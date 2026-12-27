"""各框架实现的登记：SDK 从哪来（公开地址 + SHA-256）、怎么构建、程序在哪、分发目录是哪些文件。

已登记：KUI（3.62.1）、Electron（45.8.2）、Sciter（v6.0.5.9）、Tauri（2.13.1）、Slint（1.19.1）、Avalonia（12.2.2，另有发布方式对照 avalonia-fd / -single / -trim / -aot）、Flutter（3.50.4，Dart 3.14.4）、Wails（v3.1.0，Go 1.26.12）、Ultralight（2.0.0-beta.3，Free 档）、Qt（6.12.1，QML，MinGW 套件）；其余框架的调研见 spec/FRAMEWORKS.md，后续每轮加一项。
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))
from fetch import CACHE, DOWNLOADS, copy_local, download  # noqa: E402

SDK_DIR = CACHE / "sdk"
BUILD_DIR = CACHE / "build"


@dataclass
class Package:
    name: str
    url: str
    sha256: str
    local_env: str = ""          # 环境变量：本机已有同一文件的目录（例如 KUI 仓库的 dist/）
    local_default: str = ""


@dataclass
class Framework:
    key: str
    name: str
    version: str
    packages: list[Package]
    impl: Path
    exe_name: str
    # 运行这个应用必需的文件（相对程序目录）；其余由部署助手默认复制的属于可选插件
    required: list[str] = field(default_factory=list)
    # 框架自带调试接口取图时追加的参数（不属于跨框架契约；空 = 没有这条后备取图法）
    devtools_args: list[str] = field(default_factory=list)
    # 没有 DevTools 但程序自己能经 stdin `shot PATH` 把页面渲染成 PNG 写盘时设 True（Sciter：引擎自己把根元素画到位图；
    # 与「桌面不在合成时的后备取图」同位，保真度结果里 capture 记为 "devtools" 的同义项 "shot"）
    shot_capture: bool = False
    # 主实现用了虚拟列表时，「整表真实控件」对照组的启动参数（空 = 主实现就是整表）
    full_table_args: list[str] = field(default_factory=list)
    # 更新路径对照组的启动参数（空 = 没有；Tauri：Rust 用 webview.eval 代替 Channel 把更新推给页面，不是同一口径）
    eval_args: list[str] = field(default_factory=list)
    eval_label: str = ""         # 更新路径对照组在结果里的名字（空 = Tauri 的 webview.eval 说法）
    # 1 万行普通 DOM（整表真实控件）对照组的启动参数（空 = 没有这个对照）
    plain10k_args: list[str] = field(default_factory=list)
    # 主实现是整表真实 DOM、另有「手写窗口化」对照组的启动参数（空 = 没有；Web 系框架用，对应 KUI 的 VirtualList 写法）
    virtual_args: list[str] = field(default_factory=list)
    # 程序相对 build_dir 的路径（默认 Release/<exe_name>）
    exe_rel: str = ""
    # 没有 required 清单时，精简目录 = 整个程序目录去掉这些 glob（相对程序目录）
    exclude: list[str] = field(default_factory=list)
    exclude_keep: list[str] = field(default_factory=list)   # exclude 命中但要保留的
    # update-cost 的三组写法（空 = 用 measure.UPDATE_COST_CASES，那是按 KUI 的写法定的）
    update_cost_cases: dict = field(default_factory=dict)
    # 官方安装器 / 打包产物（相对 build_dir 的 glob），体积另列
    installer_globs: list[str] = field(default_factory=list)
    # 设置屏「另一套皮肤」对照组的启动参数（空 = 没有；Slint：std-widgets 之外用基本元素按设计稿画控件，只测保真度）
    skin_args: list[str] = field(default_factory=list)
    # table10k 的两组写法（标签 → 启动参数；空 = 用 measure.TABLE10K_CASES，那是按 KUI 的写法定的）
    table10k_cases: dict = field(default_factory=dict)

    def build_dir(self) -> Path:
        return BUILD_DIR / self.key

    def exe(self) -> Path:
        return self.build_dir() / (self.exe_rel or f"Release/{self.exe_name}")

    def run_dir(self) -> Path:
        return self.exe().parent


KUI_WRAPPER = Package(
    name="kui-cpp-wrapper-sdk-3.62.1-windows-x64.zip",
    url="https://github.com/kui-engine/kui/releases/download/v3.62.1/kui-cpp-wrapper-sdk-3.62.1-windows-x64.zip",
    sha256="0082232e776e3fe7289c39196a66c30b7012565436c49d69c0914469b2a2e11f",
    local_env="BENCH_KUI_DIST",
)

# Electron 官方运行时（GitHub Release，SHA-256 取自同一 Release 的 SHASUMS256.txt，2026-12-22 核对）
ELECTRON_ZIP = Package(
    name="electron-v45.8.2-win32-x64.zip",
    url="https://github.com/electron/electron/releases/download/v45.8.2/electron-v45.8.2-win32-x64.zip",
    sha256="995589212d0daceb6e37e828dcc565765c343aba9bf2b7acbc4f912c8b1be3b3",
)

FRAMEWORKS = {
    "kui": Framework(
        key="kui", name="KUI", version="3.62.1", packages=[KUI_WRAPPER], impl=ROOT / "impl" / "kui",
        exe_name="kui_bench.exe",
        required=["kui_bench.exe", "kui.dll", "kui_c.dll", "web"],
        devtools_args=["--kui-devtools", "1"],
        # 1000 行整表真实 DOM 对照组（3.62.0 时代 1 万行撞布局护栏而设；3.62.1 起沿用，保持与 3.62.0 数据可比）
        full_table_args=["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
        # 3.62.1 起布局预算按页面大小放宽，1 万行普通 DOM 能排完（解析器单次约 14 285 行的上限仍在，所以不超过 1 万）
        plain10k_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
    ),
    # Electron 45.8.2（Chromium 156）：官方 Electron Forge 模板，主进程 + preload（contextBridge）+ 共用前端 impl/web。
    # 主实现的表体是 1 万个真实 div.row（浏览器没有官方的「虚拟列表」控件，参考实现与常见写法都是整表）；
    # 另有手写窗口化的对照组（impl/web 的 table=virtual），对应 KUI 的 VirtualList 写法。
    "electron": Framework(
        key="electron", name="Electron", version="45.8.2", packages=[ELECTRON_ZIP], impl=ROOT / "impl" / "electron",
        exe_name="bench.exe", exe_rel="out/bench-win32-x64/bench.exe",
        # 精简目录：整个目录去掉非 en-US 的语言包与许可文本；GPU / Vulkan 等运行库不动（去掉后在无 GPU 的机器上可能起不来）
        exclude=["locales/*.pak", "LICENSE", "LICENSES.chromium.html"], exclude_keep=["locales/en-US.pak"],
        installer_globs=["out/make/squirrel.windows/x64/*.exe", "out/make/zip/win32/x64/*.zip"],
        devtools_args=["--bench-cdp", "1"],
        virtual_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual"],
        update_cost_cases={
            "普通 DOM 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
            "普通 DOM 1000 行": ["--screen", "dashboard", "--rows", "1000"],
            "手写窗口化 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual"],
        },
    ),
    # Sciter.JS v6.0.5.9：进程内引擎 sciter.dll（EULA）+ 自己写的 C++ 宿主（BSD-3 的官方头文件）。SDK 不是单个压缩包，没有 packages，
    # 来源与 SHA-256 在 harness/sciter_sdk.py + harness/sciter_sdk_manifest.json。
    # 主实现的表体是官方 behavior:virtual-list（脚本 Tape 类）；另有整表真实 DOM（原生 C++ set_html 建、set_text 改）对照组。
    "sciter": Framework(
        key="sciter", name="Sciter.JS", version="6.0.5.9", packages=[], impl=ROOT / "impl" / "sciter",
        exe_name="sciter_bench.exe",
        required=["sciter_bench.exe", "sciter.dll", "web", "assets"],
        shot_capture=True,
        full_table_args=["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
        plain10k_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
    ),
    # Tauri 2.13.1（wry 0.58.2，系统 WebView2）：官方 create-tauri-app vanilla 模板 + Rust 壳 + 共用前端 impl/web。
    # Rust 工具链与 Node 依赖是构建输入，不进仓库：rust_toolchain.py 取固定版本的 rustup 并装到数据盘，npm ci 按锁文件装 @tauri-apps/cli。
    # 主实现的表体与 Electron 一样是 1 万个真实 div.row（浏览器没有官方虚拟列表控件）；另有手写窗口化对照组（table=virtual）。
    "tauri": Framework(
        key="tauri", name="Tauri", version="2.13.1", packages=[], impl=ROOT / "impl" / "tauri",
        exe_name="bench.exe", exe_rel="dist/bench.exe", required=["bench.exe"],
        installer_globs=["target/release/bundle/nsis/*.exe", "target/release/bundle/msi/*.msi"],
        devtools_args=["--bench-cdp", "1"],
        virtual_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual"],
        eval_args=["--screen", "dashboard", "--rows", "10000", "--update-path", "eval"],
        update_cost_cases={
            "普通 DOM 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
            "普通 DOM 1000 行": ["--screen", "dashboard", "--rows", "1000"],
            "手写窗口化 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual"],
        },
    ),
    # Wails v3.1.0（系统 WebView2，Go 后端）：官方 `wails3 init -t vanilla` 的模板结构 + Go 壳 + 共用前端 impl/web（原样，不经 Vite）。
    # 官方 README 的版本表：v2 与 v3 都标 Stable，官方站点 wails.io 是 v3 文档、v2 在 v2.wails.io，所以新项目用 v3（最新稳定 v3.1.0，2026-11-01）。
    # Go 1.26.12 与 wails3 CLI 装在 BENCH_GO_HOME（go_toolchain.py）；构建走官方的 `wails3 build`（Taskfile：go mod tidy、前端构建、图标、syso、go build -tags production）。
    # 主实现的表体与 Electron / Tauri 一样是 1 万个真实 div.row（浏览器没有官方虚拟列表控件）；另有手写窗口化对照组（table=virtual）。
    "wails": Framework(
        key="wails", name="Wails", version="3.1.0", packages=[], impl=ROOT / "impl" / "wails",
        exe_name="bench.exe", exe_rel="dist/bench.exe", required=["bench.exe"],
        installer_globs=["bench/bin/*-installer.exe", "bench/build/windows/nsis/*-installer.exe"],
        devtools_args=["--bench-cdp", "1"],
        virtual_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual"],
        eval_args=["--screen", "dashboard", "--rows", "10000", "--update-path", "eval"],
        eval_label="更新路径对照：Go 用 window.ExecJS 直接执行脚本（不经事件系统）",
        update_cost_cases={
            "普通 DOM 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
            "普通 DOM 1000 行": ["--screen", "dashboard", "--rows", "1000"],
            "手写窗口化 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual"],
        },
    ),
    # Slint 1.19.1（Rust，官方 slint-rust-template 的结构）：.slint 声明式界面 + std-widgets。没有 DOM，进程内单进程。
    # 主实现的表体是官方 std-widgets 的 ListView（只实例化可见行）；另有整表对照组（`for` 把全部行都实例化，--table-mode full，放在 ScrollView 里）。
    # 设置屏默认用 std-widgets 控件；--skin design 是「用基本元素按设计稿画控件」的对照组（只用于保真度对照，不进主表）。
    # 桌面不在合成时的后备取图：stdin `shot PATH` → Window::take_snapshot，写成 PNG（shot_capture，标 capture=devtools 的同义项）。
    "slint": Framework(
        key="slint", name="Slint", version="1.19.1", packages=[], impl=ROOT / "impl" / "slint",
        exe_name="bench.exe", exe_rel="dist/bench.exe", required=["bench.exe"],
        shot_capture=True,
        skin_args=["--skin", "design"],
        full_table_args=["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
        plain10k_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
        table10k_cases={
            "ListView 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000", "--probe-layout", "1"],
            "整表 for 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full", "--probe-layout", "1"],
        },
        update_cost_cases={
            "ListView 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
            "整表 for 1000 行": ["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
            "整表 for 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
        },
    ),
}


# Avalonia 12.2.2（.NET 10.0.405，官方模板 avalonia.mvvm：XAML + ViewModel + 编译绑定 + Fluent2 主题）。没有 DOM，进程内单进程。
# 主实现的表体是官方推荐的免费虚拟化写法：ListBox（默认面板 VirtualizingStackPanel，只实例化可见行）；DataGrid 已弃用、TreeDataGrid 属付费档，都不用。
# 整表对照组：ScrollViewer + ItemsControl（默认 StackPanel，--table-mode full）。设置屏 --skin design = 按设计稿重写控件样式 / 模板的对照组。
# 后备取图：stdin `shot PATH` → RenderTargetBitmap.Render(window)（shot_capture，标 capture=devtools 的同义项）。
# 发布方式：官方 Linux 部署文档写「self-contained 推荐，最终用户不用装 .NET」（Windows 没有单独的部署页，只写「需要装 .NET 运行时」），
# 主实现 = self-contained（多文件、不裁剪，dotnet publish -c Release -r win-x64 --self-contained true）；
# 另有 framework-dependent / self-contained 单文件 / 裁剪 / NativeAOT 四个对照（key 以 avalonia- 起头，只测体积、启动、内存）。
def _avalonia(key: str, name_suffix: str = "") -> Framework:
    return Framework(
        key=key, name="Avalonia" + name_suffix, version="12.2.2", packages=[], impl=ROOT / "impl" / "avalonia",
        exe_name="bench.exe", exe_rel="dist/bench.exe", exclude=["*.pdb"],
        shot_capture=True,
        skin_args=["--skin", "design"],
        full_table_args=["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
        plain10k_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
        table10k_cases={
            "ListBox 虚拟化 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000", "--probe-layout", "1"],
            "整表 ItemsControl 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full", "--probe-layout", "1"],
        },
        update_cost_cases={
            "ListBox 虚拟化 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
            "整表 ItemsControl 1000 行": ["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
            "整表 ItemsControl 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
        },
    )


AVALONIA_VARIANTS = {
    "avalonia": ("self-contained（官方推荐，主实现）", ["--self-contained", "true"]),
    "avalonia-fd": ("framework-dependent（要装 .NET 10 运行时）", ["--self-contained", "false"]),
    "avalonia-single": ("self-contained 单文件", ["--self-contained", "true", "-p:PublishSingleFile=true", "-p:IncludeNativeLibrariesForSelfExtract=true"]),
    "avalonia-trim": ("self-contained 裁剪（PublishTrimmed）", ["--self-contained", "true", "-p:PublishTrimmed=true"]),
    "avalonia-aot": ("NativeAOT", ["-p:PublishAot=true"]),
}
for _k, (_label, _args) in AVALONIA_VARIANTS.items():
    FRAMEWORKS[_k] = _avalonia(_k, "" if _k == "avalonia" else f"（{_label}）")


# Flutter 3.50.4（stable，Dart 3.14.4；官方 `flutter create --platforms=windows` 模板：Dart + C++ runner，Material 3，AOT Release）。
# 没有 DOM。进程内单进程（引擎与 Dart 都在 bench.exe 里，可能有辅助线程，没有子进程）。
# 主实现的表体是官方推荐的懒构建写法 ListView.builder（itemExtent 固定，只为可见行建 widget）；整表对照组：SingleChildScrollView + Column。
# 主更新路径：runner（C++）后台线程读 stdin → PostMessage 回平台线程 → 平台通道 MethodChannel 推给 Dart → ChangeNotifier；
# 对照：--update-path dart（Dart 自己用 dart:io 读 stdin，不是同一口径）。
# 设置屏 --skin design = 只用 ThemeData 组件主题（加一个自画开关）按设计稿改控件外观的对照组。
# 后备取图：stdin `shot PATH` → 根 RepaintBoundary.toImage()（shot_capture，标 capture=devtools 的同义项）。
FRAMEWORKS["flutter"] = Framework(
    key="flutter", name="Flutter", version="3.50.4", packages=[], impl=ROOT / "impl" / "flutter",
    exe_name="bench.exe", exe_rel="dist/bench.exe", exclude=["*.pdb"],
    shot_capture=True,
    skin_args=["--skin", "design"],
    full_table_args=["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
    plain10k_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
    eval_args=["--screen", "dashboard", "--rows", "10000", "--update-path", "dart"],
    eval_label="更新路径对照：Dart 自己读 stdin（dart:io，不经平台通道）",
    table10k_cases={
        "ListView.builder 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000", "--probe-layout", "1"],
        "整表 Column 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full", "--probe-layout", "1"],
    },
    update_cost_cases={
        "ListView.builder 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
        "整表 Column 1000 行": ["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
        "整表 Column 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
    },
)


# Ultralight 2.0.0-beta.3（公测版，Free 档，专有；WebKit / JavaScriptCore 内核，官方应用框架 AppCore）：C++ 宿主 + 与 Electron / Tauri / Wails 共用的前端 impl/web（原样）。
# 进程内单进程。SDK 是官方 7z（harness/ultralight_sdk.py 下载、核对 SHA-256、用 7zr.exe 解到 BENCH_UL_HOME），不进仓库。
# 主实现的表体与其他 Web 系一样是 1 万个真实 div.row（table=full）；另有手写窗口化对照组（table=virtual）。
# 更新 1000 格：主实现 = 2.0 的 C++ DOM 接口（stdin 线程 → App::PostTask → 主线程直接改文本与类名）；对照 --update-path eval = View::EvaluateScript 调页面脚本。
# 渲染：AppCore 默认的 D3D11 GPU 渲染器；对照 --cpu-renderer 1 = Settings::force_cpu_renderer。
# 桌面不在合成时的后备取图：stdin `shot PATH` → Window::TakeScreenshot 写 PNG（shot_capture，标 capture=devtools 的同义项）。
FRAMEWORKS["ultralight"] = Framework(
    key="ultralight", name="Ultralight", version="2.0.0-beta.3", packages=[], impl=ROOT / "impl" / "ultralight",
    exe_name="bench.exe",
    required=["bench.exe", "AppCore.dll", "Ultralight.dll", "UltralightCore.dll", "WebCore.dll", "assets"],
    shot_capture=True,
    virtual_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual", "--update-path", "eval"],
    eval_args=["--screen", "dashboard", "--rows", "10000", "--update-path", "eval"],
    eval_label="更新路径对照：View::EvaluateScript 调页面脚本 bench.update(seq)（不经 C++ DOM 接口）",
    update_cost_cases={
        "普通 DOM 1 万行（主实现，C++ DOM 接口）": ["--screen", "dashboard", "--rows", "10000"],
        "普通 DOM 1000 行": ["--screen", "dashboard", "--rows", "1000"],
        "手写窗口化 1 万行（EvaluateScript）": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "virtual", "--update-path", "eval"],
    },
)


# Qt 6.12.1（Qt Quick / QML + Qt Quick Controls；用户用官方在线安装器装的 mingw_64 套件（BENCH_QT_ROOT），GCC 15.1；只读使用，见 harness/qt_toolchain.py）。
# 没有 DOM。进程内单进程。工程结构照 Qt Creator 的「Qt Quick Application」CMake 模板：C++ 数据模型（QAbstractListModel）+ QML 界面。
# 主实现的表体是 ListView（官方推荐的长列表视图，只为视口内的行建委托）；整表对照组：Flickable + Column + Repeater。
# 更新 1000 格：后台线程读 stdin → QMetaObject::invokeMethod(Qt::QueuedConnection) 回 GUI 线程 → 改模型数据、dataChanged（批量）；
# 对照：--update-path cell = 逐格 setData 式（每格一次 dataChanged，不批量，不同口径）。
# 设置屏默认用平台默认样式的官方控件；--skin design = Basic 样式 + 自定义控件的对照组。
# 后备取图：stdin `shot PATH` → QQuickWindow::grabWindow()（shot_capture，标 capture=devtools 的同义项）。
FRAMEWORKS["qt"] = Framework(
    key="qt", name="Qt", version="6.12.1", packages=[], impl=ROOT / "impl" / "qt",
    exe_name="bench.exe", exe_rel="dist/bench.exe",
    # 精简目录 = windeployqt 默认部署的整个目录去掉用不到的：翻译、软件 OpenGL（opengl32sw）、D3D12 着色器编译器（dxcompiler）、QML 调试插件、
    # TLS / 网络状态 / 通用输入插件、图标引擎与图片格式插件（Svg）、另五个样式里没用到的四个（保留默认 Windows 样式的回退链 Fusion 与 Basic）、
    # 没用到的 QML 模块（Dialogs、Particles、Shapes、Timeline、LocalStorage、VectorImage、Layouts 等）。三个屏（含深色）与 --skin design 都实际启动验证过
    exclude=["*.pdb", "translations", "opengl32sw.dll", "dxcompiler.dll", "qmltooling", "tls", "networkinformation", "generic", "iconengines",
             "imageformats", "Qt6Svg.dll", "Qt6Quick3DUtils.dll", "Qt6QuickShapes.dll", "Qt6QuickLayouts.dll",
             "Qt6QuickControls2Imagine*.dll", "Qt6QuickControls2Material*.dll", "Qt6QuickControls2Universal*.dll", "Qt6QuickControls2FluentWinUI3*.dll",
             "qml/QtQuick/Controls/Imagine", "qml/QtQuick/Controls/Material", "qml/QtQuick/Controls/Universal", "qml/QtQuick/Controls/FluentWinUI3",
             "qml/QtQuick/Dialogs", "qml/QtQuick/LocalStorage", "qml/QtQuick/Particles", "qml/QtQuick/Shapes", "qml/QtQuick/Timeline",
             "qml/QtQuick/VectorImage", "qml/QtQuick/tooling", "qml/QtQuick/Layouts", "qml/QtQml/DesignSupport", "qml/QtQml/XmlListModel", "qml/QML"],
    shot_capture=True,
    skin_args=["--skin", "design"],
    full_table_args=["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
    plain10k_args=["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
    eval_args=["--screen", "dashboard", "--rows", "10000", "--update-path", "cell"],
    eval_label="更新路径对照：逐格 setData 式（每格一次 dataChanged，不批量；同样经 QueuedConnection 回 GUI 线程）",
    table10k_cases={
        "ListView 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000", "--probe-layout", "1"],
        "整表 Column + Repeater 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full", "--probe-layout", "1"],
    },
    update_cost_cases={
        "ListView 1 万行（主实现）": ["--screen", "dashboard", "--rows", "10000"],
        "整表 Repeater 1000 行": ["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
        "整表 Repeater 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
    },
)


def fetch(fw: Framework) -> list[Path]:
    """取 SDK 包：设了 local_env 指向的目录且里面有同名文件就从本机复制（核对 SHA-256），否则从公开地址下载。"""
    out = []
    if fw.key == "sciter":
        import sciter_sdk
        return [sciter_sdk.fetch()]
    if fw.key == "ultralight":
        import ultralight_sdk
        return [ultralight_sdk.ensure()]   # 没有 SDK 压缩包进缓存：官方 7z 下载到 BENCH_UL_HOME 并解压（harness/ultralight_sdk.py）
    if fw.key == "qt":
        import qt_toolchain
        return [qt_toolchain.ensure()]   # 没有「SDK 包」：Qt 6.12.1 + MinGW + CMake + Ninja 是用户用官方安装器装的（BENCH_QT_ROOT），只读使用，核对版本
    if fw.key == "flutter":
        import flutter_toolchain
        return [flutter_toolchain.ensure()]   # 没有「SDK 包」：Flutter SDK（固定版本，装在 BENCH_FLUTTER_HOME）+ pub 包（pubspec.lock）
    if fw.key.startswith("avalonia"):
        import dotnet_toolchain
        return [dotnet_toolchain.ensure()]   # 没有「SDK 包」：.NET SDK（固定版本，装在 BENCH_DOTNET_HOME）+ NuGet 包（csproj 固定版本）
    if fw.key == "wails":
        import go_toolchain
        return [go_toolchain.ensure()]   # 没有「SDK 包」：Go（固定版本，装在 BENCH_GO_HOME）+ wails3 CLI + Go 模块（go.sum）
    if fw.key in ("tauri", "slint"):
        import rust_toolchain
        return [rust_toolchain.ensure()]   # 没有「SDK 包」：Rust 工具链（固定版本）+ npm 依赖 / crates（锁文件）
    for pkg in fw.packages:
        dest = DOWNLOADS / pkg.name
        local = os.environ.get(pkg.local_env, pkg.local_default) if pkg.local_env else ""
        if local and (Path(local) / pkg.name).is_file():
            copy_local(Path(local) / pkg.name, dest, pkg.sha256)
            print(f"[fetch] {pkg.name} ← 本机 {local}")
        else:
            download(pkg.url, dest, pkg.sha256)
            print(f"[fetch] {pkg.name} ← {pkg.url}")
        out.append(dest)
    return out


def unpack(zip_path: Path) -> Path:
    target = SDK_DIR / zip_path.stem
    stamp = target / ".unpacked"
    if not stamp.is_file():
        if target.exists():
            shutil.rmtree(target)
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(target)
        stamp.write_text(zip_path.name, encoding="utf-8")
    return target


def build(fw: Framework) -> Path:
    if fw.key == "kui":
        return _build_kui(fw)
    if fw.key == "electron":
        return _build_electron(fw)
    if fw.key == "sciter":
        return _build_sciter(fw)
    if fw.key == "tauri":
        return _build_tauri(fw)
    if fw.key == "slint":
        return _build_slint(fw)
    if fw.key.startswith("avalonia"):
        return _build_avalonia(fw)
    if fw.key == "flutter":
        return _build_flutter(fw)
    if fw.key == "wails":
        return _build_wails(fw)
    if fw.key == "ultralight":
        return _build_ultralight(fw)
    if fw.key == "qt":
        return _build_qt(fw)
    raise SystemExit(f"{fw.key} 还没有实现")


def _build_electron(fw: Framework, make: bool = True) -> Path:
    """npm ci（锁文件固定版本）→ electron-forge package（Release：asar、Fuses 官方默认值）→ 可选 make（Squirrel 安装包 + zip）。
    node / npm 用本机已有的；npm 缓存、临时目录、Electron 缓存都在 .cache/ 下，不动全局配置。"""
    zip_path = fetch(fw)[0]
    bdir = fw.build_dir()
    app = bdir
    for sub in ("src", "web", "assets"):
        shutil.rmtree(app / sub, ignore_errors=True)
    app.mkdir(parents=True, exist_ok=True)
    for name in ("package.json", "package-lock.json", "forge.config.js"):
        if (fw.impl / name).is_file():
            shutil.copy2(fw.impl / name, app / name)
    shutil.copytree(fw.impl / "src", app / "src")
    shutil.copytree(ROOT / "impl" / "web", app / "web", ignore=shutil.ignore_patterns("README*.md"))  # 说明文档有中英两份，都不进程序目录
    shutil.copytree(ROOT / "assets" / "fonts", app / "assets" / "fonts", ignore=shutil.ignore_patterns("*.md", "*.txt"))
    # bench.css 必须与参考实现逐字节相同（impl/web/README.md）
    if (ROOT / "reference" / "bench.css").read_bytes() != (app / "web" / "bench.css").read_bytes():
        raise SystemExit("impl/web/bench.css 与 reference/bench.css 不一致")
    env = dict(os.environ)
    env.setdefault("npm_config_cache", str(CACHE / "npm"))
    env["ELECTRON_SKIP_BINARY_DOWNLOAD"] = "1"          # 运行时从已核对哈希的 zip 取（forge.config.js 的 electronZipDir）
    env["BENCH_ELECTRON_ZIP_DIR"] = str(zip_path.parent)
    env.setdefault("ELECTRON_CACHE", str(CACHE / "electron"))
    npm = shutil.which("npm.cmd") or shutil.which("npm")
    install = [npm, "ci"] if (app / "package-lock.json").is_file() else [npm, "install"]
    subprocess.run(install, cwd=app, check=True, env=env)
    if not (app / "package-lock.json").is_file():
        raise SystemExit("没有 package-lock.json")
    shutil.rmtree(app / "out", ignore_errors=True)
    subprocess.run([npm, "run", "package"], cwd=app, check=True, env=env)
    if make:
        # 安装包（Squirrel.Windows + zip）。失败不阻断构建，体积那一项会如实写没有安装包（原因记在 SPEC §7.2）
        r = subprocess.run([npm, "run", "make"], cwd=app, env=env)
        if r.returncode != 0:
            print(f"[build] electron-forge make 退出码 {r.returncode}（安装包没有生成）")
    if not fw.exe().is_file():
        raise SystemExit(f"没有生成 {fw.exe()}")
    return fw.exe()


def _build_kui(fw: Framework) -> Path:
    sdk = unpack(fetch(fw)[0])
    bdir = fw.build_dir()
    env = dict(os.environ)
    env.setdefault("KUI_MSVC_MAX_CL_PROCESSES", "4")
    subprocess.run(["cmake", "-S", str(fw.impl), "-B", str(bdir), "-A", "x64", f"-DKuiC_DIR={sdk / 'cmake'}"],
                   check=True, env=env)
    # 只有一个源文件；--parallel 4 与 /m:4 封顶，最多 4 个 cl.exe
    subprocess.run(["cmake", "--build", str(bdir), "--config", "Release", "--parallel", "4", "--", "/m:4",
                    "/p:CL_MPCount=4", "/p:VcpkgEnabled=false"], check=True, env=env)
    if not fw.exe().is_file():
        raise SystemExit(f"没有生成 {fw.exe()}")
    return fw.exe()


def _build_sciter(fw: Framework) -> Path:
    """Sciter：从 GitLab 取固定标签的 SDK 子集（harness/sciter_sdk.py，逐文件核对 SHA-256），用官方的 C++ 头文件与 sciter-main.cpp
    把 impl/sciter/main.cpp 编成宿主（MSVC Release），sciter.dll 与页面、字体放在 exe 旁。"""
    import sciter_sdk
    sdk = sciter_sdk.fetch()
    bdir = fw.build_dir()
    env = dict(os.environ)
    env.setdefault("KUI_MSVC_MAX_CL_PROCESSES", "4")
    subprocess.run(["cmake", "-S", str(fw.impl), "-B", str(bdir), "-A", "x64", f"-DSCITER_SDK={sdk.as_posix()}"], check=True, env=env)
    subprocess.run(["cmake", "--build", str(bdir), "--config", "Release", "--parallel", "4", "--", "/m:4",
                    "/p:CL_MPCount=4", "/p:VcpkgEnabled=false"], check=True, env=env)
    if not fw.exe().is_file():
        raise SystemExit(f"没有生成 {fw.exe()}")
    return fw.exe()


def _build_tauri(fw: Framework) -> Path:
    """Tauri：Rust 工具链（固定版本，装在数据盘）+ npm ci 装 @tauri-apps/cli + `tauri build`（Release：官方模板的 lto / strip / panic=abort；
    默认 bundle 目标 all = NSIS + MSI；不签名）。前端不经任何打包器，把 impl/web 与 assets/fonts 并列放进 frontend/，由 tauri 嵌进 exe。
    编译并发最多 4（CARGO_BUILD_JOBS=4）；缓存、临时目录、bundler 下载的 NSIS / WiX 全指到 .cache/。"""
    import rust_toolchain
    rust_toolchain.ensure()
    bdir = fw.build_dir()
    bdir.mkdir(parents=True, exist_ok=True)
    for sub in ("src-tauri", "frontend", "dist"):
        shutil.rmtree(bdir / sub, ignore_errors=True)
    for name in ("package.json", "package-lock.json"):
        if (fw.impl / name).is_file():
            shutil.copy2(fw.impl / name, bdir / name)
    shutil.copytree(fw.impl / "src-tauri", bdir / "src-tauri", ignore=shutil.ignore_patterns("target", "gen"))
    shutil.copytree(ROOT / "impl" / "web", bdir / "frontend" / "web", ignore=shutil.ignore_patterns("README*.md"))  # 说明文档有中英两份，都不进程序目录
    shutil.copytree(ROOT / "assets" / "fonts", bdir / "frontend" / "assets" / "fonts", ignore=shutil.ignore_patterns("*.md", "*.txt"))
    if (ROOT / "reference" / "bench.css").read_bytes() != (bdir / "frontend" / "web" / "bench.css").read_bytes():
        raise SystemExit("impl/web/bench.css 与 reference/bench.css 不一致")
    # 安装包需要图标：模板自带的图标是二进制，不进仓库；构建时用 PIL 画一张纯色占位图（只影响 exe / 安装包的图标，与测量无关）
    from PIL import Image
    icons = bdir / "src-tauri" / "icons"
    icons.mkdir(parents=True, exist_ok=True)
    base = Image.new("RGBA", (512, 512), (0x25, 0x63, 0xEB, 255))
    for size in (32, 128):
        base.resize((size, size)).save(icons / f"{size}x{size}.png")
    base.save(icons / "icon.ico", sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
    base.save(icons / "icon.icns")
    env = rust_toolchain.env()
    env.setdefault("npm_config_cache", str(CACHE / "npm"))
    env["CARGO_TARGET_DIR"] = str(bdir / "target")
    env["CARGO_BUILD_JOBS"] = "4"
    env["KUI_MSVC_MAX_CL_PROCESSES"] = "4"
    la = CACHE / "localappdata"           # tauri-bundler 把 NSIS / WiX 下载到 %LOCALAPPDATA%\tauri；系统盘没有空间，只对这个子进程改
    la.mkdir(parents=True, exist_ok=True)
    env["LOCALAPPDATA"] = str(la)
    npm = shutil.which("npm.cmd") or shutil.which("npm")
    subprocess.run([npm, "ci"] if (bdir / "package-lock.json").is_file() else [npm, "install"], cwd=bdir, check=True, env=env)
    if not (bdir / "package-lock.json").is_file():
        raise SystemExit("没有 package-lock.json")
    r = subprocess.run([npm, "run", "tauri", "--", "build"], cwd=bdir, env=env)
    built = bdir / "target" / "release" / "bench.exe"
    if not built.is_file():
        raise SystemExit(f"tauri build 失败（退出码 {r.returncode}），没有 {built}")
    if r.returncode != 0:
        print(f"[build] tauri build 退出码 {r.returncode}（exe 已生成，但安装包可能没有生成，体积那一项会如实写）")
    (bdir / "dist").mkdir(exist_ok=True)
    shutil.copy2(built, bdir / "dist" / "bench.exe")
    return fw.exe()


def _build_slint(fw: Framework) -> Path:
    """Slint：Rust 工具链（固定版本，装在数据盘）+ `cargo build --release --locked`（官方 slint-rust-template 的 Release 配置：lto、codegen-units=1）。
    源码就地在 impl/slint（.slint 经相对路径引用 ../../../assets/fonts），产物与 crates 缓存都在 .cache/；
    Rust 输出的默认资源嵌入方式是把字体 / 图片嵌进 exe（i-slint-compiler 的 EmbedAllResources），不设 SLINT_EMBED_RESOURCES。
    编译并发最多 4（CARGO_BUILD_JOBS=4）。"""
    import rust_toolchain
    cargo = rust_toolchain.ensure()
    bdir = fw.build_dir()
    bdir.mkdir(parents=True, exist_ok=True)
    env = rust_toolchain.env()
    env["CARGO_TARGET_DIR"] = str(bdir / "target")
    env["CARGO_BUILD_JOBS"] = "4"
    env["KUI_MSVC_MAX_CL_PROCESSES"] = "4"
    subprocess.run([str(cargo), "build", "--release", "--locked"], cwd=fw.impl, check=True, env=env)
    built = bdir / "target" / "release" / "bench.exe"
    if not built.is_file():
        raise SystemExit(f"cargo build 没有生成 {built}")
    (bdir / "dist").mkdir(exist_ok=True)
    shutil.copy2(built, bdir / "dist" / "bench.exe")
    return fw.exe()


def _build_avalonia(fw: Framework) -> Path:
    """Avalonia：.NET SDK（固定版本，装在数据盘，dotnet_toolchain.py）+ `dotnet publish -c Release -r win-x64`。
    源码复制到 .cache/build/<key>/impl/avalonia（Assets/avalonia-logo.ico 在 publish 之前从官方 Avalonia.Templates 包取，SHA-256 核对；字体在 .cache/build/<key>/assets/fonts，csproj 用仓库里的相对位置引用），产物在 dist/。
    主实现（key=avalonia）用 packages.lock.json + 锁定还原；其余发布方式对照（fd / single / trim / aot）不带锁文件（trim / aot 会多还原 ILLink / ILCompiler 包）。
    并发：-m:4 -nodeReuse:false；NativeAOT 的链接器是 MSVC link.exe（本机 VS 2022 生成工具），同样只有一个。"""
    import dotnet_toolchain
    dotnet_toolchain.ensure()
    label, pub_args = AVALONIA_VARIANTS[fw.key]
    bdir = fw.build_dir()
    src = bdir / "impl" / "avalonia"
    shutil.rmtree(bdir / "impl", ignore_errors=True)
    shutil.rmtree(bdir / "assets", ignore_errors=True)
    shutil.rmtree(bdir / "dist", ignore_errors=True)
    shutil.copytree(fw.impl, src, ignore=shutil.ignore_patterns("obj", "bin"))
    shutil.copytree(ROOT / "assets" / "fonts", bdir / "assets" / "fonts", ignore=shutil.ignore_patterns("*.md", "*.txt"))
    dotnet_toolchain.template_icon(src / "Assets" / "avalonia-logo.ico")   # 官方模板的图标不进仓库，构建时从 Avalonia.Templates 包取同一份
    lock = src / "packages.lock.json"
    locked = fw.key == "avalonia" and lock.is_file()
    if fw.key != "avalonia":
        lock.unlink(missing_ok=True)
    env = dotnet_toolchain.env()
    env["KUI_MSVC_MAX_CL_PROCESSES"] = "4"
    cmd = [str(dotnet_toolchain.dotnet_exe()), "publish", str(src / "bench.csproj"), "-c", "Release", "-r", "win-x64",
           *pub_args, "-o", str(bdir / "dist"), "-m:4", "-nodeReuse:false", "--nologo",
           "-p:RestorePackagesWithLockFile=" + ("true" if fw.key == "avalonia" else "false")]
    if locked:
        cmd.append("-p:RestoreLockedMode=true")
    print(f"[build] {fw.key}: {label}")
    subprocess.run(cmd, check=True, env=env)
    if fw.key == "avalonia" and not (fw.impl / "packages.lock.json").is_file() and (src / "packages.lock.json").is_file():
        shutil.copy2(src / "packages.lock.json", fw.impl / "packages.lock.json")   # 第一次生成的锁文件带回仓库
    if not fw.exe().is_file():
        raise SystemExit(f"没有生成 {fw.exe()}")
    return fw.exe()


def _build_flutter(fw: Framework) -> Path:
    """Flutter：SDK 固定版本装在 BENCH_FLUTTER_HOME（flutter_toolchain.py），`flutter pub get --enforce-lockfile` + `flutter build windows --release`
    （AOT，官方 Release 配置）。源码复制到 .cache/build/flutter/impl/flutter（模板图标 app_icon.ico 在构建前从同版本 SDK 取，字体从 assets/fonts 拷进
    assets/fonts/），产物目录（bench.exe + flutter_windows.dll + data/）复制到 dist/。并发最多 4 个 cl.exe：环境里设了
    CMAKE_BUILD_PARALLEL_LEVEL=4，工程自己没有 /MP。pub 缓存、SDK 分析配置与用户目录都在 BENCH_FLUTTER_HOME（flutter_toolchain.env()）。"""
    import flutter_toolchain
    flutter_toolchain.ensure()
    bdir = fw.build_dir()
    src = bdir / "impl" / "flutter"
    shutil.rmtree(bdir / "impl", ignore_errors=True)
    shutil.rmtree(bdir / "dist", ignore_errors=True)
    shutil.copytree(fw.impl, src, ignore=shutil.ignore_patterns("build", ".dart_tool", ".idea", "*.iml", "*.ico"))
    shutil.copytree(ROOT / "assets" / "fonts", src / "assets" / "fonts", ignore=shutil.ignore_patterns("*.md", "*.txt"))
    flutter_toolchain.template_icon(src / "windows" / "runner" / "resources" / "app_icon.ico")
    env = flutter_toolchain.env()
    flutter = str(flutter_toolchain.flutter_bat())
    subprocess.run([flutter, "pub", "get", "--enforce-lockfile"] if (fw.impl / "pubspec.lock").is_file() else [flutter, "pub", "get"],
                   cwd=src, check=True, env=env)
    if not (fw.impl / "pubspec.lock").is_file() and (src / "pubspec.lock").is_file():
        shutil.copy2(src / "pubspec.lock", fw.impl / "pubspec.lock")   # 第一次生成的锁文件带回仓库
    subprocess.run([flutter, "build", "windows", "--release"], cwd=src, check=True, env=env)
    out = src / "build" / "windows" / "x64" / "runner" / "Release"
    if not (out / "bench.exe").is_file():
        raise SystemExit(f"没有生成 {out / 'bench.exe'}")
    shutil.copytree(out, bdir / "dist")
    return fw.exe()


# 官方模板（wails3 v3.1.0 `init -t vanilla`）生成的二进制资源：构建时由固定版本的 CLI 现生成，SHA-256 核对，不入库
WAILS_TEMPLATE_BINARIES = {
    "build/appicon.png": "985eb536bb829188b6fc3cb65d8130b4743ff773fa5ed170c0955c317cb98739",
    "build/windows/icon.ico": "126f9c6bb544d001921fc60ac1fd21550940fdada477e3f41d46c73e08ae84a7",
}
WAILS_PRODUCT = ["-productname", "Bench", "-productdescription", "kui-bench", "-productversion", "0.1.0",
                 "-productcompany", "kui-bench", "-productidentifier", "cc.k-ui.bench", "-productcopyright", "kui-bench",
                 "-productcomments", "kui-bench"]


def _build_wails(fw: Framework) -> Path:
    """Wails v3：Go 1.26.12 + wails3 v3.1.0（BENCH_GO_HOME，go_toolchain.py）；在构建目录用官方 CLI `wails3 init -t vanilla` 生成模板（含二进制图标，不入库），
    覆盖上 impl/wails 的源码（main.go、host_init.js、aastart、go.mod / go.sum、frontend/package.json 与 build.mjs），把 impl/web 与 assets/fonts 摆进
    frontend/web_src/，再跑官方的 `wails3 build`（Taskfile：go mod tidy → 前端构建 → 图标 → syso → go build -tags production -trimpath
    -ldflags "-w -s -H windowsgui"）。Go 默认按核并发，不走 cl.exe（CGO_ENABLED=0）。产物 bin/bench.exe 复制到 dist/。"""
    import go_toolchain
    import hashlib
    wails = go_toolchain.ensure()
    env = go_toolchain.env()
    env.setdefault("npm_config_cache", str(CACHE / "npm"))
    bdir = fw.build_dir()
    shutil.rmtree(bdir, ignore_errors=True)
    bdir.mkdir(parents=True, exist_ok=True)
    proj = bdir / "bench"          # `wails3 init -n bench` 在当前目录下建 bench/
    r = subprocess.run([str(wails), "init", "-n", "bench", "-t", "vanilla", "-mod", "bench", "-skipgomodtidy", *WAILS_PRODUCT],
                       cwd=bdir, env=env)
    if r.returncode != 0 or not (proj / "main.go").is_file():
        raise SystemExit(f"wails3 init 失败（退出码 {r.returncode}）")
    for rel, want in WAILS_TEMPLATE_BINARIES.items():
        got = hashlib.sha256((proj / rel).read_bytes()).hexdigest()
        print(f"[build] 模板二进制 {rel} SHA-256 {got}")
        if want and got != want:
            raise SystemExit(f"{rel} 的 SHA-256 与登记值不符（{got} != {want}）：wails3 init 的输出变了？")
    # 去掉模板的示例前端与服务，换上 impl/wails
    for rel in ("greetservice.go", "README.md"):
        (proj / rel).unlink(missing_ok=True)
    shutil.rmtree(proj / "frontend", ignore_errors=True)
    for item in fw.impl.iterdir():
        dst = proj / item.name
        if item.is_dir():
            shutil.copytree(item, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("dist", "node_modules", "web_src", "bin"))
        else:
            shutil.copy2(item, dst)
    shutil.copytree(ROOT / "impl" / "web", proj / "frontend" / "web_src" / "web", ignore=shutil.ignore_patterns("README*.md"))  # 说明文档有中英两份，都不进程序目录
    shutil.copytree(ROOT / "assets" / "fonts", proj / "frontend" / "web_src" / "assets" / "fonts", ignore=shutil.ignore_patterns("*.md", "*.txt"))
    if (ROOT / "reference" / "bench.css").read_bytes() != (proj / "frontend" / "web_src" / "web" / "bench.css").read_bytes():
        raise SystemExit("impl/web/bench.css 与 reference/bench.css 不一致")
    r = subprocess.run([str(wails), "build"], cwd=proj, env=env)
    built = proj / "bin" / "bench.exe"
    if r.returncode != 0 or not built.is_file():
        raise SystemExit(f"wails3 build 失败（退出码 {r.returncode}），没有 {built}")
    # 构建任务里的 `go mod tidy` 可能改 go.mod / go.sum：之后的构建只许与仓库里提交的一致，不一致就提醒（把构建目录里的版本带回仓库）
    for name in ("go.mod", "go.sum"):
        if not (fw.impl / name).is_file() and (proj / name).is_file():
            shutil.copy2(proj / name, fw.impl / name)
        elif (proj / name).read_bytes() != (fw.impl / name).read_bytes():
            print(f"[build] 注意：`go mod tidy` 改了 {name}，与 impl/wails/{name} 不同；请核对后把构建目录里的版本带回仓库")
    if (fw.impl / "frontend" / "package-lock.json").is_file() is False and (proj / "frontend" / "package-lock.json").is_file():
        shutil.copy2(proj / "frontend" / "package-lock.json", fw.impl / "frontend" / "package-lock.json")
    (bdir / "dist").mkdir(exist_ok=True)
    shutil.copy2(built, bdir / "dist" / "bench.exe")
    # 官方打包：`wails3 package`（默认 NSIS 安装包；makensis 由 go_toolchain.ensure_nsis 装在 BENCH_GO_HOME；webview2 引导程序由 CLI 自己下载并嵌进安装包）。
    # 失败不阻断（体积那一项会如实写「没有安装包」）
    go_toolchain.ensure_nsis()
    env = go_toolchain.env()
    env.setdefault("npm_config_cache", str(CACHE / "npm"))
    r = subprocess.run([str(wails), "package"], cwd=proj, env=env)
    if r.returncode != 0:
        print(f"[build] wails3 package 退出码 {r.returncode}（exe 已生成，但安装包没有生成，体积那一项会如实写）")
    elif hashlib.sha256(built.read_bytes()).hexdigest() != hashlib.sha256((bdir / "dist" / "bench.exe").read_bytes()).hexdigest():
        print("[build] 注意：wails3 package 重新构建后 bin/bench.exe 与测量用的 dist/bench.exe 不同（dist 里仍是 package 之前的那份）")
    return fw.exe()


def _build_qt(fw: Framework) -> Path:
    """Qt：用户用官方安装器装的 Qt 6.12.1（mingw_64，BENCH_QT_ROOT）+ MinGW 15.1 + CMake + Ninja，只读使用（qt_toolchain.py，PATH 只在本进程内加）。
    CMake 配置 + Ninja Release 构建（-j4：同时最多 4 个 cc1plus），构建目录 .cache/build/qt/build（不进 Qt 目录）；
    官方 windeployqt（--release --qmldir）把运行库、QML 模块、插件部署到 .cache/build/qt/dist（exe + 字体 + 部署文件，整个目录就是发给用户的）。"""
    import qt_toolchain
    prefix = qt_toolchain.ensure()
    env = qt_toolchain.env()
    bdir = fw.build_dir()
    build = bdir / "build"
    dist = bdir / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    r = subprocess.run([qt_toolchain.exe("cmake"), "-S", str(fw.impl), "-B", str(build), "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                        f"-DCMAKE_PREFIX_PATH={prefix.as_posix()}", f"-DBENCH_FONTS_DIR={(ROOT / 'assets' / 'fonts').as_posix()}"], env=env)
    if r.returncode != 0:
        raise SystemExit(f"cmake 配置失败（退出码 {r.returncode}）")
    r = subprocess.run([qt_toolchain.exe("cmake"), "--build", str(build), "--parallel", "4"], env=env)
    if r.returncode != 0:
        raise SystemExit(f"cmake 构建失败（退出码 {r.returncode}）")
    dist.mkdir(parents=True, exist_ok=True)
    shutil.copy2(build / "bench.exe", dist / "bench.exe")
    shutil.copytree(build / "assets", dist / "assets")
    r = subprocess.run([str(prefix / "bin" / "windeployqt.exe"), "--release", "--qmldir", str(fw.impl / "qml"), str(dist / "bench.exe")], env=env)
    if r.returncode != 0:
        raise SystemExit(f"windeployqt 失败（退出码 {r.returncode}）")
    if not fw.exe().is_file():
        raise SystemExit(f"没有生成 {fw.exe()}")
    return fw.exe()


def _build_ultralight(fw: Framework) -> Path:
    """Ultralight：SDK 取固定版本（harness/ultralight_sdk.py：官方 API 下载、SHA-256 核对、7zr 解压到 BENCH_UL_HOME），用官方 CMake 包
    （find_package(Ultralight)）把 impl/ultralight/main.cpp 编成 AppCore 宿主（MSVC Release，C++20），运行库与 resources 由
    ultralight_copy_runtime_files() 放到 exe 旁，页面（impl/web 原样）与字体由 CMakeLists 拷进 assets/。最多 4 个 cl.exe。"""
    sdk = fetch(fw)[0]
    if (ROOT / "reference" / "bench.css").read_bytes() != (ROOT / "impl" / "web" / "bench.css").read_bytes():
        raise SystemExit("impl/web/bench.css 与 reference/bench.css 不一致")
    bdir = fw.build_dir()
    env = dict(os.environ)
    env.setdefault("KUI_MSVC_MAX_CL_PROCESSES", "4")
    subprocess.run(["cmake", "-S", str(fw.impl), "-B", str(bdir), "-A", "x64", f"-DCMAKE_PREFIX_PATH={sdk.as_posix()}"], check=True, env=env)
    subprocess.run(["cmake", "--build", str(bdir), "--config", "Release", "--parallel", "4", "--", "/m:4",
                    "/p:CL_MPCount=4", "/p:VcpkgEnabled=false"], check=True, env=env)
    if not fw.exe().is_file():
        raise SystemExit(f"没有生成 {fw.exe()}")
    return fw.exe()
