// kui-bench 的 Sciter.JS 实现：官方 SDK 的 C++ 宿主（sciter-x-window.hpp 的 sciter::window + sciter-main.cpp 的入口，写法照 demos/gsciter、demos/usciter）。
//
// 页面是 web/ 里的 .htm / .css / .js（Sciter 方言版本，改动见 spec/SPEC.md §7.3）。分工：
//   - 窗口、命令行、stdin、BENCH 打点、日志流、整表（--table-mode full）对照组：本文件，直接用 sciter::dom::element 改 DOM；
//   - 仪表盘虚拟列表（主实现，官方 behavior:virtual-list）与设置屏交互：web/bench.js，原生侧在收到 update 时调用脚本函数 benchUpdate(seq)。
// 命令行与 stdin 协议见 spec/SPEC.md §5。
#include "sciter-x-window.hpp"
#include "sciter-x-dom.hpp"
#include "sciter-x-threads.h"
#include "aux-cvt.h"

#include <windows.h>

#include <atomic>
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

namespace {

int64_t qpc() {
    LARGE_INTEGER v;
    QueryPerformanceCounter(&v);
    return v.QuadPart;
}
// 进程入口最早能取到的时刻：全局对象在 wmain 之前构造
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
std::wstring u82w(const std::string& s) {
    if (s.empty()) return {};
    int n = MultiByteToWideChar(CP_UTF8, 0, s.data(), static_cast<int>(s.size()), nullptr, 0);
    std::wstring w(static_cast<size_t>(n), L'\0');
    MultiByteToWideChar(CP_UTF8, 0, s.data(), static_cast<int>(s.size()), w.data(), n);
    return w;
}

sciter::value sv(const std::string& s) {
    std::wstring w = u82w(s);
    return sciter::value::make_string(w.c_str(), w.size());
}

struct Options {
    std::string screen = "dashboard";
    std::string theme = "light";
    int rows = 10000;
    int logPreload = 0;
    int logInterval = 50;
    int logMax = 1000;
    std::string dumpData;
    std::string tableMode = "virtual";  // virtual = 官方 behavior:virtual-list（主实现）；full = 整表真实 DOM，原生直接改（对照组）
    int probeLayout = 0;                // 1 = 就绪后读一次表体 scrollHeight，量首次整页布局耗时（spec/SPEC.md §6.10）
    std::string gfx;                    // 空 = 引擎默认（主测量只用默认）；d2d / skia-raster / skia-gpu / gdi / warp 供另列的对照组
    int sciterDebug = 0;                // 1 = 打开 Sciter 的调试模式（inspector 可连），能力项实测用，不属于测量
};

Options parse(const std::vector<sciter::string>& argv) {
    Options o;
    for (size_t i = 1; i + 1 < argv.size(); i += 2) {
        std::string k = w2u8(argv[i]), v = w2u8(argv[i + 1]);
        if (k == "--screen") o.screen = v;
        else if (k == "--theme") o.theme = v;
        else if (k == "--rows") o.rows = std::atoi(v.c_str());
        else if (k == "--log-preload") o.logPreload = std::atoi(v.c_str());
        else if (k == "--log-interval") o.logInterval = std::atoi(v.c_str());
        else if (k == "--log-max") o.logMax = std::atoi(v.c_str());
        else if (k == "--dump-data") o.dumpData = v;
        else if (k == "--table-mode") o.tableMode = v;
        else if (k == "--probe-layout") o.probeLayout = std::atoi(v.c_str());
        else if (k == "--sciter-gfx") o.gfx = v;
        else if (k == "--sciter-debug") o.sciterDebug = std::atoi(v.c_str());
    }
    return o;
}

// ---- 数据（spec/SPEC.md §4，与 harness/benchdata.py 逐字节相同；整表对照组与日志流在原生侧用） ----
struct XorShift32 {
    uint32_t s;
    uint32_t next() {
        uint32_t x = s;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        s = x;
        return x;
    }
};

const char* const SYL[] = {"ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo"};
const char* const STATUS[] = {"运行中", "已暂停", "异常", "已完成"};
const char* const REGION[] = {"cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"};
const char* const LEVEL[] = {"INFO", "INFO", "INFO", "INFO", "DEBUG", "DEBUG", "WARN", "ERROR"};
const char* const SRC[] = {"gateway", "scheduler", "storage", "auth", "billing", "worker"};
const char* const VERB[] = {"接收", "完成", "重试", "转发", "丢弃", "缓存"};

struct Row {
    std::string id, name, region, time;
    int status = 0;
    uint32_t cents = 0;
};

std::string money(uint32_t c) {
    char b[32];
    std::snprintf(b, sizeof b, "%u.%02u", c / 100, c % 100);
    return b;
}
std::string clock2(uint32_t t) {
    char b[16];
    std::snprintf(b, sizeof b, "%02u:%02u:%02u", t / 3600, t / 60 % 60, t % 60);
    return b;
}
uint32_t updateCents(uint32_t i, uint32_t seq) {
    return static_cast<uint32_t>((static_cast<uint64_t>(i) * 7919 + static_cast<uint64_t>(seq) * 104729) % 10000000);
}

std::vector<Row> tableRows(int n) {
    XorShift32 rng{0x12345678u};
    std::vector<Row> rows(static_cast<size_t>(n));
    for (int i = 0; i < n; ++i) {
        uint32_t r[7];
        for (auto& v : r) v = rng.next();
        Row& row = rows[static_cast<size_t>(i)];
        row.id = std::to_string(i + 1);
        row.name = std::string(SYL[r[0] % 16]) + SYL[r[1] % 16] + "-" + std::to_string(100 + r[2] % 900);
        row.status = static_cast<int>(r[3] % 4);
        row.region = REGION[r[4] % 6];
        row.cents = r[5] % 10000000;
        row.time = clock2(r[6] % 86400);
    }
    return rows;
}

std::string tsv(const std::vector<Row>& rows) {
    std::string out;
    out.reserve(rows.size() * 64);
    for (const Row& r : rows) {
        out += r.id; out += '\t'; out += r.name; out += '\t'; out += STATUS[r.status]; out += '\t';
        out += r.region; out += '\t'; out += money(r.cents); out += '\t'; out += r.time; out += '\n';
    }
    return out;
}

bool writeFile(const std::string& path, const std::string& data) {
    std::ofstream f(std::filesystem::u8path(path), std::ios::binary);
    f.write(data.data(), static_cast<std::streamsize>(data.size()));
    return static_cast<bool>(f);
}

std::filesystem::path exeDir() {
    wchar_t buf[MAX_PATH];
    DWORD n = GetModuleFileNameW(nullptr, buf, MAX_PATH);
    return std::filesystem::path(std::wstring(buf, n)).parent_path();
}

// 主线程消息：stdin 线程经 SciterPostCallback 投递（官方跨线程入口，sciter-x-api.h），wparam 指向 Cmd
struct Cmd {
    enum Kind { Update, Dump, Quit, Shot, Eval } kind;
    int64_t recv = 0;
    uint32_t seq = 0;
    std::string arg;
};

class BenchWindow : public sciter::window {
public:
    BenchWindow() : window(SW_MAIN) {}   // v6.0.5.9 起边框由页面 <html window-frame=...> 决定，没有 SW_TITLEBAR 等标志

    Options opt;
    int64_t tInit = 0, tWindow = 0, tLoaded = 0;
    bool readySent = false;
    uint32_t updateSeq = 0;

    // 整表对照组 / 日志的原生状态
    std::vector<Row> rows;
    std::vector<sciter::dom::element> valueCells;
    sciter::dom::element body, logBody, logCount;
    XorShift32 logRng{0x9E3779B9u};
    uint32_t logK = 0;
    int logShown = 0;

    sciter::dom::element rootEl() { return sciter::dom::element(sciter::dom::element::root_element(get_hwnd())); }

    // ---- 脚本经 Window.this.xcall(...) 调用的原生函数 ----
    BEGIN_FUNCTION_MAP
        FUNCTION_0("config", jsConfig);
        FUNCTION_1("ready", jsReady);
    END_FUNCTION_MAP

    sciter::value jsConfig() {
        sciter::value v;
        v.set_item("screen", sv(opt.screen));
        v.set_item("theme", sv(opt.theme));
        v.set_item("rows", sciter::value(opt.rows));
        v.set_item("tableMode", sv(opt.tableMode));
        return v;
    }

    // 脚本报告「内容建好了」（虚拟列表的第一批行 / 设置屏）；arg = Window.this.graphicsBackend
    sciter::value jsReady(sciter::value backend) {
        sendReady(w2u8(backend.get(L"")));
        return sciter::value();
    }

    void setBodyClass(bool ready, bool odd) {
        std::wstring c = u82w("screen-" + opt.screen);
        if (ready) c += L" ready";
        if (odd) c += L" upd-odd";
        body.set_attribute("class", c.c_str());
    }

    void sendReady(const std::string& backend) {
        if (readySent) return;
        readySent = true;
        setBodyClass(true, false);
        int64_t tBuilt = qpc();
        emit("BENCH ready start=" + std::to_string(g_t0) + " ready=" + std::to_string(tBuilt) + " init=" + std::to_string(tInit) +
             " window=" + std::to_string(tWindow) + " loaded=" + std::to_string(tLoaded) + " built=" + std::to_string(tBuilt));
        std::string be = backend;
        if (be.empty()) be = w2u8(rootEl().eval(L"Window.this.graphicsBackend", 27).get(L""));
        emit("BENCH backend " + be);
        {   // SciterVersion(n)：0 = 主版本 … 3 = 构建号
            std::string v;
            for (unsigned n = 0; n < 4; ++n) { if (n) v += '.'; v += std::to_string(SAPI()->SciterVersion(n)); }
            emit("BENCH sciter-version " + v);
        }
        RECT cr;
        GetClientRect(get_hwnd(), &cr);
        emit("BENCH client " + std::to_string(cr.right - cr.left) + "x" + std::to_string(cr.bottom - cr.top));
        if (!opt.dumpData.empty() && opt.tableMode == "virtual" && opt.screen == "dashboard") {
            // 虚拟列表的数据在脚本里：取出来写文件（整表对照组的数据在原生侧，buildDashboardFull 里已写）
            sciter::value s = rootEl().call_function("benchDump");
            writeFile(opt.dumpData, w2u8(s.get(L"")));
        }
        if (opt.probeLayout > 0) {
            sciter::dom::element tb = rootEl().get_element_by_id("table-body");
            POINT pos; RECT view; SIZE content;
            int64_t l0 = qpc();
            tb.get_scroll_info(pos, view, content);
            int64_t l1 = qpc();
            emit("BENCH layout start=" + std::to_string(l0) + " done=" + std::to_string(l1) + " scrollHeight=" + std::to_string(content.cy) +
                 " clientHeight=" + std::to_string(view.bottom - view.top));
        }
    }

    // ---- 整表真实 DOM 对照组：原生建、原生改（element::set_html / set_text） ----
    void buildDashboardFull() {
        rows = tableRows(opt.rows);
        uint64_t total = 0;
        uint32_t running = 0, failed = 0, maxCents = 0;
        for (const Row& r : rows) {
            if (r.status == 0) ++running;
            if (r.status == 2) ++failed;
            total += r.cents;
            if (r.cents > maxCents) maxCents = r.cents;
        }
        auto root = rootEl();
        auto setText = [&](const char* id, const std::string& t) { sciter::dom::element e = root.get_element_by_id(id); e.set_text(u82w(t).c_str()); };
        setText("card-1-value", std::to_string(running));
        setText("card-2-value", std::to_string(failed));
        setText("card-3-value", rows.empty() ? "0.00" : money(static_cast<uint32_t>(total / rows.size())));
        setText("card-4-value", money(maxCents));
        std::string html;
        html.reserve(rows.size() * 260);
        for (size_t i = 0; i < rows.size(); ++i) {
            const Row& r = rows[i];
            html += i == 2 ? "<div class=\"row selected\" id=\"row-selected\">" : "<div class=\"row\">";
            html += "<div class=\"c c-id\">"; html += r.id;
            html += "</div><div class=\"c c-name\">"; html += r.name;
            html += "</div><div class=\"c c-status\">"; html += STATUS[r.status];
            html += "</div><div class=\"c c-region\">"; html += r.region;
            html += "</div><div class=\"c c-value\">"; html += money(r.cents);
            html += "</div><div class=\"c c-time\">"; html += r.time;
            html += "</div></div>";
        }
        sciter::dom::element tb = root.get_element_by_id("table-body");
        tb.set_html(reinterpret_cast<const unsigned char*>(html.data()), html.size());
        // 前 1000 行的数值格：选出来存着，update 时直接 set_text
        struct Collect : sciter::dom::callback {
            std::vector<sciter::dom::element>* out;
            size_t limit;
            bool on_element(HELEMENT he) override { out->push_back(sciter::dom::element(he)); return out->size() >= limit; }
        } cb;
        cb.out = &valueCells;
        cb.limit = 1000;
        tb.select_elements(&cb, ".c-value");
        if (!opt.dumpData.empty()) writeFile(opt.dumpData, tsv(rows));
    }

    // ---- 日志流（原生直接改 DOM；定时用元素定时器，官方的 start_timer / handle_timer） ----
    std::string nextLogLine() {
        uint32_t r[5];
        for (auto& v : r) v = logRng.next();
        uint32_t ms = logK * 50;
        char t[24];
        std::snprintf(t, sizeof t, "%s.%03u", clock2(ms / 1000).c_str(), ms % 1000);
        const char* lv = LEVEL[r[0] % 8];
        std::string html = "<div class=\"ll\"><span class=\"lt\">";
        html += t; html += "</span><span class=\"lv lv-"; html += lv; html += "\">"; html += lv;
        html += "</span><span class=\"lm\">"; html += SRC[r[1] % 6]; html += ' '; html += VERB[r[2] % 6];
        html += " 请求 #"; html += std::to_string(100000 + r[3] % 900000); html += " 用时 ";
        html += std::to_string(r[4] % 1000); html += " ms</span></div>";
        ++logK;
        ++logShown;
        return html;
    }

    void trimAndScroll() {
        while (logShown > opt.logMax) {
            HELEMENT first = logBody.child(0);
            if (!first) break;
            sciter::dom::element(first).detach();
            --logShown;
        }
        logCount.set_text(u82w(std::to_string(logK) + " 行").c_str());
        logBody.update(true);   // 先强制重新排版再读内容高度（与网页版读 scrollHeight 同样会触发排版）
        POINT pos; RECT view; SIZE content;
        logBody.get_scroll_info(pos, view, content);
        POINT to{0, content.cy - (view.bottom - view.top)};
        logBody.set_scroll_pos(to);
    }

    void appendLog() {
        std::string h = nextLogLine();
        logBody.set_html(reinterpret_cast<const unsigned char*>(h.data()), h.size(), SIH_APPEND_AFTER_LAST);
        trimAndScroll();
    }

    void buildLog() {
        auto root = rootEl();
        logBody = root.get_element_by_id("log-body");
        logCount = root.get_element_by_id("log-count");
        if (opt.logPreload > 0) {
            std::string all;
            for (int i = 0; i < opt.logPreload; ++i) all += nextLogLine();
            logBody.set_html(reinterpret_cast<const unsigned char*>(all.data()), all.size(), SIH_APPEND_AFTER_LAST);
            trimAndScroll();
        }
        if (opt.logInterval > 0) root.start_timer(static_cast<unsigned>(opt.logInterval), nullptr);
    }

    bool handle_timer(HELEMENT, TIMER_PARAMS&) override {
        appendLog();
        return true;   // 继续计时
    }

    // ---- 主线程上执行 stdin 命令 ----
    LRESULT on_posted_notification(LPSCN_POSTED_NOTIFICATION p) override {
        std::unique_ptr<Cmd> c(reinterpret_cast<Cmd*>(p->wparam));
        switch (c->kind) {
        case Cmd::Update: doUpdate(c->seq, c->recv); break;
        case Cmd::Dump: {
            bool ok;
            if (opt.tableMode == "full") ok = writeFile(c->arg, tsv(rows));
            else {
                sciter::value s = rootEl().call_function("benchDump");
                ok = writeFile(c->arg, w2u8(s.get(L"")));
            }
            emit(std::string("BENCH dumped ") + (ok ? "ok" : "fail"));
            break;
        }
        case Cmd::Shot: {
            // 桌面不在合成时的后备取图：引擎自己把根元素渲染到位图（脚本 Graphics.Image(w, h, element)），harness 标 capture=shot
            sciter::value png = rootEl().call_function("benchShot", sv(""));
            bool ok = false;
            if (png.is_bytes()) {
                aux::bytes bs = png.get_bytes();
                std::ofstream f(std::filesystem::u8path(c->arg), std::ios::binary);
                f.write(reinterpret_cast<const char*>(bs.start), static_cast<std::streamsize>(bs.length));
                ok = static_cast<bool>(f) && bs.length > 0;
            }
            emit(std::string("BENCH shot ") + (ok ? "ok" : "fail"));
            break;
        }
        case Cmd::Eval: {   // 开发调试用（不属于测量契约）：stdin `eval <JS>`，在页面脚本里执行并打印结果
            std::wstring js = u82w(c->arg);
            sciter::value r = rootEl().eval(js.c_str(), js.size());
            emit(std::string("BENCH eval ") + w2u8(r.to_string()));
            break;
        }
        case Cmd::Quit: close(); break;
        }
        return 0;
    }

    void doUpdate(uint32_t seq, int64_t recv) {
        int64_t start = qpc();
        if (opt.tableMode == "full") {
            // 原生直接改 DOM：前 1000 行的数值格 set_text
            size_t m = std::min<size_t>(1000, rows.size());
            for (size_t i = 0; i < m; ++i) rows[i].cents = updateCents(static_cast<uint32_t>(i), seq);
            for (size_t i = 0; i < m && i < valueCells.size(); ++i) valueCells[i].set_text(u82w(money(rows[i].cents)).c_str());
        } else {
            // 官方推荐写法：数据与渲染都在脚本里，原生侧只传 seq
            rootEl().call_function("benchUpdate", sciter::value(static_cast<int>(seq)));
        }
        setBodyClass(true, seq % 2 == 1);
        int64_t done = qpc();
        emit("BENCH update seq=" + std::to_string(seq) + " recv=" + std::to_string(recv) + " start=" + std::to_string(start) +
             " done=" + std::to_string(done));
    }
};

BenchWindow* g_win = nullptr;

void stdinLoop(HWINDOW hwnd) {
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
            Cmd* c = nullptr;
            if (line == "update") { c = new Cmd{Cmd::Update, recv, ++seq, {}}; }
            else if (line.rfind("dump ", 0) == 0) { c = new Cmd{Cmd::Dump, recv, 0, line.substr(5)}; }
            else if (line.rfind("shot ", 0) == 0) { c = new Cmd{Cmd::Shot, recv, 0, line.substr(5)}; }
            else if (line.rfind("eval ", 0) == 0) { c = new Cmd{Cmd::Eval, recv, 0, line.substr(5)}; }
            else if (line == "quit") { c = new Cmd{Cmd::Quit, recv, 0, {}}; }
            if (c) {
                bool quit = c->kind == Cmd::Quit;
                SAPI()->SciterPostCallback(hwnd, reinterpret_cast<UINT_PTR>(c), 0, 0);
                if (quit) return;
            }
        }
    }
}

}  // namespace

// ---- 入口：sciter-main.cpp 提供 wmain，调用这里的 uimain（官方写法） ----
int uimain(std::function<int()> run) {
    Options o = parse(sciter::application::argv());
    int64_t tInit = qpc();
    if (o.gfx == "d2d") SciterSetOption(nullptr, SCITER_SET_GFX_LAYER, GFX_LAYER_D2D);
    else if (o.gfx == "skia-raster") SciterSetOption(nullptr, SCITER_SET_GFX_LAYER, GFX_LAYER_SKIA_RASTER);
    else if (o.gfx == "skia-gpu") SciterSetOption(nullptr, SCITER_SET_GFX_LAYER, GFX_LAYER_SKIA_GPU);
    else if (o.gfx == "gdi") SciterSetOption(nullptr, SCITER_SET_GFX_LAYER, GFX_LAYER_GDI);
    else if (o.gfx == "warp") SciterSetOption(nullptr, SCITER_SET_GFX_LAYER, GFX_LAYER_WARP);

    // 开发用（--sciter-debug 2）：引擎的脚本 / CSS 报错与 console.log 写到 stderr
    struct StderrOutput : sciter::debug_output {
        void print(const WCHAR* text) override { std::string s = w2u8(text); std::fwrite(s.data(), 1, s.size(), stderr); std::fflush(stderr); }
        void print(const char* text) override { std::fputs(text, stderr); std::fflush(stderr); }
    };
    std::unique_ptr<StderrOutput> console;
    if (o.sciterDebug == 2) console = std::make_unique<StderrOutput>();
    sciter::om::hasset<BenchWindow> pwin = new BenchWindow();
    g_win = pwin.ptr();
    pwin->opt = o;
    pwin->tInit = tInit;
    HWND hwnd = pwin->get_hwnd();
    if (o.sciterDebug) SciterSetOption(hwnd, SCITER_SET_DEBUG_MODE, TRUE);
    pwin->tWindow = qpc();
    std::string pageName = o.screen == "dashboard" && o.tableMode == "full" ? "dashboard-full" : o.screen;
    std::filesystem::path page = exeDir() / "web" / (pageName + ".htm");
    std::wstring url = L"file://" + page.generic_wstring();
    pwin->load(url.c_str());
    pwin->tLoaded = qpc();
    auto root = sciter::dom::element(sciter::dom::element::root_element(pwin->get_hwnd()));
    root.set_attribute("data-theme", o.theme == "dark" ? L"dark" : L"light");
    pwin->body = root.find_first("body");
    pwin->setBodyClass(false, false);
    pwin->expand();
    // 客户区 1280 × 800（不可改大小，没有 SW_RESIZEABLE）：按窗口样式反推外框
    {
        RECT r{0, 0, 1280, 800};
        AdjustWindowRectEx(&r, static_cast<DWORD>(GetWindowLongPtrW(hwnd, GWL_STYLE)), FALSE, static_cast<DWORD>(GetWindowLongPtrW(hwnd, GWL_EXSTYLE)));
        SetWindowPos(hwnd, nullptr, 100, 60, r.right - r.left, r.bottom - r.top, SWP_NOZORDER | SWP_NOACTIVATE);
    }
    if (o.screen == "dashboard" && o.tableMode == "full") {
        pwin->buildDashboardFull();
        pwin->sendReady("");
    } else if (o.screen == "log") {
        pwin->buildLog();
        pwin->sendReady("");
    } else if (o.screen == "settings") {
        pwin->sendReady("");   // 设置屏的交互脚本在 load() 时已执行完
    }
    // 虚拟列表（仪表盘主实现）：第一批行是在首次布局时由脚本的 oncontentrequired 建的，由脚本 xcall("ready")
    std::thread(stdinLoop, pwin->get_hwnd()).detach();
    int code = run();
    emit("BENCH exit");
    return code;
}
