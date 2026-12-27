// kui-bench 的 Wails v3 实现：契约见 spec/SPEC.md §5。
// 官方推荐写法：`wails3 init -t vanilla` 的模板结构（application.New + Services + Assets + app.Window.NewWithOptions + go:embed 前端产物），
// 页面是 impl/web 里的共用前端，经资源服务器中间件注入的 window.benchHost 与 Go 通信（host_init.js）。
package main

import (
	"bufio"
	"bytes"
	"embed"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"

	"bench/aastart"

	"github.com/wailsapp/wails/v3/pkg/application"
)

// 前端产物（frontend/dist）由 `wails3 build` 的 build:frontend 任务生成：web/ 与 assets/fonts/ 并列，原样嵌进 exe。
//
//go:embed all:frontend/dist
var assets embed.FS

// 页面载入前注入的桥接脚本（window.benchHost），与 Electron 的 preload.js、Tauri 的 host_init.js 同位。
//
//go:embed host_init.js
var hostInitJS []byte

// 外框比客户区多出的像素（96 DPI，WS_OVERLAPPEDWINDOW 创建后再去掉可调整大小的边框，实测）
const frameW, frameH = 16, 39

const cdpPort = 9343 // 后备取图：WebView2 的远程调试端口（Electron 9341、Tauri 9342）

func emit(line string) {
	// 立即 flush：直接写 os.Stdout（Go 的 os.File 没有用户态缓冲）
	_, _ = os.Stdout.WriteString(line + "\n")
}

// ---------------------------------------------------------------- 启动参数
type opts struct {
	screen, theme, dumpData, tableMode      string
	rows, logPreload, logInterval, logMax   int
	cdp, evalPath                           bool
}

func parseArgs() opts {
	o := opts{screen: "dashboard", theme: "light", rows: 10000, logInterval: 50, logMax: 1000, tableMode: "full"}
	a := os.Args[1:]
	for i := 0; i+1 < len(a); {
		k, v := a[i], a[i+1]
		atoi := func(def int) int {
			if n, err := strconv.Atoi(v); err == nil {
				return n
			}
			return def
		}
		switch k {
		case "--screen":
			o.screen = v
		case "--theme":
			o.theme = v
		case "--rows":
			o.rows = atoi(10000)
		case "--log-preload":
			o.logPreload = atoi(0)
		case "--log-interval":
			o.logInterval = atoi(50)
		case "--log-max":
			o.logMax = atoi(1000)
		case "--dump-data":
			o.dumpData = v
		case "--table-mode":
			o.tableMode = v
		case "--bench-cdp":
			o.cdp = v != "0"
		case "--update-path":
			o.evalPath = v == "eval" // 对照组：window.ExecJS 直接执行脚本（默认是事件系统 app.Event.Emit）
		default:
			i++
			continue
		}
		i += 2
	}
	return o
}

// ---------------------------------------------------------------- 共享状态
type shared struct {
	o                      opts
	start                  int64
	initT, windowT, loaded atomic.Int64
	readySent              atomic.Bool
	seq                    atomic.Uint32
	mu                     sync.Mutex
	pending                map[uint32]int64 // seq → recv 时刻
	dumpWaiters            []dumpWaiter
	app                    *application.App
	win                    *application.WebviewWindow
}

type dumpWaiter struct {
	path     string
	announce bool
}

var sh = &shared{start: aastart.T, pending: map[uint32]int64{}}

func requestDump(path string, announce bool) {
	sh.mu.Lock()
	sh.dumpWaiters = append(sh.dumpWaiters, dumpWaiter{path, announce})
	sh.mu.Unlock()
	sh.app.Event.Emit("bench:dump", 0)
}

func handleCommand(line string, recv int64) {
	line = strings.TrimSpace(line)
	word := line
	if i := strings.IndexAny(line, " \t"); i >= 0 {
		word = line[:i]
	}
	switch word {
	case "update":
		seq := sh.seq.Add(1)
		sh.mu.Lock()
		sh.pending[seq] = recv
		sh.mu.Unlock()
		if sh.o.evalPath {
			// 对照组：window.ExecJS（与事件系统不是同一口径，见 spec/SPEC.md §7.8 第 3 条）
			sh.win.ExecJS(fmt.Sprintf("window.__benchEval&&window.__benchEval(%d)", seq))
			return
		}
		sh.app.Event.Emit("bench:update", seq) // 官方的 Go → 前端路径
	case "dump":
		requestDump(strings.TrimSpace(line[len("dump"):]), true) // stdin 的 dump 才打 BENCH dumped；--dump-data 不打
	case "quit":
		sh.app.Quit()
	}
}

// stdin 在后台 goroutine 读（契约要求不阻塞 UI 线程）；读到一行立刻取 QPC，再经事件推给页面。
func startStdin() {
	go func() {
		r := bufio.NewReaderSize(os.Stdin, 1<<16)
		for {
			line, err := r.ReadString('\n')
			recv := aastart.QPC()
			if len(strings.TrimSpace(line)) > 0 {
				handleCommand(line, recv)
			}
			if err != nil {
				if err != io.EOF {
					_ = err
				}
				sh.app.Quit()
				return
			}
		}
	}()
}

// ---------------------------------------------------------------- 绑定给页面的服务（官方 Services：导出方法自动生成绑定）
type BenchService struct{}

// Ready：页面报告「内容已建好」。t 是页面里的 now()（已标定到 QPC）；rttMs 是时钟标定的最短往返。
func (b *BenchService) Ready(t int64, rttMs float64) {
	goRecv := aastart.QPC() // Go 收到页面「内容已建好」的时刻；与 t 的差 = 调用的投递延迟
	if sh.readySent.Swap(true) {
		return
	}
	emit(fmt.Sprintf("BENCH ready start=%d ready=%d init=%d window=%d loaded=%d built=%d gorecv=%d",
		sh.start, t, sh.initT.Load(), sh.windowT.Load(), sh.loaded.Load(), t, goRecv))
	emit(fmt.Sprintf("BENCH clock rtt_us=%d", int64(rttMs*1000+0.5)))
	if sh.o.cdp {
		emit(fmt.Sprintf("BENCH devtools port=%d", cdpPort))
	}
	if sh.o.dumpData != "" {
		requestDump(sh.o.dumpData, false)
	}
	startStdin()
}

// Updated：页面改完 DOM 后回报这次更新的 start / done（页面里的 now()）。
func (b *BenchService) Updated(seq uint32, start, done int64) {
	sh.mu.Lock()
	recv := sh.pending[seq]
	delete(sh.pending, seq)
	sh.mu.Unlock()
	emit(fmt.Sprintf("BENCH update seq=%d recv=%d start=%d done=%d", seq, recv, start, done))
}

// DumpResult：页面把当前表格文本（§4.2 格式）交回来，Go 写文件。
func (b *BenchService) DumpResult(text string) {
	sh.mu.Lock()
	var w dumpWaiter
	have := len(sh.dumpWaiters) > 0
	if have {
		w = sh.dumpWaiters[0]
		sh.dumpWaiters = sh.dumpWaiters[1:]
	}
	sh.mu.Unlock()
	if !have {
		return
	}
	err := os.WriteFile(w.path, []byte(text), 0o644)
	if w.announce {
		if err == nil {
			emit("BENCH dumped ok")
		} else {
			emit("BENCH dumped fail")
		}
	}
}

// ---------------------------------------------------------------- 资源服务器中间件（官方扩展点 AssetOptions.Middleware）
// 1) /bench/clock：同步 XHR 标定 QPC（页面里只有 performance.now()，见 host_init.js）；
// 2) /bench/host_init.js：桥接脚本；
// 3) 对 HTML 响应在 <head> 里注入桥接脚本与 Wails 运行时（页面是与 Electron / Tauri 共用的 impl/web，不改）。
func benchMiddleware(next http.Handler) http.Handler {
	const inject = `<script src="/bench/host_init.js"></script><script type="module" src="/wails/runtime.js"></script>`
	return http.HandlerFunc(func(rw http.ResponseWriter, req *http.Request) {
		p := req.URL.Path
		switch {
		case p == "/bench/clock":
			rw.Header().Set("Content-Type", "text/plain")
			rw.Header().Set("Cache-Control", "no-store")
			_, _ = fmt.Fprintf(rw, "%d %d", aastart.QPC(), aastart.Freq())
			return
		case p == "/bench/host_init.js":
			rw.Header().Set("Content-Type", "application/javascript")
			_, _ = rw.Write(hostInitJS)
			return
		case req.Method == http.MethodGet && strings.HasSuffix(p, ".html"):
			sh.loaded.CompareAndSwap(0, aastart.QPC())
			rec := httptest.NewRecorder()
			next.ServeHTTP(rec, req)
			res := rec.Result()
			body, _ := io.ReadAll(res.Body)
			if res.StatusCode == http.StatusOK {
				body = bytes.Replace(body, []byte("<head>"), []byte("<head>"+inject), 1)
			}
			for k, v := range res.Header {
				if strings.EqualFold(k, "Content-Length") {
					continue
				}
				rw.Header()[k] = v
			}
			rw.WriteHeader(res.StatusCode)
			_, _ = rw.Write(body)
			return
		}
		next.ServeHTTP(rw, req)
	})
}

func main() {
	sh.o = parseArgs()
	o := sh.o

	wopts := application.WindowsOptions{}
	// 用户数据目录（WebView2 的缓存等）：默认在 %APPDATA%\<exe 名>（系统盘），测评机系统盘几乎没有空间，
	// 测量脚本经 BENCH_DATA_DIR 指到数据盘上一个固定目录（跨轮保留）。官方选项：Windows.WebviewUserDataPath
	if d := os.Getenv("BENCH_DATA_DIR"); d != "" {
		wopts.WebviewUserDataPath = filepath.Join(d, "wails")
	}
	// 后备取图（只在桌面不在合成时用）：WebView2 的远程调试端口，官方选项 Windows.AdditionalBrowserArgs
	if o.cdp {
		wopts.AdditionalBrowserArgs = []string{fmt.Sprintf("--remote-debugging-port=%d", cdpPort)}
	}

	app := application.New(application.Options{
		Name:        "bench",
		Description: "kui-bench",
		Services: []application.Service{
			application.NewService(&BenchService{}),
		},
		Assets: application.AssetOptions{
			Handler:    application.AssetFileServerFS(assets),
			Middleware: benchMiddleware,
		},
		Windows: wopts,
	})
	sh.app = app
	sh.initT.Store(aastart.QPC())

	page := "dashboard"
	if o.screen == "log" || o.screen == "settings" {
		page = o.screen
	}
	url := fmt.Sprintf("/web/%s.html?theme=%s&rows=%d&logPreload=%d&logInterval=%d&logMax=%d&table=%s",
		page, o.theme, o.rows, o.logPreload, o.logInterval, o.logMax, o.tableMode)

	sh.win = app.Window.NewWithOptions(application.WebviewWindowOptions{
		Name:                "main",
		Title:               "Bench",
		// Wails 的 Width / Height 是窗口外框尺寸（含标题栏与边框），契约要的是客户区 1280 × 800：
		// 96 DPI 下实测外框比客户区多 16 × 39（边框 + 标题栏），所以这里加上；实测核对见 spec/SPEC.md §7.8 第 8 条
		Width:               1280 + frameW,
		Height:              800 + frameH,
		DisableResize:       true,
		MaximiseButtonState: application.ButtonDisabled,
		URL:                 url,
	})
	sh.windowT.Store(aastart.QPC())

	err := app.Run()
	emit("BENCH exit")
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
