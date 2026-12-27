// kui-bench 的 Qt 实现：Qt 6.12.1（MinGW 15.1 套件）+ Qt Quick / QML + Qt Quick Controls。
// 工程结构照 Qt Creator 的「Qt Quick Application」CMake 模板（qt_add_executable + qt_add_qml_module + loadFromModule），
// 数据与测量契约在 C++（QAbstractListModel、QML 单例 Bench），界面在 QML。命令行与 stdin 协议见 spec/SPEC.md §5，改动记账见 §7.10。
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>

#include <QDir>
#include <QFile>
#include <QFontDatabase>
#include <QGuiApplication>
#include <QImage>
#include <QMetaObject>
#include <QQmlApplicationEngine>
#include <QQuickItem>
#include <QQuickStyle>
#include <QQuickWindow>
#include <QSGRendererInterface>
#include <QStyleHints>
#include <QTimer>

#include <atomic>
#include <memory>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string>
#include <thread>

#include "bench.h"

namespace {

int64_t qpc() {
    LARGE_INTEGER v;
    QueryPerformanceCounter(&v);
    return v.QuadPart;
}

std::mutex g_outMutex;
// 直接 WriteFile 到标准输出句柄：窗口子系统的程序里 C 运行库的 stdout 不一定接着管道
void benchOut(const std::string& line) {
    std::lock_guard<std::mutex> lock(g_outMutex);
    HANDLE out = GetStdHandle(STD_OUTPUT_HANDLE);
    if (out == nullptr || out == INVALID_HANDLE_VALUE) return;
    std::string s = line + "\n";
    DWORD written = 0;
    WriteFile(out, s.data(), static_cast<DWORD>(s.size()), &written, nullptr);
}

std::string num(int64_t v) { return std::to_string(v); }

bench::Options parse(int argc, char** argv) {
    bench::Options o;
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--screen") o.screen = QString::fromStdString(v);
        else if (k == "--theme") o.theme = QString::fromStdString(v);
        else if (k == "--rows") o.rows = std::atoi(v.c_str());
        else if (k == "--log-preload") o.logPreload = std::atoi(v.c_str());
        else if (k == "--log-interval") o.logInterval = std::atoi(v.c_str());
        else if (k == "--log-max") o.logMax = std::atoi(v.c_str());
        else if (k == "--dump-data") o.dumpData = QString::fromStdString(v);
        else if (k == "--table-mode") o.tableMode = QString::fromStdString(v);
        else if (k == "--skin") o.skin = QString::fromStdString(v);
        else if (k == "--probe-layout") o.probeLayout = std::atoi(v.c_str());
        else if (k == "--update-path") o.updatePath = QString::fromStdString(v);
    }
    return o;
}

bool writeFile(const QString& path, const std::string& data) {
    QFile f(path);
    if (!f.open(QIODevice::WriteOnly | QIODevice::Truncate)) return false;
    return f.write(data.data(), static_cast<qint64>(data.size())) == static_cast<qint64>(data.size());
}

const char* apiName(QSGRendererInterface::GraphicsApi api) {
    switch (api) {
        case QSGRendererInterface::Direct3D11: return "d3d11";
        case QSGRendererInterface::Direct3D12: return "d3d12";
        case QSGRendererInterface::OpenGL: return "opengl";
        case QSGRendererInterface::Vulkan: return "vulkan";
        case QSGRendererInterface::Metal: return "metal";
        case QSGRendererInterface::Software: return "software";
        case QSGRendererInterface::Null: return "null";
        default: return "other";
    }
}

QString exeDir() {
    wchar_t buf[MAX_PATH];
    DWORD n = GetModuleFileNameW(nullptr, buf, MAX_PATH);
    QString p = QString::fromWCharArray(buf, static_cast<int>(n));
    return p.left(p.lastIndexOf(QLatin1Char('\\')));
}

// 后台线程读 stdin（契约 §5.2），读到命令后用官方的跨线程办法回到 GUI 线程：
// QMetaObject::invokeMethod(context 对象, 函数, Qt::QueuedConnection) = 往 GUI 线程的事件队列里投递一个事件
void stdinLoop(bench::Bench* bench, QQuickWindow* window) {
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
                QMetaObject::invokeMethod(
                    bench,
                    [bench, s, recv] {
                        int64_t start = qpc();
                        bench->applyUpdate(s);
                        int64_t done = qpc();
                        benchOut("BENCH update seq=" + num(s) + " recv=" + num(recv) + " start=" + num(start) + " done=" + num(done));
                    },
                    Qt::QueuedConnection);
            } else if (line.rfind("dump ", 0) == 0) {
                QString path = QString::fromUtf8(line.substr(5).c_str());
                QMetaObject::invokeMethod(
                    bench,
                    [bench, path] {
                        bool ok = writeFile(path, bench::tsv(bench->table()->rows()));
                        benchOut(std::string("BENCH dumped ") + (ok ? "ok" : "fail"));
                    },
                    Qt::QueuedConnection);
            } else if (line.rfind("shot ", 0) == 0) {
                // 后备取图（桌面不在合成时）：QQuickWindow::grabWindow() 把窗口内容渲染成 QImage，写 PNG
                QString path = QString::fromUtf8(line.substr(5).c_str());
                QMetaObject::invokeMethod(
                    bench,
                    [window, path] {
                        QImage img = window->grabWindow();
                        bool ok = !img.isNull() && img.save(path, "PNG");
                        benchOut("BENCH shot " + std::string(ok ? "ok" : "fail") + " w=" + num(img.width()) + " h=" + num(img.height()));
                    },
                    Qt::QueuedConnection);
            } else if (line == "quit") {
                QMetaObject::invokeMethod(bench, [] { QCoreApplication::quit(); }, Qt::QueuedConnection);
                return;
            }
        }
    }
}

}  // namespace

int main(int argc, char* argv[]) {
    const int64_t t0 = qpc();
    const bench::Options opt = parse(argc, argv);

    // 着色器 / 管线缓存：Qt Quick 默认写 QStandardPaths::CacheLocation（Windows 上是 %LOCALAPPDATA%\<程序名>\cache，由系统接口取，不看环境变量
    // LOCALAPPDATA）。测量时 harness 设了 BENCH_DATA_DIR，就用文档里的官方环境变量 QSG_RHI_PIPELINE_CACHE_LOAD / _SAVE 指到数据盘，C 盘不新增东西
    if (const QByteArray dir = qgetenv("BENCH_DATA_DIR"); !dir.isEmpty()) {
        const QByteArray file = dir + "/qt/pipeline.cache";
        if (qgetenv("QSG_RHI_PIPELINE_CACHE_LOAD").isEmpty()) qputenv("QSG_RHI_PIPELINE_CACHE_LOAD", file);
        if (qgetenv("QSG_RHI_PIPELINE_CACHE_SAVE").isEmpty()) qputenv("QSG_RHI_PIPELINE_CACHE_SAVE", file);
        QDir().mkpath(QString::fromUtf8(dir + "/qt"));
    }

    // 官方 API 选控件样式：主实现用平台默认样式（不设）；对照组 --skin design 用 Basic 样式 + 自定义控件
    if (opt.skin == "design") QQuickStyle::setStyle("Basic");

    QGuiApplication app(argc, argv);
    app.styleHints()->setColorScheme(opt.theme == "dark" ? Qt::ColorScheme::Dark : Qt::ColorScheme::Light);

    // 字体：同一份 assets/fonts/BenchSans-*.ttf（构建时拷到 exe 旁），家族 Bench Sans
    const QString fonts = exeDir() + QStringLiteral("/assets/fonts/");
    QFontDatabase::addApplicationFont(fonts + QStringLiteral("BenchSans-Regular.ttf"));
    QFontDatabase::addApplicationFont(fonts + QStringLiteral("BenchSans-SemiBold.ttf"));
    QFont f(QStringLiteral("Bench Sans"));
    f.setPixelSize(14);
    QGuiApplication::setFont(f);
    const int64_t tInit = qpc();

    bench::Bench bench(opt);
    bench::Bench::instance() = &bench;
    if (!opt.dumpData.isEmpty() && opt.screen == "dashboard") writeFile(opt.dumpData, bench::tsv(bench.table()->rows()));

    QQmlApplicationEngine engine;
    QObject::connect(&engine, &QQmlApplicationEngine::objectCreationFailed, &app, [] { QCoreApplication::exit(-1); }, Qt::QueuedConnection);
    const int64_t tWindow = qpc();
    engine.loadFromModule("BenchApp", "Main");
    const int64_t tLoaded = qpc();
    if (engine.rootObjects().isEmpty()) return -1;
    auto* window = qobject_cast<QQuickWindow*>(engine.rootObjects().first());
    if (!window) return -1;

    // 渲染线程上的分段时刻：built = 首次场景图同步前（所有项含 ListView 的委托都已建好）；ready = 首帧已 present（frameSwapped）
    auto built = std::make_shared<std::atomic<int64_t>>(0);
    auto readyDone = std::make_shared<std::atomic<bool>>(false);
    QObject::connect(window, &QQuickWindow::beforeRendering, window,
                     [built] { int64_t z = 0; built->compare_exchange_strong(z, qpc()); }, Qt::DirectConnection);
    QObject::connect(window, &QQuickWindow::sceneGraphInitialized, window, [window] {
        benchOut(std::string("BENCH backend api=") + apiName(window->rendererInterface()->graphicsApi()));
    }, Qt::DirectConnection);
    QObject::connect(window, &QQuickWindow::frameSwapped, window,
                     [=, &bench] {
                         if (readyDone->exchange(true)) return;
                         int64_t ready = qpc();
                         benchOut("BENCH ready start=" + num(t0) + " ready=" + num(ready) + " init=" + num(tInit) + " window=" + num(tWindow) +
                              " loaded=" + num(tLoaded) + " built=" + num(built->load()));
                         if (opt.probeLayout > 0) {
                             // 首次整页布局（口径见 §7.10 第 8 条）：engine.loadFromModule 开始 → 首帧 present；表体总高从 GUI 线程读
                             QMetaObject::invokeMethod(&bench, [=] {
                                 double sh = 0, ch = 0;
                                 if (auto* tv = window->findChild<QQuickItem*>("tableView")) {
                                     sh = tv->property("contentHeight").toDouble();
                                     ch = tv->height();
                                 }
                                 benchOut("BENCH layout start=" + num(tWindow) + " done=" + num(ready) + " scrollHeight=" +
                                      num(static_cast<int64_t>(sh)) + " clientHeight=" + num(static_cast<int64_t>(ch)));
                             }, Qt::QueuedConnection);
                         }
                     }, Qt::DirectConnection);

    benchOut("BENCH style name=" + QQuickStyle::name().toStdString() + " scheme=" + (opt.theme == "dark" ? "dark" : "light"));

    window->show();

    QTimer logTimer;
    if (opt.screen == "log" && opt.logInterval > 0) {
        QObject::connect(&logTimer, &QTimer::timeout, &bench, &bench::Bench::appendLog);
        logTimer.start(opt.logInterval);
    }

    std::thread(stdinLoop, &bench, window).detach();
    int code = QGuiApplication::exec();
    benchOut("BENCH exit");
    return code;
}
