# KUI 3.62.1 与 Flutter 3.50.4 对照

[English](compare-kui-3.62.1-vs-flutter-3.50.4.md) | 简体中文

<!-- W20 -->
## 第二十轮过夜补测更新（2026-12-24）：控制台 / 本机显卡条件下的截屏类指标

W20 在用户不在场（`GetLastInputInfo` ≥ 3 分钟无输入）、会话切到本机控制台（GTX 1650，约 74 Hz）后补测截屏类指标（含对照组），5 轮中位数；数据在 `results/raw/flutter/2026-12-24-console/` 与 `results/raw/kui/2026-12-24-console-cpu/`。**KUI 这一列是 `KUI_FORCE_CPU=1` 的 CPU 光栅变体，不是默认配置**：控制台会话里 KUI 默认的 GPU(OpenGL) 窗口屏幕上是白的（诊断见 `results/raw/kui/2026-12-24-console-gpu-blank/`；Slint 的 WGL OpenGL 默认渲染器同样，所以 Slint 一列若出现是软件渲染变体），KUI 默认 GPU 路径的屏幕数字只有 W19 远程数字（标「〔W19 远程 66 Hz〕」）。本轮没有完整数据的项退回 W19（`2026-12-23-screen`，远程 66 Hz），两种条件的数字不可直接比。总表、测量条件、桌面合成时间线见 `results/screen-remeasure-2026-12-24-console.zh-CN.md`。下面 W19 块与更早的表原位保留，与本节不一致时以本节为准（注意本节 KUI 是 CPU 变体）。内存不重测，沿用 W19 块。

| 指标 | KUI 3.62.1 | Flutter 3.50.4 |
|---|---|---|
| 启动 → 窗口出现（ms） | 48.1〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 启动 → 屏幕上出现首帧标记（ms） | 234.2〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 更新 1000 格：发命令 → 屏幕上看到（ms） | 32.76〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 表格滚动帧间隔 p50 / p95 / p99（ms） | 16.75 / 33.81 / 34.35；>25 ms 6 次〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 保真度（屏幕截图口径） | 仪表盘浅 13/13，≤1 px 11，最大边误差 7，像素差 0.42%；设置浅 16/16，≤1 px 16，最大边误差 1，像素差 0.41%；设置深 16/16，≤1 px 16，最大边误差 1，像素差 0.44%；日志浅 6/6，≤1 px 5，最大边误差 7，像素差 6.89%〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 更新 1000 格：整表 1000 行真实控件（ms） | 216.58〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 更新 1000 格：1 万行普通 DOM / 整表（ms） | 1299.94〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 1 万行整表滚动 p50 / p95 / p99（ms） | 124.75 / 150.97 / 151.47；>25 ms 8 次〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 保真度：1 万行整表（仪表盘浅） | 仪表盘浅 13/13，≤1 px 11，最大边误差 7，像素差 0.40%〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |
| 保真度：设置屏皮肤对照组 | —（没有设置屏皮肤对照组） | —（控制台下屏幕上是白的，本轮不测） |
| 更新 1000 格：手写窗口化（ms） | —（没有手写窗口化对照组） | —（控制台下屏幕上是白的，本轮不测） |
| 手写窗口化滚动 p50 / p95 / p99（ms） | —（没有手写窗口化对照组） | —（控制台下屏幕上是白的，本轮不测） |
| 更新 1000 格：更新路径对照（ms） | —（没有更新路径对照组） | —（控制台下屏幕上是白的，本轮不测） |
| table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照 | 123.5（23.8 MiB） / 3553.0（911.5 MiB）〔CPU 光栅变体〕 | —（控制台下屏幕上是白的，本轮不测） |

<!-- /W20 -->

<!-- W19 -->
## 第十九轮统一补测更新（2026-12-23）：截屏类指标与内存以本节为准

两个框架的**截屏类指标**（启动上屏、更新上屏、滚动帧间隔、保真度，含对照组）与**内存**在第十九轮于同一时段统一重测：`set_topmost` 已修好（§6.9），5 轮中位数，数据在 `results/raw/kui/2026-12-23-screen/` 与 `results/raw/flutter/2026-12-23-screen/`，测量条件、输入法条件与没有数据的项见 `results/screen-remeasure-2026-12-23.zh-CN.md`。**下面各表里这些指标的旧值（当时桌面不在合成而留空，或取自当时的测量）保留在原位，与本节不一致时以本节为准**；内存在统一输入法条件下重测，旧值（2026-12-22 / 2026-12-23）见 git 历史与各框架旧汇总。体积、CPU、update-cost 等不依赖屏幕与输入法的指标没有重测，沿用下表。

| 指标 | KUI 3.62.1 | Flutter 3.50.4 |
|---|---|---|
| 启动 → 窗口出现（ms） | 661.7 | —（没有测到） |
| 启动 → 屏幕上出现首帧标记（ms） | 925.0 | —（没有测到） |
| 更新 1000 格：发命令 → 屏幕上看到（ms） | 16.77 | —（没有测到） |
| 表格滚动帧间隔 p50 / p95 / p99（ms） | 15.31 / 31.37 / 32.91；>25 ms 9 次 | —（没有测到） |
| 保真度（屏幕截图口径） | 仪表盘浅 13/13，≤1 px 11，像素差 0.42%；设置浅 16/16，≤1 px 16，像素差 0.41%；设置深 16/16，≤1 px 16，像素差 0.44%；日志浅 6/6，≤1 px 5，像素差 6.89% | —（没有测到） |
| 更新 1000 格，整表 1000 行真实控件 / 1 万行普通 DOM（ms） | 213.69 / 1380.04 | —（没有测到） / —（没有测到） |
| 1 万行整表滚动帧间隔 p50 / p95 / p99（ms） | 122.25 / 137.35 / 137.71；>25 ms 8 次 | —（没有测到） |
| table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照 | 901.9（161.4 MiB） / 4611.4（1049.6 MiB） | —（没有测到） |
| 内存：设置屏（私有提交 MiB），统一条件（被测窗口不取得焦点） | 119.8（10 个样本；搜狗未载入） | 143.3（5 个样本；搜狗未载入） |
| 内存：仪表盘 1 万行（私有提交 MiB），统一条件 | 126.5（10 个样本；搜狗未载入） | 144.5（5 个样本；搜狗未载入） |

<!-- /W19 -->
同一台机器（`spec/MACHINE.zh-CN.md`）、同一份规格（`spec/SPEC.zh-CN.md`）、同一套测量脚本，5 轮中位数。KUI 取自 2026-12-22 的 `results/kui-2026-12-22.zh-CN.md`（公开 C++ Wrapper SDK 3.62.1；程序内各段取同一天「桌面不在合成」那一遍，`results/raw/kui/2026-12-22-desktop-off/`）；Flutter 取自 `results/flutter-2026-12-23.zh-CN.md`（Flutter 3.50.4 stable，Dart 3.14.4，官方 `flutter create --platforms=windows` 模板结构，`flutter build windows --release`，Material 3，默认渲染配置）。本机一台 VirtualBox 虚拟机一直在跑（系统 CPU 约 6～10%），每份原始 JSON 里有测量前后的后台状态。

**读这张表前先看七件事：**

1. **桌面画面不在合成**：测 Flutter 时远程桌面会话没有稳定合成桌面，所以所有「屏幕上看到」的指标（首帧上屏、更新上屏、滚动帧间隔、屏幕截图口径的保真度）Flutter 这边是空的。保真度用 Flutter 自己的 `RepaintBoundary.toImage()` 取图（标 `capture=devtools`，口径是「框架自己渲染的窗口内容」），KUI 的保真度取的是屏幕截图，两者不完全同口径。
2. **Flutter 不是 Web**：界面用 Dart widget 重写，没有 DOM / CSS；设置屏主实现用官方 Material 3 控件，**控件外观默认与设计稿不同**，所以和设计稿的差别里有「官方控件不是这份设计稿」的成分；另有一组用 `ThemeData` 组件主题加一个手画开关改成设计稿外观的对照（`--skin design`），单列。
3. **更新路径是平台通道**：Flutter 的原生代码要把「更新 1000 格」命令送进 Dart，主表走官方平台通道（C++ runner 后台线程读 stdin → `PostMessage` 回平台线程 → `MethodChannel` → Dart）。另测了「Dart 自己读 stdin」的路径（`dart:io`，不经平台通道），**不是同一口径**，单列。
4. **表格写法**：两边主实现都是各自官方的虚拟化写法（KUI `VirtualList` 池模式，Flutter `ListView.builder` + `itemExtent`）；另有「不写虚拟列表」的整表对照（KUI 普通 DOM，Flutter `SingleChildScrollView` + `Column`）。
5. **「首次整页布局」口径不同**：KUI 是同步排一次版；Flutter 记的是首帧 `scheduleFrameCallback` 到首帧 `drawFrame` 结束的时间（含构建 widget 与布局，不含光栅化）。表里列出但不直接比大小。
6. **`BENCH ready` 在 Flutter 是 Dart 侧的就绪，不是屏幕上出现**：Flutter 的 ready（首个 post-frame 回调）约 253 ms，而窗口真正出现要 1071 ms；中间约 0.8 s 是引擎光栅线程的首次出画（ANGLE / Impeller 初始化与首次提交），没有拆开量。比启动请看「启动 → 窗口出现」，不要拿两边的 ready 比。
7. **Flutter 3.50.4 的 Windows 版只有 Impeller**（OpenGLES 后端，经 ANGLE），Release 版忽略引擎开关，**无法关掉 Impeller 换成 Skia 对照**；见下「渲染路径」一节。

| 指标 | KUI 3.62.1 | Flutter 3.50.4 | 谁更好、为什么 |
|---|---|---|---|
| 分发体积：默认目录 / 精简目录（MiB） | 168.7 / 32.1 | 26.9 / 26.9（14 个文件，没有可选插件，也没有 `*.pdb`） | **Flutter**（对默认目录）；精简后 Flutter 小约 16%。注意 Flutter 的 `bench.exe` 动态链接 VC++ 运行库（`VCRUNTIME140`、`MSVCP140`，字符串搜索到，没用 `dumpbin`），需要用户机上有 VC++ 可再发行组件；`flutter_windows.dll` 里搜不到 |
| 分发体积：zip（deflate 9）默认 / 精简（MiB） | 69.8 / 13.5 | 11.2 / 11.2 | **Flutter** 略小（精简下 KUI 13.5） |
| 启动 → 窗口出现（ms，桌面不在合成） | **649.0** | 1071.5 | **KUI**，约快 1.65 倍 |
| 启动 → 收到 `BENCH ready`（ms） | 705.3 | 253.2（Dart 侧就绪，**口径不同**，见上第 6 条） | 不比 |
| 启动里程碑（Flutter，程序内）：启动 → `main()` / 平台初始化 / 创建窗口 / 载入页面（引擎起 Dart 到 `main()`）/ 建内容（ms） | — | 13.8 / 2.6 / 2.2 / 200.3 / 28.0 | 引擎加载 Dart 快照（`app.so`）与 isolate 约 200 ms 是大头 |
| 启动 → 首帧上屏 | 892.9（桌面在合成） | 没测（桌面不在合成） | — |
| 内存：设置屏 / 仪表盘 1 万行（私有提交，MiB） | **120.0 / 126.5**（VirtualList） | 143.2 / 146.9（`ListView.builder`） | **KUI**（少约 16%～17%） |
| 内存：工作集（同上，MiB） | **72.8 / 78.8** | 92.7 / 95.1 | **KUI**（少约 20%） |
| 进程数 | 1 | 1（Flutter 桌面端没有子进程；线程 61 个，其中引擎自己的 UI / 光栅 / IO 线程） | 相当 |
| CPU 空闲（仪表盘 1 万行，占一个核） | 0.00% | 0.00% | 相当 |
| CPU 日志流从空开始（每 50 ms 一行） | **1.35%** | 13.69% | **KUI**，约 10 倍；Flutter 的原因没有查清：试过去掉每行追加后的 `jumpTo` 到底部，CPU 没变（13.7%，三次 13.1～15.2%），所以不是它；没有再往下拆 |
| CPU 日志流已到上限 | **4.79%** | 14.47% | **KUI**，约 3 倍 |
| 更新 1000 格：后台线程收到 → 改完（程序内，ms） | **0.18** | 0.19（UI 线程开始处理 0.094 + 改数据 0.097） | 相当；发命令 → 改完 KUI 0.22 / Flutter 0.24；桌面 66 Hz 下上屏要一帧（约 15 ms），两边的上屏都没测 |
| 更新 1000 格：Dart 自己读 stdin 的对照路径（程序内，ms，**不是同一口径**） | — | 发命令 → 改完 0.43（读到 0.335，处理 0.090） | 单列：省掉平台通道与 `PostMessage` 一跳；发命令 → 收到更长（0.335 对 0.06），原因没有查 |
| 更新 1000 格整表对照（程序内，ms） | KUI 普通 DOM 1000 行：1.07 | Flutter `Column` 1000 行：**0.09**（改数据与界面） | Flutter 只是改数据、标脏、重建；真正的布局与绘制在随后的帧里，要看下一行的整帧 CPU |
| 更新 1000 格的整帧 CPU 代价：1 万行整表 / 1000 行整表 / 虚拟化（秒） | 1.391 / 0.203 / ≈0 | 1.797 / 0.266 / **0.016** | 虚拟化与整表 KUI 与 Flutter 同量级；Flutter 整表略高约 30%。CPU 时间粒度 15.6 ms，小值只看量级 |
| 1 万行整表：首次整页（ms，**口径不同**）/ 私有提交（MiB） | 3 287.6 / 1 014 | 4 950.1（首帧构建与布局）/ 1 871.8（解析与建 widget 6 258.5） | **KUI**：时间与内存都更好；Flutter 的整表写法在 1 万行下启动慢、内存约 1.8 GiB |
| 1 万行虚拟化：首次整页（ms，口径不同）/ 私有提交（MiB） | 11.3 / 125.8 | 20.2 / 146.4 | 内存 **KUI** 低约 14%；时间口径不同不比 |
| 保真度：色块边误差 ≤ 1 px 的个数 / 找到的色块（仪表盘 / 设置浅 / 设置深 / 日志） | 11/13、16/16、16/16、5/6 | 11/13、6/6（只找到 6 个，其余 10 个官方控件的色块与设计稿不同）、6/6（同）、5/6；`--skin design` 对照：13/16、13/16（16/16 都找到，最大边误差 9：滑块轨道、邮箱输入框高度） | **KUI**（对官方控件，对样式化也略好）。Flutter 的 Material 3 滑块轨道总比设计稿缩进半个滑块直径；输入框高度靠 `TextField(expands: true)` 才压到 36 px，邮箱不合格的底色要用 `WidgetStateColor` |
| 保真度：与参考像素差 > 32 的占比（仪表盘 / 设置浅 / 设置深 / 日志，%） | **0.42 / 0.41 / 0.44 / 6.89** | 3.26 / 1.73 / 3.60 / 9.90；`--skin design` 对照 1.00 / 1.23 | **KUI**。Flutter 仪表盘与日志表体多 15 px（滚动条悬浮不占布局宽度，参考是 15 px 经典滚动条，最大边误差 15）；文字栅格化与 Chrome 的差异大概也计入像素差（没有拆开验证） |
| 表格滚动帧间隔 | 15.2 ms（p50） | 没测（桌面不在合成） | — |

## 渲染路径（`results/raw/flutter/2026-12-23/renderer-probe.json`，`harness/flutter_renderer_probe.py`）

| 项 | 结果 |
|---|---|
| 渲染后端 | 启动时引擎日志：`Using the Impeller rendering backend (OpenGLESSDF)`。Windows 上 Impeller 经 ANGLE 走 OpenGL ES，不是 Skia，也不是 Vulkan / D3D 直接后端 |
| 能不能换成 Skia | **不能**。设 `FLUTTER_ENGINE_SWITCHES=1`、`FLUTTER_ENGINE_SWITCH_1=enable-impeller=false`，以及 `enable-software-rendering=true`，Release 构建启动日志都仍是 Impeller（引擎在 Release 里忽略这些开关）。所以没有 Skia / Impeller 的 A/B，**也没有软件渲染对照** |
| 进程里加载的图形模块 | `d3d11`、`d3dcompiler_47`、`dcomp`、`dwrite`、`dxgi`、`opengl32`、`nvwgf2umx`（显卡驱动的 D3D11 用户态）、`directmanipulation`、`uiautomationcore`（共 90 个模块） |
| 进程树 | 1 个进程（`bench.exe`），61 个线程；没有 GPU 进程、渲染子进程，与 Electron / Tauri（WebView）不同 |
| UI 线程 | `flutter_windows.dll` 默认让 Dart 的 UI isolate 跑在独立的 UI 线程上（`Default` 策略，从引擎头文件读到），不是平台（窗口）线程，所以从 C++ 线程调平台通道必须先 `PostMessage` 回平台线程 |

## 发布方式

只测了一种：官方 `flutter build windows --release`（AOT 编译，`data/app.so` 5.2 MiB，`flutter_windows.dll` 20.3 MiB，`icudtl.dat` 0.8 MiB）。Flutter 没有官方的单文件 exe 打包；官方安装器是 MSIX（`flutter pub run msix:create`，第三方包）与 Inno Setup 等，本轮没有做。

## 能力项（实测与官方文档）

| 项 | KUI | Flutter |
|---|---|---|
| 热重载 | DevTools 里可改 DOM / 样式 / 重载页面；页面是 HTML，改完 `kui_reload` | **官方、免费、保留状态**。实测（Debug 构建，`flutter run -d windows`，日志屏，每 50 ms 一行）：改 Dart 方法体后按 `r`，`Reloaded 1 of 1068 libraries in 361ms (compile 29 ms, reload 94 ms, reassemble 108 ms)`，**从改文件并发出命令到界面已用新代码重建 0.31 s**；日志计数器在重建时是 61（首次建是 0），即日志流与状态**没有重置**。写出语法错误后再按 `r`：编译器报 7 条错误并列出位置，`Try again after fixing the above error(s)`，应用**继续运行旧代码**不崩溃；改回后 `Reloaded 2 of 1068 libraries in 286ms`。热重启（`R`）`Restarted application in 467ms`，计数器回到 0，**状态重置**。第一次 `flutter run` 编译 Debug 构建到出界面约 36 s。**Release 构建没有热重载**（AOT，没有 JIT） |
| AI 调试 | 随包 DevTools MCP（`tools/devtools_mcp/`）：DOM、样式、盒模型、截图、点击、键入、性能 | **官方 Dart and Flutter MCP server**（`dart mcp-server`，1.2.2，Dart SDK 自带，免费）。用一个 Python 脚本当 MCP 客户端（stdio JSON-RPC，声明 roots 能力）实测，默认 14 个工具：`dtd`、`vm_service`、`hot_reload`、`hot_restart`、`get_runtime_errors`、`widget_inspector`、`flutter_driver_command`、`analyze_files`、`pub`、`pub_dev_search`、`lsp`、`roots`、`read_package_uris`、`rip_grep_packages`。**连接**：`flutter run` 起 Debug 应用后，`dtd` 的 `listDtdUris` 找到 DTD，`connect` 后自动列出应用（Package: bench）；也可用 `vm_service` 的 `connect` 直连 VM Service 的 ws 地址。**实测可用**：`hot_reload`（0.19～0.37 s，`Hot reload succeeded`，改标签后 0.31 s 内界面重建）、`hot_restart`（0.37 s）、`widget_inspector get_widget_tree`（仅用户代码，约 6.8 万字符的 JSON 树，带 `createdByLocalProject`）、`get_runtime_errors`（我在 `build()` 里加了 `throw StateError` 并热重载，读到 `Exception caught by widgets library … StateError thrown building LogScreen` 完整 `Flutter.Error` 事件，含 widget 与堆栈属性）、`vm_service callMethod getVM`（读到 VM 信息、isolate）。**不能做**：**截图**——`vm_service callMethod _flutter.screenshot` 回 `Could not capture image screenshot`（本机桌面不在合成，没有查是不是原因，不下结论）；`flutter_driver_command` 里有 `screenshot` / `tap` / `enter_text`，但要求应用里 `enableFlutterDriverExtension()`，没启用时回 `The flutter driver extension is not enabled`（要改应用入口、加 `flutter_driver` 依赖，没做）；**没有内建的点击 / 键入工具**。MCP 帮助里还列了 `launch_app`、`list_devices`、`stop_app`、`get_app_logs`、`run_tests`、`dart_fix` 等功能名，默认列表里没有（需 `--enable`），没有试 |
| DevTools / VM Service | 内建 DevTools（CDP 风格，HTTP + WebSocket，默认 9229） | `flutter run` 输出 VM Service 地址与 DevTools 链接（DevTools 2.61.0，浏览器里的 widget inspector、CPU / 内存 / 网络 / 帧分析）；VM Service 可被任何客户端连（上面的 MCP 就是）。**没有在浏览器里实际点 DevTools 界面**，只确认了链接输出与 VM Service 方法可调 |
| 插件 | `kuiext_*` C ABI 扩展（编辑器 / 3D / PDF）、`kui_media_*` 媒体后端 | pub.dev 生态（包与插件，Dart / Flutter / 平台插件）；平台通道（本工程的 `bench/host` 就是）；`dart:ffi` 调 C ABI（本工程用它读 QPC，`package:ffi` 的 `calloc`）；`ffigen` 等工具；Material 的 `material_ui` 在 3.50 起是独立包 |
| 平台 | Windows / macOS / Linux | Windows、macOS、Linux、iOS、Android、Web（官方）；嵌入式只能走自定义 embedder（官方有 embedder API）或第三方方案（本轮没有试） |
| 许可证 | 商业源码交付，不免费开源 | **BSD-3-Clause**（框架与引擎，可免费商用，要保留版权声明；pub.dev 包各自许可证不同）。本轮没有查应用里实际带入的第三方许可证清单（`data/flutter_assets/NOTICES.Z` 是引擎与依赖的许可证汇总，0.1 MiB 压缩） |

## 对方强在哪里（本轮数据与已知事实）

- **热重载保留状态、免费、官方**：0.3 s 级，语法错误不会弄崩应用，热重启也不到 0.5 s；KUI 要改页面后重载页面，状态要自己存。这是日常开发体验上最明显的差距。
- **跨平台一致的渲染**：自带渲染引擎（Impeller），同一份 Dart widget 在 Windows、macOS、Linux、iOS、Android、Web 上画的东西一致，不依赖系统控件。KUI 的三个桌面平台也自带渲染，但没有移动与浏览器。
- **移动优先与生态**：iOS / Android 是一等公民；pub.dev 的包与插件数量、培训资料和招聘池都远大于 KUI。
- **官方 DevTools 与官方 MCP 免费**：widget inspector、性能分析、热重载、运行时错误、VM Service 都有官方工具，MCP 开箱接上（对比 Avalonia 的官方 DevTools MCP 属付费档）。
- **完整的 Material / Cupertino widget 库与无障碍、国际化**：控件齐全且行为（焦点、键盘、文本输入、辅助功能）是官方实现的。
- **分发体积**：Release 目录 26.9 MiB、zip 11.2 MiB，比 KUI 的默认部署目录小得多，精简目录也略小（代价是 `bench.exe` 要用户机有 VC++ 运行库）。
- 如实写**弱项**：本轮量到的启动慢（窗口出现 1.07 s，KUI 0.65 s）、内存高（私有提交 143～147 MiB，KUI 120～127 MiB）、日志流 CPU 高（13.7% 对 1.35%）、整表 1 万行 1.87 GiB；Windows 桌面只有 Impeller，关不掉；设置屏用官方控件时与设计稿差得多，要靠主题加手画开关才能贴上，滑块轨道仍有 9 px 误差。

## 什么时候该选 Flutter

要一套代码覆盖移动、桌面与浏览器，尤其以 iOS / Android 为主；团队愿意用 Dart；界面以标准 Material / Cupertino 控件为主、可以接受不是设计稿的外观；重视官方的热重载与 DevTools、pub.dev 生态与可招聘性；应用有大量动画与自绘需求且接受 Impeller 的统一渲染。

## 什么时候该选 KUI

界面本来就是 HTML/CSS（设计稿、已有页面、CSS 动画与 CSS 布局）并要求高保真还原且不想为每个控件写主题；要更低的启动延迟、内存与日志流这类 CPU 敏感场景的占用；要 DOM / CSS / DevTools 这套工作流与 Lua 脚本；要 CSS 级排版与富文本；要自带运行库、不依赖 VC++ 可再发行组件；C ABI 多语言绑定（Go / Rust / C）已经是路线；只面向三个桌面平台。

## 局限

- 屏幕类指标（首帧上屏、更新上屏、滚动帧间隔）没有数据，Flutter 的真实滚动与首帧体验、Impeller 首次出画的延迟在真实显示器上的表现没有量到。
- 「首次整页布局」两边口径不同（第 5 条）；Flutter 的 ready 不是屏幕上出现（第 6 条）。
- 日志流 CPU 为什么高没有查清，只排除了每行追加后 `jumpTo`；没有在 DevTools 里做 CPU 采样。
- 只测了 Release 的 AOT 构建与 Windows；没有试 Skia（Release 关不掉 Impeller）、没有试 Flutter 的 Web / 移动端、没有试第三方嵌入式 embedder。
- 热重载与 MCP 实测用的是 Debug 构建的临时拷贝（`.cache/build/flutter-cap/`，带探针 `debugPrint`，**不是测量用的 exe**，不进仓库）；Debug 版的内存、CPU 与 Release 不可比，没有记录。
- 官方 MCP 的截图与点击 / 键入没有跑通（见上），不等于做不到：`flutter_driver` 路线需要改应用入口。
