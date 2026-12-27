// kui-bench 的 Ultralight 实现（2.0.0-beta.3，Free 档）：官方应用框架 AppCore（App::Create → Window::Create → AddPanel），
// 写法照 SDK 自带的 samples/02-basic-app、05-javascript-bridge、06-dom-api；页面是与 Electron / Tauri / Wails 共用的 impl/web/，原样使用。
//
// 分工（spec/SPEC.md §7.9）：
//   - 页面：impl/web/ 的 HTML / CSS / JS 在 Ultralight 的 JavaScriptCore（Free 档没有 JIT）里照常执行，建表、日志流、设置屏交互都是页面脚本；
//   - 宿主（本文件）：窗口、命令行、stdin、BENCH 打点；`window.benchHost` 在 LoadListener::OnWindowObjectReady 里用 JavaScriptCore C API 注入；
//   - 「从原生代码更新 1000 格」主实现：stdin 线程 → App::PostTask（官方线程安全入口）→ 主线程用 2.0 的 C++ DOM 接口（dom::Element::textContent、
//     classList.toggle）直接改；对照 `--update-path eval`：View::EvaluateScript 调页面脚本的 bench.update(seq)。
// 命令行与 stdin 协议见 spec/SPEC.md §5。
#include <AppCore/App.h>
#include <AppCore/Window.h>
#include <JavaScriptCore/JavaScript.h>
#include <Ultralight/DOM.h>
#include <Ultralight/Ultralight.h>

#include <windows.h>
#include <shellapi.h>

#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

using namespace ultralight;

namespace {

int64_t qpc() {
    LARGE_INTEGER v;
    QueryPerformanceCounter(&v);
    return v.QuadPart;
}
// 进程入口最早能取到的时刻：全局对象在 main 之前构造
const int64_t g_t0 = qpc();

std::mutex g_outMutex;
void emit(const std::string& line) {
    std::lock_guard<std::mutex> lock(g_outMutex);
    std::fwrite(line.data(), 1, line.size(), stdout);
    std::fputc('\n', stdout);
    std::fflush(stdout);
}

std::string w2u8(const std::wstring& w) {
    if (w.empty()) return {};
    int n = WideCharToMultiByte(CP_UTF8, 0, w.data(), static_cast<int>(w.size()), nullptr, 0, nullptr, nullptr);
    std::string s(static_cast<size_t>(n), '\0');
    WideCharToMultiByte(CP_UTF8, 0, w.data(), static_cast<int>(w.size()), s.data(), n, nullptr, nullptr);
    return s;
}

struct Options {
    std::string screen = "dashboard";
    std::string theme = "light";
    int rows = 10000;
    int logPreload = 0;
    int logInterval = 50;
    int logMax = 1000;
    std::string dumpData;
    std::string tableMode = "full";      // full = 1 万个真实 div.row（主实现）；virtual = 手写窗口化对照组（impl/web 的 table=virtual）
    std::string updatePath = "dom";      // dom = 2.0 的 C++ DOM 接口（主实现，仅 table=full）；eval = View::EvaluateScript 调页面脚本（对照）
    int cpu = 0;                         // 1 = Settings::force_cpu_renderer（对照组；默认用 D3D11 的 GPU 渲染器）
    int inspector = 0;                   // 1 = 就绪后 View::CreateLocalInspectorView（能力项实测用，不属于测量）
    int probeFirstFrame = 0;             // 1 = 就绪后轮询读回窗口像素，量就绪标记第一次出现的时刻（桌面不在合成时的首帧上屏后备口径，探针，不属于契约）
    int probeLayout = 0;                 // 1 = 就绪后读一次表体 scrollHeight 并打一行 BENCH layout（spec/SPEC.md §6.10）
};

Options parse(int argc, wchar_t** argv) {
    Options o;
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = w2u8(argv[i]), v = w2u8(argv[i + 1]);
        if (k == "--screen") o.screen = v;
        else if (k == "--theme") o.theme = v;
        else if (k == "--rows") o.rows = std::atoi(v.c_str());
        else if (k == "--log-preload") o.logPreload = std::atoi(v.c_str());
        else if (k == "--log-interval") o.logInterval = std::atoi(v.c_str());
        else if (k == "--log-max") o.logMax = std::atoi(v.c_str());
        else if (k == "--dump-data") o.dumpData = v;
        else if (k == "--table-mode") o.tableMode = v;
        else if (k == "--update-path") o.updatePath = v;
        else if (k == "--cpu-renderer") o.cpu = std::atoi(v.c_str());
        else if (k == "--ul-inspector") o.inspector = std::atoi(v.c_str());
        else if (k == "--probe-firstframe") o.probeFirstFrame = std::atoi(v.c_str());
        else if (k == "--probe-layout") o.probeLayout = std::atoi(v.c_str());
    }
    return o;
}

// ---- §4 / §5.3 的数据公式（只用到更新的数值与格式化；表格数据由页面脚本生成） ----
uint32_t updateCents(uint32_t i, uint32_t seq) {
    return static_cast<uint32_t>((static_cast<uint64_t>(i) * 7919 + static_cast<uint64_t>(seq) * 104729) % 10000000);
}
std::string money(uint32_t c) {
    char b[32];
    std::snprintf(b, sizeof b, "%u.%02u", c / 100, c % 100);
    return b;
}

std::filesystem::path u8p(const std::string& s) { return std::filesystem::path(std::u8string(s.begin(), s.end())); }
std::string u8s(const std::filesystem::path& p) { std::u8string u = p.u8string(); return std::string(u.begin(), u.end()); }

bool writeFile(const std::string& path, const std::string& data) {
    std::ofstream f(u8p(path), std::ios::binary);
    f.write(data.data(), static_cast<std::streamsize>(data.size()));
    return static_cast<bool>(f);
}

std::string utf8(const ultralight::String& s) {
    String8 u = s.utf8();
    return std::string(u.data(), u.length());
}

std::string jsToUtf8(JSContextRef ctx, JSValueRef v) {
    JSStringRef js = JSValueToStringCopy(ctx, v, nullptr);
    size_t cap = JSStringGetMaximumUTF8CStringSize(js);
    std::string out(cap, '\0');
    size_t n = JSStringGetUTF8CString(js, out.data(), cap);
    JSStringRelease(js);
    out.resize(n ? n - 1 : 0);
    return out;
}

// 日志：库默认在 %APPDATA%/<developer_name>/<app_name>/ultralight.log 写文件（系统盘，官方没有选项改这个位置；APPDATA 环境变量无效，
// 实测库用 SHGetKnownFolderPath）。官方允许在 App::Create() 之前自己设 Platform::set_logger()，库就不再装它的文件日志：
// 这里写到 <BENCH_DATA_DIR>/ultralight/ultralight.log（没有 BENCH_DATA_DIR 时写 stderr）。
class FileLogger : public Logger {
public:
    explicit FileLogger(const std::string& path) { if (!path.empty()) f_.open(u8p(path), std::ios::app | std::ios::binary); }
    void LogMessage(LogLevel level, const String& message) override {
        std::lock_guard<std::mutex> lock(m_);
        static const char* const names[] = {"FATAL", "ERROR", "WARN", "INFO", "DEBUG"};
        std::string line = std::string("[") + names[static_cast<int>(level) % 5] + "] " + utf8(message) + "\n";
        if (f_.is_open()) { f_.write(line.data(), static_cast<std::streamsize>(line.size())); f_.flush(); }
        else std::fwrite(line.data(), 1, line.size(), stderr);
    }
private:
    std::mutex m_;
    std::ofstream f_;
};

// ---- 应用 ----
class BenchApp;
BenchApp* g_app = nullptr;

class BenchApp : public WindowListener, public LoadListener, public ViewListener {
public:
    Options opt;
    std::unique_ptr<FileLogger> logger_;
    RefPtr<App> app_;
    RefPtr<Window> window_;
    RefPtr<Panel> panel_;
    RefPtr<Window> inspectorWindow_;
    RefPtr<Panel> inspectorPanel_;
    int64_t tInit = 0, tWindow = 0, tLoaded = 0;
    bool readySent = false;
    std::atomic<bool> stdinStarted{false};
    std::vector<dom::Element> valueCells;   // table=full 时前 1000 行的数值格（就绪时一次选出，update 时直接改）
    dom::Element body;
    // eval 路径里，页面经 benchHost.updated 回报 start / done；recv 由 stdin 线程记下，按 seq 对应
    std::mutex recvMutex;
    std::vector<std::pair<uint32_t, int64_t>> recvTimes;

    View* view() { return panel_->view().get(); }

    void create() {
        Settings settings;
        settings.developer_name = "kui-bench";
        settings.app_name = "ultralight";
        settings.force_cpu_renderer = opt.cpu != 0;
        Config config;
        const char* dataDir = std::getenv("BENCH_DATA_DIR");
        if (dataDir && *dataDir) {
            // 数据盘上的会话数据目录（缓存、cookie 等）；日志见 FileLogger
            std::filesystem::path p = u8p(dataDir) / "ultralight" / "cache";
            std::filesystem::create_directories(p);
            config.cache_path = u8s(p).c_str();
        }
        std::string logPath;
        if (dataDir && *dataDir) logPath = u8s(u8p(dataDir) / "ultralight" / "ultralight.log");
        logger_ = std::make_unique<FileLogger>(logPath);
        Platform::instance().set_logger(logger_.get());
        app_ = App::Create(settings, config);
        tInit = qpc();
        // 客户区 1280 × 800（逻辑像素）、标题 Bench、可改大小的标志不给；先隐藏，页面载入并稳定后再显示（官方推荐写法，见 sample 02）
        window_ = Window::Create(app_->main_monitor(), 1280, 800, false, WindowFlags::Titled | WindowFlags::Hidden);
        window_->SetTitle("Bench");
        window_->set_listener(this);
        panel_ = window_->AddPanel();
        tWindow = qpc();
        view()->set_load_listener(this);
        view()->set_view_listener(this);

        std::string url = "file:///web/" + opt.screen + ".html?theme=" + opt.theme + "&rows=" + std::to_string(opt.rows) +
                          "&table=" + opt.tableMode + "&logPreload=" + std::to_string(opt.logPreload) +
                          "&logInterval=" + std::to_string(opt.logInterval) + "&logMax=" + std::to_string(opt.logMax);
        view()->LoadURL(url.c_str());
        tLoaded = qpc();
        window_->ShowWhenReady();
    }

    void run() { app_->Run(); }

    // ---- WindowListener ----
    void OnClose(ultralight::Window* window) override {
        if (window == window_.get()) app_->Quit();
    }

    // ---- ViewListener：检查器（能力项实测用） ----
    RefPtr<View> OnCreateInspectorView(ultralight::View* caller, bool is_local, const String& inspected_url) override {
        inspectorWindow_ = Window::Create(app_->main_monitor(), 1000, 700, false, WindowFlags::Titled | WindowFlags::Resizable);
        inspectorWindow_->SetTitle("Bench Inspector");
        inspectorWindow_->set_listener(this);
        inspectorPanel_ = inspectorWindow_->AddPanel();
        return inspectorPanel_->view();
    }

    // ---- LoadListener ----
    // window 对象就绪、页面脚本还没跑：注入 window.benchHost（JavaScriptCore C API）
    void OnWindowObjectReady(ultralight::View* caller, uint64_t frame_id, bool is_main_frame, const String& url) override {
        if (!is_main_frame) return;
        RefPtr<JSContext> lock = caller->LockJSContext();
        JSContextRef ctx = lock->ctx();
        JSObjectRef global = JSContextGetGlobalObject(ctx);
        JSObjectRef host = JSObjectMake(ctx, nullptr, nullptr);
        auto add = [&](const char* name, JSObjectCallAsFunctionCallback cb) {
            JSStringRef n = JSStringCreateWithUTF8CString(name);
            JSObjectSetProperty(ctx, host, n, JSObjectMakeFunctionWithCallback(ctx, n, cb), kJSPropertyAttributeNone, nullptr);
            JSStringRelease(n);
        };
        add("now", &BenchApp::jsNow);
        add("ready", &BenchApp::jsReady);
        add("onUpdate", &BenchApp::jsOnUpdate);
        add("updated", &BenchApp::jsUpdated);
        add("onDump", &BenchApp::jsOnDump);
        JSStringRef hn = JSStringCreateWithUTF8CString("benchHost");
        JSObjectSetProperty(ctx, global, hn, host, kJSPropertyAttributeDontDelete, nullptr);
        JSStringRelease(hn);
    }

    static JSValueRef jsNow(JSContextRef ctx, JSObjectRef, JSObjectRef, size_t, const JSValueRef[], JSValueRef*) {
        return JSValueMakeNumber(ctx, static_cast<double>(qpc()));   // QPC 原始计数，同步返回，不需要时钟标定
    }
    static JSValueRef jsReady(JSContextRef ctx, JSObjectRef, JSObjectRef, size_t argc, const JSValueRef argv[], JSValueRef*) {
        double t = argc > 0 ? JSValueToNumber(ctx, argv[0], nullptr) : static_cast<double>(qpc());
        g_app->onPageReady(static_cast<int64_t>(t));
        return JSValueMakeUndefined(ctx);
    }
    // 页面注册的更新回调：保存成全局 __benchEval，eval 路径里由 View::EvaluateScript 调它（host.js 的包装：量 start / done 再 benchHost.updated 回报）
    static JSValueRef jsOnUpdate(JSContextRef ctx, JSObjectRef, JSObjectRef, size_t argc, const JSValueRef argv[], JSValueRef*) {
        if (argc > 0) {
            JSObjectRef global = JSContextGetGlobalObject(ctx);
            JSStringRef n = JSStringCreateWithUTF8CString("__benchEval");
            JSObjectSetProperty(ctx, global, n, argv[0], kJSPropertyAttributeNone, nullptr);
            JSStringRelease(n);
        }
        return JSValueMakeUndefined(ctx);
    }
    static JSValueRef jsUpdated(JSContextRef ctx, JSObjectRef, JSObjectRef, size_t argc, const JSValueRef argv[], JSValueRef*) {
        if (argc >= 3) {
            uint32_t seq = static_cast<uint32_t>(JSValueToNumber(ctx, argv[0], nullptr));
            int64_t start = static_cast<int64_t>(JSValueToNumber(ctx, argv[1], nullptr));
            int64_t done = static_cast<int64_t>(JSValueToNumber(ctx, argv[2], nullptr));
            g_app->reportUpdate(seq, start, done);
        }
        return JSValueMakeUndefined(ctx);
    }
    static JSValueRef jsOnDump(JSContextRef ctx, JSObjectRef, JSObjectRef, size_t, const JSValueRef[], JSValueRef*) {
        return JSValueMakeUndefined(ctx);   // dump 由宿主按需读：eval 路径用 bench.dump()，dom 路径读 DOM（doDump）
    }

    void reportUpdate(uint32_t seq, int64_t start, int64_t done) {
        int64_t recv = 0;
        {
            std::lock_guard<std::mutex> lock(recvMutex);
            for (size_t i = 0; i < recvTimes.size(); ++i)
                if (recvTimes[i].first == seq) { recv = recvTimes[i].second; recvTimes.erase(recvTimes.begin() + static_cast<long>(i)); break; }
        }
        emit("BENCH update seq=" + std::to_string(seq) + " recv=" + std::to_string(recv) + " start=" + std::to_string(start) +
             " done=" + std::to_string(done));
    }

    // 页面脚本末尾（host.js）调 benchHost.ready(t)：内容已建好
    void onPageReady(int64_t built) {
        if (readySent) return;
        readySent = true;
        dom::Document doc(view());
        body = doc.querySelector("body");
        int64_t tCache0 = qpc();
        if (opt.screen == "dashboard" && opt.tableMode == "full" && opt.updatePath == "dom") {
            // 前 1000 行的数值格：一次选出来存着（Electron 的 valueCells、KUI 的 valueCells 同位）
            dom::ElementList cells = doc.querySelectorAll(".row:nth-child(-n+1000) .c-value");
            valueCells.reserve(cells.length());
            for (size_t i = 0; i < cells.length(); ++i) valueCells.push_back(cells[i]);
        }
        int64_t tReady = qpc();
        emit("BENCH ready start=" + std::to_string(g_t0) + " ready=" + std::to_string(tReady) + " init=" + std::to_string(tInit) +
             " window=" + std::to_string(tWindow) + " loaded=" + std::to_string(tLoaded) + " built=" + std::to_string(built) +
             " cached=" + std::to_string(tReady - tCache0) + " cells=" + std::to_string(valueCells.size()));
        emit(std::string("BENCH backend ") + (view()->is_accelerated() ? "gpu" : "cpu"));
        {
            RECT cr{0, 0, 0, 0};
            HWND h = static_cast<HWND>(window_->native_handle());
            GetClientRect(h, &cr);
            emit("BENCH client " + std::to_string(cr.right - cr.left) + "x" + std::to_string(cr.bottom - cr.top));
        }
        if (opt.probeFirstFrame > 0) app_->PostTask([this] { pollFirstFrame(qpc(), 0); });
        if (opt.probeLayout > 0) {
            int64_t l0 = qpc();
            std::string r = utf8(view()->EvaluateScript("document.getElementById('table-body').scrollHeight + ' ' + document.getElementById('table-body').clientHeight"));
            int64_t l1 = qpc();
            emit("BENCH layout start=" + std::to_string(l0) + " done=" + std::to_string(l1) + " size=" + r);
        }
        if (!opt.dumpData.empty()) {
            std::string path = opt.dumpData;
            app_->PostTask([this, path] { doDump(path, false); });
        }
        if (opt.inspector) view()->CreateLocalInspectorView();
        startStdin();
    }

    // ---- 主线程上执行 stdin 命令（App::PostTask：官方线程安全入口，会唤醒主循环） ----
    void doUpdate(uint32_t seq, int64_t recv) {
        if (opt.updatePath == "dom" && !valueCells.empty()) {
            int64_t start = qpc();
            // 2.0 的 C++ DOM 接口：直接改 1000 个格子的文本并切换标记类名，页面脚本不参与
            for (size_t i = 0; i < valueCells.size(); ++i) {
                std::string t = money(updateCents(static_cast<uint32_t>(i), seq));
                valueCells[i].textContent = t.c_str();
            }
            body.classList.toggle("upd-odd", seq % 2 == 1);
            int64_t done = qpc();
            emit("BENCH update seq=" + std::to_string(seq) + " recv=" + std::to_string(recv) + " start=" + std::to_string(start) +
                 " done=" + std::to_string(done));
        } else {
            // 对照 / table=virtual：View::EvaluateScript 调页面脚本（host.js 的包装量 start / done，经 benchHost.updated 回报）
            {
                std::lock_guard<std::mutex> lock(recvMutex);
                recvTimes.emplace_back(seq, recv);
            }
            String exc;
            view()->EvaluateScript(("window.__benchEval(" + std::to_string(seq) + ")").c_str(), &exc);
            if (!exc.empty()) emit("BENCH error eval " + utf8(exc));
        }
    }

    void doDump(const std::string& path, bool reply) {
        bool ok;
        if (opt.updatePath == "dom" && opt.tableMode == "full" && opt.screen == "dashboard") {
            // 数据在 DOM 里（原生改过的值只有 DOM 知道）：逐行读六个格子
            dom::Document doc(view());
            dom::ElementList rows = doc.querySelectorAll("#table-body .row");
            std::string out;
            out.reserve(rows.length() * 64);
            for (size_t i = 0; i < rows.length(); ++i) {
                dom::ElementList cells = rows[i].children();
                for (size_t c = 0; c < cells.length(); ++c) {
                    std::string t(cells[c].textContent);
                    out += t;
                    out += c + 1 < cells.length() ? '\t' : '\n';
                }
            }
            ok = writeFile(path, out);
        } else {
            ok = writeFile(path, utf8(view()->EvaluateScript("window.bench.dump()")));
        }
        if (reply) emit(std::string("BENCH dumped ") + (ok ? "ok" : "fail"));
    }

    // 就绪标记（#00E676，客户区 [1244, 20, 16, 16] 的中心）是否已经出现在读回的窗口像素里
    static bool markerShown(Bitmap* bmp) {
        if (!bmp || bmp->width() < 1280 || bmp->height() < 800) return false;
        const uint8_t* d = static_cast<const uint8_t*>(static_cast<const Bitmap*>(bmp)->LockPixels());
        if (!d) return false;
        size_t off = static_cast<size_t>(28) * bmp->row_bytes() + static_cast<size_t>(1252) * 4;   // BGRA
        bool ok = std::abs(d[off + 2] - 0x00) <= 2 && std::abs(d[off + 1] - 0xE6) <= 2 && std::abs(d[off] - 0x76) <= 2;
        bmp->UnlockPixels();
        return ok;
    }

    // 桌面不在合成时的后备取图：Window::TakeScreenshot（读回窗口最近一次呈现的像素），标 capture=shot。
    // 1 万行的首帧在 BENCH ready 之后还要几秒才画出来，所以先等就绪标记出现在读回的像素里（与屏幕截图口径「先等首帧标记上屏」同位），最多等 60 s
    void doShot(const std::string& path, int64_t t0 = 0) {
        if (!t0) t0 = qpc();
        RefPtr<Bitmap> bmp = window_->TakeScreenshot();
        bool shown = markerShown(bmp.get());
        double waited = static_cast<double>(qpc() - t0) / 1e7;
        if (!shown && waited < 60.0) {
            app_->PostDelayedTask(50.0, [this, path, t0] { doShot(path, t0); });
            return;
        }
        bool ok = bmp && bmp->WritePNG(path.c_str());
        emit(std::string("BENCH shot ") + (ok ? "ok" : "fail") + (bmp ? " " + std::to_string(bmp->width()) + "x" + std::to_string(bmp->height()) : "") +
             " marker=" + (shown ? "1" : "0") + " waitedMs=" + std::to_string(static_cast<int>(waited * 1000)));
    }

    // 探针（--probe-firstframe 1，不属于契约）：就绪后每 ~5 ms 读回一次窗口像素，就绪标记第一次出现的时刻 = 首帧真正画出来的时刻
    void pollFirstFrame(int64_t t0, int polls) {
        RefPtr<Bitmap> bmp = window_->TakeScreenshot();
        if (markerShown(bmp.get())) {
            emit("BENCH firstframe t=" + std::to_string(qpc()) + " polls=" + std::to_string(polls + 1));
            return;
        }
        if (qpc() - t0 > 600000000) { emit("BENCH firstframe none"); return; }
        app_->PostDelayedTask(5.0, [this, t0, polls] { pollFirstFrame(t0, polls + 1); });
    }

    void doEval(const std::string& js) {
        String exc;
        std::string r = utf8(view()->EvaluateScript(js.c_str(), &exc));
        emit("BENCH eval " + r + (!exc.empty() ? " [exception: " + utf8(exc) + "]" : ""));
    }

    void startStdin() {
        if (stdinStarted.exchange(true)) return;
        std::thread([this] {
            HANDLE in = GetStdHandle(STD_INPUT_HANDLE);
            if (in == nullptr || in == INVALID_HANDLE_VALUE) return;
            std::string buf;
            char chunk[4096];
            uint32_t seq = 0;
            for (;;) {
                DWORD got = 0;
                if (!ReadFile(in, chunk, sizeof chunk, &got, nullptr) || got == 0) return;
                buf.append(chunk, got);
                size_t nl;
                while ((nl = buf.find('\n')) != std::string::npos) {
                    std::string line = buf.substr(0, nl);
                    buf.erase(0, nl + 1);
                    if (!line.empty() && line.back() == '\r') line.pop_back();
                    int64_t recv = qpc();
                    if (line == "update") {
                        uint32_t s = ++seq;
                        app_->PostTask([this, s, recv] { doUpdate(s, recv); });
                    } else if (line.rfind("dump ", 0) == 0) {
                        std::string p = line.substr(5);
                        app_->PostTask([this, p] { doDump(p, true); });
                    } else if (line.rfind("shot ", 0) == 0) {
                        std::string p = line.substr(5);
                        app_->PostTask([this, p] { doShot(p); });
                    } else if (line.rfind("eval ", 0) == 0) {
                        std::string j = line.substr(5);
                        app_->PostTask([this, j] { doEval(j); });
                    } else if (line.rfind("ishot ", 0) == 0) {   // 能力项实测用：检查器窗口的读回截图
                        std::string pth = line.substr(6);
                        app_->PostTask([this, pth] {
                            RefPtr<Bitmap> b = inspectorWindow_ ? inspectorWindow_->TakeScreenshot() : RefPtr<Bitmap>();
                            bool ok = b && b->WritePNG(pth.c_str());
                            emit(std::string("BENCH ishot ") + (ok ? "ok" : "fail"));
                        });
                    } else if (line == "reload") {   // 能力项实测用：View::Reload()，页面重新载入后会再打一行 BENCH ready
                        app_->PostTask([this] { readySent = false; valueCells.clear(); int64_t r = qpc(); view()->Reload(); emit("BENCH reload called t=" + std::to_string(r)); });
                    } else if (line == "quit") {
                        app_->PostTask([this] { app_->Quit(); });
                        return;
                    }
                }
            }
        }).detach();
    }
};

}  // namespace

int main() {
    int argc = 0;
    wchar_t** argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    Options o = parse(argc, argv);
    LocalFree(argv);

    BenchApp bench;
    g_app = &bench;
    bench.opt = o;
    bench.create();
    bench.run();
    emit("BENCH exit");
    return 0;
}
