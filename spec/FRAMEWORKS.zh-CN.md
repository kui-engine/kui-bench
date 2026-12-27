# 竞品框架调研（第一轮，只调研、未安装）

[English](FRAMEWORKS.md) | 简体中文

查询日期：**2026-12-19**。版本、日期、许可都以链接里的官方页面或官方仓库为准；「推断」是据证据做的推论，「未查到」是没找到官方明文，两者都要在接入那一轮实测。本轮没有安装任何竞品工具链。

本机前提（影响「能否全放 G 盘」）：C 盘只剩约 1 GB；Visual Studio 2022 生成工具（MSVC 19.43，含「使用 C++ 的桌面开发」）已装在 D 盘，Tauri / Flutter / Qt（MSVC）/ Slint（C++）/ Ultralight 需要的 C++ 编译器不用再装；Windows 10 22H2 自带 WebView2 运行时。所有工具链的缓存目录都必须改到 G 盘（下面每节写了环境变量），默认值大多在 `%LOCALAPPDATA%` / `%USERPROFILE%`，即 C 盘。

## 总表

| 框架 | 最新稳定版 | 发布日期 | 许可 | 测评仓库能否带它的二进制 | Windows 工具链（估计体积） | 全放 G 盘 | 需要用户做的事 |
|---|---|---|---|---|---|---|---|
| Electron | [45.8.2](https://github.com/electron/electron/releases/tag/v45.8.2)（Chromium 156） | 2026-12-18 | MIT | 许可允许，但运行时 zip 158.6 MB，只写下载脚本 | Node ≥ 22.12 + npm（`node.exe` 单文件约 100 MB + 运行时 159 MB） | 能：`npm_config_cache`、`electron_config_cache` | 无 |
| Tauri 2 | [2.13.1](https://github.com/tauri-apps/tauri/releases/tag/tauri-v2.13.1) | 2026-12-12 | MIT 或 Apache-2.0 | 没有运行时二进制（用系统 WebView2） | Rust（MSVC）+ VS C++（已有）+ WebView2（系统自带）；Node 可选 | 能：`RUSTUP_HOME`、`CARGO_HOME`、`CARGO_TARGET_DIR` | 无（VS 已装） |
| Wails | v2 [2.17.1](https://github.com/wailsapp/wails/releases/tag/v2.17.1)；v3 [3.1.0](https://github.com/wailsapp/wails/releases/tag/v3.1.0)（README 标 Stable） | 均 2026-11-01 | MIT | 同 Tauri | Go 1.26+（zip 75 MB）+ WebView2；npm 可选 | 能：zip 版 Go + `GOPATH` / `GOMODCACHE` / `GOCACHE` | 无 |
| Sciter.JS | [6.0.5.9](https://gitlab.com/sciter-engine/sciter-js-sdk/-/tags/6.0.5.9) | 2026-12-15 | SDK 源码 BSD-3；引擎二进制走 [EULA](https://gitlab.com/sciter-engine/sciter-js-sdk/-/blob/main/SCITER-ENGINE-EULA.md)（免费商用，About 里要署名） | EULA 没写可单独再分发 `sciter.dll`，只写下载脚本 | 无需编译器（`scapp.exe`）；C++ 宿主用已有 MSVC（`sciter.dll` 19.6 MB） | 能：解压即用 | 无（公开 GitLab，免注册） |
| Flutter | [3.50.3](https://storage.googleapis.com/flutter_infra_release/releases/releases_windows.json)（Dart 3.14.3） | 2026-12-10 | BSD-3-Clause | SDK 不入库 | Flutter SDK zip **1.87 GB** + Git + VS C++（已有） | 能：SDK 解压到 G 盘、`PUB_CACHE` | 装 Git（若本机没有） |
| Qt 6（QML） | [6.12.1 LTS](https://www.qt.io/blog/qt-6.12.1-released) | 2026-11-24 | LGPLv3 / GPLv3 / 商业；部分模块只有 GPL（[Licensing](https://doc.qt.io/qt-6/licensing.html)） | LGPL 下可发 DLL 但有义务，不入库 | 在线安装器 + MSVC 2022（已有）；msvc2022_64 套件解压 **2.59 GB**，调试信息另 4.25 GB（[Updates.xml](https://download.qt.io/online/qtsdkrepository/windows_x86/desktop/qt6_6121/qt6_6121_msvc2022_64/Updates.xml)） | 基本能：`--root <目录>`；登录凭据 `qtaccount.ini` 在 `%APPDATA%\Qt`（很小） | **必须注册并登录 Qt 账号**；开源许可加 `--accept-licenses --accept-obligations` |
| Avalonia | [12.2.2](https://github.com/AvaloniaUI/Avalonia/releases/tag/12.2.2)（11.x 维护线 [11.3.24](https://github.com/AvaloniaUI/Avalonia/releases/tag/11.3.24)） | 2026-12-15 | MIT（热重载、DevTools MCP、TreeDataGrid 属付费档） | NuGet 还原，不入库 | .NET 10 SDK（安装包 218 MB） | 能：`dotnet-install -InstallDir`、`NUGET_PACKAGES` | 无（付费功能才要许可证密钥） |
| Ultralight | [2.0.0-beta.3](https://ultralig.ht/api/v1/sdk/releases)（公测；最后正式版 [1.4](https://ultralig.ht/blog/ultralight-1-4-out-now)） | 2.0 公测公告 [2026-10-06](https://ultralig.ht/blog/ultralight-2-0-out-now)；beta.3 日期未查到 | 专有；Free 档要求营业额与融资都 < 20 万美元，60 FPS 封顶、检查器受限（[pricing](https://ultralig.ht/pricing/)） | **不能**：[Terms](https://ultralig.ht/terms) 4.7 禁止再分发库、头文件、工具 | VS C++（已有）+ CMake；Free SDK 7z 27 MB | 能：7z 解压 | **确认是否符合 Free 档资格并接受 SDK 许可协议**；2.0 仍是 beta，要决定测 2.0 还是 1.4 |
| Slint | [1.19.1](https://github.com/slint-ui/slint/releases/tag/v1.19.1) | 2026-11-24 | 三选一：Royalty-free / GPLv3 / 商业（[LICENSE.md](https://github.com/slint-ui/slint/blob/master/LICENSE.md)） | Rust 路线从 crates 源码构建，不入库 | Rust ≥ 1.95；C++ 路线另需 CMake 3.21+ | 能：同 Tauri 的 Rust 变量 | 选许可证（Royalty-free 要在界面里披露用了 Slint；GPLv3 会约束测评仓库） |

另外两个测量工具：[PresentMon 2.6.1](https://github.com/GameTechDev/PresentMon/releases/tag/v2.6.1)（2026-12-04，MIT，命令行版 0.98 MB，需在「Performance Log Users」组或管理员；本机账户已在该组）与 DXGI Desktop Duplication（系统 API）。结论见文末与 `spec/SPEC.zh-CN.md` §6.6。

## 各项测量怎么接

契约见 `spec/SPEC.zh-CN.md` §5：命令行参数、stdin 命令（`update` / `dump PATH` / `quit`）、stdout 的 `BENCH` 行、首帧标记与更新标记。下表是每个框架落地契约的路线（都待实测）。

| 框架 | 首帧标记 | 原生侧更新 1000 格的入口 | 进程树 | 上屏路径（PresentMon 能否按进程采） |
|---|---|---|---|---|
| Electron | 原样复用 `reference/`：`bench.js` 在内容建好后给 `body` 加 `ready` | main 进程读 stdin，`webContents.send` → preload `ipcRenderer.on` → `bench.update(seq)`（[ipc](https://github.com/electron/electron/blob/main/docs/tutorial/ipc.md)）；或 `executeJavaScript` | 多进程：main + 每窗口 renderer + GPU + utility（[process-model](https://www.electronjs.org/docs/latest/tutorial/process-model)），都是 main 的子进程 | Chromium GPU 进程经 DirectComposition 呈现（`CreateSwapChainForComposition`，[源码](https://chromium.googlesource.com/chromium/src/+/main/ui/gl/swap_chain_presenter.cc)，main 分支）；帧落在 GPU 进程 PID；PresentMon 自述 DComp 合成路径「指标可能不正确」——推断，须实测 |
| Tauri 2 | 同 Electron（页面原样） | Rust 读 stdin，`Channel<T>`（官方称快、有序）或 `webview.eval`；事件系统官方说不适合高吞吐（[calling-frontend](https://v2.tauri.app/develop/calling-frontend/)） | 宿主 + `msedgewebview2.exe` 进程组（browser + renderer + GPU…，[WebView2 进程模型](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/process-model)）；是不是宿主的子进程未查到，进程树求和前要实测 | wry 用 HWND 托管（`CreateCoreWebView2Controller`，[源码](https://github.com/tauri-apps/wry/blob/dev/src/webview2/mod.rs)）；帧在 WebView2 的 GPU 进程（推断） |
| Wails | 同 Electron（页面原样） | Go 读 stdin，`app.Event.Emit` / `window.EmitEvent`（[events](https://github.com/wailsapp/wails/blob/master/docs/mpress/content/reference/events.md)） | 同 Tauri | v3 默认 HWND 托管，`WebView2CompositionHosting=true` 才走 DComp（[选项源码](https://github.com/wailsapp/wails/blob/master/v3/pkg/application/webview_window_options.go)） |
| Sciter | 页面基本可复用（Sciter 的 CSS 方言要逐项核对，改动记账）；C++ 宿主内容建好后加 `ready` | C++ 宿主读 stdin，`sciter::dom::element::set_text` 等（[sciter-x-dom.hpp](https://gitlab.com/sciter-engine/sciter-js-sdk/-/blob/main/include/sciter-x-dom.hpp)）；长列表有官方 `behavior:virtual-list`（[文档](https://gitlab.com/sciter-engine/sciter-js-sdk/-/blob/main/docs/md/behaviors/behavior-virtual-list.md)） | 单进程（进程内 DLL） | 图形层可选 GDI / D2D / Skia / ANGLE 等；DirectComposition 只在 Windows 11 默认开（[sciter-x-def.h](https://gitlab.com/sciter-engine/sciter-js-sdk/-/blob/main/include/sciter-x-def.h)）；Win10 上 AUTO 选哪层未查到 |
| Flutter | Dart 重写界面；首帧后把标记块换成就绪色 | 两条要分开计：Dart 内部更新，或 C++ runner 读 stdin 经平台通道 / `dart:ffi` 推给 Dart（[interop](https://docs.flutter.dev/interop)）；长列表 `ListView.builder` | 单进程（推断，未查到明文） | ANGLE（D3D11）上的 OpenGL（[engine 源码](https://github.com/flutter/flutter/blob/master/engine/src/flutter/shell/platform/windows/flutter_windows_engine.cc)，master）；Impeller 自 3.47 在 Windows 默认开（[impeller.md](https://github.com/flutter/website/blob/main/sites/docs/src/content/perf/impeller.md)）；按应用进程可采（推断） |
| Qt 6 QML | QML 重写；首帧后标记换色 | C++ 读 stdin，`QAbstractItemModel` 子类发 `dataChanged`；`TableView` 复用视口外的行（[TableView](https://doc.qt.io/qt-6/qml-qtquick-tableview.html)） | 单进程 | RHI D3D11，`FLIP_DISCARD` + `CreateSwapChainForHwnd`（[qrhid3d11.cpp](https://github.com/qt/qtbase/blob/dev/src/gui/rhi/qrhid3d11.cpp)，dev 分支）；按进程可采（推断） |
| Avalonia | XAML 重写；首帧后标记换色 | C# 读 stdin，ViewModel 属性通知 / 可观察集合；`DataGrid` 已标 Deprecated，免费可用的是 ListBox 虚拟化 + 自绘行（TreeDataGrid 属 Pro 档，[页](https://docs.avaloniaui.net/docs/reference/controls/treedatagrid/)） | 单进程 | 默认 AngleEgl；合成模式默认依次试 WinUIComposition → DirectComposition → RedirectionSurface（[CompositionMode](https://api-docs.avaloniaui.net/docs/P_Avalonia_Win32PlatformOptions_CompositionMode)）；DComp 路径可能落入 PresentMon 的缺口（推断） |
| Ultralight | 页面基本可复用（WebKit 内核，JS 可开）；`ready` 同 Electron | C++ 读 stdin，2.0 的 C++ DOM API 或 `View::EvaluateScript`（[DOM API](https://ultralig.ht/docs/2.0/about-the-dom-api)） | 单进程（进程内库） | AppCore 在 Windows 用 D3D11 驱动（[GPU Renderer](https://ultralig.ht/docs/2.0/gpu-renderer-overview)）；swapchain 模式未查到；**Free 档 60 FPS 封顶**，滚动帧时间要注明 |
| Slint | `.slint` 重写；首帧后标记换色 | Rust 读 stdin，`VecModel::set_row_data`；`ListView` 只实例化可见项（[listview](https://github.com/slint-ui/slint/blob/v1.19.1/docs/astro/src/content/docs/reference/std-widgets/views/listview.mdx)） | 单进程 | 默认先试 Skia（若编译时启用），回退 FemtoVG（OpenGL），再回退软件渲染（[backends](https://docs.slint.dev/latest/docs/slint/guide/backends-and-renderers/backends_and_renderers/)，摘要，正文未逐字核对） |

字体：Web 系（Electron / Tauri / Wails / Ultralight / Sciter）走 CSS `@font-face`，与参考实现同一份 `assets/fonts/`；Flutter 用 `pubspec.yaml` 打包字体，Qt 用 `FontLoader`，Avalonia 用 `avares://` 资源，Slint 在 `.slint` 里 `import "x.ttf"`。都用 `Bench Sans` 这一个家族，避免回退字体造成的差异。

## 热重载与 AI 调试（官方说法）

| 框架 | 热重载 | AI / MCP 调试 | 出处 |
|---|---|---|---|
| Electron | Electron Forge 的 Vite 插件带渲染进程 HMR，标 experimental | 官方未查到；第三方 electron-mcp | [Forge Vite](https://www.electronforge.io/config/plugins/vite) |
| Tauri | `tauri dev` 接前端开发服务器；Rust 改动是否热替换未查到 | 官方未查到；有官方 WebDriver 测试文档；第三方 mcp-server-tauri、tauri-plugin-mcp | [develop](https://v2.tauri.app/develop/)、[Tests](https://github.com/tauri-apps/tauri-docs/tree/v2/src/content/docs/develop/Tests) |
| Wails | `wails3 dev`：「frontend hot reload」 | **官方内置 MCP 服务**（v3，Experimental，`mcp` 构建标签，查 DOM、执行 JS、模拟输入、调绑定方法） | [cli.md](https://github.com/wailsapp/wails/blob/master/docs/mpress/content/reference/cli.md)、[mcp-service.md](https://github.com/wailsapp/wails/blob/master/docs/mpress/content/guides/mcp-service.md) |
| Sciter | CHANGELOG：usciter 的 LiveReload 可用；SDK 带 `inspector.exe` | 官方未查到 | [CHANGELOG](https://gitlab.com/sciter-engine/sciter-js-sdk/-/blob/main/CHANGELOG.md) |
| Flutter | 官方 hot reload | **官方 Dart and Flutter MCP 服务**（实验性，`dart mcp-server`，Dart 3.9+） | [hot-reload](https://docs.flutter.dev/tools/hot-reload)、[MCP](https://docs.flutter.dev/ai/mcp-server) |
| Qt 6 | QML 热重载自 6.12 起内置于 QML 引擎 | 官方 Qt Agentic Tools（文档类 MCP）；QML Live Preview MCP 面向嵌入式，桌面是否可用未核实 | [6.12 公告](https://www.qt.io/blog/qt-6.12-released)、[hot reload](https://www.qt.io/blog/hot-reload-in-qt-6.12)、[agentic tools](https://doc.qt.io/agentictools/mcp/) |
| Avalonia | 官方 Hot Reload，需 Avalonia 12+ 与有效许可证密钥 | **官方 DevTools MCP**（可视树、改属性、截图、输入），明写付费功能，Free / Community 不含 | [hot-reload](https://docs.avaloniaui.net/tools/hot-reload/)、[MCP](https://docs.avaloniaui.net/tools/developer-tools/mcp) |
| Ultralight | 未查到 | 未查到；有远程 Web Inspector（Free 档受限） | [Optimizing Performance](https://ultralig.ht/docs/2.0/optimizing-performance) |
| Slint | LSP live-preview、`slint-viewer --auto-reload`、应用内特性 `slint/live-preview`（2026-12-23 实测：改 `.slint` 文件约 1.5 s 内界面更新，语法错误保留上一个好版本并在 stderr 报诊断，改回后自动重载；Rust 代码改动仍要重新编译） | **官方嵌入式 MCP**（Cargo 特性 `slint/mcp` + `SLINT_EMIT_DEBUG_INFO=1` 构建 + 运行时 `SLINT_MCP_PORT`，绑 127.0.0.1、无鉴权；2026-12-23 实测 18 个工具，树 / 属性 / 截图 / 点击 / 设值 / 滚轮 / 键盘 / 事件记录都通） | [lsp](https://github.com/slint-ui/slint/blob/v1.19.1/tools/lsp/README.md)、随包 `skills/slint/guidance/reference/debugging-and-mcp.md` |

KUI 一侧作对照：Wrapper SDK 自带 DevTools（CDP 风格）与随包 MCP 工具（`tools/devtools_mcp/`），本轮的后备取图就是经它拿的（`harness/cdp.py`）。

## 帧时间测量工具的结论

- **PresentMon**：能按进程拿 Present 时刻与显示时刻，跨 DXGI / D3D9 / OpenGL / Vulkan（OpenGL / Vulkan 插桩更少）。源码注释明说「Composed Composition Atlas（DirectComposition）」路径「无法追踪合成依赖，指标可能不正确」（[PresentMonTraceConsumer.hpp](https://github.com/GameTechDev/PresentMon/blob/main/PresentData/PresentMonTraceConsumer.hpp)），Chromium / WebView2 / Avalonia 默认都可能落在这条路径上；Web 系的帧出自 GPU 子进程，要按那个 PID 采。KUI 的 DevTools 也把 PresentMon 列为「显示时刻」的提供者（`KUI_PRESENTMON_PATH`），说明这条路对 KUI 可用。
- **DXGI Desktop Duplication**：`LastPresentTime` 是整张桌面图像更新的 QPC 时刻，不分窗口；合帧（`AccumulatedFrames > 1`）时分辨不出短间隔。适合作独立于 ETW 的交叉校验：保证屏幕上只有被测窗口在动时，看「真正到屏幕」的节奏。
- 本轮 harness 用的是第三条、最弱但不依赖权限与图形栈的办法（GDI 截一竖条看变化），见 `spec/SPEC.zh-CN.md` §6.6。下一轮建议把 PresentMon 做成主口径、Desktop Duplication 做交叉校验、GDI 截条留作没有 ETW 权限时的后备。

## 下一轮的接入顺序（建议）

按「工具链风险低、对文章价值高」排：

1. **Electron**——文章最常被问的对照；只要 npm，参考实现原样复用，接入成本最低。风险：159 MB 运行时与缓存都要指到 G 盘。
2. **Sciter**——定位与 KUI 最接近（原生 HTML/CSS 引擎、单进程、体积小），解压即用、不需要编译器。风险：CSS 方言差异要逐项记账；EULA 要求 About 署名。
3. **Tauri**——「轻量 Web 壳」的代表，VS C++ 已在，只缺 Rust；风险：WebView2 进程是否在宿主进程树里要先验证，否则内存 / CPU 会少算。
4. **Slint**——复用 Tauri 装好的 Rust；原生声明式 UI 的代表。风险：要先定许可证选项。
5. **Avalonia**——.NET 脚本安装到 G 盘、风险低；注意 Windows 10 是 Tier 2，DataGrid 已弃用。
6. **Flutter**——价值高，但 SDK 1.87 GB；要决定「更新 1000 格」从 C++ 经通道推还是 Dart 内部改，两者分开计。
7. **Qt 6 QML**——价值高，但要用户注册 Qt 账号、套件 2.6 GB；6.12 是最后支持 Windows 10 的版本。
   - **第十一轮已完成（2026-12-23）**：用户用官方在线安装器装了 Qt 6.12.1（`mingw_64` 套件，GCC 15.1，不是上表写的 msvc2022_64），测评只读使用；热重载实测走 `qmlpreview`（要 `QT_QML_DEBUG`，不保留状态），三类官方 MCP 都没有实际接上，详见 `results/compare-kui-3.62.1-vs-qt-6.12.1.zh-CN.md` 与 `spec/SPEC.zh-CN.md` §7.10。上表 Qt 一行里「表格用 `TableView`」「在线安装器 + MSVC」是调研时的计划，实际是 `ListView` 与 mingw 套件。
8. **Wails**——工具链风险低，但与 Tauri 同属 WebView2 壳，增量信息少。
9. **Ultralight**——要用户确认 Free 档资格；2.0 仍是 beta、Free 档 60 FPS 封顶，结论要单独说明。

## 接入记录

- **Electron（2026-12-22）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.2、`results/electron-2026-12-22.zh-CN.md`、`results/compare-kui-3.62.1-vs-electron-45.8.2.zh-CN.md`。实际版本：Electron 45.8.2（Chromium 156.0.8078.159）、Electron Forge 8.1.2、本机 Node.js 22.16.0。调研表里的「进程树」「帧路径」推断已核对：进程树是主进程 + GPU + 渲染 + 网络服务 4 个（都是主进程的后代）；`process.stdin` 在 GUI 主进程里不可用（见 §7.2 第 5 条）；PresentMon 仍未接入。

- **Sciter.JS（2026-12-22）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.3、`results/sciter-2026-12-22.zh-CN.md`、`results/compare-kui-3.62.1-vs-sciter-6.0.5.9.zh-CN.md`。实际版本：SDK 标签 v6.0.5.9（提交 `d1e8836a…`，`sciter.dll` 运行时 `SciterVersion` 读出 v6.0.5.9）。调研表里的推断已核对：**进程**是单进程（进程树 1 个）；**Win10 上 AUTO 选的图形层**是 `windows-dx11-angle-skia`（`Window.this.graphicsBackend` 读出，Skia 跑在 ANGLE / D3D11 上；`--sciter-gfx skia-raster` 得 `windows-raster-skia`，`d2d` / `warp` 在本机这个 `sciter.dll` 上报 `windows-unknown`）；**不需要编译器**一条只对 `scapp.exe` 成立——要「原生侧读 stdin、改 1000 格」就得写 C++ 宿主，用已有的 MSVC；`sciter.dll` 实测只导入 Windows 系统 DLL（不需要 VC++ 运行库）。SDK 下载：GitLab 对匿名请求限流（连续约 50～60 个文件后返回 429，`Retry-After: 3600`，窗口会被后续请求续期），`harness/sciter_sdk.py` 因此限速、遇 429 立即停；清单只登记编译与许可需要的 66 个文件，文档与示例由 `docs` 子命令另取、不进清单。v6.0.5.9 的头文件已去掉 `SW_TITLEBAR` 等窗口创建标志，边框由页面 `<html window-frame>` 决定（SPEC §7.3 第 11 条）。

- **Tauri 2（2026-12-22）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.4、`results/tauri-2026-12-22.zh-CN.md`、`results/compare-kui-3.62.1-vs-tauri-2.13.1.zh-CN.md`。实际版本：tauri 2.13.1、tauri-build 2.8.1、wry 0.58.2、tao 0.38.0、`@tauri-apps/cli` 2.13.1、Rust 1.100.1（MSVC）、本机 WebView2 运行时 159.0.4402.72。调研表里的推断已核对：**进程树**：WebView2 的浏览器进程**是宿主的直接子进程**，它的 crashpad / GPU / 网络 / 存储 / 渲染进程又是它的子进程，`psutil` 递归即可取全（共 7 个，含宿主）；同机其他程序的 `msedgewebview2.exe` 不在树里。**更新入口**：`Channel<T>` 与 `webview.eval` 都能用，实测无可分辨差别（Rust → 页面约 0.6 ms）；`invoke`（页面 → Rust）在 1 万行首次整页排版期间会被排队约 520 ms（SPEC §7.4 第 5 条）。**时钟**：页面里没有 QPC，用自定义协议 + 同步 XHR 标定（误差约 ±0.4 ms）。**权限**：应用自己的命令与 Channel 不需要任何核心权限，`capabilities` 可以是空清单。**打包**：`tauri build` 默认同时出 NSIS（1.42 MiB）与 MSI（2.02 MiB），bundler 自己下载 WiX 3.14 与 NSIS 3.13（本机经 `LOCALAPPDATA` 指到 `.cache/`）；exe 4.2 MiB（zip 1.7），前端嵌入、WebView2 加载器与 VC 运行库静态链接。

- **Slint（2026-12-23）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.5、`results/slint-2026-12-23.zh-CN.md`、`results/compare-kui-3.62.1-vs-slint-1.19.1.zh-CN.md`。实际版本：slint / slint-build 1.19.1（`=` 固定）、slint-rust-template `e41e4a22…`、Rust 1.100.1（MSVC，与 Tauri 共用）、默认渲染器 femtovg（OpenGL，经 NVIDIA 驱动）。许可证选项选 Royalty-free 2.0（闭源桌面应用免费，要求 `AboutSlint` 署名，不覆盖嵌入式）。调研表的「MCP 位于 testing backend」不准确：嵌入式 MCP 服务在 winit 后端的普通窗口应用里直接可用（`SLINT_BACKEND=headless` 另有无显示器模式）。官方预编译 `slint-viewer` / `slint-lsp` 1.19.1 的下载与 SHA-256 在 `harness/slint_tools.py`。
- **Avalonia（2026-12-23）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.6、`results/avalonia-2026-12-23.zh-CN.md`、`results/avalonia-variants-2026-12-23.zh-CN.md`、`results/compare-kui-3.62.1-vs-avalonia-12.2.2.zh-CN.md`。实际版本：Avalonia / Avalonia.Desktop / Themes.Fluent2 12.2.2、CommunityToolkit.Mvvm 8.4.2、.NET SDK 10.0.405（运行时 10.0.16，官方 `dotnet-install.ps1` 装到数据盘，SHA-256 `e8b873e1…a13d6`）、官方 `avalonia.mvvm` 模板。调研表的修正与补充：① 官方 Hot Reload 在 **Plus 档（€299 /座席 / 年）起**，Community 不含，官方给 Pro 30 天试用；② DevTools MCP 要 Plus 许可证；官方 **Build MCP 免费但只查文档**，不连运行中的应用；③ 免费路线：`dotnet watch` 改 C# 能热更新（实测 632 ms，进程不重启），改 `.axaml` 不能；第三方 HotAvalonia 3.1.5 在 12.2.2 上能编译运行但本轮改 XAML 没有生效；④ Windows UI Automation 免费可用（读树、写值、点按钮实测通过）；⑤ NativeAOT 在本机能构建并通过三屏启动核对与 `check-data`（需要 `vswhere.exe` 在 PATH 上，`harness/dotnet_toolchain.py` 进程内补）；⑥ framework-dependent 变体在没有 .NET 10 运行时的机器上起不来。
- **Wails（2026-12-23）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.8、`results/wails-2026-12-23.zh-CN.md`、`results/compare-kui-3.62.1-vs-wails-3.1.0.zh-CN.md`。实际版本：Wails v3.1.0（v2 现为 2.17.1，不测）、Go 1.26.12、本机 WebView2 运行时 159.0.4402.72。调研表里的推断已核对：**进程树**与 Tauri 相同，宿主 + WebView2 的 6 个进程，共 7 个，全是宿主的后代；**官方 MCP** 实测可用（16 个工具，`127.0.0.1:9099/mcp`，`mcp` 构建标签，`screenshot_dom` 返回 DOM 结构而不是像素）；**热重载**：前端改动 70～125 ms 生效（改 HTML / JS 整页刷新、状态丢失，`src/` 里 import 的 CSS 走 HMR 保留状态），改 Go 约 7 s 重编译并重启；**ready 投递**不排在首次排版之后（约 2.4 ms），与 Tauri 不同。
- **Ultralight（2026-12-23）**：已实现并测量，见 `spec/SPEC.zh-CN.md` §7.9、`results/ultralight-2026-12-23.zh-CN.md`、`results/compare-kui-3.62.1-vs-ultralight-2.0.0-beta.3.zh-CN.md`。实际版本：2.0.0-beta.3（公测，Free 档，库 2.0.0，WebKit 615.1.18.100.1）。调研表里的推断已核对：**下载不需要注册**（官方接口给 5 分钟签名地址，SHA-256 与 releases 接口一致）；**没有 benchmark 条款**，但 Terms 1.1.6 / 第 9 章的保密范围很宽，维护者已于 2026-12-24 确认测量结果可以公开；**单进程**（实测 1 个进程）；**检查器**：本地 Web Inspector 在 Free 档可用（需 `inspector/` 资源，宿主要处理 `OnCreateInspectorView`），远程检查器头文件写明 Free 档恒返回 false，协议不是 CDP；**热重载**无，只有 `View::Reload()`；**MCP / AI 调试**官方与社区均未查到；60 FPS 封顶实测成立（页面 rAF 57～60 fps，显示器 66 Hz）。
