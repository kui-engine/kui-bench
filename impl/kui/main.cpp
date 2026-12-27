// kui-bench 的 KUI 实现：公开的 C++ Wrapper SDK 3.62.1（find_package(KuiC) + KuiC::Cpp）。
//
// 页面直接用参考实现的 HTML / CSS（reference/*.html、reference/bench.css 原样复制到程序旁的 web/）；
// 参考实现里由 bench.js 做的事（生成数据、填表、校验、日志追加）在这里由原生代码经 DOM 接口做，页面里的
// <script type="text/javascript"> KUI 不执行。命令行与 stdin 协议见 spec/SPEC.md §5。
#include <kui/kui.h>

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>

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

std::mutex g_outMutex;
void emit(const std::string& line) {
    std::lock_guard<std::mutex> lock(g_outMutex);
    std::fwrite(line.data(), 1, line.size(), stdout);
    std::fputc('\n', stdout);
    std::fflush(stdout);
}

struct Options {
    std::string screen = "dashboard";
    std::string theme = "light";
    int rows = 10000;
    int logPreload = 0;
    int logInterval = 50;
    int logMax = 1000;
    int devtools = 0;
    std::string dumpData;
    std::string tableMode = "virtual";
    int probeLayout = 0;  // 1 = 内容就绪后在 UI 线程读一次表体 scrollHeight，量首次整页布局耗时（见 spec/SPEC.md §6.10）
};

Options parse(int argc, char** argv) {
    Options o;
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--screen") o.screen = v;
        else if (k == "--theme") o.theme = v;
        else if (k == "--rows") o.rows = std::atoi(v.c_str());
        else if (k == "--log-preload") o.logPreload = std::atoi(v.c_str());
        else if (k == "--log-interval") o.logInterval = std::atoi(v.c_str());
        else if (k == "--log-max") o.logMax = std::atoi(v.c_str());
        else if (k == "--kui-devtools") o.devtools = std::atoi(v.c_str());
        else if (k == "--dump-data") o.dumpData = v;
        else if (k == "--table-mode") o.tableMode = v;
        else if (k == "--probe-layout") o.probeLayout = std::atoi(v.c_str());
    }
    return o;
}

// ---- 数据（spec/SPEC.md §4，与 harness/benchdata.py 逐字节相同） ----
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

// /^[^@\s]+@[^@\s]+\.[^@\s]+$/ 的等价判断
bool validEmail(const std::string& s) {
    size_t at = s.find('@');
    if (at == std::string::npos || at == 0 || s.find('@', at + 1) != std::string::npos) return false;
    for (char c : s) if (c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' || c == '\v') return false;
    std::string domain = s.substr(at + 1);
    size_t dot = domain.rfind('.');
    return dot != std::string::npos && dot > 0 && dot + 1 < domain.size();
}

std::filesystem::path exeDir() {
    wchar_t buf[MAX_PATH];
    DWORD n = GetModuleFileNameW(nullptr, buf, MAX_PATH);
    return std::filesystem::path(std::wstring(buf, n)).parent_path();
}

struct App {
    Options opt;
    kui::Document* doc = nullptr;
    kui::Element* body = nullptr;
    // 仪表盘
    std::vector<Row> rows;
    std::vector<kui::RefPtr<kui::Element>> valueCells;          // --table-mode full
    std::unique_ptr<kui::VirtualList> list;                     // --table-mode virtual（默认）
    std::vector<std::vector<kui::RefPtr<kui::Element>>> slots;  // 池里每个行元素的 6 个单元格
    // 日志
    kui::Element* logBody = nullptr;
    kui::Element* logCount = nullptr;
    XorShift32 logRng{0x9E3779B9u};
    uint32_t logK = 0;
    int logShown = 0;
    // 设置
    bool dragging = false;

    void buildDashboard() {
        rows = tableRows(opt.rows);
        uint64_t total = 0;
        uint32_t running = 0, failed = 0, maxCents = 0;
        for (const Row& r : rows) {
            if (r.status == 0) ++running;
            if (r.status == 2) ++failed;
            total += r.cents;
            if (r.cents > maxCents) maxCents = r.cents;
        }
        doc->getElementById("card-1-value")->setTextContent(std::to_string(running));
        doc->getElementById("card-2-value")->setTextContent(std::to_string(failed));
        doc->getElementById("card-3-value")->setTextContent(rows.empty() ? "0.00" : money(static_cast<uint32_t>(total / rows.size())));
        doc->getElementById("card-4-value")->setTextContent(money(maxCents));

        auto* tableBody = doc->getElementById("table-body");
        if (opt.tableMode == "full") {
            // 参考实现原样：每行都是真实 DOM。3.62.0 起每趟布局预算按页面大小放宽（max(5 万, 4 × 趟初盒数)），
            // 1 万行能排完；解析器单次约 10 万个节点的上限（约 14 285 行）仍在，所以 --rows 不超过 10000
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
            tableBody->setInnerHTML(html);
            auto cells = doc->querySelectorAll("#table-body .c-value");
            size_t m = std::min<size_t>(1000, cells.size());
            valueCells.assign(cells.begin(), cells.begin() + static_cast<std::ptrdiff_t>(m));
        } else {
            // KUI 推荐的长列表写法：VirtualList 池模式，行元素只建一次，滚动时原地换成要显示的记录
            kui::VirtualListConfig cfg;
            cfg.totalItems = static_cast<kui::u32>(rows.size());
            cfg.itemHeight = 32.0f;
            cfg.overscan = 6;
            cfg.createRow = [this](kui::Document* d, kui::u32 slot) {
                auto row = d->createElement("div");
                row->setAttribute("class", "row");
                row->setInnerHTML("<div class=\"c c-id\"></div><div class=\"c c-name\"></div><div class=\"c c-status\"></div>"
                                  "<div class=\"c c-region\"></div><div class=\"c c-value\"></div><div class=\"c c-time\"></div>");
                if (slots.size() <= slot) slots.resize(slot + 1);
                slots[slot] = row->querySelectorAll(".c");
                return row;
            };
            cfg.bindRow = [this](kui::Element* row, kui::u32 slot, kui::u32 index) { bind(row, slot, index); };
            list = std::make_unique<kui::VirtualList>();
            list->setup(tableBody, cfg);
        }
        if (!opt.dumpData.empty()) writeFile(opt.dumpData, tsv(rows));
    }

    void bind(kui::Element* row, kui::u32 slot, kui::u32 index) {
        const Row& r = rows[index];
        auto& c = slots[slot];
        c[0]->setTextContent(r.id);
        c[1]->setTextContent(r.name);
        c[2]->setTextContent(STATUS[r.status]);
        c[3]->setTextContent(r.region);
        c[4]->setTextContent(money(r.cents));
        c[5]->setTextContent(r.time);
        if (index == 2) { row->addClass("selected"); row->setAttribute("id", "row-selected"); }
        else if (row->hasClass("selected")) { row->removeClass("selected"); row->removeAttribute("id"); }
    }

    // 从原生代码更新 1000 个单元格（spec/SPEC.md §5.3），在主线程执行
    void update(uint32_t seq, int64_t recv) {
        int64_t start = qpc();
        size_t m = std::min<size_t>(1000, rows.size());
        for (size_t i = 0; i < m; ++i) rows[i].cents = updateCents(static_cast<uint32_t>(i), seq);
        if (opt.tableMode == "full") {
            for (size_t i = 0; i < m && i < valueCells.size(); ++i) valueCells[i]->setTextContent(money(rows[i].cents));
        } else {
            list->refresh();  // 视口里（含上下缓冲）的行按新数据重新绑定
        }
        if (seq % 2) body->addClass("upd-odd");
        else body->removeClass("upd-odd");
        int64_t done = qpc();
        emit("BENCH update seq=" + std::to_string(seq) + " recv=" + std::to_string(recv) + " start=" +
             std::to_string(start) + " done=" + std::to_string(done));
    }

    void buildSettings() {
        auto* email = doc->getElementById("email");
        auto* hint = doc->getElementById("email-hint");
        auto validate = [email, hint] {
            bool ok = validEmail(email->value());
            if (ok) { email->removeClass("invalid"); hint->addClass("hidden"); }
            else { email->addClass("invalid"); hint->removeClass("hidden"); }
        };
        email->addEventListener("input", [validate](kui::Event&) { validate(); });
        validate();
        auto* sw = doc->getElementById("auto-update");
        sw->addEventListener("click", [sw](kui::Event&) {
            bool on = !sw->hasClass("on");
            if (on) sw->addClass("on"); else sw->removeClass("on");
            sw->setAttribute("aria-checked", on ? "true" : "false");
        });
        auto* slider = doc->getElementById("interval");
        auto* fill = doc->getElementById("slider-fill");
        auto* thumb = doc->getElementById("slider-thumb");
        auto* label = doc->getElementById("interval-value");
        auto setValue = [slider, fill, thumb, label](float clientX) {
            float v = (clientX - slider->boundingClientRect().x) / 592.0f * 100.0f;
            int iv = static_cast<int>(v + 0.5f);
            iv = iv < 0 ? 0 : (iv > 100 ? 100 : iv);
            int px = (592 * iv + 50) / 100;
            fill->style()->setProperty("width", std::to_string(px) + "px");
            thumb->style()->setProperty("left", std::to_string(px - 9) + "px");
            label->setTextContent(std::to_string(iv) + " 秒");
            slider->setAttribute("aria-valuenow", std::to_string(iv));
        };
        slider->addEventListener("mousedown", [this, setValue](kui::MouseEvent& e) { dragging = true; setValue(e.clientX()); });
        slider->addEventListener("mousemove", [this, setValue](kui::MouseEvent& e) { if (dragging) setValue(e.clientX()); });
        body->addEventListener("mouseup", [this](kui::Event&) { dragging = false; });
    }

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

    // 超过上限就删最早的行；更新行数；滚到底
    void trimAndScroll() {
        while (logShown > opt.logMax) {
            auto* first = logBody->firstElementChild();
            if (!first) break;
            first->remove();
            --logShown;
        }
        logCount->setTextContent(std::to_string(logK) + " 行");
        logBody->setScrollTop(logBody->scrollHeight());
    }

    void appendLog() {
        logBody->insertAdjacentHTML("beforeend", nextLogLine());
        trimAndScroll();
    }

    void buildLog() {
        logBody = doc->getElementById("log-body");
        logCount = doc->getElementById("log-count");
        // 预载一次性插入、最后滚一次（逐行插入并读 scrollHeight 会每行强制排一次版，1000 行要约 30 s，见 spec/SPEC.md §7.1）
        if (opt.logPreload > 0) {
            std::string all;
            for (int i = 0; i < opt.logPreload; ++i) all += nextLogLine();
            logBody->insertAdjacentHTML("beforeend", all);
            trimAndScroll();
        }
        if (opt.logInterval > 0)
            kui::Platform::setInterval([this] { appendLog(); }, static_cast<kui::u32>(opt.logInterval));
    }
};

App g_app;

void stdinLoop() {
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
                kui::Platform::postToMainThread([s, recv] { g_app.update(s, recv); });
            } else if (line.rfind("dump ", 0) == 0) {
                std::string path = line.substr(5);
                kui::Platform::postToMainThread([path] {
                    bool ok = writeFile(path, tsv(g_app.rows));
                    emit(std::string("BENCH dumped ") + (ok ? "ok" : "fail"));
                });
            } else if (line == "quit") {
                kui::Platform::postToMainThread([] { kui::Platform::quit(0); });
                return;
            }
        }
    }
}

}  // namespace

int main(int argc, char** argv) {
    int64_t t0 = qpc();
    g_app.opt = parse(argc, argv);
    const Options& o = g_app.opt;
    if (!kui::Platform::init()) return 1;
    int64_t tInit = qpc();
    kui::WindowConfig cfg;
    cfg.title = "Bench";
    cfg.width = 1280;
    cfg.height = 800;
    cfg.resizable = false;
    auto window = kui::Window::create(cfg);
    int64_t tWindow = qpc();
    auto* doc = window->document();
    g_app.doc = doc;
    std::filesystem::path page = exeDir() / "web" / "reference" / (o.screen + ".html");
    doc->loadFile(page.u8string());
    int64_t tLoaded = qpc();
    doc->documentElement()->setAttribute("data-theme", o.theme == "dark" ? "dark" : "light");
    g_app.body = doc->body();
    if (o.screen == "dashboard") g_app.buildDashboard();
    else if (o.screen == "settings") g_app.buildSettings();
    else if (o.screen == "log") g_app.buildLog();
    g_app.body->addClass("ready");
    int64_t tBuilt = qpc();
    if (o.devtools > 0) {
        // --kui-devtools 1 = 自动分配端口；实际端口以 port() 为准（显式端口被占用时 KUI 会往后找）。
        // 不叫 --devtools：kui::Platform::init() 自己会读进程命令行里的 --devtools / --devtools=PORT 并自动开 DevTools
        if (auto* d = window->startDevTools(o.devtools == 1 ? 0 : static_cast<kui::u16>(o.devtools)))
            emit("BENCH devtools port=" + std::to_string(d->port()));
    }
    // 附加的分段时刻（不属于跨框架契约）：init = Platform::init 返回，window = Window::create 返回，loaded = 页面载入，built = 内容建好
    emit("BENCH ready start=" + std::to_string(t0) + " ready=" + std::to_string(qpc()) + " init=" + std::to_string(tInit) +
         " window=" + std::to_string(tWindow) + " loaded=" + std::to_string(tLoaded) + " built=" + std::to_string(tBuilt));
    if (o.probeLayout > 0 && g_app.body) {
        // 读 scrollHeight 会同步排一次版：这一段就是「首次整页布局」的耗时（不含解析与建 DOM，那部分在 built 前）。
        // 放在 ready 行之后，不改变 ready 的含义；结果另起一行 BENCH layout。
        auto* tb = doc->getElementById("table-body");
        int64_t l0 = qpc();
        float sh = tb ? tb->scrollHeight() : 0.0f;
        int64_t l1 = qpc();
        float ch = tb ? tb->clientHeight() : 0.0f;
        emit("BENCH layout start=" + std::to_string(l0) + " done=" + std::to_string(l1) + " scrollHeight=" + std::to_string(static_cast<long long>(sh)) +
             " clientHeight=" + std::to_string(static_cast<long long>(ch)));
    }
    std::thread(stdinLoop).detach();
    int code = kui::Platform::run();
    g_app.list.reset();
    g_app.slots.clear();
    g_app.valueCells.clear();
    emit("BENCH exit");
    return code;
}
