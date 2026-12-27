# kui-bench

[English](README.md) | 简体中文

同一份设计（仪表盘 + 设置表单 + 日志流三个屏）用不同桌面 GUI 框架各实现一遍，用同一套脚本量分发体积、冷启动、内存、CPU、原生侧更新延迟、滚动帧间隔与对 Chrome 参考的还原度。

第一轮（2026-12-19）完成了规格、参考实现、测量脚本与 KUI 一侧的实现和首批数据（公开 SDK 3.62.0）；第二轮（2026-12-22）KUI 改用公开的 3.62.1 包重测，补了 1 万行普通 DOM 对照组和一部分截屏类指标。第三轮（2026-12-22）接入第一个竞品 Electron 45.8.2（共用前端 `impl/web/`，Tauri / Wails 复用）。此后每轮接入一个竞品（Slint、Avalonia、Flutter、Wails、Ultralight 依次完成）；第十一轮（2026-12-23）接入 Qt 6.12.1（QML，`mingw_64` 套件）。9 个竞品现已全部接入，对照表在 `results/compare-*.zh-CN.md`。

**谁做的**：本仓库由 [KUI](https://k-ui.cc) 的开发者维护。KUI 是用 HTML/CSS 写界面、用 C / C++ / Go / Rust 驱动的原生桌面 GUI 引擎（不是浏览器，不跑 JavaScript），公开 SDK 与示例在 [github.com/kui-engine/kui](https://github.com/kui-engine/kui)；官网的横评文章 [k-ui.cc/zh/compare/benchmark-2026](https://k-ui.cc/zh/compare/benchmark-2026/) 用的就是这里的数据。我们自己是被测的一方，所以把规格、各框架的实现、测量脚本和全部原始数据都放出来供复核：每个框架都从官方模板起步、用官方推荐写法实现，偏离之处逐条记在 `spec/SPEC.zh-CN.md` §7（KUI 自己的问题也照记）。发现哪个框架的写法不地道或测量有错，欢迎指出（附原始数据或复现步骤更好）。

**先看结论**：每个竞品与 KUI 的逐项对照在 `results/compare-kui-3.62.1-vs-<框架>-<版本>.zh-CN.md`；截屏类指标（启动到首帧上屏、更新上屏、滚动帧间隔、保真度）的统一补测总表是 `results/screen-remeasure-2026-12-24-console.zh-CN.md`（控制台会话，桌面由本机显卡输出）与 `results/screen-remeasure-2026-12-23.zh-CN.md`（远程桌面会话）。

**局限**：全部数据只来自一台机器（`spec/MACHINE.zh-CN.md`：Windows 10 22H2、i7-11700K、GTX 1650，多数轮次经远程桌面使用），没有在别的机器、别的系统上复测；绝对值只代表这台机器，请以同一台机器上的相对差为主来读。每项测量的方法与局限见 `spec/SPEC.zh-CN.md` §6。

**读记录前**：`spec/` 与 `results/` 是测评过程中逐轮写下的记录，保留了当时的说法。其中「用户」指本仓库的维护者（做决定、使用测量机的人）；「第 N 轮」是接入或补测的轮次，W19 = 第十九轮统一补测（2026-12-23，远程桌面会话），W20 = 第二十轮过夜补测（2026-12-24，控制台会话）。

**语言**：每份文档都有英文（`X.md`，GitHub 默认显示）与中文（`X.zh-CN.md`）两个版本。记录是测评时用中文写下的，英文是 2026-12-27 的译文，两者不一致时以中文记录为准。原始 JSON 里的用例名、跳过原因保持记录时的中文，英文汇总按 `harness/i18n.py` 里的对照表译出。

## 目录

| 路径 | 内容 |
|---|---|
| `spec/SPEC.zh-CN.md` | 规格：窗口与字体、三个屏的全部尺寸与颜色、数据算法、测量契约、每项测量的方法与局限、各实现的改动记账 |
| `spec/design.json` / `spec/golden.json` | 机器可读的色块与期望几何 / 数据的 SHA-256 摘要 |
| `spec/FRAMEWORKS.zh-CN.md` | 9 个竞品框架的版本、许可、工具链、测量接入方式与官方热重载 / AI 调试说法（带出处与查询日期） |
| `spec/MACHINE.zh-CN.md` | 测量机器 |
| `reference/` | 参考实现：纯 HTML/CSS + 少量 JS（`bench.js`），Web 系框架可原样复用 |
| `assets/fonts/` | 测评用字体 Bench Sans（Noto Sans SC 子集，SIL OFL 1.1） |
| `harness/` | Python 测量脚本：`bench.py` 是入口；第十九轮统一补测另有 `remeasure.py`（按桌面开关调度）、`ime.py`（输入法模块探测，只读）、`screen_report.py` / `w19_compare_update.py`（由原始数据生成总表与对照块）；`i18n.py` 是双语输出的辅助函数 |
| `impl/kui/` | KUI 3.62.1 实现（公开 C++ Wrapper SDK） |
| `impl/web/` | Electron / Tauri / Wails / Ultralight 共用的前端（`reference/` 的复制 + 适配层，改动清单见该目录 README） |
| `impl/electron/` | Electron 45.8.2 的壳：官方 Forge 模板 + 主进程 + preload；`package-lock.json` 固定依赖，`node_modules` 不进仓库 |
| `impl/slint/` | Slint 1.19.1 实现（第六轮）：Rust + `.slint`，官方 slint-rust-template 结构；`Cargo.lock` 固定依赖，构建产物不进仓库 |
| `impl/avalonia/` | Avalonia 12.2.2 实现（第七轮）：C# + XAML，官方 `avalonia.mvvm` 模板结构；`packages.lock.json` 固定依赖，构建产物不进仓库；另有 framework-dependent / 单文件 / 裁剪 / NativeAOT 四个发布方式对照 |
| `impl/flutter/` | Flutter 3.50.4 实现（第八轮）：Dart + Material 3，官方 `flutter create` 的 Windows 模板结构（C++ runner 里加了读 stdin 的线程与平台通道）；`pubspec.lock` 固定依赖，模板图标与构建产物不进仓库；Release 只有 Impeller，另有 `--skin design` 样式化对照与 Dart 自己读 stdin 的更新路径对照 |
| `impl/wails/` | Wails 3.1.0 实现（第九轮）：Go + 系统 WebView2，官方 `wails3 init -t vanilla` 模板结构；`go.mod` / `go.sum` 固定依赖，模板图标与构建产物不进仓库；页面是 `impl/web/`，由资源服务器中间件注入桥接脚本 |
| `impl/ultralight/` | Ultralight 2.0.0-beta.3 实现（第十轮，公测版 Free 档）：自写 C++ 宿主 + 官方 AppCore，页面是 `impl/web/`；SDK 不入库（许可 4.7），`harness/ultralight_sdk.py` 只做下载与校验 |
| `impl/qt/` | Qt 6.12.1 实现（第十一轮）：C++ + QML（Qt Quick / Qt Quick Controls），Qt Creator 模板结构（`qt_add_qml_module`）；用官方在线安装器装的 `mingw_64` 套件（GCC 15.1；位置用 `BENCH_QT_ROOT` 指定，默认 `C:\Qt`），只读使用（`harness/qt_toolchain.py`）；`Pal.qml` 由 `tools/gen_qt_palette.py` 从 `reference/bench.css` 生成；模板图标与构建产物不进仓库 |
| `results/reference/chrome-<版本>/` | Chrome 参考截图与几何 |
| `results/raw/<框架>/<日期>/` | 每项测量的原始 JSON（含每轮数据、后台状态、本机信息）与保真度截图；JSON 里的 `commit` 是开发历史里的提交号，开发历史不公开（见 `results/commit-map.zh-CN.md`） |
| `results/<框架>-<日期>.zh-CN.md` | 由原始 JSON 生成的汇总表（`bench.py summary` 同时写英文 `.md` 与中文 `.zh-CN.md`） |
| `results/compare-*.zh-CN.md` | 两个实现 / 两个版本之间的对照表 |
| `tools/build_fonts.py` | 重新生成字体子集 |
| `tools/gen_qt_palette.py` | 由 `reference/bench.css` 生成 `impl/qt/qml/Pal.qml`（`--check` 核对） |
| `tools/check_leaks.py` | 提交前自检：不收二进制、不含 KUI 引擎源码路径、不含 IP / 令牌 / 邮箱 |
| `tools/check_i18n.py` | 双语检查：每份文档中英两份都在，切换链接与文档引用指向同一语言，英文正文里没有残留中文 |

## 一条命令重跑 KUI 一侧

前提：Windows 10 / 11 x64；Visual Studio 2022（或生成工具）的「使用 C++ 的桌面开发」与 CMake 3.20+；Python 3.11+；测窗口类指标时桌面要处于可见状态（远程桌面客户端不能最小化，屏幕不能锁定）；`measure` 的 `--resume` 跳过已有完整结果的指标，`--desktop-wait` 控制等桌面的时间。

```powershell
python -m pip install -r harness/requirements.txt
python harness/bench.py all kui          # 取 SDK → 构建 → 数据核对 → 全部测量（每项 5 轮）→ 汇总
```

KUI SDK 有两种取法，都会核对 SHA-256（`harness/frameworks.py` 里写死）：

- **公开地址**（默认）：`https://github.com/kui-engine/kui/releases/download/v3.62.1/kui-cpp-wrapper-sdk-3.62.1-windows-x64.zip`。需要代理时设 `BENCH_PROXY=http://host:port`。
- **本机目录**：设 `BENCH_KUI_DIST=<含同名 zip 的目录>`（例如 KUI 发版产物的 `dist/`），从那里复制。

分步命令：`fetch kui`、`build kui`、`check-data kui`、`measure kui --metrics size,startup,memory,cpu,update,update-full,scroll,fidelity --rounds 5`、`summary kui`；`reference` 重拍 Chrome 参考（需要本机 Chrome，或用 `BENCH_CHROME` 指定路径）。

下载的 SDK、构建产物、临时测量文件都放在仓库的 `.cache/`（已忽略）；`harness/bench.py` 也把 Playwright、pip、npm 的缓存目录指到这里，不往系统盘写。

## 数据在哪

- 汇总：`results/kui-2026-12-22.zh-CN.md`（3.62.1，当前）、`results/kui-2026-12-19.zh-CN.md`（3.62.0，第一轮）；前后对照：`results/compare-kui-3.62.0-vs-3.62.1.zh-CN.md`
- 原始：`results/raw/kui/2026-12-22/*.json`（`size` / `startup` / `memory` / `cpu` / `update` / `update-full` / `update-plain10k` / `update-cost` / `table10k` / `scroll` / `scroll-plain10k` / `fidelity` / `fidelity-plain10k` / `check-data` / `machine`）；`results/raw/kui/2026-12-22-desktop-off/` 是同一天第一遍全量（其中几项当时桌面不在合成，保留作对照）
- 参考：`results/reference/chrome-157.0.8103.80/`
- Chrome 一侧的日志追加开销（对照 KUI 日志流）：`results/reference/log_cost.json`，由 `python harness/chrome_log_cost.py` 生成

桌面画面（远程桌面会话）时开时关，每份汇总末尾有一张表写明每项测量开始时桌面是否在合成；不在合成时屏幕截图类观测为空，不拿后备口径冒充。原因与处理见 `spec/SPEC.zh-CN.md` §6.9。

## 许可

- 脚本、参考实现、各框架实现与文档：MIT（`LICENSE`）。
- 字体 `assets/fonts/*.ttf`：SIL Open Font License 1.1（`assets/fonts/OFL.txt`），来源与生成方法见 `assets/fonts/FONTS.zh-CN.md`。
- 第三方 SDK 与运行库（KUI 与各竞品框架）**不在仓库里**：只登记下载地址、版本与 SHA-256，由脚本下载到 `.cache/`。仓库不收任何 `.dll` / `.exe` / `.lib` 等二进制（`.gitignore`），官方模板自带的图标也不收（构建时从官方包按 SHA-256 取）。
- 来自官方模板的文件（各自 README 里写了哪些是模板原样、哪些改过）：
  - `impl/flutter/`：`windows/` 下的 CMake 与 runner 骨架、`analysis_options.yaml`、`.gitignore`、`.metadata` 大部分来自 Flutter 3.50.4 的 `flutter create` 模板（BSD-3-Clause，Copyright 2014 The Flutter Authors）；
  - `impl/avalonia/`：工程骨架来自官方 `avalonia.mvvm` 模板（Avalonia.Templates 12.2.2，MIT）；
  - `impl/electron/`：Electron Forge 模板（`npm init electron-app`，MIT）；
  - `impl/tauri/`：`create-tauri-app` 4.7.5 的 vanilla 模板（MIT / Apache-2.0）；
  - `impl/wails/`：`wails3 init -t vanilla` 模板（Wails，MIT）；
  - `impl/slint/`：[slint-rust-template](https://github.com/slint-ui/slint-rust-template) 的工程结构、`build.rs` 与 `.cargo/config.toml`（MIT）；
  - `impl/qt/`：只照 Qt Creator「Qt Quick Application」向导用了同样的 CMake 结构（`qt_standard_project_setup` / `qt_add_qml_module` 等几行），代码是自己写的。
- `impl/sciter/web/` 里默认隐藏的 About 浮层是 Sciter 引擎 EULA 第 1 条要求的署名原文。
- 自己构建、运行各框架时适用各框架自己的许可：例如 Ultralight 的 SDK 许可（下载即接受；Free 档有资格条件，以官方 pricing 为准；SDK 与构建出的程序目录都不得再分发）、Sciter 引擎 EULA（About 署名）、Slint 的 Royalty-free 2.0（界面里要有 `AboutSlint`，本实现已带）、Qt 的 LGPL-3.0 / GPL-3.0 / 商业三选一。条款摘要与出处见 `spec/FRAMEWORKS.zh-CN.md` 与 `spec/SPEC.zh-CN.md` §7。

## 重跑 Electron 一侧

前提同上，另需 Node.js 22.13+（本机 22.16.0）与 npm；工具链、缓存都放在被忽略的 `.cache/` 下（`npm_config_cache`、`ELECTRON_CACHE`），不改全局配置。运行时 zip 要先放进 `.cache/downloads/`（或让 `fetch` 下载，需要代理时设 `BENCH_PROXY`），脚本会核对 SHA-256（与 Electron 45.8.2 Release 的 `SHASUMS256.txt` 一致）。

```powershell
python harness/bench.py all electron     # 取运行时 → npm ci + electron-forge package/make → 数据核对 → 全部测量 → 汇总
python harness/bench.py measure electron --metrics startup,update,update-virtual --no-desktop-ok --rounds 5   # 桌面不在合成时只测程序内各段
```

## 重跑其他框架

入口都一样：`python harness/bench.py all <框架>`（取工具链 / SDK → 构建 → 数据核对 → 全部测量 → 汇总），框架名：`kui`、`electron`、`sciter`、`tauri`、`slint`、`avalonia`（另有发布方式对照 `avalonia-fd` / `-single` / `-trim` / `-aot`）、`flutter`、`wails`、`ultralight`、`qt`。前提在「重跑 KUI 一侧」之外按下表补齐；脚本自动取的东西都核对 SHA-256 或锁文件，装进 `.cache/`（或下面环境变量指定的目录），不改系统与用户的全局配置。

| 框架 | 脚本自动取 | 需要自己装 / 自己确认 |
|---|---|---|
| KUI 3.62.1 | 公开的 C++ Wrapper SDK 包 | Visual Studio 2022 C++、CMake |
| Electron 45.8.2 | Electron 运行时 zip；npm 依赖（锁文件） | Node.js 22.13+ 与 npm |
| Sciter.JS v6.0.5.9 | SDK（GitLab 固定提交，逐文件核对） | Visual Studio 2022 C++、CMake；Sciter 引擎 EULA |
| Tauri 2.13.1 | Rust 1.100.1（官方 rustup-init）；crates 与 `@tauri-apps/cli`（锁文件）；打包时 tauri-bundler 自己取 NSIS / WiX | Visual Studio 2022 C++（MSVC 链接器）、Node.js 与 npm、系统的 WebView2 运行时 |
| Slint 1.19.1 | Rust 同上；crates（锁文件） | Visual Studio 2022 C++ |
| Avalonia 12.2.2 | .NET SDK 10.0.405（官方 `dotnet-install.ps1`）；NuGet 包（锁文件）；模板图标 | NativeAOT 变体要 Visual Studio 2022 C++ |
| Flutter 3.50.4 | Flutter SDK（约 1.9 GB）；pub 包（锁文件）；模板图标 | Visual Studio 2022 C++（`flutter build windows` 需要） |
| Wails 3.1.0 | Go 1.26.12、`wails3` CLI、Go 模块（`go.sum`）、NSIS 3.11 | Node.js 与 npm（官方 Taskfile 跑前端构建）、系统的 WebView2 运行时 |
| Ultralight 2.0.0-beta.3 | Free 档 SDK（官方接口下载，不需要注册）、7-Zip 的 `7zr.exe` | Visual Studio 2022 C++、CMake；下载即接受 Ultralight SDK 许可，先确认自己符合 Free 档条件 |
| Qt 6.12.1 | 不自动安装 | 用 Qt 官方在线安装器装 Qt 6.12.1 的 `mingw_64` 套件与 Tools 里的 MinGW 15.1.0、CMake 3.30.5、Ninja 1.12.1（脚本会核对这几个版本），装好后设 `BENCH_QT_ROOT` |

工具链的位置都可以用环境变量改（磁盘空间紧时指到数据盘）：

| 环境变量 | 管什么 | 默认 |
|---|---|---|
| `BENCH_PROXY` | 下载与包管理器用的代理，如 `http://host:port` | 不用代理 |
| `BENCH_KUI_DIST` | 从本机目录取 KUI 包（目录里要有同名 zip） | 从公开地址下载 |
| `BENCH_CHROME` | 重拍 Chrome 参考用的 Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| `BENCH_RUST_HOME` | Rust 工具链（Tauri、Slint 共用） | `.cache/tools/tauri` |
| `BENCH_DOTNET_HOME` | .NET SDK 与 NuGet 缓存（Avalonia） | `.cache/tools/avalonia` |
| `BENCH_FLUTTER_HOME` | Flutter SDK 与 pub 缓存 | `.cache/tools/flutter` |
| `BENCH_GO_HOME` | Go、`wails3`、NSIS 与 Go 缓存（Wails） | `.cache/tools/wails` |
| `BENCH_UL_HOME` | Ultralight SDK | `.cache/tools/ultralight` |
| `BENCH_SLINT_TOOLS` | `slint-viewer` / `slint-lsp`（只用于热重载等能力项实测） | `.cache/tools/slint` |
| `BENCH_QT_ROOT` | Qt 安装目录（只读使用） | `C:\Qt` |
| `BENCH_TMP` | 构建子进程的临时目录 | `.cache/tmp` |

每个框架的构建细节、额外命令行参数与改动记账见 `impl/<框架>/README.zh-CN.md` 与 `spec/SPEC.zh-CN.md` §7。截屏类指标对桌面状态敏感（远程桌面客户端最小化、锁屏、控制台会话下部分 GPU 路径不上屏），见 `spec/SPEC.zh-CN.md` §6.9；夜间按「桌面在合成且用户空闲」调度的入口是 `harness/overnight.py`。
