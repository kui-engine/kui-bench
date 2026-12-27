# KUI 3.62.1 与 Avalonia 12.2.2 对照

[English](compare-kui-3.62.1-vs-avalonia-12.2.2.md) | 简体中文

<!-- W20 -->
## 第二十轮过夜补测更新（2026-12-24）：控制台 / 本机显卡条件下的截屏类指标

W20 在用户不在场（`GetLastInputInfo` ≥ 3 分钟无输入）、会话切到本机控制台（GTX 1650，约 74 Hz）后补测截屏类指标（含对照组），5 轮中位数；数据在 `results/raw/avalonia/2026-12-24-console/` 与 `results/raw/kui/2026-12-24-console-cpu/`。**KUI 这一列是 `KUI_FORCE_CPU=1` 的 CPU 光栅变体，不是默认配置**：控制台会话里 KUI 默认的 GPU(OpenGL) 窗口屏幕上是白的（诊断见 `results/raw/kui/2026-12-24-console-gpu-blank/`；Slint 的 WGL OpenGL 默认渲染器同样，所以 Slint 一列若出现是软件渲染变体），KUI 默认 GPU 路径的屏幕数字只有 W19 远程数字（标「〔W19 远程 66 Hz〕」）。本轮没有完整数据的项退回 W19（`2026-12-23-screen`，远程 66 Hz），两种条件的数字不可直接比。总表、测量条件、桌面合成时间线见 `results/screen-remeasure-2026-12-24-console.zh-CN.md`。下面 W19 块与更早的表原位保留，与本节不一致时以本节为准（注意本节 KUI 是 CPU 变体）。内存不重测，沿用 W19 块。

| 指标 | KUI 3.62.1 | Avalonia 12.2.2 |
|---|---|---|
| 启动 → 窗口出现（ms） | 48.1〔CPU 光栅变体〕 | 1076.9 |
| 启动 → 屏幕上出现首帧标记（ms） | 234.2〔CPU 光栅变体〕 | 1325.3 |
| 更新 1000 格：发命令 → 屏幕上看到（ms） | 32.76〔CPU 光栅变体〕 | 16.83 |
| 表格滚动帧间隔 p50 / p95 / p99（ms） | 16.75 / 33.81 / 34.35；>25 ms 6 次〔CPU 光栅变体〕 | 16.58 / 17.68 / 18.03；>25 ms 0 次 |
| 保真度（屏幕截图口径） | 仪表盘浅 13/13，≤1 px 11，最大边误差 7，像素差 0.42%；设置浅 16/16，≤1 px 16，最大边误差 1，像素差 0.41%；设置深 16/16，≤1 px 16，最大边误差 1，像素差 0.44%；日志浅 6/6，≤1 px 5，最大边误差 7，像素差 6.89%〔CPU 光栅变体〕 | 仪表盘浅 13/13，≤1 px 11，最大边误差 15，像素差 1.45%；设置浅 6/16，≤1 px 6，最大边误差 0，像素差 1.63%；设置深 6/16，≤1 px 6，最大边误差 0，像素差 3.43%；日志浅 6/6，≤1 px 5，最大边误差 15，像素差 10.47% |
| 更新 1000 格：整表 1000 行真实控件（ms） | 216.58〔CPU 光栅变体〕 | 49.26 |
| 更新 1000 格：1 万行普通 DOM / 整表（ms） | 1299.94〔CPU 光栅变体〕 | 49.03 |
| 1 万行整表滚动 p50 / p95 / p99（ms） | 124.75 / 150.97 / 151.47；>25 ms 8 次〔CPU 光栅变体〕 | 16.67 / 17.54 / 17.79；>25 ms 0 次 |
| 保真度：1 万行整表（仪表盘浅） | 仪表盘浅 13/13，≤1 px 11，最大边误差 7，像素差 0.40%〔CPU 光栅变体〕 | 仪表盘浅 13/13，≤1 px 11，最大边误差 15，像素差 1.45% |
| 保真度：设置屏皮肤对照组 | —（没有设置屏皮肤对照组） | 设置浅 16/16，≤1 px 16，最大边误差 1，像素差 0.62%；设置深 16/16，≤1 px 16，最大边误差 1，像素差 0.59% |
| table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照 | 123.5（23.8 MiB） / 3553.0（911.5 MiB）〔CPU 光栅变体〕 | 1343.2（105.6 MiB） / 8124.4（2198.4 MiB） |

<!-- /W20 -->

<!-- W19 -->
## 第十九轮统一补测更新（2026-12-23）：截屏类指标与内存以本节为准

两个框架的**截屏类指标**（启动上屏、更新上屏、滚动帧间隔、保真度，含对照组）与**内存**在第十九轮于同一时段统一重测：`set_topmost` 已修好（§6.9），5 轮中位数，数据在 `results/raw/kui/2026-12-23-screen/` 与 `results/raw/avalonia/2026-12-23-screen/`，测量条件、输入法条件与没有数据的项见 `results/screen-remeasure-2026-12-23.zh-CN.md`。**下面各表里这些指标的旧值（当时桌面不在合成而留空，或取自当时的测量）保留在原位，与本节不一致时以本节为准**；内存在统一输入法条件下重测，旧值（2026-12-22 / 2026-12-23）见 git 历史与各框架旧汇总。体积、CPU、update-cost 等不依赖屏幕与输入法的指标没有重测，沿用下表。

| 指标 | KUI 3.62.1 | Avalonia 12.2.2 |
|---|---|---|
| 启动 → 窗口出现（ms） | 661.7 | —（没有测到） |
| 启动 → 屏幕上出现首帧标记（ms） | 925.0 | —（没有测到） |
| 更新 1000 格：发命令 → 屏幕上看到（ms） | 16.77 | —（没有测到） |
| 表格滚动帧间隔 p50 / p95 / p99（ms） | 15.31 / 31.37 / 32.91；>25 ms 9 次 | —（没有测到） |
| 保真度（屏幕截图口径） | 仪表盘浅 13/13，≤1 px 11，像素差 0.42%；设置浅 16/16，≤1 px 16，像素差 0.41%；设置深 16/16，≤1 px 16，像素差 0.44%；日志浅 6/6，≤1 px 5，像素差 6.89% | —（没有测到） |
| 更新 1000 格，整表 1000 行真实控件 / 1 万行普通 DOM（ms） | 213.69 / 1380.04 | —（没有测到） / —（没有测到） |
| 1 万行整表滚动帧间隔 p50 / p95 / p99（ms） | 122.25 / 137.35 / 137.71；>25 ms 8 次 | —（没有测到） |
| table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照 | 901.9（161.4 MiB） / 4611.4（1049.6 MiB） | —（没有测到） |
| 内存：设置屏（私有提交 MiB），统一条件（被测窗口不取得焦点） | 119.8（10 个样本；搜狗未载入） | 102.7（5 个样本；搜狗未载入） |
| 内存：仪表盘 1 万行（私有提交 MiB），统一条件 | 126.5（10 个样本；搜狗未载入） | 105.5（5 个样本；搜狗未载入） |

<!-- /W19 -->
同一台机器（`spec/MACHINE.zh-CN.md`）、同一份规格（`spec/SPEC.zh-CN.md`）、同一套测量脚本，5 轮中位数。KUI 取自 2026-12-22 的 `results/kui-2026-12-22.zh-CN.md`（公开 C++ Wrapper SDK 3.62.1；程序内各段取同一天「桌面不在合成」那一遍，`results/raw/kui/2026-12-22-desktop-off/`）；Avalonia 取自 `results/avalonia-2026-12-23.zh-CN.md`（Avalonia 12.2.2，.NET 10.0.405，官方 `avalonia.mvvm` 模板结构，Release，**self-contained 多文件**发布，默认渲染 / 合成配置）。本机一台 VirtualBox 虚拟机一直在跑（系统 CPU 约 6～10%），每份原始 JSON 里有测量前后的后台状态。

**读这张表前先看六件事：**

1. **桌面画面不在合成**：测 Avalonia 时远程桌面会话没有稳定合成桌面（`remoteSession=True`），所以所有「屏幕上看到」的指标（首帧上屏、更新上屏、滚动帧间隔、屏幕截图口径的保真度）Avalonia 这边是空的，留给最后统一补测。保真度用 Avalonia 自己的 `RenderTargetBitmap.Render(window)` 取图（标 `capture=devtools`，口径是「框架自己渲染的窗口内容」），KUI 的保真度取的是屏幕截图，两者不完全同口径。
2. **Avalonia 不是 Web**：界面用 XAML 重写，没有 DOM / CSS；设置屏主实现用官方 Fluent2 控件，**控件外观默认与设计稿不同**，所以和设计稿的差别里有「官方控件不是这份设计稿」的成分；另有一组用样式 / 模板 / 主题资源改成设计稿外观的对照（`--skin design`），单列。
3. **表格写法**：两边主实现都是各自官方的虚拟化写法（KUI `VirtualList` 池模式，Avalonia `ListBox` + `VirtualizingStackPanel`）；另有「不写虚拟列表」的整表对照（KUI 普通 DOM，Avalonia `ScrollViewer` + `ItemsControl`）。
4. **「首次整页布局」口径不同**：KUI 是同步排一次版；Avalonia 记的是把表体 `ItemsSource` 摘掉再绑回、同步 `UpdateLayout()` 的耗时（含重新实例化行容器）。表里列出但不直接比大小。整表 1 万行的内存用不带探针的运行补测（探针会让内存虚高，见 `spec/SPEC.zh-CN.md` §7.6 第 12 条）。
5. **发布方式**：主表用 self-contained 多文件（官方 Linux 部署页推荐，用户不必装运行时）。framework-dependent 小得多但要用户装 .NET 10 运行时（Windows 不自带），NativeAOT 启动与内存明显好，单列在下面一节与 `results/avalonia-variants-2026-12-23.zh-CN.md`。
6. **Avalonia 的日志流 CPU 明显更高**（8.7～13.3%，KUI 1.35～4.79%），没有查具体是哪一段；见下表。

| 指标 | KUI 3.62.1 | Avalonia 12.2.2 | 谁更好、为什么 |
|---|---|---|---|
| 分发体积：默认目录 / 精简目录（MiB） | 168.7 / 32.1 | 204.9 / 104.7（self-contained，221 个文件）；framework-dependent 128.2 / 28.0；NativeAOT 204.9（含约 168 MiB 符号）/ 36.5 | **KUI**（对 self-contained）；Avalonia 的 framework-dependent 与 NativeAOT 精简后与 KUI 同量级，代价分别是用户装运行时、AOT 限制 |
| 分发体积：zip（deflate 9）默认 / 精简（MiB） | 69.8 / 13.5 | 69.9 / 44.9；framework-dependent 35.9 / 10.9；NativeAOT 52.6 / 14.4 | **KUI** |
| 启动 → 窗口出现（ms，桌面不在合成） | **649.0** | 1132.2（NativeAOT 280.9） | **KUI**（对主表）；NativeAOT 的 Avalonia 快约 2.3 倍 |
| 启动 → 收到 `BENCH ready`（ms） | **705.3** | 1140.5（NativeAOT 280.2） | **KUI**（对主表）；Avalonia 的 ready 在 `Opened` 事件，几乎与窗口同时 |
| 启动里程碑（Avalonia，程序内）：启动 → `main()` / 平台初始化 / 创建窗口 / 建内容（ms） | — | 55.1 / 480.4 / 163.9 / 21.3 | 平台初始化（Skia、ANGLE、窗口系统）占大头 |
| 启动 → 首帧上屏 | 892.9（桌面在合成） | 没测（桌面不在合成） | — |
| 内存：设置屏 / 仪表盘 1 万行（私有提交，MiB） | 120.0 / 126.5（VirtualList） | **102.7 / 105.6**（ListBox 虚拟化）；NativeAOT 81.0 / 84.8 | **Avalonia**（少约 17%；NativeAOT 少约 33%） |
| 内存：工作集（同上，MiB） | **72.8 / 78.8** | 119.5 / 125.3；NativeAOT 69.9 / 77.6 | **KUI**（对主表）；NativeAOT 持平 |
| 进程数 | 1 | 1 | 相当 |
| CPU 空闲（仪表盘 1 万行，占一个核） | 0.00% | 0.05% | 相当 |
| CPU 日志流从空开始（每 50 ms 一行） | **1.35%** | 13.33% | **KUI**，约 10 倍；原因没有拆开量，猜测与每行追加后的列表项实例化和 `ScrollIntoView` 有关，未验证 |
| CPU 日志流已到上限 | **4.79%** | 8.70% | **KUI** |
| 更新 1000 格：后台线程收到 → 改完（程序内，ms） | **0.18** | 0.39（UI 线程改数据与界面 0.22） | **KUI**，差 0.2 ms；桌面 66 Hz 下上屏要一帧（约 15 ms），屏幕上看不出来；两边的上屏都没测 |
| 更新 1000 格整表对照（程序内，ms） | KUI 普通 DOM 1000 行：**1.07** | Avalonia `ItemsControl` 1000 行：3.27 | **KUI** |
| 更新 1000 格的整帧 CPU 代价：1 万行整表 / 1000 行整表 / 虚拟化（秒） | 1.391 / 0.203 / ≈0 | **0.125 / 0.141 / 0.172** | 1 万行整表 **Avalonia** 低约 11 倍（属性通知只改前 1000 格的绑定，不重排整表）；虚拟化与 1000 行整表 KUI 更低。CPU 时间粒度 15.6 ms，小值只看量级 |
| 1 万行整表：首次整页（ms，**口径不同**）/ 私有提交（MiB） | 3 287.6 / 1 014 | 5 796.5（摘掉再绑回 + `UpdateLayout`；窗口首次显示到 ready 约 6 800）/ 1 266（不带探针） | **KUI**：时间与内存都更好；Avalonia 的整表写法在 1 万行下几乎不可用（启动 6.8 s、1.27 GiB） |
| 1 万行虚拟化：首次整页（ms，口径不同）/ 私有提交（MiB） | 11.3 / 125.8 | 40.4 / 106.8 | 内存 **Avalonia** 略低；时间口径不同不比 |
| 保真度：色块边误差 ≤ 1 px 的个数 / 找到的色块（仪表盘 / 设置浅 / 设置深 / 日志） | 11/13、16/16、16/16、5/6 | 11/13、6/6（只找到 6 个，其余 10 个官方控件的色块与设计稿不同）、6/6（同）、5/6；`--skin design` 对照：**16/16、16/16** | **KUI**（对官方控件）；样式化后的 Avalonia 达到同样的 16/16 |
| 保真度：与参考像素差 > 32 的占比（仪表盘 / 设置浅 / 设置深 / 日志，%） | **0.42 / 0.41 / 0.44 / 6.89** | 1.45 / 1.63 / 3.42 / 10.49；`--skin design` 对照 0.62 / 0.59 | **KUI**。Avalonia 仪表盘与日志表体多 15 px（悬浮滚动条不占布局宽度，参考实现是 15 px 经典滚动条，最大边误差 15） |
| 表格滚动帧间隔 | 15.2 ms（p50） | 没测（桌面不在合成） | — |

## 发布方式（`results/avalonia-variants-2026-12-23.zh-CN.md`）

| 方式 | 精简目录 MiB | 启动 → 窗口出现 ms | 私有提交（设置屏）MiB | 备注 |
|---|---:|---:|---:|---|
| self-contained 多文件（主表） | 104.7 | 1132.2 | 102.7 | |
| framework-dependent | 28.0 | 1205.4 | 102.8 | 要用户装 .NET 10 运行时；没装时起不来 |
| self-contained 单文件 | 98.1 | 1220.6 | 102.7 | 启动时自解压 |
| 裁剪 | 43.8 | 1458.0 | 101.7 | 启动更慢，有 IL2026 警告 |
| NativeAOT | 36.5 | **280.9** | **81.0** | 一个 exe + 三个原生库 |

## 渲染路径对照（同一个 exe，`harness/avalonia_renderer_probe.py`，5 轮，`results/raw/avalonia/2026-12-23/renderer-compare.json`）

| 配置 | 启动 → 窗口出现 ms | 启动 → ready ms | 设置屏私有提交 MiB | 仪表盘 1 万行私有提交 MiB | 进程里加载的图形模块 |
|---|---:|---:|---:|---:|---|
| 默认（AngleEgl，合成模式默认顺序） | 1194.2 | 1199.1 | 102.1 | 104.9 | `av_libglesv2`、`d3d11`、`dxgi`、`dcomp`、`Windows.UI` |
| `--render software`（CPU 软件渲染） | 966.1 | 973.4 | **41.4** | **48.5** | 没有 `av_libglesv2`，其余同上 |
| `--composition redirection`（重定向表面） | 1172.5 | 1180.2 | 111.5 | 114.1 | 同默认 |

默认配置下 ANGLE（GL 后端）确实在用；软件渲染省启动约 220 ms、私有提交约 60 MiB。**合成模式具体落在 WinUI / DirectComposition / 重定向表面哪一种没有公开 API 可读**，`Windows.UI.dll` 与 `dcomp.dll` 被加载是线索而不是证据。软件渲染没有测保真度、更新与 CPU，不代表整体更快。

## 能力项（实测与官方文档）

| 项 | KUI | Avalonia |
|---|---|---|
| 热重载 | DevTools 里可改 DOM / 样式 / 重载页面；页面是 HTML，改完 `kui_reload` | **官方 Hot Reload 是付费功能**（Plus 档，每座席每年 €299；Community 不含，官方提供 Pro 30 天试用；需 Avalonia 12+、许可证密钥、`AvaloniaUI.DiagnosticsSupport.HotReload` 包，经 `dotnet watch` / Visual Studio / VS Code 驱动）：**没有实测，原因是付费，不申请试用**。**免费路线实测**（Debug 构建，`dotnet watch run`，.NET 10.0.405）：改 C# 方法体，`dotnet watch` 报 `C# and Razor changes applied in 632ms`，进程不重启（同一 pid），新返回值在下一个定时输出里出现；**改 `.axaml` 文本，`dotnet watch` 报 `No managed code changes to apply`，界面不更新**（XAML 编译进了程序集，免费的 .NET Hot Reload 管不到，要重启）。第三方 **HotAvalonia 3.1.5**（NuGet 页只声明 `Avalonia.Markup.Xaml.Loader >= 11.0.0`，没写支持 12）：在 12.2.2 上能编译、能运行，**改 `.axaml` 40 s 内界面没有更新**，没有查原因，不能下「不支持」的结论 |
| AI 调试 | 随包 DevTools MCP（`tools/devtools_mcp/`）：DOM、样式、盒模型、截图、点击、键入、性能 | **官方 DevTools MCP 是付费功能**（文档写明 Free 与 Community 许可证不含，要 Plus 许可证与环境变量 `AVALONIA_TOOLS_LICENSE_KEY`，需 `avdt` 工具与 `AvaloniaUI.DiagnosticsSupport` 包）：能做的是连接运行中的应用或 XAML 预览器，看可视树 / 逻辑树、按类型或名字查元素、读改属性、截图、发输入事件，**没有实测，原因是付费**。**官方 Build MCP 免费**（远程 HTTP 服务，不用许可证），只查文档、规则、迁移提示，**不连运行中的应用**。旧的免费 F12 `Avalonia.Diagnostics` 在 11.3.24 停更，12 的开发者工具是 `avdt`，文档要求账号 / 许可证激活（Community 许可证免费但要注册，本轮不注册）。**第三方社区 MCP**（只从搜索结果登记，没有试）：`AvaloniaMcp`（开源，自动发现运行中的应用，可视树 / 属性 / 样式 / 资源）、`XamlMcp`、`Declarative.Avalonia.AgentTools`、`InProcess.DevTools` |
| 无障碍 / UI Automation 读树与点击 | DevTools 可读 DOM、`kui_accessibility`、点击键入 | **实测可用，免费**：Windows UIA（`System.Windows.Automation`，FlaUI 底层同一套）能读到窗口 30 个元素（`Button` / `Edit` / `ComboBox` / `Slider` / `Thumb` / `Text`，`x:Name` 变成 AutomationId），`ValuePattern.SetValue` 把输入框从 `Ada Lovelace` 改成 `Grace Hopper`，`InvokePattern.Invoke` 点了「保存」按钮，均成功；`ToggleSwitch` 暴露成 `Button`（没有深查开关状态读取）。没有单独装 FlaUI |
| 插件 | `kuiext_*` C ABI 扩展（编辑器 / 3D / PDF）、`kui_media_*` 媒体后端 | NuGet 生态（控件库、MVVM、图表等）与 .NET 全部库；原生互操作用 P/Invoke（本工程用它读 QPC）；付费控件另售（TreeDataGrid、Charts、Media Player、PDF Viewer 等在 Pro 档） |
| 平台 | Windows / macOS / Linux | Windows（11 24H2 为 Tier 1；**Windows 10 22H2 x64 是 Tier 2**，即尽力而为，本机就是 Windows 10）、macOS、Linux（X11；Wayland 自 12.1.0 起可选）、iOS、Android、WebAssembly、嵌入式 Linux（framebuffer / DRM；Raspberry Pi OS 为 Tier 1）。桌面最低 .NET 8，移动端要 .NET 10 |
| 许可证 | 商业源码交付，不免费开源 | 框架 **MIT**（可免费商用，不要署名）；开发工具分档：Free（MIT 框架 + VS Code Community）、Plus €299 /座席 / 年（含 Visual Studio 集成、DevTools、Parcel、Hot Reload）、Pro €899（再加 Media Player、TreeDataGrid、Markdown Viewer、富文本编辑器、屏幕键盘、PDF Viewer、70+ 图表）、Enterprise 起价 €21 000 / 年（3 座席，LTS 5 年、响应时限支持）；价格取自官方定价页，不含 VAT，会变 |

## 对方强在哪里（本轮数据与已知事实）

- **一套 XAML 跑桌面、移动、浏览器、嵌入式 Linux**：KUI 只有三个桌面平台。
- **控件模板可深度改**：设置屏五个官方控件用样式 + 模板 + 主题资源改成设计稿，保真度 16/16 色块、边误差全 ≤ 1 px；不用重画控件，行为（焦点、键盘、无障碍）仍是官方的。Slint 的 std-widgets 做不到逐项改色。
- **.NET 生态与 WPF 开发者容易上手**：C# + XAML + MVVM + 编译绑定，NuGet 上库最多。
- **长表格的数据绑定更新很省**：整表 1 万行更新 1000 格整帧 CPU 约 0.13 s，KUI 是 1.4 s；虚拟化后内存 107 MiB 低于 KUI 的 126 MiB。
- **NativeAOT**：窗口出现 281 ms、私有提交 81 MiB、精简目录 36.5 MiB（zip 14.4 MiB），启动与内存都超过主表里的 KUI；代价是 AOT 对反射的限制与构建需要 MSVC 链接器。
- **免费的 UI Automation**：外部工具能读树、写值、点按钮。
- **社区与商业支持**：Tier 1/2/3 的支持分级、企业 LTS 与响应时限支持都写在官方页。
- 如实写**付费墙**：官方热重载（Plus 起）、DevTools MCP（Plus 起）、TreeDataGrid / 图表（Pro 起）免费拿不到；免费路线是 `dotnet watch` 改 C# 能热更新、改 XAML 不能，第三方 HotAvalonia 在 12.2.2 上本轮没跑通；免费的 AI 调试是官方 Build MCP（只查文档）与第三方社区 MCP（未试）。

## 什么时候该选 Avalonia

团队是 .NET / WPF 背景，要一套代码覆盖桌面、移动和浏览器；界面以标准控件为主、可以接受「对设计稿的还原靠样式与模板」；要 NuGet 生态与成熟的 MVVM 工具链；愿意为官方热重载与 DevTools 付订阅（或接受免费路线的缺口）；可以用 NativeAOT 换启动与内存。

## 什么时候该选 KUI

界面本来就是 HTML/CSS（设计稿、已有页面、CSS 动画与 CSS 布局）并要求高保真还原且不想为每个控件写样式 / 模板；要小体积的自带运行库（精简 32 MiB、不依赖 .NET 运行时安装）；需要 DOM / CSS / DevTools 这套工作流与 Lua 脚本；要 CSS 级排版与富文本；日志流、频繁增量更新这类 CPU 敏感的场景（本轮 Avalonia 的日志流 CPU 约为 KUI 的 2～10 倍）；C ABI 多语言绑定（Go / Rust / C）已经是路线。

## 局限

- 屏幕类指标（首帧上屏、更新上屏、滚动帧间隔）没有数据，Avalonia 的真实滚动与首帧体验、ANGLE 初始化延迟在真实显示器上的表现没有量到。
- 「首次整页布局」两边口径不同（第 4 条）；整表 1 万行的内存已更正（探针会让它虚高）。
- 保真度的取图口径不同（Avalonia 是 `RenderTargetBitmap`，KUI 是屏幕截图），设置屏的差异主要来自官方控件的外观，不应读成排版引擎的好坏。
- 日志流 CPU 的高值没有拆开原因；只测了一台机器、一种远程桌面会话，直连显示器、macOS / Linux 未测。
- 热重载与 UI Automation 是用 Debug 构建（.NET 10.0.405）实测的，不是测量用的 exe；官方 Hot Reload、DevTools、DevTools MCP 都没有实测（付费）。社区 MCP 与 FlaUI 只记了搜索结果或底层 UIA 的实测，没有装来用。
- 发布方式变体只测了体积、启动、内存，NativeAOT 另外只做了 `check-data` 与三屏启动核对。
