# 横评规格

[English](SPEC.md) | 简体中文

一份设计、三个屏，每个框架照同一份规格实现，用同一套脚本测量。参考实现是纯 HTML/CSS 加少量 JS（`reference/`），在 Chrome 里截图并记录几何作为「设计稿的真值」（`results/reference/`）。机器可读的数字在 `spec/design.json`（色块与期望几何）和 `spec/golden.json`（数据摘要）；本文件是给人看的完整说明，两者不一致时以 `reference/bench.css` 与这两个 JSON 为准，并在同一次提交里修正本文件。

## 1. 原则

- **同一设计**：尺寸、颜色、圆角、间距、字号、行高全部写死（§3），不依赖任何框架的默认主题。
- **同一数据**：表格、更新与日志的内容由一个确定的伪随机算法生成（§4），各实现逐字节相同，由 `harness/bench.py check-data` 核对。
- **同一契约**：启动参数、stdin 命令、stdout 打点、屏幕上的测量标记（§5），harness 只通过这些和程序打交道，不读框架内部。
- **可测的保真度**：关键元素各有一个互不相同的纯色底（§3.5），截图后按颜色分割出矩形，与 Chrome 参考逐边比较（§6.7）。文字渲染差异另行描述，不进几何分。
- **改动记账**：实现若不能原样使用参考 HTML/CSS（或换成框架自己的控件），每一处改动都记在 §7，连同原因与对测量的影响。

## 2. 窗口、显示与字体

| 项 | 值 |
|---|---|
| 客户区 | **1280 × 800** 逻辑像素，不可改大小，窗口标题 `Bench` |
| 缩放 | 100%（96 DPI）；在其他缩放下测要在结果里写明，本轮机器已核对是 96 DPI |
| 刷新率 | 每份结果的 `machine.json` 都记；本轮机器是 66 Hz（远程桌面的虚拟显示器，见 `spec/MACHINE.zh-CN.md`） |
| 字体 | 只用 `Bench Sans` 一个家族：`assets/fonts/BenchSans-Regular.ttf`（400）、`BenchSans-SemiBold.ttf`（600），由 `tools/build_fonts.py` 从 Noto Sans SC 生成（静态实例 + 子集 + 改名，SIL OFL 1.1，来源与 SHA-256 见 `assets/fonts/FONTS.zh-CN.md`）；字符集覆盖页面与数据里出现的全部字符，不会触发回退字体 |
| 字体格式 | TTF：各框架都支持；改名是为了不会误用系统里装的同名字体 |

## 3. 设计稿

坐标都是客户区内的逻辑像素，`[x, y, 宽, 高]`。三个屏共用顶栏与侧栏。

### 3.1 公共框架

| 元素 | 几何 | 样式 |
|---|---|---|
| 顶栏 `#topbar` | `[0, 0, 1280, 56]` | 底色 `--topbar-bg`；左内边距 20；标题「Bench 控制台」18px / 600 / 行高 24，颜色 `--topbar-fg` |
| 首帧标记 `#marker-ready` | `[1244, 20, 16, 16]` | 内容就绪前与顶栏同色（看不见），就绪后 `#00E676` |
| 更新标记 `#marker-update` | `[1220, 20, 16, 16]` | 就绪后偶数次更新 `#2979FF`（含第 0 次），奇数次 `#FF9100` |
| 侧栏 `#sidebar` | `[0, 56, 220, 744]` | 底色 `--sidebar-bg`；内边距 16 12 0 12 |
| 导航项 ×5 | 第 k 项 `[12, 72 + 44k, 196, 40]` | 高 40、行高 40、下间距 4、左内边距 16、圆角 8、14px；文字：仪表盘 / 设置 / 日志 / 报表 / 帮助；当前屏那一项底色 `--nav-active-bg`、600 |
| 主区 `#main` | `[220, 56, 1060, 744]` | 底色 `--main-bg`；内边距 24，内容区 `[244, 80, 1012, 696]` |
| 正文 | — | 14px / 400 / 行高 20 |

### 3.2 ① 仪表盘（`reference/dashboard.html`）

| 元素 | 几何 | 样式 |
|---|---|---|
| 统计卡 ×4 | `[244 + 257k, 80, 241, 96]` | 等分、间距 16、内边距 16、圆角 12；底色 `--card-1..4`；标签 13px / 行高 20；数值上间距 8、26px / 600 / 行高 32 |
| 卡片文字 | — | 运行中节点 / 异常节点 / 平均数值 / 最大数值；数值按 §4.3 计算 |
| 表格 `#table` | `[244, 200, 1012, 576]` | 圆角 8、裁切；底色 `--table-bg` |
| 表头 `#table-head` | `[244, 200, 1012, 40]` | 底色 `--table-head-bg`；13px / 600 / 行高 40；列名：# / 名称 / 状态 / 区域 / 数值 / 更新时间 |
| 表体 `#table-body` | `[244, 240, 1012, 536]` | 纵向滚动；滚动条占位宽度由框架决定（Chrome 是 15，比较时从右边扣掉，§6.7） |
| 行 | 高 32 | 下边框 1px `--row-line`；13px / 行高 31；文字 `--row-fg` |
| 选中行（第 3 行） | `[244, 304, 1012 − 滚动条, 32]` | 底色与下边框都是 `--row-selected` |
| 列宽 | 80 / 220 / 120 / 160 / 160 / 余下 | 每格左右内边距 16、不换行、溢出裁切；「数值」列右对齐 |
| 行数 | 10 000（`--rows` 可改） | 固定行高 |

### 3.3 ② 设置表单（`reference/settings.html`，浅色与深色两套）

面板 `#panel` `[244, 80, 640, 526]`：内边距 24（内容宽 592）、圆角 12、底色 `--panel-bg`。自上而下：

| 元素 | 几何 | 样式 |
|---|---|---|
| 标题「偏好设置」 | 顶 104 | 20px / 600 / 行高 28，下间距 20 |
| 字段 | — | 每个字段下间距 20；标签 13px / 600 / 行高 20、下间距 6 |
| 姓名输入框 `#name` | `[268, 178, 592, 36]` | 边框 1px `--input-border`、圆角 8、左右内边距 12、14px；值「Ada Lovelace」 |
| 邮箱输入框 `#email` | `[268, 260, 592, 36]` | 初始值「ada@example」不合格，带 `.invalid`：边框 `--invalid-border`、底色 `--invalid-bg` |
| 校验提示 `#email-hint` | `[268, 302, 592, 28]` | 上间距 6、左右内边距 10、圆角 6、12px / 行高 28；文字「请输入有效的邮箱地址」；邮箱合格时隐藏（`display:none`） |
| 下拉框 `#lang` | `[268, 376, 280, 36]` | 去掉原生外观；边框 `--select-border`、圆角 8、左内边距 12、右内边距 32；右侧 12px 的「▼」，距右 12 |
| 开关行 | 高 24，顶 432 | 左边「自动更新」14px / 行高 24；右边开关 `[816, 432, 44, 24]`，圆角 12，开为 `--switch-on`；圆钮 `[840, 436, 16, 16]`（开）/ 左 4（关），`--knob` |
| 滑块标题 | — | 左「刷新间隔」，右「50 秒」13px `--muted-fg`；下间距 12 |
| 滑块 `#interval` | `[268, 508, 592, 18]` | 轨道顶 6、高 6、圆角 3，`--slider-track`；已填部分宽 296（值 50%），`--slider-fill`；拇指 18 × 18、圆角 9、左 287，`--slider-thumb` |
| 按钮 | 「保存」`[268, 546, 96, 36]`、「取消」`[376, 546, 96, 36]` | 圆角 8、14px / 600 / 行高 36、间距 12；主按钮 `--primary-bg`、次按钮 `--secondary-bg`（按钮行的上间距 14 与字段下间距 20 折叠为 20） |

交互（不进测量，但要实现）：邮箱输入按 `^[^@\s]+@[^@\s]+\.[^@\s]+$` 实时校验并切换提示；点开关切换开 / 关；拖滑块按 `round(592 × v / 100)` 定位，标题右侧显示「v 秒」。

### 3.4 ③ 日志流（`reference/log.html`）

| 元素 | 几何 | 样式 |
|---|---|---|
| 日志面板 `#log-panel` | `[244, 80, 1012, 696]` | 圆角 8、裁切、底色 `--log-bg` |
| 标题条 `#log-head` | `[244, 80, 1012, 36]` | 底色 `--log-head-bg`；左右内边距 12、13px / 行高 36；左「实时日志」600，右「N 行」 |
| 日志区 `#log-body` | `[244, 116, 1012, 660]` | 纵向滚动、内边距 6 12；每行高 20、13px、不换行 |
| 列 | 时间 104 / 级别 56（600）/ 消息 余下 | 级别颜色 INFO `#38BDF8`、DEBUG `#94A3B8`、WARN `#FBBF24`、ERROR `#F87171` |
| 行为 | 每 `--log-interval` ms（默认 50）追加一行（§4.4），自动滚到底；超过 `--log-max`（默认 1000）行就删最早的一行 | |

### 3.5 色块与调色板

下表是做色块分割的元素（`spec/design.json` 的 `cases[*].elements` 是完整清单，含每个元素的选择器与标志位）。同一用例里这些颜色互不相同，文字颜色也避开了它们。

| 变量 | 浅色 | 深色 | 用在 |
|---|---|---|---|
| `--topbar-bg` | `#1E293B` | `#020617` | 顶栏 |
| `--sidebar-bg` | `#E9EDF3` | `#111827` | 侧栏 |
| `--nav-active-bg` | `#C7D7FE` | `#1E3A8A` | 当前导航项 |
| `--main-bg` | `#F5F7FA` | `#0B1220` | 主区底 |
| `--card-1..4` | `#DBEAFE` `#DCFCE7` `#FEF3C7` `#FCE7F3` | 同浅色 | 统计卡 |
| `--table-bg` / `--table-head-bg` | `#FFFFFF` / `#DDE3EC` | 同浅色 | 表体 / 表头 |
| `--row-selected` | `#FDE68A` | 同浅色 | 选中行 |
| `--panel-bg` | `#FFFFFF` | `#1E293B` | 设置面板 |
| `--input-bg` / `--input-border` | `#F1F5F9` / `#CBD5E1` | `#0F172A` / `#334155` | 姓名输入框 |
| `--invalid-bg` / `--invalid-border` | `#FEF2F2` / `#DC2626` | `#2A1215` / `#F87171` | 不合格的邮箱框 |
| `--hint-bg` | `#FEE2E2` | `#450A0A` | 校验提示 |
| `--select-bg` / `--select-border` | `#EEF2FF` / `#C7D2FE` | `#1E1B4B` / `#3730A3` | 下拉框 |
| `--switch-on` / `--knob` | `#16A34A` / `#FAFAF9` | `#22C55E` / `#F8FAFC` | 开关 / 圆钮 |
| `--slider-track` / `--slider-fill` / `--slider-thumb` | `#E2E8F0` / `#7C3AED` / `#5B21B6` | `#334155` / `#A78BFA` / `#8B5CF6` | 滑块 |
| `--primary-bg` / `--secondary-bg` | `#2563EB` / `#E5E7EB` | `#3B82F6` / `#374151` | 按钮 |
| `--log-bg` / `--log-head-bg` | `#0F172A` / `#172033` | 同浅色 | 日志区 / 标题条 |
| 标记 | `#00E676` / `#2979FF` / `#FF9100` | 同 | 首帧 / 更新（偶）/ 更新（奇） |

文字颜色等其余变量见 `reference/bench.css` 的 `:root` 与 `:root[data-theme="dark"]`。

## 4. 数据

Python 参考实现：`harness/benchdata.py`；JS：`reference/bench.js`；C++：`impl/kui/main.cpp`。三者已核对逐字节相同。

### 4.1 伪随机数

xorshift32：`x ^= x << 13; x ^= x >> 17; x ^= x << 5`，全部按 32 位无符号截断，每次返回新的 `x`。表格种子 `0x12345678`，日志种子 `0x9E3779B9`。

### 4.2 表格（10 000 行）

第 i 行（从 0 起）依次取 7 个数 `r0..r6`：

| 列 | 值 |
|---|---|
| # | `i + 1` |
| 名称 | `SYL[r0 % 16] + SYL[r1 % 16] + "-" + (100 + r2 % 900)`，`SYL = ka lo mi nu ra se ti vo ze pa qu do fe gi ha jo` |
| 状态 | `["运行中", "已暂停", "异常", "已完成"][r3 % 4]` |
| 区域 | `["cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"][r4 % 6]` |
| 数值 | 分 `c = r5 % 10 000 000`，显示 `⌊c / 100⌋ + "." + 两位的 c % 100` |
| 更新时间 | `s = r6 % 86 400`，显示 `HH:MM:SS` |

导出格式（`--dump-data` / stdin `dump`）：每行 `# \t 名称 \t 状态 \t 区域 \t 数值 \t 时间 \n`，UTF-8、LF、无 BOM。前三行：`1 senu-164 运行中 eu-west-1 89338.37 05:11:57`、`2 pavo-517 运行中 cn-north-1 3360.32 21:11:49`、`3 tipa-586 已暂停 cn-east-2 66510.28 09:56:15`。

### 4.3 统计卡

按初始数据算，更新后不重算：运行中个数 `2452`、异常个数 `2448`、平均数值 `money(⌊Σc / 行数⌋) = 50376.85`、最大数值 `99979.60`。

### 4.4 日志

第 k 行（从 0 起）取 5 个数 `r0..r4`：时间 `k × 50 ms` 显示为 `HH:MM:SS.mmm`；级别 `[INFO×4, DEBUG×2, WARN, ERROR][r0 % 8]`；消息 `SRC[r1 % 6] + " " + VERB[r2 % 6] + " 请求 #" + (100000 + r3 % 900000) + " 用时 " + (r4 % 1000) + " ms"`，`SRC = gateway scheduler storage auth billing worker`，`VERB = 接收 完成 重试 转发 丢弃 缓存`。第 0 行：`00:00:00.000 INFO gateway 重试 请求 #305621 用时 951 ms`。

### 4.5 黄金摘要

`spec/golden.json`（`python harness/benchdata.py --write-golden` 生成）：初始表格、第 1 次与第 2 次更新后的表格、前 1000 行日志的 SHA-256，以及上面的卡片与首行文本。

## 5. 测量契约

### 5.1 命令行

| 参数 | 默认 | 含义 |
|---|---|---|
| `--screen dashboard\|settings\|log` | dashboard | 启动哪个屏 |
| `--theme light\|dark` | light | 主题 |
| `--rows N` | 10000 | 表格行数 |
| `--log-preload N` | 0 | 日志屏启动时先放 N 行 |
| `--log-interval MS` | 50 | 追加间隔，0 = 不追加 |
| `--log-max N` | 1000 | 日志最多保留的行数 |
| `--dump-data PATH` | — | 启动后把表格按 §4.2 写到 PATH |

实现可以有自己的附加参数，但不得与框架自身读取的命令行参数冲突（例如 KUI 的 `Platform::init()` 会读 `--devtools` / `--devtools=PORT`，所以 KUI 实现的调试端口参数叫 `--kui-devtools`）。参考实现（浏览器）用同名的地址参数：`?theme=dark&rows=…&logPreload=…&logInterval=…&logMax=…`。

### 5.2 stdin 与 stdout

- stdin：一行一个命令，UTF-8，`\n` 结尾。`update`：做一次 §5.3 的更新；`dump PATH`：把当前表格写到 PATH；`quit`：退出。stdin 必须在后台线程读，再交给 UI 线程执行（各框架自己的方式），不能阻塞 UI 线程。
- stdout：一行一条，立即 flush。时刻都是 Windows `QueryPerformanceCounter` 的原始计数（harness 用同一个时钟）。

| 行 | 什么时候 |
|---|---|
| `BENCH ready start=<qpc> ready=<qpc>` | 当前屏的内容全部建好（表格数据、卡片、日志预载都已交给界面）之后；`start` 是进程入口最早能取到的时刻。实现可以在后面追加别的 `键=qpc`（例如 KUI 的 `init= window= loaded= built=`），harness 只把认识的拆成分段，不作跨框架比较 |
| `BENCH update seq=<k> recv=<qpc> start=<qpc> done=<qpc>` | 每次更新：后台线程读到命令、UI 线程开始处理、UI 线程改完数据与界面 |
| `BENCH dumped ok\|fail` | `dump` 写完 |
| `BENCH exit` | 事件循环结束 |

### 5.3 更新 1000 个单元格

第 seq 次更新（从 1 起）：前 1000 行（i < 1000）的「数值」改为 `(i × 7919 + seq × 104729) % 10 000 000` 分；卡片不重算；同一批界面修改里切换更新标记的颜色（seq 为奇数用 `#FF9100`，偶数用 `#2979FF`）。**数据与界面都必须由原生一侧改**（C++ / Rust / Go / C# / Dart 宿主代码），Web 系框架由原生侧把 seq 发给页面、页面调用 `bench.update(seq)` 也算，但要在 §7 写明传递方式。

### 5.4 测量标记

首帧标记在内容就绪的同一帧里变成就绪色；更新标记与 1000 格在同一批修改里换色。这两个块必须是不透明纯色、不受主题与动画影响，harness 截取它们中心 4 × 4 像素判断。

## 6. 测量方法与局限

入口 `python harness/bench.py measure <框架> --rounds 5`。每项都写一个 JSON 到 `results/raw/<框架>/<日期>/<指标>.json`，带每轮原始值、中位数、测量前后的后台状态（§6.8）与本机信息（`machine.json`）；`python harness/bench.py summary <框架>` 汇总成 `results/<框架>-<日期>.zh-CN.md`。所有比较都用中位数。

### 6.1 分发体积

- **方法**：程序目录逐文件求和。两个口径都报：①部署助手默认目录（框架官方部署命令 / 助手的默认产物，例如 KUI 的 `kui_c_copy_runtime_dlls()`、Qt 的 `windeployqt`）；②精简目录——只放这个应用必需的文件，并实际启动三个屏确认能跑。安装包口径：框架有官方安装器 / 打包器就用它的产物；没有的（KUI）用 zip（deflate 9）压缩目录代替。
- **局限**：不含系统自带或需另装的运行库（VC++ 运行库、WebView2、.NET 运行时若用框架依赖部署），这些要在结果里单列说明。

### 6.2 冷启动到首帧

- **方法**：每轮新起进程。harness 在 `Popen` 前取 QPC；之后紧密轮询进程树里标题为 `Bench` 的可见窗口（windowMs），再截取客户区里首帧标记的中心像素，变成 `#00E676` 的时刻为 **firstFrameMs**（主指标）。另记收到 `BENCH ready` 的时刻（readyLineMs）与程序自报的 main → ready；实现自报了分段的（§5.2），再拆成平台初始化、创建窗口、载入页面、建内容。轮间隔 1 s。
- **局限**：文件缓存是热的——没有管理员权限，清不掉系统的备用页缓存；第 1 轮通常最慢，结果另给「去掉第 1 轮」的中位数，真正的冷启动（开机后第一次）没有测。轮询截屏的分辨率约等于一次截屏的耗时（几毫秒）。

### 6.3 内存

- **方法**：两个场景：空闲（设置屏）与仪表盘 1 万行；就绪且窗口出现后再等 5 s，按进程树求和（psutil 递归子进程）：私有提交（`PrivateUsage`）、工作集、私有工作集（只属于本进程的页）。主指标是**私有提交**。
- **局限**：显卡驱动在显存里的分配不一定计入进程私有提交；共享的系统 DLL 只在工作集里出现。多进程框架（Electron、WebView2）要先确认辅助进程确实是宿主的后代，否则会少算（WebView2 的进程关系见 `spec/FRAMEWORKS.zh-CN.md`）。
- **输入法条件（第十九轮起，查明 Qt 一轮的 88 / 123 MiB 之差）**：内存读数与会话里的输入法（本机是搜狗拼音）有关。每个内存样本（`memory`、`memory-virtual`、`table10k`）与每个 `startup` 样本都在原始 JSON 的 `ime` 里记：进程树各进程的模块数、搜狗模块是否在进程里、被测窗口当时是不是前台窗口（`harness/ime.py`：`EnumProcessModulesEx` 列已载入模块，`psutil.memory_maps` 看内存映射的文件，按名字判断；只读，不改系统与用户的输入法设置）。搜狗的痕迹是两个 DLL（`sogoupy.ime`、`sogoutsf.ime`）加约 23 个映射的词库 / 数据文件。机制有两类：①**原生程序**（KUI、Qt、Avalonia ……）：搜狗文本服务在窗口**第一次取得键盘焦点时**才载入进程，载入后私有提交多约 35～40 MiB（Qt 的探测 89.6 → 125.5 MiB；KUI 的 `table10k` 普通 DOM 1 万行样本里取得前台的 4 个是 1048～1050 MiB、没取得的 1 个是 1014.9 MiB，原始值在 `results/raw/kui/2026-12-23-screen/table10k.json`；Avalonia 的一次运行里取得前台的样本 141.0 / 142.7 对其余 102～106 MiB，该次数据后来被重测覆盖）；②**Chromium 系**（Electron 主进程、Tauri / Wails 的 WebView2 浏览器进程）：创建窗口时 Chromium 自己初始化 TSF，搜狗模块**与焦点无关，每个样本里都在进程里**（浏览器进程 2 个 DLL + 23 个映射文件；桌面不在合成、没有任何前台窗口时也在），不改系统输入法设置就没法让它们不载入，所以它们的内存里一直含有输入法这一份（没有单独量化，量级大概与原生程序载入后多出的相当，只是推断）。
  **统一条件取「被测窗口不取得焦点」**（`--ime-mode unfocused`）：harness 自己开一个 8 × 8 的小窗口（`win.FocusHolder`，屏幕右下角，工具窗口样式）占住前台并 `LockSetForegroundWindow`，被测窗口抢不到焦点；桌面不在合成时没有任何窗口取得前台，等价。原生程序里输入法不载入，这是 harness 能复现、不依赖用户是否在场的条件，也是此前多数读数的状态；Chromium 系照样载入，汇总里单独标出。**没有选「都载入」**：让原生程序取得焦点要靠 `SetForegroundWindow`，用户在场（鼠标在动、前台是浏览器 / 终端）时系统的前台锁会让它失败（`--ime-mode focused`：KUI、Electron 各 10/10 个样本都没取得前台，原始值在 `results/raw/{kui,electron}/2026-12-23-screen/memory.json`），所以「都载入」不是 harness 能保证的条件。汇总里的**主列 = 样本里搜狗模块未载入的那些（原生程序）/ 全部样本（Chromium 系）的中位数**，另列「输入法载入后」的样本中位数与样本数。
  **对其他指标的影响**：`unfocused` 只用在内存；启动、更新、滚动、保真度不干预前台（`natural`），harness 对被测窗口只置顶、不抢焦点，被测窗口是否取得焦点没有控制（用户空闲时会自己取得，如 KUI 的 `startup` 样本 5/5 取得并载入了搜狗；用户在场时不会），`startup` 样本里记了 `ime` 状态。CPU 没有重测：没有证据显示输入法影响 CPU，也没有专门测过（按任务卡「若查明 CPU 也受输入法影响先停下」的要求：本轮没有这样的证据，所以没有停）。

### 6.4 CPU

- **方法**：仪表盘 1 万行就绪后等 5 s，读进程树每个进程的 user + system CPU 时间，30 s 后再读，差值求和；另测日志流两种：①从空列表开始每 50 ms 一行（就绪后等 3 s，再量 30 s，量完约到 660 行）；②**已到上限**：先预载 1000 行、上限 1000，之后每加一行删最早一行。报 CPU 秒与「占一个逻辑核的百分比」。
- **局限**：Windows 的进程 CPU 时间按时钟中断采样，单次很小的值（< 0.1 s）误差相对大；30 s 窗口里系统后台活动会混入别的进程，不会混入被测进程。

### 6.5 原生代码更新 1000 个单元格

- **方法**：仪表盘就绪后 2 s 开始，每个进程 10 次、5 个进程。harness 取 QPC 后写 `update`，轮询截取更新标记中心像素，变成这次奇偶色的时刻为 visible；同时比较第 1 行数值格的像素，确认单元格与标记一起上屏。主指标 **发命令 → 屏幕上看到**（sendToVisibleMs）；程序自报的三个时刻拆出管道传递、跨线程投递、UI 线程处理三段。
- **局限**：visible 的分辨率是截屏轮询间隔加桌面合成节奏（本机 66 Hz，约 15 ms 一帧），所以单次的绝对值带最多一帧的量化；比较中位数。用虚拟列表的实现只会真改视口里的行，数据层仍改 1000 行——这正是各框架推荐写法下用户看到的代价；KUI 另测了两组真实 DOM 的对照：「1000 行全是真实 DOM」（`update-full`，3.62.0 起沿用，保持数据可比）与「1 万行普通 DOM」（`update-plain10k`，3.62.1 起，§6.10）。

### 6.6 表格滚动帧时间

- **方法（本轮）**：窗口置顶后，向表格中央下最深的子窗口 `PostMessage` 40 次 `WM_MOUSEWHEEL`（每次 −120，间隔 16 ms，不动用户的光标）；同时 GDI 截屏不停截取表格「#」列一竖条，画面变化的时刻记为一帧，统计相邻变化的间隔（p50 / p95 / p99 / 最长 / 超过 25 ms 与 50 ms 的次数）。
- **局限**：看到的是桌面合成后的结果，分辨率受截屏耗时与显示刷新率限制，丢帧在合成层被合并时分辨不出；`PostMessage` 的滚轮不经过系统输入栈，不含输入延迟。这是不依赖权限与图形栈的后备口径。
- **调研结论与下一轮**：PresentMon（ETW，按进程的 Present / 显示时刻）作主口径——它对 DirectComposition 合成路径自述可能不准，Web 系框架的帧出在 GPU 子进程；DXGI Desktop Duplication（`LastPresentTime`）作交叉校验，只能看整张桌面。详见 `spec/FRAMEWORKS.zh-CN.md` 末节。

### 6.7 保真度

- **方法**：四个用例（仪表盘浅色、设置浅色、设置深色、日志浅色；日志用 `--log-preload 40 --log-interval 0` 固定内容），每个起一次程序，屏幕截图口径下先等首帧标记上屏、再过 1.5 s 截客户区（3.62.1 一轮起；此前固定等 1.5 s，1 万行普通 DOM 的首帧要几秒，会截到没排完的半成品）。按 `spec/design.json` 的颜色（容差 ±2）在 Chrome 参考色块外扩 32 px 的范围里找像素，做 2 × 2 开运算去掉文字抗锯齿的零星像素，保留面积 ≥ 16 的连通块取外接矩形；与 Chrome 截图用同一方法分割的结果逐边比较，**edgeError = 四条边的最大偏差（px）**。Chrome 一侧的分割结果已与 DOM 几何核对（`results/reference/*/geometry.json` 的 `checks`）。另报与 Chrome 截图「任一通道差 > 32」的像素占比，它包含文字差异，只作参考。
- **局限**：圆角与圆形最外一圈是抗锯齿过渡色，允许 1 px；被别的元素盖住一部分的（滑块轨道）只比分割结果。滚动条宽度各框架不同，表体与选中行的右边界因此不同，结果里单独看。文字（字形、字距、基线、抗锯齿）不进几何分，看截图人工比较。
- **Chrome 参考**：Chrome 157.0.8103.80，Playwright 无头、DPR 1、`--force-color-profile=srgb`、保留滚动条，见 `harness/reference_capture.py`。

### 6.8 后台状态与离群值

每项测量前后各记一次：系统 CPU 占用（1 s 采样）、可用内存、VirtualBox 进程是否在跑、前台窗口、是否远程会话、**桌面画面是否在合成**、光标位置。测量前系统 CPU > 25% 时最多等 120 s。超过中位数 1.5 倍的样本在结果的 `outliers` 里标出（只标不删）。窗口类测量会把被测窗口临时置顶，不关闭、不移动用户的其他程序。

### 6.9 本机的限制

- 机器经远程桌面使用，主显示器是「Microsoft Remote Display Adapter」2560 × 1440 / 66 Hz；独立显卡 GTX 1650 在机器里，但会话的桌面由远程显示适配器合成。
- **远程桌面客户端最小化（或锁屏）时，会话不合成桌面画面**：GDI 截屏失败（`GetPixel` 返回 `CLR_INVALID`，`BitBlt` 报拒绝访问），依赖截屏的 firstFrameMs、sendToVisibleMs、滚动与屏幕截图保真度都测不了。harness 会记 `desktopDisplayed=false` 并跳过或改用后备口径（保真度可用框架自带调试接口取图，结果标 `capture=devtools`）。
- **3.62.1 一轮的实际情况**：桌面画面时开时关（开的时间只有几分钟一段）。harness 因此加了三条：截屏类指标开测前要桌面连续 4 次（间隔 5 s）都在合成；测量中途掉线（样本缺上屏观测、或截屏抛错）整项作废重测，掉线只丢个别样本（≤ 10%）算完整；累计等桌面不超过 40 min，之后该项记「跳过」（保真度改 DevTools 取图）。每份 `results/<框架>-<日期>.zh-CN.md` 末尾有一张表，写明每项测量开始时桌面是否在合成。仍没有数据的项在结果里写明，不拿后备口径冒充。
- **置顶修复（第十一轮）**：`harness/win.py` 的 `set_topmost` 以前没有真正置顶：`SetWindowPos` 的句柄没按指针宽度传，`HWND_TOPMOST = -1` 在 64 位下变成 `0x00000000FFFFFFFF`，调用静默失败。屏幕截图口径的取图（保真度、滚动）靠置顶让被测窗口盖在别的窗口之上，没置顶时只要有别的窗口压在上面就会取到别的内容；量 Qt 时第二遍的保真度取到了终端窗口、滚动帧间隔全空，才发现。已修（`wt.HWND` 显式传）并用 `GetWindowLong(GWL_EXSTYLE)` 核对。**之前各轮的屏幕类数据没有重测**：它们取图时窗口没有被遮挡（保真度的几何与像素差都正常），不受影响，但没有逐项核对遮挡情况。
- **第十九轮统一补测（2026-12-23，`results/raw/<框架>/2026-12-23-screen/` 与 `-unfocused/`，总表 `results/screen-remeasure-2026-12-23.zh-CN.md`）**：置顶修好后，把 10 个主实现的截屏类指标（含各框架的对照组）与内存统一重测（5 轮中位数，变体只补 `avalonia-aot` 的 `startup`）。这一轮桌面的实际情况：会话「在合成」的时间只有约三分之一，一次十几分钟，开关没有规律，**在合成的时段里用户多半在场**（光标在动、前台是浏览器或终端），所以：①harness 新增调度（`harness/remeasure.py --schedule`）：桌面在合成时测需要屏幕的项，不在合成时测不需要屏幕的 `unfocused` 内存；每个任务开测前记一次后台状态（`background.json`，含 VirtualBox 虚拟机在采样间隔里实际占的 CPU，`virtualBoxCpuPercentOfOneCore`；本轮虚拟机一直在跑、一直占约 1 个逻辑核，没有暂停）；②用户在场时新窗口会落在前台窗口（浏览器）后面，被盖住的像素读不到首帧标记，所以 `startup`、`table10k` 现在窗口出现后立即置顶（`SWP_NOACTIVATE`，不抢焦点）；③**修了一个测量缺陷**：`startup` 取首帧标记用的是窗口刚出现时的客户区位置，Sciter 窗口出现后还会改尺寸，旧写法一直盯着错的屏幕位置，所以 Sciter 的首帧上屏以前一直没测到；现在每次轮询重取客户区。②③对 KUI、Electron 已测的启动数据没有影响（窗口一开始就在前台、位置不变），不重测。④没有等到桌面稳定的项按原规则重测，仍不完整的写明原因。本轮覆盖：**主指标（startup / update / scroll / fidelity）完整的：KUI 3.62.1、Electron 45.8.2、Sciter.JS v6.0.5.9；部分的：Tauri 2.13.1（update 无、scroll 无、fidelity 部分）；没有任何屏幕类数据的：Slint 1.19.1、Avalonia 12.2.2、Flutter 3.50.4、Wails 3.1.0、Ultralight 2.0.0-beta.3、Qt 6.12.1**。对照组（update-full、table10k、plain10k、virtual、eval、skin）的覆盖见总表。内存 10 个主实现全部在统一条件下测到。
- **第二十轮过夜补测（2026-12-24，`results/raw/<框架>/2026-12-24-console*/`，总表 `results/screen-remeasure-2026-12-24-console.zh-CN.md`）：两种条件，不混在同一列里比。**①**开测条件**：截屏类任务只在「桌面在合成（连续 4 次、间隔 5 s 都读得出屏幕像素且读得到非黑画面）」且「用户不在场（`GetLastInputInfo` 显示至少 180 s 无键盘 / 鼠标输入）」同时满足时开跑，测量中途用户回来则当前任务照常跑完、之后等再次空闲满 3 分钟；每个任务开跑前还核对显示适配器仍是 NVIDIA（不是 Microsoft Remote Display Adapter），否则不再开新任务；开测前先确认桌面能在用户离开后连续合成 10 分钟（01:47～01:58 通过）。调度器 `harness/overnight.py`，每个任务的开测空闲秒数、测量中用户输入次数记在该框架 `background.json`，桌面在合成的时间线在 `results/raw/_w20/timeline-console.jsonl`（切换前的远程阶段 `timeline-remote.jsonl`，没有测任何任务）。②**条件**：用户同意后，主会话用 `tscon <会话号> /dest:console` 把会话从远程桌面切到本机控制台，桌面改由 NVIDIA GeForce GTX 1650 输出，2560 × 1440，系统报告 75 Hz（主会话实测约 74 Hz），DPI 100%；W19 是远程会话，Microsoft Remote Display Adapter 2560 × 1440 / 66 Hz。**以控制台为准，远程（W19）只作补充，两种条件的数字不混在同一列里比。**③**控制台下一部分框架的默认渲染路径屏幕上不可用**（开测前可见性探测 `visible-probe.json`）：KUI 默认 GPU（Skia / WGL OpenGL）、Slint 默认 femtovg（WGL OpenGL）、Flutter（Impeller / ANGLE）窗口屏幕上纯白（GDI、`PrintWindow`、Windows Graphics Capture 三种取图一致；KUI 的 DevTools 截图有内容；证据 `results/raw/kui/2026-12-24-console-gpu-blank/`）；Qt 默认 D3D11（D3D12 与 basic 渲染循环同样）首帧之后屏幕画面不再更新；Sciter 默认（ANGLE D3D11 + Skia）屏幕上是黑白乱块。Avalonia、Electron、Tauri、Wails、Ultralight 正常。这是 tscon 切出的会话，不是本机直接登录的会话，是否环境问题待在真实本机登录下复现（已作为 KUI 的已知问题登记）。处理：KUI 测官方开关 `KUI_FORCE_CPU=1`（CPU 光栅），Slint 测 `SLINT_BACKEND=winit-software`，Sciter 测 `--sciter-gfx skia-raster`，Qt 的 update / scroll 类测 `QT_QUICK_BACKEND=software`（`BENCH_EXTRA_ARGS` 把变体参数追加到启动命令行，目录后缀 `-cpu` / `-sw` / `-raster`）；表里一律标〔变体〕，**不是默认配置，不能与别家的默认配置数字、也不能与 W19 的默认配置数字直接比**；Flutter 没有变体，本轮不测，Slint 默认 / KUI 默认 GPU 的屏幕数字只有 W19 远程数字。④harness 新增 `BENCH_EXTRA_ARGS`（`measure.App`）与开测前可见性探测；`update` 的采样间隔在控制台下仍是约 16.7 ms（`samplePeriodMs`），所以快路径的 `update` 上屏读数有约 16.7 ms 的底（KUI W19 的 16.8 ms 同样）。内存不重测，引用 W19 的统一输入法条件结果。
- 另：本机的 VirtualBox 虚拟机在测量期间一直在跑（占约 1 个逻辑核，系统总 CPU 约 6～10%），每项测量前后的后台状态都记在原始 JSON 里；它不在被测进程树里，被测进程的 CPU / 内存读数不受影响，计时类读数可能带一点抖动。

### 6.10 1 万行：VirtualList 池模式与普通 DOM（3.62.1 起）

- **背景**：3.62.0 里 1 万行普通 DOM 撞 KUI 每趟 5 万次的布局工作量护栏（约 1 200 行起整页布局不完整），所以主实现用 `VirtualList` 池模式；3.62.1 把预算改成按页面大小放宽（每趟 = max(5 万, 4 × 趟初计数盒数)），1 万行普通 DOM 能排完。本节的对照组量化这一点，不改变主实现的写法（VirtualList 仍是官方推荐写法）。
- **方法**（指标 `table10k`）：仪表盘 1 万行，每个写法每轮新起进程。程序在 `BENCH ready` 之后于 UI 线程读一次表体 `scrollHeight`（参数 `--probe-layout 1`，同步排一次版），QPC 前后差 = **首次整页布局耗时**（不含解析与建 DOM，那部分是 ready 行里 `loaded → built` 的 `appBuildContentMs`）；`scrollHeight` 应为 10 000 × 32 = 320 000，否则内容不完整；就绪后再等 5 s 记进程树私有提交 / 工作集 / 私有工作集；读 stderr 有没有 `[KUI-LAYOUT-GUARD]`。桌面在合成时另记启动 → 首帧标记上屏。另有 `update-cost`（一次「更新 1000 格」的整帧 CPU 代价：更新前后进程树 CPU 时间之差，三种写法：VirtualList 1 万行 / 普通 DOM 1000 行 / 普通 DOM 1 万行；程序自报的 UI 线程处理只含改 DOM，之后的样式、排版、绘制在下一帧里，不截屏也能量）、`update-plain10k`（同样的 1000 格更新）、`scroll-plain10k`（滚动帧间隔）、`fidelity-plain10k`（仪表盘浅色保真度）。
- **局限**：读 `scrollHeight` 是在首帧之前强制排版，与正常首帧里的排版相比多一次同步点、少一次窗口刷新，耗时的绝对值只在同一程序的不同写法之间比；解析器单次约 10 万个节点（约 14 285 行）的上限仍在（KUI 的已知限制），普通 DOM 的整段 `setInnerHTML` 写法不能超过 1 万行，所以对照组停在 1 万行，不外推到更多行。

## 7. 各实现的改动记账

### 7.1 KUI 3.62.1（`impl/kui/`，公开 C++ Wrapper SDK；3.62.0 的偏差见 `results/kui-2026-12-19.zh-CN.md` 与本文件的 git 历史）

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | `reference/*.html` 与 `bench.css` **原样使用**，零修改（构建时拷到程序目录 `web/`） | — | 保真度测的就是 KUI 对同一份 HTML/CSS 的排版 |
| 2 | `bench.js` 不执行，同样的逻辑在 C++ 里写（数据、卡片、表格、校验、开关、滑块、日志） | KUI 不执行 JavaScript（脚本是可选的 Lua）；页面里的 `<script>` 被忽略 | 数据逐字节相同（已核对）；交互由 C++ 事件监听实现 |
| 3 | 表体用 **`kui::VirtualList` 池模式**（行高 32、上下各缓冲 6 行），不是 1 万个真实 `div.row` | VirtualList 是 KUI 文档推荐的长列表写法（3.62.0 起有池模式）。**3.62.0 时这条的原因是「约 1 200 行起撞每趟 5 万次的布局护栏、整页布局不完整」，3.62.1 已不成立**：预算按页面大小放宽（每趟 = max(5 万, 4 × 趟初计数盒数)），1 万行普通 DOM 能完整排出（§6.10）。保留池模式是因为它仍是官方写法，且数据要和 3.62.0 可比 | 行结构与类名不变，VirtualList 给行加绝对定位的内联几何；内存、CPU、滚动、更新的主指标测的是这个写法。另有两组真实 DOM 对照：1000 行（`update-full`，3.62.0 起沿用）与 **1 万行普通 DOM**（`table10k`、`update-plain10k`、`scroll-plain10k`、`fidelity-plain10k`，3.62.1 起；行数不超过 1 万，因为 HTML 解析器单次约 10 万个节点、约 14 285 行的上限仍在） |
| 4 | 主题由 C++ 设 `<html data-theme>` | 参考实现由 JS 读地址参数 | 无 |
| 5 | 调试端口参数叫 `--kui-devtools` | `Platform::init()` 自己会读 `--devtools` | 无；只在后备取图时用 |
| 6 | 日志预载（`--log-preload N`）一次插入 N 行、最后滚一次到底；每 50 ms 的追加仍是一行一插、删首行、`scrollTop = scrollHeight` | 逐行预载时每行读 `scrollHeight` 都强制排一次版，1000 行要约 32 s（3.62.0 的数字）；参考实现的 `bench.js` 也是逐行，Chrome 157 约 5 s（`results/reference/log_cost.json`） | 只影响启动时间（日志屏）；日志流 CPU 测的仍是逐行写法 |
| 7 | 新增启动参数 `--probe-layout 1`：ready 行之后读一次表体 `scrollHeight` 并打一行 `BENCH layout start= done= scrollHeight= clientHeight=`（3.62.1 一轮起） | 量 1 万行两种写法的首次整页布局耗时与内容是否完整（§6.10） | 只在 `table10k` 里用，其余测量不带这个参数 |

**3.62.0 一轮登记给 KUI 的问题与 3.62.1 的状态**（都已作为 KUI 的已知问题登记）：

- 长表格撞布局工作量护栏（约 1 200 行的 flex 行表格，整页布局不完整）——上表第 3 条的原因。**3.62.1 已修**（预算按页面大小放宽），1 万行普通 DOM 能排完，代价见 §6.10 与 `results/kui-2026-12-22.zh-CN.md`（首排约 3.3 s、私有提交约 1 GiB）。
- 长列表尾部追加 + 删首行 + 读 `scrollHeight`：1000 行时每次约 70 ms 布局，已到上限的日志流占满一个核。**3.62.1 已修**：到上限的日志流 CPU 100.4% → 4.8%（占一个核，5 轮中位数）。第 6 条的「逐行预载要约 32 s」是 3.62.0 的数字，3.62.1 没有重测，实现仍保持一次插入，以便与 3.62.0 数据可比。
- `Platform::init()` 读命令行 `--devtools` 没写进公开文档——上表第 5 条的原因；未变。
- Windows 上 `Window::create()` 约 640 ms（桌面不在合成时 635 ms；桌面在合成时 749 ms）——冷启动的主要部分；仍只在远程桌面会话下测过，直连显示器待复测。
- 设置页的下拉框与输入框文字比 Chrome 偏 1～4 px（色块几何全部一致）；3.62.1 的保真度数字与 3.62.0 逐项相同。
- 3.62.1 一轮新登记（只登记不修）：1 万行普通 DOM 更新 1000 个文本格每次整帧约 1.4 s CPU；该写法下表格滚动约 8 fps。已作为 KUI 的已知问题登记。

- **第十九轮补记（2026-12-23）**：内存在统一输入法条件（不取得焦点）下重测，设置屏 / 仪表盘 1 万行 119.8 / 126.5 MiB，与此前的 120.0 / 126.5 一致（此前几轮的读数就是搜狗未载入的状态）；KUI 窗口取得焦点时搜狗载入、多约 35 MiB（§6.3）。截屏类指标重测（启动 → 首帧上屏、更新上屏、滚动、保真度）见总表，与第二轮的数字同量级。
- **第二十轮补记（2026-12-24，控制台）**：控制台会话里 KUI 默认 GPU（WGL OpenGL）窗口屏幕上是白的（SDK 自带 `kui_dashboard.exe` 同样），`KUI_FORCE_CPU=1` 正常；本轮 KUI 的屏幕类数字是 CPU 光栅变体，不是默认配置（§6.9）。默认 GPU 的屏幕数字只有 W19 远程数字。待在真实本机登录下复现，已作为 KUI 的已知问题登记。

### 7.2 Electron 45.8.2（`impl/electron/` + 共用前端 `impl/web/`；2026-12-22）

壳（主进程、preload、Forge 配置）在 `impl/electron/`；页面是 `impl/web/`，Electron、Tauri、Wails 三轮共用同一份（改动清单见 `impl/web/README.zh-CN.md`）。官方模板是 `npm init electron-app@latest` 的默认模板（Electron Forge 8.1.2），运行时是 GitHub Release 的官方 `electron-v45.8.2-win32-x64.zip`（SHA-256 与同一 Release 的 `SHASUMS256.txt` 核对，`harness/frameworks.py`）。主进程用 `contextIsolation: true`、`nodeIntegration: false`、`sandbox: true`，经 preload 的 `contextBridge` 暴露 `window.benchHost`；打包用 `electron-forge package`（asar，Fuses 取官方模板默认值），Release，不签名。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 页面用 `impl/web/`：`bench.css` 与参考实现逐字节相同；三个 HTML 只多一行 `<script src="host.js">`；`bench.js` 逻辑相同，新增地址参数 `table=virtual`；新增 `host.js`（壳与页面的适配层） | 契约要求原生一侧发命令；`contextIsolation` 下 preload 碰不到页面里的 `window.bench`，要页面自己向 `benchHost` 注册回调 | 保真度测的就是 Chromium 156 对同一份 HTML/CSS 的排版（与 Chrome 157 参考几乎同内核）。`bench.js` 在 Electron 里照常执行（Electron 与 KUI 的差别之一） |
| 2 | 表体主实现 = **1 万个真实 `div.row`**（`table=full`，与参考实现一致）；另有手写窗口化对照组（`table=virtual`：占位块 + 约 29 个复用的绝对定位行，约 40 行 JS） | 浏览器没有官方的虚拟列表控件，参考实现与常见写法都是整表；KUI 主实现用 VirtualList，所以补一组对应写法 | 主指标 `memory` / `cpu` / `update` / `scroll` / `fidelity` 测整表；对照组指标名带 `-virtual`，数据层仍改 1000 行，只有视口内的行真改 DOM。KUI 的 `update-full` / `table10k` / `*-plain10k` 在这里没有对应项（主实现已经是整表，不是 3.62.1 才排得完的那种），汇总里写「没有测」 |
| 3 | **更新路径**（测的是「主进程 → IPC → 渲染进程改 DOM」）：stdin 的后台线程读到命令（`recv`）→ 主进程 `webContents.send('bench:update')` → preload `ipcRenderer.on` → 页面 `host.js` → `bench.update(seq)` 改 1000 个格子的 `textContent` 并切换标记类名（`done`）→ 页面再 `ipcRenderer.send` 把 `start` / `done` 报回主进程打印 | 「原生侧」在 Electron 里就是主进程（Node）；用官方推荐的 `contextBridge` + `ipcRenderer` | `recv → start` 含一次主进程 → 渲染进程的 IPC；`done` 是 DOM 改完的时刻，样式、排版、绘制在随后的帧里（`update-cost` 量这部分）。**另附一组渲染进程内直接改 DOM 的对照不是同一口径，本轮没有做**（页面里 `bench.update` 本身就是这段 JS，`done − start` 即是） |
| 4 | **时钟**：主进程 `process.hrtime.bigint()`（Windows 上是 QueryPerformanceCounter 换成纳秒）按测量脚本经环境变量 `BENCH_QPC_FREQ` 给的频率换回原始计数；preload 里沙箱没有 Node 的 hrtime，用 `performance.now()` 加一个加载时向主进程校准的偏移（一次同步 IPC，往返约 0.1 ms）；`performance.now()` 在渲染进程里有 0.1 ms 级的取整 | 契约要求所有时刻是同一个 QPC 时钟 | `BENCH update` 的 `start` / `done` 带约 0.1～0.2 ms 的校准误差，对 `sendToVisibleMs`（主指标）无影响，只影响拆出的分段。`BENCH ready` 的 `start` 是 `main.js` 第一行，Electron 运行时自己的启动（约 `launchToMainMs`）算在「启动 → main」里 |
| 5 | **stdin**：Electron 的 GUI 主进程里 `process.stdin` 在管道上是个空壳 `Readable`，立刻 `end`；改用 `worker_threads` 里的阻塞 `fs.readSync(0)`，读到一行带 hrtime 交回主线程。这个线程要等窗口首次渲染完成（`ready-to-show`）且页面报告就绪之后才启动 | 实测：线程先于窗口启动时，Chromium 之后再起子进程会卡住，应用无响应（推断是对同一管道句柄的同步 I/O 互相等待）；先起窗口后读管道正常 | 命令在管道里排队、不会丢，但早于「首帧之后」发的命令要等线程启动才处理（`check-data` 的第一条 `update` 就是这样）；`recv` 是线程读到的时刻 |
| 6 | 日志流：页面自己的 `setInterval(…, 50)` 在渲染进程里追加（与参考实现相同），不由主进程逐行推送 | 日志流测的是「一直在追加的界面」的 CPU，参考实现就是页面计时器；Tauri / Wails 同用 | 与 KUI 的日志流（原生线程驱动 DOM）工作量等价、驱动方不同 |
| 7 | 窗口：`useContentSize` 1280 × 800、不可改大小、`Menu.setApplicationMenu(null)`（没有菜单栏），默认立即显示；标题由页面 `<title>Bench</title>` 决定 | 与其他框架同一客户区、同一标题 | 无 |
| 8 | 用户数据目录改到 `BENCH_DATA_DIR`（测量脚本指到 `.cache/appdata/`），跨轮保留 | 默认在 `%APPDATA%`（系统盘），测评机系统盘几乎没有空间 | 第一轮之后 Chromium 的缓存、GPU 着色器缓存是热的（与已安装应用的第二次起相同）；第 1 轮单独看 |
| 9 | 后备取图：`--bench-cdp 1` 打开 Chromium 自带的 `--remote-debugging-port`（固定 9341），harness 经 CDP 的 `Page.captureScreenshot` 取图，标 `capture=devtools` | 桌面不在合成时的后备 | 取的是页面视口（1280 × 800 CSS 像素），不含窗口边框，与屏幕截图口径可能有亚像素差，不能冒充屏幕截图口径 |
| 10 | 与官方模板的差别：去掉开发便利的 `openDevTools()`；去掉只在 Linux 上用的 `deb` / `rpm` maker；`forge.config.js` 加 `electronZipDir`（指向已核对哈希的运行时 zip，打包时不联网）与固定程序名 `bench.exe`；其余（asar、Fuses 默认值、`auto-unpack-natives`、`electron-squirrel-startup`）原样 | Release 配置；可复现 | 无 |
| 11 | 精简目录 = 整个 `bench-win32-x64/` 去掉非 `en-US` 的语言包与两个许可文本（`LICENSE`、`LICENSES.chromium.html`）；GPU / Vulkan / D3D 编译器等运行库不动 | 「必需」没有官方清单；去掉 GPU 相关库在无 GPU 的机器上可能起不来 | 体积的下限不是最小可运行集，写明；分发许可文本是法律义务，这里只是度量口径 |
| 12 | **安装包**：官方 Squirrel.Windows maker 在本机失败（`Squirrel.exe --releasify` 报 `SharpCompress … WriteEntryTo or OpenEntryStream can only be called once`，抛出的是重试后的二次异常，原始错误被吞；复现 3 次（`TEMP` 在 G 盘、每次先清掉旧输出），未深究根因），所以安装包口径只有 Forge zip maker 的产物（`out/make/zip/win32/x64/*.zip`）；统一口径的 zip（deflate 9）另报 | 「安装包（若做）」 | 体积表里没有 Setup.exe，不拿 zip 冒充安装器 |
| 13 | **多进程**：进程树 = 主进程 + GPU + 渲染 + 网络服务（utility）共 4 个（按 `--type` 核对；没有 crashpad 子进程）；内存 / CPU 都是进程树求和，进程数写进结果 | §6.3 / §6.4 | 私有提交里各进程的 Chromium 运行时部分互相不共享，所以比「只算渲染进程」大得多 |

### 7.3 Sciter.JS v6.0.5.9（`impl/sciter/`，自写 C++ 宿主 + Sciter 方言页面；2026-12-22）

宿主 `impl/sciter/main.cpp` 是官方 `sciter::window`（`sciter-x-window.hpp`）+ 官方 `sciter-main.cpp`（`wmain` → `uimain`）的写法，MSVC Release，Windows x64；页面在 `impl/sciter/web/`，从 `impl/web/` 复制后改成 Sciter 方言。`impl/web/` 本身**没有改动**（Electron 的 `check-data` 不受影响）。SDK 是 GitLab 标签 v6.0.5.9（提交 `d1e8836a…`）的一个子集，由 `harness/sciter_sdk.py` 逐文件下载并按 `harness/sciter_sdk_manifest.json` 核对 SHA-256（`sciter.dll` 的哈希见该清单与结果汇总）；SDK 与二进制都不进本仓库。许可：SDK 源码 BSD-3-Clause，`sciter.dll` 走 EULA（见下表第 12 条）。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | **布局：`display:flex` 改成 Sciter 的 `flow` + flex 单位**（`flow:horizontal\|vertical`，`width:*` / `height:*`）。涉及 `body`、`.topbar`、`.app`、`.main`、`.cards` / `.card`、`.table` / `.table-head`、`.row`、`.row-field`、`.slider-head`、`.actions`、`.log` / `.log-head` / `.ll`；`flex:0 0 Npx`、`min-height:0`、`justify-content`、`align-items` 都不再写，用显式尺寸与 `content-vertical-align:middle` 代替 | 官方文档与示例（`docs/md/css/flows-and-flexes.md`、`docs/md/css/demo/flow-vs-flexbox.htm`）：Sciter 不支持 `display:flex` 的 Web 语义，布局靠 `flow` 与 `*` 单位；`html, body {height:100%}` 同理改成 `height:*` | 几何必须与 Chrome 参考一致，保真度测的就是改写后的结果（§6.7） |
| 2 | **行内 `span` 要 `display:block` 才吃宽度**：日志行的 `.lt` / `.lv` / `.lm` | 在 `flow:horizontal` 的容器里 `span` 仍是行内元素，`width` 与 `*` 都不生效（实测 `.lm` 宽度为 0，消息列看不见） | 无 |
| 3 | **`overflow:hidden` 在 `.c`（表格单元格）与 `.lm` 上去掉**；`.hint`、`.row-field`、`.slider-head`、`.nav-item` 上反而加上 | 实测：`flow` 行里带 `overflow:hidden` 的文本格宽度塌成 0（单元格内容消失）；相反，行高被设置的块在行高大于内容行盒时会多出约 1 px（`.hint` 29 而不是 28，`.row-field` 25 而不是 24 …），加 `overflow:hidden` 后与设计稿一致 | 去掉 `.c` 的 `overflow:hidden` 后超宽文字不再被裁；本数据里最长的「ap-southeast-1」装得下，不影响显示 |
| 4 | **输入框与下拉框显式 `line-height:20px`** | 实测：不写时 `input` 的盒高是 36 + 3 = 39（内部行盒按字体自然行高撑大），写了与设计稿同为 36 | 无 |
| 5 | **`<select>`**：Sciter 的 `select` 自带 `caption` 与 `button[role="dropdown"]`（箭头），`.select > button[role="dropdown"]` 用 `!important` 压成 0 宽并去掉前景图，保留设计稿自画的「▼」 | 元素树实测：`<select>` 实例化后是 `popup` + `caption` + `button`；不加 `!important` 压不住（推断：引擎默认样式对 `button[role="dropdown"]` 的特异性更高，未查源） | 无 |
| 6 | **滑块轨道**：`.slider-track` 由 `position:absolute; top:6px` 改成 `position:relative; margin-top:6px` | 实测：Sciter 里对该元素写 `position:relative; top:6px` 会偏 12 px（偏移叠了一次），`margin-top` 精确 | 无 |
| 7 | **脚本：Sciter JS（QuickJS）重写 `bench.js`**：全局没有 `$`，改 `document.$(…)`；设文字用 `innerText`（原型阶段在 v6.0.0.3 上实测 `element.text = …` 没有效果，改 `innerText` 后正常）；没有 `host.js`；不再读地址参数，改由宿主经 `Window.this.xcall("config")` 给出 | 官方文档的写法；页面由 `file://` 加载，没有 `location.search` 的约定 | 数据算法与 `impl/web/bench.js`、`harness/benchdata.py` 相同（xorshift32，`check-data` 逐字节核对 = 通过）；设置屏的校验 / 开关 / 滑块逻辑相同 |
| 8 | **表体主实现 = 官方 `behavior:virtual-list`**（脚本里 `class Tape extends Element`，`oncontentrequired` 里按 `appendElements` / `prependElements` / `replaceElements` 建 JSX 行；`.table-body[virtual] { behavior:virtual-list; prototype:Tape }`），行结构与类名不变（`.row` / `.c-*`，选中行 id `row-selected`）；另有**整表真实 DOM** 对照组（`--table-mode full`，`dashboard-full.htm`，原生 C++ 用 `set_html` 一次建好、保留前 1000 个 `.c-value` 句柄） | 任务卡：有官方虚拟列表就用它做主实现；整表对照照 KUI 的 `full_table_args` / `plain10k_args`。官方 `virtual-list` 由脚本驱动（数据放在脚本里，行由 `oncontentrequired` 按需建），原生侧拿不到「第 N 行的单元格」 | 主指标 `memory` / `cpu` / `update` / `scroll` / `fidelity` 测的是虚拟列表；对照指标 `update-full`（1000 行整表）、`table10k` / `update-plain10k` / `scroll-plain10k` / `fidelity-plain10k`（1 万行整表）测整表。**虚拟列表下 `scrollHeight` 不是全部行的总高**（`table10k` 的 `scrollHeight` 是缓冲区高度 5120 而不是 320000，不能当作「内容排完了」的判据）；没有「手写窗口化」对照组（`virtual_args`），主实现已是官方虚拟列表 |
| 9 | **更新路径（测哪一条）**：stdin 后台线程读到命令（`recv`）→ `SAPI()->SciterPostCallback(hwnd, …)`（`sciter-x-api.h`，官方的跨线程入口）→ UI 线程 `on_posted_notification`（`start`）。**虚拟列表（主实现）**：原生侧 `call_function("benchUpdate", seq)`，由脚本改数据并 `patch` 缓冲区里的行，原生再切测量标记类名（`done`）；**整表对照**：原生侧直接 `element::set_text` 改前 1000 个 `.c-value`（Sciter 与 Electron / Tauri / Wails 的关键差别：原生代码直接改 DOM，不经 IPC、不经脚本） | 官方推荐的虚拟列表写法就是「数据在脚本里」，所以主实现是「原生调脚本函数、脚本改 DOM」；原生直改 DOM 的路径只在整表对照组里有。**两条路径不是同一口径**：前者只真改视口内（含缓冲）约几十个格子，后者真改 1000 个 | `update` 与 `update-full` 不能直接比大小；跨框架比较时 `update-full`（1000 个真实格子的真改）与 KUI 的 `update-full` 同口径 |
| 10 | **日志流**：原生 C++ 做（`set_html(SIH_APPEND_AFTER_LAST)` 追加一行、`detach` 删首行、读内容高度后 `set_scroll_pos` 到底，元素定时器 `start_timer` / `handle_timer` 驱动，不用脚本）；预载 N 行一次 `set_html`、最后滚一次 | 与 KUI 一样由原生驱动 DOM；Sciter 的 `element::update(true)` 先排版再读高度，对应网页版读 `scrollHeight` 会强制排版 | 与 §7.1 第 6 条同口径（预载一次插入） |
| 11 | **窗口**：v6.0.5.9 起 `SW_TITLEBAR` / `SW_CONTROLS` / `SW_RESIZEABLE` 等创建标志已从头文件里去掉，边框由页面 `<html window-frame="standard" window-resizable="false">` 决定；创建后用 `AdjustWindowRectEx` + `SetWindowPos` 把客户区校准到 1280 × 800（不校准时客户区是 800 × 600）；标题由 `<title>Bench</title>` | 与其他框架同一客户区与标题 | 无 |
| 12 | **About 署名**（EULA 第 1 条）：三个页面各带一个默认隐藏（`display:none`）的 `#about` 浮层，点侧栏「帮助」显示，内容是 EULA 规定的原文 `This Application (or Component) uses Sciter Engine (http://sciter.com/), copyright Terra Informatica Software, Inc.` | 引擎二进制的使用条件；本测评程序不对外分发，但按「实现里照做」处理 | 隐藏时不参与排版，不影响设计稿几何与测量 |
| 13 | **后备取图**：stdin 新增 `shot PATH`——引擎用 `new Graphics.Image(1280, 800, document.documentElement).toBytes("png")` 把根元素渲染成 PNG 由宿主写盘，harness 标 `capture=devtools` 的同义项（保真度结果里写 `capture=devtools`，说明里注明是 Sciter 离屏渲染） | 桌面不在合成时屏幕截图不可用；`PrintWindow` 对 Sciter 窗口取到全白，不可用 | 取的是引擎离屏渲染（不含窗口边框，与屏幕截图口径可能有亚像素 / 抗锯齿差），不能冒充屏幕截图口径 |
| 14 | **时钟**：宿主进程 `QueryPerformanceCounter`（原始计数，与测量脚本同一时钟），`start`（`wmain` 之前取的全局 QPC）/ `init` / `window` / `loaded` / `built` 各段打在 `BENCH ready` 行 | 契约 | 无 |
| 15 | **图形后端**：默认设置（不传 `--sciter-gfx`），启动后用 `Window.this.graphicsBackend` 读出实际后端并打 `BENCH backend` 行 | 任务要求查实 AUTO 在本机选了哪一层；不为刷分换后端 | 本机实测 `windows-dx11-angle-skia`（Skia on ANGLE/D3D11）；另组「其他后端」对照另列（`--sciter-gfx`），不进主表 |
| 16 | **进程数**：1（进程内 DLL；进程树求和同样做，结果里记 `processes`） | §6.3 / §6.4 | 无 |

- **第十九轮补记（2026-12-23）**：Sciter 的屏幕类指标补测到了：启动 → 首帧标记上屏 516.8 ms（窗口出现 317.6 ms）、更新 1000 格 → 上屏 92.17 ms、滚动 p50 / p95 / p99 为 15.22 / 30.77 / 36.27 ms、屏幕截图口径保真度 13/13、16/16、16/16、6/6（边误差最大 1 px）。「首帧上屏」此前空着不只是桌面不在合成：`startup` 取首帧标记用窗口刚出现时的客户区位置，Sciter 窗口出现后还会改尺寸，旧写法一直盯着错的屏幕位置，已修（§6.9）。内存在统一输入法条件下重测 81.6 / 94.6 MiB（此前 83.8 / 95.5）。
- **第二十轮补记（2026-12-24，控制台）**：默认后端（ANGLE D3D11 + Skia）在控制台屏幕上是黑白乱块，`--sciter-gfx warp` / `d2d` 同样，`skia-raster`、`gdi` 正常；本轮 Sciter 的屏幕类数字是 `skia-raster` 变体（§6.9），默认后端的屏幕数字只有 W19 远程数字。

### 7.4 Tauri 2.13.1（`impl/tauri/` + 共用前端 `impl/web/`；2026-12-22）

壳（Rust、配置、注入脚本）在 `impl/tauri/`；页面是 `impl/web/`，与 Electron 同一份，**没有改动**（`bench.css` 逐字节等于参考实现，构建脚本核对；Electron 的 `check-data` 不受影响）。模板是官方 `create-tauri-app` 4.7.5 的 vanilla 模板（`npm create tauri-app@latest bench -- --manager npm --template vanilla`）。版本由锁文件固定：`tauri` 2.13.1、`tauri-build` 2.8.1、`tauri-runtime-wry` 2.14.0、`wry` 0.58.2、`tao` 0.38.0、`webview2-com` 0.39.1、`@tauri-apps/cli` 2.13.1；Rust 1.100.1（MSVC，`harness/rust_toolchain.py` 用官方 rustup-init 装到数据盘，SHA-256 核对）；本机 WebView2 运行时 159.0.4402.72（经 CDP `Browser.getVersion` 读出 `Edg/159.0.4402.72`，注册表同）。打包 `tauri build`，Release（模板的 `[profile.release]`：lto、strip、panic=abort、opt-level 3），默认 bundle 目标 all = NSIS + MSI，不签名。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 页面用 `impl/web/`：不改。前端不经打包器，构建脚本把 `web/` 与 `assets/fonts/` 并列放进 `frontend/`（`tauri.conf.json` 的 `frontendDist = ../frontend`），由 tauri 在编译期嵌进 exe | 模板的 vanilla 前端只有一个 `index.html`；`bench.css` 用 `../assets/fonts/` 引用字体 | 保真度测的就是 WebView2（Chromium 159）对同一份 HTML/CSS 的排版；`bench.js` 在页面里照常执行 |
| 2 | 表体主实现 = 1 万个真实 `div.row`（`table=full`）；另有手写窗口化对照组（`--table-mode virtual`） | 与 Electron 相同的理由：浏览器没有官方虚拟列表控件 | 主指标测整表；对照组指标名带 `-virtual`；KUI 的 `update-full` / `table10k` / `*-plain10k` 在这里没有对应项 |
| 3 | **更新路径**（测的是「Rust → Channel → 页面 JS 改 DOM」）：stdin 后台线程读到命令（`recv`，线程里取 QPC）→ 页面事先经命令 `bench_subscribe_update` 交给 Rust 的 `Channel<u32>` 把 seq 推给页面 → `host.js` → `bench.update(seq)` 改 1000 个格子的 `textContent` 并切换标记类名（`done`）→ 页面 `invoke('bench_updated')` 把 `start` / `done` 报回 Rust 打印。**选 Channel 的理由**：官方文档（`develop/calling-frontend`）写事件系统「不是为低延迟或高吞吐设计的」，并指明 channel 是为流式数据优化的实现；`webview.eval` 是另一条官方路径，只作对照 | 「原生侧」就是 Rust 进程；中间有一次 Channel 投递。**另附对照组** `--update-path eval`（`update-eval` 指标）：Rust 用 `WebviewWindow::eval` 推同一个 seq，**不是同一口径**，只在日志里与 Channel 并列。`recv → start` 含 Channel 投递，也含时钟标定误差（下一条） |
| 4 | **时钟**：`now()` 必须是 QPC 原始计数，页面里只有 `performance.now()`，而 `invoke` 是异步的、页面脚本一口气同步跑完，等不到回包。所以 Rust 注册了一个自定义协议 `bench://`（Windows 上是 `http://bench.localhost/`，官方的 `register_uri_scheme_protocol`），注入脚本在页面载入前用**同步 XMLHttpRequest** 请求它 8 次，按往返最短的一次取 `offset = qpc − 往返中点的 performance.now() × 频率`。回报在 `BENCH clock rtt_us=` 行里 | 契约要求所有时刻是同一时钟 | 最短往返约 0.8～0.9 ms，所以 `start` / `done` 的绝对值约 ±0.4 ms 误差（`performance.now()` 另有 0.1 ms 取整）。`done − start`（页面改 DOM 的时间）两端误差相同、基本抵消；`recv → start`（含 Channel 投递）带这 ±0.4 ms 的偏差，只影响拆出的分段，不影响整体 `recv → done` 的量级判断。标定本身给启动加约 7 ms |
| 5 | **ready 的投递延迟**：页面在 `host.js` 末尾调 `ready(t)`（`t` = JS 里的 `now()`），经 `invoke('bench_ready')` 送到 Rust 才打 `BENCH ready`。`ready=` / `built=` 填页面自报的 `t`；另加 `rustrecv=`（Rust 收到的 QPC）。**实测 1 万行时 `built → rustrecv` 约 520 ms，`settings` 屏只有约 30 ms，100 行约 6 ms**：invoke 的请求要等页面首次整页排版之后才送达 | 契约里 `ready` 的含义是「内容全部交给界面之后」，Electron 的 IPC 立刻送达，这里不是。没有用同步 XHR 去绕开——那不是官方通信路径，也不是 Tauri 应用开发者会写的 | `readyLineMs`（harness 收到 `BENCH ready` 的时刻）比页面自报的 `built` 晚约 520 ms；两个数字都在结果里，**跨框架比较「收到 ready 行」时要带这条说明**；`appReadyIpcMs` 单列。首帧上屏（桌面在合成时）不受影响 |
| 6 | **stdin**：Rust `std::thread` 里 `read_line`，读到立刻取 QPC。线程在 `bench_ready` 收到后才启动（命令在管道里排队，不会丢） | 契约：不阻塞 UI 线程。Electron 里 `process.stdin` 在 GUI 进程不可用的问题在 Rust 里不存在，线程起得更早也行；晚起是为了保证 Channel 已订阅 | 与 Electron 一样，`ready` 之前发的命令要等 ready 之后才处理（harness 总是先等 ready 行） |
| 7 | 日志流：页面自己的 `setInterval(…, 50)` 追加（与参考实现、Electron 相同），不由 Rust 逐行推送 | 同 §7.2 第 6 条 | 与 KUI（原生线程驱动 DOM）工作量等价、驱动方不同 |
| 8 | 窗口：`WebviewWindowBuilder` 在 Rust 的 `setup` 里按命令行建（`tauri.conf.json` 的 `windows` 留空）：`inner_size` 1280 × 800 逻辑像素、不可改大小、不可最大化、标题 `Bench`；实测客户区 1280 × 800、没有菜单栏 | 与其他框架同一客户区与标题；页面 `<title>` 不会改窗口标题（wry 不同步），所以标题由 Rust 设 | **`windowMs`（窗口出现）约 58 ms，这时窗口是空白的原生窗口**：`tao` 先建窗口，WebView2 环境与控件要再约 375 ms（`appWindowCreateMs`，`WebviewWindowBuilder::build()` 阻塞到它建好）。不能与 Electron 的「窗口出现 331 ms」直接比（两边「窗口出现」的含义不同）；看 `readyLineMs` 与首帧上屏 |
| 9 | 权限（capabilities）：`capabilities/default.json` 的 `permissions` 为**空数组**（模板默认是 `core:default` + `opener:default`） | 测量只用应用自己的命令（`#[tauri::command]`，没有定义应用清单时默认放行）和 Channel；官方文档（`security/capabilities`）写应用用 `invoke_handler` 注册的命令默认对所有窗口放行（要收紧得用 `AppManifest::commands`），`calling-frontend` 写事件与通道没有能力系统的细粒度控制。去掉 `opener` 插件与 `greet` 命令 | 无；`core:default` 里的窗口 / 事件 / 路径等读权限都没有开。`withGlobalTauri = true` 保留（模板默认），注入的 `window.__TAURI__` 就是页面用的 `Channel` 的来源 |
| 10 | 与官方模板的其他差别：去掉 `tauri-plugin-opener`、`serde`、`serde_json` 依赖（用不上）；`Cargo.toml` 的 `[profile.release]`、`bundle.targets = "all"`、图标：模板自带的是二进制图标，不进仓库，构建时用 PIL 画纯色占位图（`32x32.png`、`128x128.png`、`icon.ico`、`icon.icns`；`bundle.icon` 去掉了模板里可选的 2x 图标）；包名 `bench` → `bench.exe` | Release 配置；可复现 | 无 |
| 11 | 用户数据目录：`data_directory(<BENCH_DATA_DIR>/tauri)`（WebView2 的 `EBWebView`），跨轮保留；默认在 `%LOCALAPPDATA%\<identifier>`（系统盘，没有空间） | 同 Electron 第 8 条 | 第一轮之后 WebView2 的缓存是热的（与已安装应用的第二次起相同） |
| 12 | 后备取图：`--bench-cdp 1` 设环境变量 `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=9342`（WebView2 官方支持），harness 经 CDP 的 `Page.captureScreenshot` 取图，标 `capture=devtools` | 桌面不在合成时的后备 | 取的是页面视口（1280 × 800 CSS 像素），不含窗口边框，与屏幕截图口径可能有亚像素差，不能冒充屏幕截图口径 |
| 13 | **分发体积**：Tauri 没有「部署目录」——前端（含字体）在编译期压缩嵌进 exe，WebView2 的加载器静态链接，VC 运行库由 `static_vcruntime` 静态链接（exe 里没有 `VCRUNTIME140.dll` 的导入，只导入系统的 UCRT `api-ms-win-crt-*`）；所以「默认目录」「精简目录」都只有 `bench.exe` 一个文件。官方安装包两种都生成了：NSIS（`-setup.exe`）与 MSI（WiX 3.14，bundler 自己下载）。**WebView2 运行时不计入体积**：依赖系统已装的运行时，Windows 10（1803 起）及以后自带（官方 `start/prerequisites`）；安装包默认 `webviewInstallMode = downloadBootstrapper`（运行时缺失时安装包联网下载 bootstrapper 并运行，0 MB；`embedBootstrapper` 约 +1.8 MB、`offlineInstaller` 约 +127 MB、`fixedVersion` 约 +180 MB，官方文档 `distribute/windows-installer`） | §6.1 | 体积表单列这几项；本机的 WebView2 运行时本身有几百 MB（与 Edge 共用），不在表里 |
| 14 | **多进程**：进程树 = 宿主 `bench.exe` + `msedgewebview2.exe` 浏览器进程（宿主的直接子进程）+ 它的子进程 crashpad-handler、GPU、网络服务（utility）、存储服务（utility）、渲染，**共 7 个**，用 `psutil` 递归子进程即可取全，已逐个核对父子关系与命令行（`--embedded-browser-webview=1 --webview-exe-name=bench.exe`、`--user-data-dir` 指向本测评的数据目录）。同机其他程序（Edge、别的应用）的 `msedgewebview2.exe` 不在这棵树里，没有算进来；每轮收尾核对过没有带本测评数据目录的残留进程 | §6.3 / §6.4；`spec/FRAMEWORKS.zh-CN.md` 里「是不是宿主的子进程未查到」在这里查到了：**是** | 内存 / CPU 是 7 个进程求和，进程数写进结果 |
| 15 | 更新 1000 格 / 滚动等屏幕类指标：本轮桌面画面不在合成，空着（理由与做法同 §7.2 末）；`update-cost`、内存、CPU、`size` 不依赖屏幕 | §6.9 | 无数据的项不拿后备口径冒充 |

### 7.5 Slint 1.19.1（`impl/slint/`，Rust + `.slint` 声明式界面；2026-12-23）

工程结构照官方模板 [slint-rust-template](https://github.com/slint-ui/slint-rust-template)（提交 `e41e4a22…`：`build.rs` + `slint-project.json` + `ui/*.slint` + `src/main.rs` + `.cargo/config.toml`，`Cargo.toml` 的 `[profile.release]` 用模板的 `codegen-units = 1`、`lto = true`），`slint` 与 `slint-build` 都用 `=1.19.1` 固定，传递依赖由提交的 `Cargo.lock` 固定，构建用 `cargo build --release --locked`；Rust 1.100.1（MSVC，`harness/rust_toolchain.py` 装到数据盘，与 Tauri 同一份）。默认特性（winit 后端 + femtovg(OpenGL) 渲染器 + 软件渲染器可选 + 无障碍 + 系统托盘），**没有开 Skia**。界面是 `.slint` 语言重写的，**没有 DOM、没有 HTML/CSS**，设计稿的数值（颜色、间距、字号）逐项抄进 `ui/theme.slint` 与各屏。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 设计稿用 `.slint` 重写：`Theme` 全局放两套颜色、窗口 1280 × 800（`min` = `max`，不可改大小）、字体用同一份 `assets/fonts/BenchSans-*.ttf`（`.slint` 里 `import "../../../assets/fonts/…"`，编译期嵌进 exe，所以体积里含字体）。位置多用显式 `x` / `y`（设计稿本来就是固定几何） | Slint 没有 CSS；固定几何用显式坐标最接近设计稿 | 保真度测的是 Slint 的文字排版、抗锯齿与圆角绘制对设计稿的还原 |
| 2 | 表体：主实现 = 官方 `ListView`（std-widgets，只实例化可见行；`content-height`、`ensure-row-visible`）；对照组 = `ScrollView` + `for` 整表（`--table-mode full`，真实例化每一行，1000 行与 1 万行两种）。两个组件都在、用 `visible` 切换，只有一个收事件 | `ListView` 是官方对长列表的写法（文档：`for` 放 `ScrollView` 里会实例化全部行）；整表对照与 KUI 的「普通 DOM」同类，量化「不写虚拟列表」的代价 | 主指标测 `ListView`；`update-full`（1000 行整表）、`table10k` 的第二组、`update-plain10k`、`update-cost` 的整表项对应对照组；`ListView` 的滚动条是**悬浮的、不占布局宽度**，表体比参考实现宽 15 px（见第 10 条） |
| 3 | **更新路径**（测的是「后台线程 → UI 线程改模型」）：stdin 后台线程读到命令（`recv`，线程里取 QPC）→ `slint::invoke_from_event_loop`（官方的跨线程入口，`Weak` 可带着走）→ UI 线程用 `VecModel::set_row_data` 把前 1000 行的「数值」改成第 seq 次的值，并翻转更新标记（`done`）→ 打印 | 官方文档的跨线程更新写法；模型是 Slint 的数据绑定边界，`.slint` 里没有「改 DOM」这一层 | `recv → start` 约 0.09 ms（队列投递），`start → done` 对 `ListView` 只改视口内可见行的绑定（约 20 行），整表对照真改 1000 个单元（见 §7.5 第 4 条） |
| 4 | 数据在 **Rust 的 `VecModel<RowData>`** 里，`ListView` 直接绑定它；更新写的是模型里的 1000 行，**不是**视口内行。`ListView` 只为可见行建界面元素，所以 `update` 的 UI 线程耗时约 0.24 ms（模型 1000 次 `set_row_data` + 可见行重绑定）；整表对照 1.2～1.5 ms（1000 个单元都在界面树里） | `ListView` 的设计就是如此；不是作弊，数据完全按契约更新，`dump` 也从这个模型读 | `update` 与 `update-full` 不同口径：前者只重绑可见行，后者重绑 1000 个真实元素；跨框架比较要带这条 |
| 5 | **`dump` 从 UI 持有的模型读**（`ListView` 绑定的 `VecModel`，不是另存的一份 Rust 数组）：按契约格式化后写文件，`check-data slint` 的初始与更新 1 次后两个哈希都与黄金摘要一致 | 契约 §4.5：dump 必须是界面里的数据 | 无 |
| 6 | **后备取图** `shot PATH`：stdin 命令，UI 线程里用官方 `Window::take_snapshot()` 取窗口像素写 PNG（手写的无压缩 PNG 编码，不依赖 `png` crate），harness 标 `capture=devtools`（Slint 没有 DevTools，口径是「框架自己渲染的窗口内容」）。**要等窗口真正建好**才取得到：Slint 的窗口在事件循环开始后才创建，`show()` 约 35 µs 就返回（不是窗口已出现），所以 harness 先等窗口、`shot` 命令在事件循环里执行 | 桌面不在合成时的保真度取图；见 §6.9 | 取的是 1280 × 800 窗口客户区、不含边框，与屏幕截图口径可能有亚像素差，不冒充屏幕截图口径 |
| 7 | **`--probe-layout 1`**（`table10k` 用）：Slint 没有「只排版、不绘制」的公开入口，所以用官方 `Window::set_rendering_notifier` 记**第一帧**渲染的 `BeforeRendering → AfterRendering` 的 QPC 差，并在该帧之后读 `ListView` / `ScrollView` 的 `content-height`（应为 10 000 × 32 = 320 000）。耗时里含这一帧的实例化可见行、排版与发绘制命令，**不含呈现到屏幕**，含 GL 上传 | 契约里 §6.10 的「首次整页布局」在 KUI 是同步排一次版；Slint 没有等价入口，不能照抄 | **口径不同**：KUI 的 `firstLayoutMs` 是同步排版；Slint 是第一帧渲染（`ListView` 只排可见行，整表对照排全部 1 万行，所以两者的差只在 Slint 内部两组之间可比）。结果表里照写、不与 KUI 直接比大小 |
| 8 | 设置屏：**主实现用官方 std-widgets**（`LineEdit`、`ComboBox`、`Switch`、`Slider`、`Button`），位置与宽度按设计稿给，外观是 fluent 风格（`Palette` 全局只有 `color-scheme` 可写，其余只读；std-widgets **不能逐项改颜色 / 圆角**）。深浅色靠 `Palette.color-scheme` 切换整套控件。邮箱不合格用设计稿的提示条（`.slint` 里的 `Rectangle` + `Text`），没有设计稿里的红色「无效」边框（`LineEdit` 没有这个状态）；开关 / 滑块的外观是 fluent 的蓝色，不是设计稿的绿色 / 紫色 | 用户用 Slint 的真实做法是用官方控件；强行改色等于重写控件，不再是「官方控件」 | 保真度里设置屏的色块多数找不到（6/16）：这是**官方控件与设计稿不同**，不是还原失败；`--skin design` 的对照组量化了「用基本元素自己画」能还原到哪里（第 9 条） |
| 9 | **对照组 `--skin design`**：设置屏用基本元素（`Rectangle`、`TextInput`、`TouchArea`、`PopupWindow`）按设计稿画五个控件（输入框、下拉、开关、滑块、按钮）。只测保真度（`fidelity-skin`），不进主指标；邮箱校验仍走同一个 Rust 回调 | 回答「Slint 能不能还原这份设计稿」：能，但要自己画控件（约 100 行 `.slint`） | 结果单列，标明不是主实现 |
| 10 | 滚动条：参考实现里表体有 15 px 的经典滚动条（表体宽 997），Slint 的 `ListView` 是悬浮滚动条（表体宽 1012）。没有为了贴参考去缩窄列表或自画滚动条 | 属于 Slint 默认行为；缩窄只是在贴参考几何 | 仪表盘与日志的表体 / 选中行宽度差 15 px，是保真度表里「最大边误差 15」的来源 |
| 11 | 日志流：`slint::Timer`（`TimerMode::Repeated`，50 ms）在 UI 线程里向 `VecModel<LogRow>` `push`，超过上限 `remove(0)`；追加后 `ListView::ensure-row-visible` 滚到最后一行（`ScrollBehavior.instant`）。预载 1000 行在 `ready` 之前同步放进模型 | 官方的定时与模型接口；用 `content-y` 直接赋值在首次布局之前无效，`ensure-row-visible` 才可靠 | 与 KUI（原生线程驱动 DOM）工作量等价、驱动方不同 |
| 12 | **渲染器**：默认特性下 Windows 用 **femtovg（OpenGL）**，经 NVIDIA 驱动（进程里加载了 `opengl32.dll`、`nvoglv64.dll`）；`SLINT_BACKEND=winit-software` 切到 CPU 软件渲染。**主测量全部用默认渲染器**；软件渲染器只在 `results/raw/slint/<日期>/renderer-compare.json` 里单列启动与内存（`harness/slint_renderer_probe.py`），不测保真度 | 默认值就是用户拿到的；两者差别很大，不写进主表会误导 | 默认渲染器的「启动 → 窗口出现」约 0.76 s（窗口要等 OpenGL 渲染器初始化好才出现；原因只按这个对比推断，没有逐段打点），软件渲染约 65 ms；私有提交 90 MiB 对 8 MiB。**本机是远程桌面 + 独显的混合环境，GL 初始化的成本可能比直连显示器的机器更高**，只测了这一台 |
| 13 | **单进程**：Slint 没有子进程，进程树就是宿主 `bench.exe`；内存 / CPU 即这一个进程 | — | 进程数 1 |
| 14 | **许可证署名**：Royalty-free License 2.0 §2(a) 要求应用的「关于」对话框（从顶层菜单可达）或启动画面里展示 `AboutSlint`，或 §2(b) 在公开网页放徽章。本实现的侧栏「帮助」项打开覆盖层，里面是 `AboutSlint` 与关闭按钮（`ui/app-window.slint`），**测量用的是含这个覆盖层的构建**（覆盖层默认不显示，`if` 不实例化） | 不署名就不符合该许可证；§3 另写「不覆盖嵌入式系统」，本测评是桌面 | 无；覆盖层只在点「帮助」时才创建 |
| 15 | 更新 1000 格 / 滚动等屏幕类指标：本轮桌面画面不在合成（会话没有稳定合成桌面，累计等待后放弃），空着，理由与做法同 §7.2 末；程序内各段（`update`、`update-full`、`update-plain10k`、`table10k`、`startup`）用 `--no-desktop-ok` 照测，`scroll*` 无数据；`update-cost`、内存、CPU、`size`、DevTools 口径（`shot`）的保真度不依赖屏幕 | §6.9 | 无数据的项不拿后备口径冒充 |
| 16 | **分发体积**：Slint 没有部署目录，一个 exe（字体、界面都编进去）；「默认目录」「精简目录」都只有 `bench.exe`。**VC 运行库不是静态链接的**：导入表里有 `VCRUNTIME140.dll`（再加系统的 UCRT `api-ms-win-crt-*`、`opengl32.dll`、`dwrite.dll` 等），干净的 Windows 上需要装 VC++ 2015-2022 可再发行组件（本机已有）；本表体积不含它（约 100 KB 量级，没有单独量），也没有改 `crt-static`（那是在改官方模板的构建配置）。不设 `SLINT_EMBED_RESOURCES`（默认就把资源嵌进 exe）。官方没有安装器，只算 zip | §6.1 | 体积表两项相同 |

- 能力项实测用的构建都在 `.cache/build/slint-cap/`（带 `slint/mcp` 与 `slint/live-preview` 特性，复制自 `impl/slint/`），**不是测量用的 exe**；它们对体积 / 启动 / 内存的影响单列。
- **第二十轮补记（2026-12-24，控制台）**：默认 femtovg（WGL OpenGL）在控制台屏幕上是白的，本轮屏幕类数字用 `SLINT_BACKEND=winit-software` 变体（§6.9）；变体下 1 万行普通 DOM 的 `table10k` 与 `scroll-plain10k` 因软件渲染太慢、滚动变化帧不足（单帧约 400 ms）测不完整，无数据。默认 femtovg 的屏幕数字两夜都没有。

### 7.6 Avalonia 12.2.2（`impl/avalonia/`，C# + XAML，.NET 10；2026-12-23）

工程按官方 `avalonia.mvvm` 模板（`Avalonia.Templates` 12.2.2：XAML + ViewModel、编译绑定、Fluent2 主题、`CommunityToolkit.Mvvm` 8.4.2）起步；`Avalonia`、`Avalonia.Desktop`、`Avalonia.Themes.Fluent2` 都固定 12.2.2，`AvaloniaUI.DiagnosticsSupport` 2.2.3 只在 Debug 引用；主实现用提交的 `packages.lock.json` 锁定还原（`dotnet publish -c Release -r win-x64 --self-contained true -m:4 -nodeReuse:false`）。.NET SDK 10.0.405 / 运行时 10.0.16，用官方 `dotnet-install.ps1`（SHA-256 `e8b873e1…a13d6`）装到数据盘，`harness/dotnet_toolchain.py` 只在进程内设环境变量。**没有 DOM、没有 HTML/CSS**，界面是 XAML。窗口图标 `Assets/avalonia-logo.ico` 是官方模板自带的标志（175 875 字节），因仓库不收 `.ico`，不入库：构建时 `harness/dotnet_toolchain.py` 的 `template_icon()` 从 NuGet 的 `Avalonia.Templates` 12.2.2 包取同一份放进构建目录（包 SHA-256 `acd9879316dc990eb06c1276295937c766bfd9b38bc1d20380652ad72f454eb4`，图标 SHA-256 `63bd34c6b0215a4d7507538f619308dfe20130f6bb0018ee075eb7d3891ba203`，都核对；与测量用的逐字节相同）。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 设计稿用 XAML 重写：两套颜色放在 `App.axaml` 的 `ThemeDictionaries`（Light / Dark，值取自设计稿 `theme.slint` 同一组色值），`RequestedThemeVariant` 切换；窗口 1280 × 800；字体用同一份 `assets/fonts/BenchSans-*.ttf`，作为 `AvaloniaResource` 以 `avares://bench/Assets/Fonts/…` 嵌入，家族 `Bench Sans`。位置与尺寸多用显式 `Width` / `Height` / 网格列宽（设计稿本来就是固定几何） | Avalonia 没有 CSS；固定几何用 `Grid` 与显式尺寸最接近设计稿 | 保真度测的是 Skia 的文字排版、抗锯齿与圆角绘制对设计稿的还原 |
| 2 | 表体：主实现 = `ListBox`（默认面板 `VirtualizingStackPanel`，只实例化可见行；官方文档 app-development/performance 与 listbox how-to 推荐的免费写法），`ListBoxItem` 模板换成只剩一个 `ContentPresenter`、去掉选中 / 悬停外观；对照组 = `ScrollViewer` + `ItemsControl`（默认 `StackPanel`，`--table-mode full`，每一行都实例化）。`DataGrid` 已标 Deprecated、`TreeDataGrid` 属付费档，都不用 | 官方推荐写法；整表对照与 KUI 的「普通 DOM」同类，量化「不写虚拟列表」的代价 | `update-full`、`table10k` 的第二组用对照组；`ListBox` 只给前 1000 行里的可见部分建界面元素，但数据（`RowItem`）全在 |
| 3 | **更新路径**：stdin 后台线程读到命令（`recv`）→ `Dispatcher.UIThread.Post`（官方的跨线程入口）→ UI 线程改前 1000 行 `RowItem.Value`（`INotifyPropertyChanged`，绑定框架把变化推到界面）并翻转更新标记 → 打印 `start` / `done`。数据在 ViewModel 的 `List<RowItem>` 里，`dump` 从这批绑定的 `RowItem` 读，不是另存一份 | 官方跨线程更新写法；`INotifyPropertyChanged` 是 XAML 绑定的边界 | `recv → start` 约 0.1 ms；`start → done` 对 `ListBox` 只触到可见行的绑定，对整表对照是 1000 个真实元素 |
| 4 | **设置屏主实现用官方 Fluent2 控件**（`TextBox`、`ComboBox`、`ToggleSwitch`、`Slider`、`Button`），位置与宽度按设计稿给；少量主题资源覆盖（开关去掉 154 的最小宽度与前后内容边距）。邮箱不合格用设计稿的提示条，没有设计稿里的红色「无效」边框；开关 / 滑块是 Fluent 的主题色，不是设计稿的绿色 / 紫色 | 用户用 Avalonia 的真实做法是用官方控件 | 保真度里设置屏的色块多数找不到（6/16）：这是**官方控件与设计稿不同**，不是还原失败 |
| 5 | **对照组 `--skin design`**（`Styles/DesignSkin.axaml`，只在该参数时加进 `Application.Styles`）：同样五个 Fluent 控件，用**样式 / 模板 / 主题资源**改成设计稿外观：输入框与下拉改属性与状态样式；开关**整个换 `ControlTemplate`**（必须保留 `PART_MovingKnobs` 等命名部件，模板验证器会报错）；滑块**不换模板，覆盖 Fluent 暴露的主题资源**（`SliderTrackValueFill`、`SliderThumbBackground`、`SliderTrackThemeHeight` 等，深浅两套写在 `ThemeDictionaries` 里；资源值不能写 `DynamicResource`，换模板的做法试过，已填部分画不出来，没查原因）；按钮的底色要打到模板里的 `ContentPresenter` 上（只改 `Button.Background` 不够）。结果见 `fidelity-skin`：16/16 色块、边误差全部 ≤ 1 px | 回答「Avalonia 能不能还原这份设计稿」：能，而且是在官方控件的行为之上改外观，不用重写控件 | 结果单列，标明不是主实现。**比 Slint 灵活**：Slint 的 std-widgets 不能逐项改色，只能用基本元素重画（约 100 行 `.slint`）；Avalonia 约 140 行样式即可（`DesignSkin.axaml` 137 行），但要熟悉控件的命名部件与主题资源名，踩过三处坑 |
| 6 | 后备取图 `shot PATH`：stdin 命令，UI 线程里用官方 `RenderTargetBitmap.Render(window)` 写 PNG，harness 标 `capture=devtools`（口径是「框架自己渲染的窗口内容」，不含窗口边框）。`Bitmap.Save(string)` 标了过时，用 `#pragma` 压警告 | 桌面不在合成时的后备；见 §6.9 | 与屏幕截图口径可能有亚像素差，不冒充屏幕截图口径 |
| 7 | **`--probe-layout 1`**（`table10k` 用）：Avalonia 没有「只排版」的公开入口；就绪后把表体 `ItemsSource` 摘掉再绑回，同步 `UpdateLayout()`，记 QPC 前后差，并读内部 `ScrollViewer.Extent.Height`（应为 10 000 × 32 = 320 000）。**口径与 KUI、Slint 都不同**，含重新实例化行容器；且这样做会让整表对照的内存虚高（见 #12），所以整表 1 万行的内存另用不带探针的运行补测 | 契约里「首次整页布局」在 KUI 是同步排一次版；这里没有等价入口 | 只在 Avalonia 内部两种写法之间可比；整表 1 万行的**首次**布局（含窗口显示）在「启动 → ready」里是约 6.8 s |
| 8 | 日志流：`DispatcherTimer`（50 ms）在 UI 线程里向 `ObservableCollection<LogRow>` 追加，超过上限 `RemoveAt(0)`；追加后 `ListBox.ScrollIntoView` 滚到最后一行。预载 1000 行在 `ready` 之前同步放进集合 | 官方写法 | 日志流 CPU 在三个框架里最高（见结果），没有查是哪一段 |
| 9 | 滚动条：参考实现表体有 15 px 的经典滚动条（表体宽 997），Avalonia 的滚动条是悬浮（overlay）的，表体宽 1012。没有为了贴参考去缩窄列表 | Avalonia 默认行为 | 仪表盘与日志的表体 / 选中行宽度各有 15 px 的边误差，与 Slint 同 |
| 10 | **渲染与合成**：默认配置（不设 `Win32PlatformOptions`）下，进程里加载了 `av_libglesv2.dll`（ANGLE 的 GL 后端）、`d3d11`、`dxgi`、`dcomp`、`Windows.UI`（`--bench-probe 1` 读进程模块得到，Avalonia 12 的服务定位器不再公开）；窗口后端 `Avalonia.Win32.WindowImpl`。**合成模式（WinUI / DirectComposition / 重定向表面）具体落在哪一种没有公开 API 可读**，只能说 `Windows.UI.dll` 与 `dcomp.dll` 都被加载，没有证据排除前两种之一；本机是远程桌面会话（`SM_REMOTESESSION` = 真），文档说远程会话下会降级，实测默认配置仍加载了 GL 模块。软件渲染（`--render software`）与重定向表面（`--composition redirection`）对照单列（`results/raw/avalonia/<日期>/renderer-compare.json`） | 用户拿到的是默认配置 | 主测量全部用默认配置 |
| 11 | **单进程**：进程树就是宿主 `bench.exe`，没有子进程；内存 / CPU 即这一个进程 | — | 进程数 1 |
| 12 | **1 万行整表的内存**：`table10k.json` 里整表 1 万行私有提交 2 199.7 MiB 含 `--probe-layout` 的摘掉再绑回（行容器被实例化两次，旧的一批还没被回收）；不带探针、同参数起 3 个进程等 5 s 的私有提交为 1 261 / 1 266 / 1 273 MiB，对比表用这组 | 探针污染了内存，如实更正 | 无 |
| 13 | 更新 1000 格 / 滚动等屏幕类指标：本轮桌面画面不在合成（会话没有稳定合成桌面，每个指标累计等待后放弃），空着，理由与做法同 §7.2 末；`update-cost`、内存、CPU、`size`、`startup` 的程序内各段不依赖屏幕 | §6.9 | 无数据的项不拿后备口径冒充 |
| 14 | **分发体积与发布方式**：主表用 **self-contained 多文件**（官方 Linux 部署页推荐自包含；Windows 没有单独的部署页，.NET 官方对桌面应用的默认也是随应用带运行时让用户不必装）：目录 204.9 MiB（含 `*.pdb`），去掉 `*.pdb` 的精简目录 104.7 MiB（221 个文件）。另记四种，单列：framework-dependent（**要用户装 .NET 10 运行时，Windows 不自带**；本机除数据盘的 SDK 外没有 .NET 10，不设 `DOTNET_ROOT` 时起不来）28.0 MiB、self-contained 单文件 98.1 MiB、裁剪（`PublishTrimmed`，有 IL2026 警告，`--skin design` 用的 `StyleInclude` 不保证裁剪后可用）43.8 MiB、NativeAOT 36.5 MiB（VS 的 `vswhere.exe` 要在 PATH 上，`dotnet_toolchain.py` 进程内补）。VC 运行库：`libSkiaSharp`、`libHarfBuzzSharp`、`av_libglesv2`、`coreclr`、`bench.exe` 里搜不到 `VCRUNTIME140` / `MSVCP140` / `CONCRT140` 字符串（只做了字符串搜索，没用 `dumpbin`），所以没有发现需要 VC++ 可再发行组件 | SPEC §6.1 | 主表只用第一种；其余在 `results/avalonia-<变体>-<日期>.zh-CN.md` 与对比文件的「发布方式」一节 |
| 15 | 许可证：框架 MIT，不要署名；付费的是开发工具（热重载、DevTools、DevTools MCP、TreeDataGrid 等），见能力项 | — | 无 |
| 16 | 能力项实测用的构建都在会话临时目录（Debug，带临时探针类），**不是测量用的 exe**，不进仓库 | — | 无 |

- 测量用的 exe 与最终提交的源码只差 `Styles/DesignSkin.axaml`（只影响 `--skin design`）：`fidelity-skin` 在改完样式后用最终构建补测；`size` 等在改样式之前的构建上量，差几 KiB 的编译产物。
- 软件渲染对照与测量对象同一个 exe（`harness/avalonia_renderer_probe.py`）。
- 发布方式变体各 5 轮只测 `size`、`startup`、`memory`（harness 的 `measure <key> --metrics size,startup,memory`）；framework-dependent 变体补测时进程内设了 `DOTNET_ROOT`（等于用户装了 .NET 10 运行时）；trim 的第一遍与 framework-dependent 残留进程同时在跑，已重测。
- 一个 harness 缺陷顺手修了：被测程序起不来、等不到窗口时，`measure._launch_ready` 没有收掉进程，会留在后台污染后面的测量；现在 `except` 里先 `app.quit()` 再抛。

### 7.7 Flutter 3.50.4（`impl/flutter/`，Dart + Flutter widget，Windows runner 为 C++；2026-12-23）

工程由官方 `flutter create --platforms=windows` 的模板起步（Dart 界面 + C++ runner，Material 3；Material 在 3.50 里是独立的 pub 包 `material_ui`，`pubspec.lock` 入库，`flutter pub get --enforce-lockfile`）；Flutter 3.50.4 stable（Dart 3.14.4，引擎 `9cd60c2018`，DevTools 2.61.0），用官方 Windows zip（SHA-256 `e0a7cfff…bece2`）解压到数据盘（`BENCH_FLUTTER_HOME`），`harness/flutter_toolchain.py` 只在进程内设 `PUB_CACHE`、`APPDATA`、`LOCALAPPDATA`、`USERPROFILE` / `HOME`（Flutter 与 Dart 的分析配置、`.dartServer`、`.flutter` 默认写用户目录）、`FLUTTER_SUPPRESS_ANALYTICS`、`CMAKE_BUILD_PARALLEL_LEVEL=4`、`MSBUILDDISABLENODEREUSE=1`。构建 `flutter build windows --release`（MSVC 2022，runner 工程加了 `/utf-8`，其余沿用模板的 `/W4 /WX`）。**没有 DOM、没有 HTML/CSS**，界面是 Dart widget。窗口图标 `app_icon.ico` 是官方模板自带的（33 772 字节），因仓库不收 `.ico`，不入库：构建时 `flutter_toolchain.template_icon()` 从 pub 包 `flutter_template_images` 5.0.0 取同一份（包 SHA-256 `0120589a…222fe`，图标 SHA-256 `c098d3fc…69cbf8`，都核对）。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 设计稿用 Dart 重写：调色板 `lib/palette.dart` 由 `reference/bench.css` 一次性生成（56 个颜色字段，浅 / 深两套），字体用同一份 `assets/fonts/BenchSans-*.ttf`（`pubspec.yaml` 声明，构建时拷入，不在 `impl/flutter` 里再放一份），家族 `Bench Sans`；窗口客户区 1280 × 800，不可缩放（runner 的 `win32_window.cpp` 去掉 `WS_THICKFRAME` 与最大化键，用 `AdjustWindowRectExForDpi` 按客户区算外框）。位置与尺寸用显式 `SizedBox` / `Padding`，文字用 `ts()` 帮助函数按「行高 / 字号」设 `height` 并均分行距（`TextHeightBehavior`） | Flutter 没有 CSS；固定几何用显式尺寸最接近设计稿 | 保真度测的是 Impeller 的文字排版、抗锯齿与圆角绘制对设计稿的还原 |
| 2 | 表体：主实现 = `ListView.builder`（`itemExtent: 32`，官方推荐的长列表写法，只为可见行建 widget）；对照组 = `SingleChildScrollView` + `Column`（`--table-mode full`，每一行都建 widget）。数据（`RowData`）全在 Dart 里 | 官方推荐写法；整表对照与 KUI 的「普通 DOM」同类，量化「不写懒加载」的代价 | `update-full`、`table10k` 的第二组用对照组 |
| 3 | **更新路径**：主表走官方平台通道（`bench/host` `MethodChannel`）：runner 里读 stdin 的后台线程读到命令（`recv_qpc`，线程里取 QPC）→ `PostMessage`（`WM_APP+1`）回平台线程 → `FlutterWindow` 在平台线程用 `InvokeMethod("update", {seq, recv})` → Dart `setMethodCallHandler` → 改前 1000 行 `RowData` 的值，翻转更新标记，`BenchModel.notifyListeners()`（`ListenableBuilder` 重建）→ 打印 `start` / `done`。**为什么要 `PostMessage`**：Windows 引擎默认让 Dart UI isolate 跑在独立线程（`UIThreadPolicy::Default`），向消息信使发调用必须在平台线程，从后台线程直接调会撞锁；回平台线程是官方推荐的写法。**另一条对照路径** `--update-path dart`：Dart 自己用 `dart:io` 读 stdin（`stdin.listen`），不经平台通道。**不是同一口径**，单列（`update-eval`，口径标签「更新路径对照：Dart 自己读 stdin（dart:io，不经平台通道）」） | 「后台线程 → UI 线程」在 Flutter 里就是原生宿主 → 平台通道 → Dart；Dart 读 stdin 是只有纯 Dart 才有的另一种常见做法 | 主表 `recv → start` 约 0.09 ms；对照路径省一跳，但发命令 → 收到更长（0.335 ms），原因没有查 |
| 4 | **`dump` 从界面读的同一批 Dart 对象**（`ListView.builder` 的数据源 `RowData`）按契约格式化，不是另存一份数组；`check-data flutter` 的初始与更新 1 次后两个哈希都与黄金摘要一致 | 契约 §4.5：dump 必须是界面里的数据 | 无 |
| 5 | **设置屏主实现用官方 Material 3 控件**（`TextField`、`DropdownMenu`、`Switch`、`Slider`、`FilledButton` / `.tonal`），位置与宽度按设计稿给；邮箱不合格用设计稿的提示条。控件外观是 Material 3 的（开关 52 × 32、滑块轨道缩进半个滑块直径、输入框高度由内部 padding 定） | 用户用 Flutter 的真实做法是用官方控件 | 保真度里设置屏的色块多数找不到（6/16）：这是**官方控件与设计稿不同**，不是还原失败 |
| 6 | **对照组 `--skin design`**：同样五个 Material 控件，用 `ThemeData` 的组件主题（`InputDecorationTheme`、`SliderThemeData`、`FilledButtonThemeData`、`DropdownMenuThemeData`）改成设计稿外观，**开关手画**（`DesignSwitch`，约 40 行）。踩到的限制：① M3 `Switch` 固定 52 × 32，不能主题成 44 × 24；② `filledButtonTheme` 同时作用于 `FilledButton` 与 `.tonal`，要逐个按钮 `styleFrom` 给色；③ `InputDecoration.constraints` 与 `contentPadding` 压不出 36 px 的高，要 `TextField(expands: true, maxLines: null)` 放进 `SizedBox(height: 36)`；④ 邮箱不合格的填充色要 `WidgetStateColor.resolveWith`；⑤ 滑块轨道总要缩进滑块半径，贴不上设计稿。结果见 `fidelity-skin`：16/16 色块，13 个边误差 ≤ 1 px，最大 9 px（滑块轨道）| 回答「Flutter 能不能还原这份设计稿」：基本能，但开关要手画、滑块与输入框高度要绕开官方行为 | 结果单列，标明不是主实现 |
| 7 | 后备取图 `shot PATH`：命令经平台通道到 Dart，对根 `RepaintBoundary` 调 `toImage()` 写 PNG，harness 标 `capture=devtools`（口径是「框架自己渲染的窗口内容」，不含窗口边框） | 桌面不在合成时的后备；见 §6.9 | 与屏幕截图口径可能有亚像素差，不冒充屏幕截图口径 |
| 8 | **`--probe-layout 1`**（`table10k` 用）：Flutter 没有「只排版」的公开入口；用首帧的 `scheduleFrameCallback`（t0）到首个持久帧回调（`drawFrame` 结束，t1）的 QPC 差，并读内部 `ScrollController.position.maxScrollExtent` 与视口高算出 `scrollHeight`（应为 10 000 × 32 = 320 000）。**口径与 KUI、Slint、Avalonia 都不同**：含构建 widget 与布局，不含光栅化 | 契约里「首次整页布局」在 KUI 是同步排一次版；这里没有等价入口 | 只在 Flutter 内部两种写法之间可比 |
| 9 | 日志流：`Timer.periodic`（50 ms）在 UI isolate 里向 `List<LogRow>` 追加，超过上限 `removeAt(0)`，`notifyListeners()`；每次追加后在 post-frame 回调里 `ScrollController.jumpTo(maxScrollExtent)`。预载 1000 行在 `ready` 之前同步放进列表 | 官方写法 | 日志流 CPU 在已测框架里偏高（见结果）；试过去掉 `jumpTo` 对照，CPU 不变，所以不是它，没有再往下拆 |
| 10 | 滚动条：参考实现表体有 15 px 的经典滚动条（表体宽 997），Flutter 桌面的滚动条是悬浮的，表体宽 1012。没有为了贴参考去缩窄列表 | Flutter 默认行为 | 仪表盘与日志的表体 / 选中行宽度各有 15 px 的边误差，与 Slint、Avalonia 同 |
| 11 | **QPC 与计时**：Dart 用 `dart:ffi` 调 `QueryPerformanceCounter`（`package:ffi` 的 `calloc<Int64>`），与 harness 同一时钟；runner 在 `main()` 开头取 `start`，创建引擎后取 `init`，窗口创建后取 `window`，作为 `--bench-q-start/-init/-window` 入口参数传给 Dart；`loaded` = Dart `main()` 入口，`built` = 首帧 `drawFrame` 结束（持久帧回调），`ready` = 首个 post-frame 回调。**注意 `ready` 是 Dart 侧就绪，不是屏幕上出现**：本机上 ready 约 253 ms，而窗口出现约 1072 ms，差的约 0.8 s 在引擎光栅线程首次出画，没有拆开 | 契约要求这些时间点；Flutter 没有「首帧已上屏」的回调 | 比启动看「启动 → 窗口出现」，不要拿 ready 与别家比 |
| 12 | **渲染器**：Release 里只有 **Impeller（OpenGLESSDF，经 ANGLE）**，启动日志 `Using the Impeller rendering backend (OpenGLESSDF)`；用 `FLUTTER_ENGINE_SWITCH_1=enable-impeller=false` 与 `enable-software-rendering=true` 试过，Release 都忽略，**无法换成 Skia 或软件渲染做对照**（`harness/flutter_renderer_probe.py`，`results/raw/flutter/<日期>/renderer-probe.json`）。进程加载的图形模块：`d3d11`、`d3dcompiler_47`、`dcomp`、`dwrite`、`dxgi`、`opengl32`、显卡驱动 D3D11 用户态、`directmanipulation`、`uiautomationcore` | 用户拿到的是默认配置 | 主测量全部用默认配置 |
| 13 | **单进程**：进程树就是 `bench.exe`，没有子进程（没有 GPU 进程、没有渲染进程）；61 个线程 | — | 进程数 1 |
| 14 | 更新 1000 格 / 滚动等屏幕类指标：本轮桌面画面不在合成（会话没有稳定合成桌面，每个指标累计等待后放弃），空着，理由与做法同 §7.2 末；`update-cost`、内存、CPU、`size`、`startup` 的程序内各段不依赖屏幕。测量命令用 `--desktop-wait 0 --no-desktop-ok` | §6.9 | 无数据的项不拿后备口径冒充 |
| 15 | **分发体积**：官方 `flutter build windows --release` 的 Release 目录整个目录发：26.9 MiB、14 个文件（`flutter_windows.dll` 20.3、`data/app.so` 5.2、`icudtl.dat` 0.8、`bench.exe` 0.1），没有 `*.pdb`，没有可选插件，所以默认目录与精简目录相同；zip 11.2 MiB。`bench.exe` 动态链接 VC++ 运行库（字符串搜索到 `VCRUNTIME140.dll`、`MSVCP140.dll`、`VCRUNTIME140_1.dll`，没用 `dumpbin`），用户机上要有 VC++ 可再发行组件；`flutter_windows.dll` 里搜不到。Flutter 没有官方单文件 exe 打包 | SPEC §6.1 | 只测了这一种发布方式 |
| 16 | **整表 1 万行的 `update-plain10k`**：命令到达时 UI 线程还在忙首帧，`recv → start` 826 ms（KUI 普通 DOM 1 万行 959 ms，同一现象），不是改数据慢（改数据 0.14 ms） | 契约里没有「等首帧结束再发命令」的同步点，对照组故意不加 | 只当「整表写法在更新时 UI 线程被首帧占住」的证据，不当更新耗时 |
| 17 | 许可证：框架与引擎 BSD-3-Clause；pub.dev 包各自许可证不同，本轮只用了 `material_ui`、`ffi`（均为 Flutter 团队维护） | — | 无 |
| 18 | 能力项实测用的构建在 `.cache/build/flutter-cap/`（Debug，带临时 `debugPrint` 探针），日志流 CPU 的排查实验改的是构建目录里的临时拷贝，**都不是测量用的 exe**，不进仓库 | — | 无 |

- 日志流 CPU 排查：原版 14.67%（3 次 14.99 / 14.67 / 13.22）；去掉 `jumpTo` 的临时构建 13.74%（15.2 / 13.74 / 13.12）；相当于噪声范围内，不是它。
- 热重载与官方 MCP 的实测方法与结果在 `results/compare-kui-3.62.1-vs-flutter-3.50.4.zh-CN.md` 的「能力项」一节；用的是 Debug 构建的临时拷贝与一个 Python 写的最小 MCP 客户端（不进仓库）。
- 官方模板被动过的地方：`windows/runner/main.cpp`（QPC、参数、stdin 线程与退出打点）、`flutter_window.cpp/.h`（平台通道与 `PostMessage` 转发）、`win32_window.cpp`（客户区尺寸、不可缩放）、`CMakeLists.txt`（加 `bench_host.cpp` 与 `/utf-8`）；新增 `bench_host.h/.cpp`。其余 runner 文件原样。
- **第二十轮补记（2026-12-24，控制台）**：Flutter（Impeller / ANGLE）窗口在控制台屏幕上是白的，Release 不能换渲染器，没有变体可测，截屏类指标仍无数据（失败的 startup 与可见性探测留在 `results/raw/flutter/2026-12-24-console/`）；以后在远程条件下补。

### 7.8 Wails 3.1.0（`impl/wails/` + 共用前端 `impl/web/`；2026-12-23）

壳（Go、资源服务器中间件、桥接脚本）在 `impl/wails/`；页面是 `impl/web/`，与 Electron、Tauri 同一份，**没有改动**（`bench.css` 逐字节等于参考实现，构建脚本核对）。**版本选择**：Wails 现有 v2（2.17.1）与 v3（3.1.0，README 标 Stable），本轮用 v3：官方文档（getting-started）面向 v3，CLI 是 `wails3`，v2 不测，只在能力项里提。模板是官方 `wails3 init -n bench -t vanilla -mod bench -skipgomodtidy`；版本由 `go.mod` / `go.sum` 固定（`wails/v3 v3.1.0`）；Go 1.26.12（官方 zip，SHA-256 与 `go.dev/dl/?mode=json` 核对，`harness/go_toolchain.py` 装到数据盘，只在进程内设 `GOROOT` / `GOPATH` / `GOMODCACHE` / `GOCACHE` / `GOTMPDIR` / `GOBIN` / `GOENV` / `GOTOOLCHAIN=local` / `GOTELEMETRY=off` 与 `APPDATA` / `LOCALAPPDATA` / `USERPROFILE`）；本机 WebView2 运行时 159.0.4402.72。打包 `wails3 build`（模板 Taskfile 的 Release：`-tags production -trimpath -ldflags="-w -s -H windowsgui"`），安装包 `wails3 package`（NSIS，不签名）。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 页面用 `impl/web/`：不改，**也不经模板的 Vite**。模板的 `frontend/` 整个换成 `package.json`（`build` 脚本是 `node build.mjs`，无依赖，`package-lock.json` 是空锁）+ `build.mjs`：把构建脚本放进 `frontend/web_src/` 的 `web/` 与 `assets/fonts/`（并列，`bench.css` 用 `../assets/fonts/`）原样拷到 `frontend/dist/`，再写一个最小 `index.html` 当资源根标记（官方 `AssetFileServerFS` 靠它定位嵌入目录的根）；Go 用 `//go:embed all:frontend/dist` 嵌进 exe。模板的 `greetservice.go`、`README.md` 去掉 | 页面是静态 HTML，不需要打包器；Vite 会改页面与路径，违背「同一份页面」 | 保真度测的就是 WebView2（Chromium 159）对同一份 HTML/CSS 的排版 |
| 2 | 表体：主实现 = 1 万个真实 `div.row`（`table=full`），另有手写窗口化对照组（`--table-mode virtual`） | 同 §7.4 第 2 条 | 同 Tauri：KUI 的 `update-full` / `table10k` / `*-plain10k` 在这里没有对应项（`bench.py` 的 `not_applicable()`） |
| 3 | **更新路径**（测的是「Go → 事件系统 → 页面 JS 改 DOM」）：stdin 的 goroutine 读到命令（`recv`，goroutine 里取 QPC）→ `app.Event.Emit("bench:update", seq)` → 页面 `Events.On` 回调 → `host.js` → `bench.update(seq)` 改 1000 个格子 → `Call.ByName("main.BenchService.Updated")` 把 `start` / `done` 报回 Go 打印。**选事件系统的理由**：官方 v3 的 Go → 前端路径就是事件（`features/events`）；官方没有像 Tauri `Channel` 那样专为流式设计的接口（`guides/streams` 是 HTTP 流，用来传大数据，不是推 seq）。**对照组** `--update-path eval`（`update-eval` 指标）：Go 用 `window.ExecJS` 执行 `window.__benchEval(seq)`，不经事件系统，**不是同一口径** | 「原生侧」是 Go 进程，经事件系统投递 | `recv → start` 含投递，也含时钟标定误差（下一条） |
| 4 | **时钟**：`now()` 必须是 QPC 原始计数，页面里只有 `performance.now()`。资源服务器的**中间件**（官方扩展点 `AssetOptions.Middleware`）实现 `/bench/clock`（返回 QPC 与频率），桥接脚本在页面载入前用**同步 XMLHttpRequest** 请求 8 次，取往返最短的一次：`offset = qpc − 往返中点的 performance.now() × 频率`。`BENCH clock rtt_us=` 报最短往返 | 契约要求所有时刻是同一时钟 | 与 Tauri 同一方法、同一量级的误差（约 ±最短往返的一半）；`done − start` 基本抵消。标定给启动加几毫秒 |
| 5 | **桥接脚本注入**：页面不改，所以资源服务器中间件在 HTML 响应的 `<head>` 里注入 `<script src="/bench/host_init.js">` 与 `<script type="module" src="/wails/runtime.js">`（官方运行时，页面 → Go 的 `Call` 与事件都用它）。桥接脚本用 `import("/wails/runtime.js")` 取同一个模块实例；`window.benchHost` 的 `ready` / `updated` / `onDump` 在运行时就绪前排队 | 与 Electron 的 preload、Tauri 的 `initialization_script` 同位 | 无 |
| 6 | **ready 的投递延迟**：页面在 `host.js` 末尾调 `ready(t)` → `Call.ByName("main.BenchService.Ready")` → Go 打 `BENCH ready`。`ready=` / `built=` 填页面自报的 `t`；另加 `gorecv=`（Go 收到的 QPC）。**实测 `built → gorecv` 约 2.4 ms**：Wails 的 `Call` 是页面向资源服务器发的 HTTP 请求，不等首次整页排版（与 Tauri 的 invoke 排在 1 万行首排之后、约 520 ms 不同）。`harness/measure.py` 的 `appReadyIpcMs` 同时认 `rustrecv` 与 `gorecv` | §5：`ready` 是「内容全部交给界面之后」 | 「启动 → 收到 ready」与页面自报时刻基本一致，不需要像 Tauri 那样带说明 |
| 7 | **stdin**：goroutine 里 `ReadString('\n')`，读到立刻取 QPC。goroutine 在 `Ready` 收到后才启动（命令在管道里排队，不会丢）。`BENCH exit` 在 `app.Run()` 返回后打 | 契约：不阻塞 UI 线程 | 与 Tauri 相同：`ready` 之前发的命令要等 ready 之后才处理（harness 总是先等 ready 行） |
| 8 | **窗口**：`app.Window.NewWithOptions`：`Width` / `Height` 在 Wails 里是**窗口外框尺寸**，所以写 `1280 + 16`、`800 + 39`（96 DPI 下标准边框与标题栏，实测）；`DisableResize: true`、`MaximiseButtonState: ButtonDisabled`、标题 `Bench`、无菜单栏。实测客户区 1280 × 800（`GetClientRect`） | 与其他框架同一客户区与标题 | 外框常数只对 96 DPI 成立（本机 100% 缩放）；别的缩放比例下客户区会不同，本轮未覆盖 |
| 9 | **窗口出现时机**：Wails 在页面首次 `NavigationCompleted` 之前不显示窗口（官方的首次绘制规避：`Hide()` 再 `Show()`，源码 `webview_window_windows.go`）。仪表盘窗口在约 1240～1285 ms 才可见，晚于 ready 行（约 500 ms，1 万行还在首次排版）；设置屏窗口与 ready 同时（约 490 ms）。逐毫秒窗口枚举探针实测（只看窗口可见性，不动被测程序） | 官方行为，没有改 | `windowMs`（窗口出现）不能与 Tauri 的「空白窗口 58 ms」或 KUI 直接比，只能与 `readyLineMs` 一起读 |
| 10 | **用户数据目录**：`Windows.WebviewUserDataPath = <BENCH_DATA_DIR>/wails`（`application.Options.Windows`），跨轮保留；默认在 `%APPDATA%\<exe 名>`（系统盘，没有空间） | 同 Electron 第 8 条 | 第一轮之后 WebView2 缓存是热的 |
| 11 | **渲染**：v3 默认 HWND 托管 WebView2（`WebView2CompositionHosting` 与 `UseVisualHosting` 都是 `false`），用默认值测；没有试过 `CompositionHosting` | 任务要求用默认值测 | 无 |
| 12 | 后备取图：`--bench-cdp 1` 经 `Windows.AdditionalBrowserArgs = ["--remote-debugging-port=9343"]`（官方选项）打开 WebView2 的 CDP，harness 经 `Page.captureScreenshot` 取图，标 `capture=devtools`。端口 9343（Electron 9341、Tauri 9342） | 桌面不在合成时的后备 | 取的是页面视口（1280 × 800 CSS 像素），不含窗口边框；不能冒充屏幕截图口径 |
| 13 | **分发体积**：exe 单文件，前端与字体嵌在里面（9.81 MiB，`-ldflags "-w -s"`、`-trimpath`），没有 DLL（Wails 在 Windows 上是纯 Go，WebView2 经 COM 调用，没有 cgo）。默认目录与精简目录相同。zip 3.94 MiB。官方安装包 NSIS（`wails3 package`）5.65 MiB，内含 WebView2 bootstrapper（运行时缺失时安装），没有 MSI。**WebView2 运行时不计入**，依赖系统已装的 | §6.1 | 体积表单列这几项 |
| 14 | **NSIS 的取得**：`wails3 package` 需要本机有 `makensis`。官方文档没有给 Windows 下载包的哈希；`harness/go_toolchain.py` 从 SourceForge 的官方发布页下载 `nsis-3.11.zip`，**SHA-256 是本轮下载后自己算的**（写在脚本里以便复现核对），解压到数据盘、只在进程内加进 `PATH` | 数据盘安装、不写注册表 | 只影响安装包一项；打包失败不影响 exe |
| 15 | **模板二进制不进仓库**：`build/appicon.png`、`build/windows/icon.ico` 由 `wails3 init` 取官方同一份，构建脚本核对固定的 SHA-256（`WAILS_TEMPLATE_BINARIES`），不符就失败；`go.mod` 的 `go mod tidy` 结果若与入库的不同会告警 | 照 W14b | 无 |
| 16 | **多进程**：进程树 = 宿主 `bench.exe` + `msedgewebview2.exe` 浏览器进程 + crashpad、GPU、网络（utility）、存储（utility）、渲染，**共 7 个**，全是宿主的后代（`psutil` 递归，命令行带 `--embedded-browser-webview=1 --webview-exe-name=bench.exe` 与本测评的 `--user-data-dir`）。设置屏静止时逐进程私有内存：Go 宿主 52.1 MiB、浏览器 65.5、GPU 71.3、渲染 29.9、网络 7.5、存储 11.0、crashpad 2.4；Tauri 的 Rust 宿主只有 5.6 MiB。每轮收尾只核对命令行带本测评数据目录的 `msedgewebview2.exe`，没有碰别的程序的 | §6.3 / §6.4 | 内存 / CPU 是 7 个进程求和，进程数写进结果 |
| 17 | 屏幕类指标（首帧上屏、更新上屏、滚动帧间隔）：桌面画面不在合成，空着；测量命令 `bench.py measure wails --rounds 5 --desktop-wait 0 --no-desktop-ok`；`update-cost`、内存、CPU、`size`、`startup` 的程序内各段不依赖屏幕；保真度走 CDP 后备 | §6.9 | 无数据的项不拿后备口径冒充 |
| 18 | 与官方模板的其他差别：去掉 `main.go` 里模板的 `GreetService` 与示例前端；应用名 `bench`、identifier `cc.k-ui.bench`（`wails3 init` 的 `-product*` 参数）；`go.mod` 的 `module bench` | 精简到契约所需 | 无 |
| 19 | 能力项实测用的构建在 `.cache/build/wails-dev/`（模板自带 Vite 前端，`wails3 dev`）与 `.cache/build/wails-cap/`（`-tags mcp`），**都不是测量用的 exe**，实测脚本在会话临时目录，不进仓库 | — | 无 |

- 空闲 CPU：仪表盘 1 万行静止时，渲染进程每隔一段时间有约 1 s CPU 的突发（Wails 与 Tauri 都有，其余时间是 0）；30 s 窗口里撞上一次就是约 3%，所以 Wails 的 3.49% 与 Tauri 的 0.10% 不是稳定的差别（JS 侧经 CDP 采样为空闲，没有查清突发来自 WebView2 内部哪个线程）。
- 官方模板被动过的地方：`main.go`（整体重写）、`frontend/`（整体换掉）、删 `greetservice.go` 与 `README.md`；`build/`（Taskfile、NSIS 脚本、清单）原样；`go.mod` 只多 `bench` 的包名。

### 7.9 Ultralight 2.0.0-beta.3（`impl/ultralight/` + 共用前端 `impl/web/`；2026-12-23）

自写 C++ 宿主（官方应用框架 AppCore，写法照 SDK 自带 samples 02 / 05 / 06），页面是 `impl/web/`，与 Electron、Tauri、Wails 同一份，**没有改动**（`bench.css` 逐字节等于参考实现，构建脚本核对）。**版本**：Ultralight 2.0 仍是**公测版**（官方 releases 接口只有 `2.0.0-beta.2` / `beta.3`；最后正式版 1.4.0，用户已定测 2.0），库版本 2.0.0，WebKit 615.1.18.100.1（UA 里是 Safari 16.4）。**Free 档**：60 FPS 封顶、没有 JS JIT、没有媒体播放（官方 pricing 脚注）。SDK 取自 `ul-sdk-2.0.0-beta.3-win-x64-free.7z`，SHA-256 `2f35c93c…1994`（官方 releases 接口给出，下载后核对，`harness/ultralight_sdk.py check-hash` 可再核对一次）。

**许可（带原文条款号；2026-12-23 读的网站 Terms「SDK License Agreement 2026-08」与 SDK 包内 `license/LICENSE.txt`「Free License Agreement V2」）**

1. **下载要不要注册**：**不要**。官方下载页写明可命令行取，`GET /api/v1/sdk/download?platform=windows-x64&version=2.0.0-beta.3&format=json` 返回 5 分钟有效的签名地址，不带账号、不填个人信息；下载即视为接受 SDK 许可协议（测评按 Free 档许可使用）。
2. **有没有禁止公开性能测试结果的条款**：**没有 benchmark / DeWitt 条款**（全文搜 `benchmark`、`performance test`、`publish` 无命中）。但有两处会**波及公开**的宽条款，所以对照表开头曾标「公开前须确认许可」：① Terms 1.1.6 与第 9 章：Ultralight 的保密信息「包括 Ultralight 软件、其源码，以及通过官网、下载服务或文件库提供的任何构建、文件或文档，无论是否标注」，9.1 禁止为协议目的之外使用或披露（LICENSE.txt 1.1.6 / 9.1 同）；② Terms 2.1「开发许可」不含公开展示的权利（2.3 的商业分发许可才含）。测评数据本身（我们自己程序的耗时、内存）不是 SDK 文件，但这两条是否覆盖「公开发表对其 SDK 的测量」没有法律判断，由维护者确认；维护者已于 2026-12-24 确认测量结果可以公开。
3. **Terms 4.7「不得再分发 Ultralight 软件」（库、头文件、工具）；4.9「不得作开发者平台」**：我们的做法合规——测评仓库只有 `harness/ultralight_sdk.py`（下载 + 校验脚本）与自己写的宿主源码，**没有任何 SDK 文件、二进制、SDK 自带示例页面**；SDK 解压在数据盘（`BENCH_UL_HOME`），构建产物在 `.cache/build/ultralight*`（`.gitignore`，不入库）；保真度截图是我们自己程序画的我们自己的页面。分发体积一行只写大小，不分发。注意 LICENSE.txt 的 4.7 条是「更新联系方式」，两份协议同一编号内容不同，以网站 Terms 为准引用。

**改动与记账**

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | 页面用 `impl/web/`：不改。页面放进应用目录 `assets/web/`（地址 `file:///web/<屏>.html?theme=..&rows=..&table=..`），字体放 `assets/assets/fonts/`（`bench.css` 的 `../assets/fonts/` 因此成立）。AppCore 的文件系统根默认就是 `./assets/` | 官方默认文件系统 | 无。页面的任何显示差异都留着，不改 CSS 去掩盖 |
| 2 | **`window.benchHost` 注入**：`LoadListener::OnWindowObjectReady` 里用 JavaScriptCore C API（`View::LockJSContext` → `JSObjectMake` + `JSObjectMakeFunctionWithCallback`）挂 `now`、`ready`、`onUpdate`、`updated`、`onDump`。`now()` 同步返回 QPC 原始计数（同一进程，不需要 Tauri / Wails 的时钟标定）；`onUpdate(fn)` 把页面的回调存成 `window.__benchEval`，供对照路径用 | 官方推荐的 C++ ↔ JS 绑定方式 | 无时钟标定误差 |
| 3 | 表体：主实现 = 1 万个真实 `div.row`（`table=full`），另有手写窗口化对照组（`--table-mode virtual`） | 同 §7.4 第 2 条 | KUI 的 `update-full` / `table10k` / `*-plain10k` 在这里没有对应项。另用 `--probe-layout 1` 读表体 `scrollHeight`：1 万行整表首次整页布局约 940 ms（3 轮 952 / 894 / 940），窗口化 9 ms，`scrollHeight` 都是 320000 |
| 4 | **更新路径（主实现，C++ DOM 接口）**：stdin 线程读到命令（`recv`，线程里取 QPC）→ `App::PostTask`（官方线程安全入口；Ultralight 的 API 只能在主线程调，PostTask 把闭包投到 AppCore 主循环）→ 主线程用 2.0 的 `dom::Element::textContent` 赋值改**事先缓存好**的 1000 个 `.c-value` 格子、在 `body` 上 `classList.toggle("upd-odd")` 切标记类名（与页面脚本 `bench.update` 同一做法） → 打 `BENCH update seq= recv= start= done=`。`start` = 闭包开始、`done` = 全部改完。缓存在就绪时用 `querySelectorAll` 一次取好（不计入更新） | 任务要求主实现走 2.0 的 C++ DOM 接口 | 测的是「C++ 经 DOM 接口逐格改 1000 个真实 DOM 节点」，改完到帧上屏的代价另见 `update-cost` |
| 5 | **更新路径（对照，不同口径）**：`--update-path eval`：同样的 PostTask，主线程 `View::EvaluateScript("window.__benchEval(seq)")` 调页面脚本 `bench.update(seq)`，页面脚本改格子并回 `benchHost.updated`。表里写作「更新路径对照」 | 任务要求单列 | 多一次 C++ → JS 调用与脚本里的 DOM 写入 |
| 6 | **主线程**：AppCore 的主循环在 `App::Run()`；`BENCH ready`、`update` 都是主线程上的 QPC；stdin 线程只打 `recv` 并投递，不碰任何 Ultralight 对象 | 契约：不阻塞 UI 线程 | 与其他 C++ 宿主同 |
| 7 | **窗口**：`Window::Create(monitor, 1280, 800, false, WindowFlags::Titled \| WindowFlags::Hidden)`（不可改大小：不带 Resizable）、标题 `Bench`，`AddPanel` 铺满，页面就绪（`ShowWhenReady`）后显示。`BENCH client` 实测客户区 **1280 × 800**（`--probe-layout` 同时打印）。AppCore 的窗口按设备无关单位，本机缩放 100%，所以逻辑 1280 × 800 = 像素 1280 × 800 | 同一客户区 | 无 |
| 7a | **渲染器**：默认 AppCore 的 GPU 渲染器（Windows 上 D3D11，`BENCH backend gpu`），主表一律默认。附组（`harness/ultralight_renderer_probe.py`，不进主表）：`--cpu-renderer 1` = `Settings::force_cpu_renderer`，`BENCH backend cpu` | 任务要求默认配置测 | 见对照文件的「另组」 |
| 7b | **Free 档 60 FPS 封顶**：页面 `requestAnimationFrame` 计数实测 GPU 渲染器 57.0 / 59.6 fps、CPU 渲染器 60.4 fps（本机远程显示适配器刷新率 66 Hz，所以 60 是库的封顶，不是显示器）。所有「帧」类指标都要带这一条；本轮滚动帧间隔因桌面不在合成没有测 | 官方 pricing：Free 档 60 FPS cap | 帧间隔的下限是 16.7 ms |
| 8 | **后备取图**（桌面不在合成）：`shot PATH` 命令 → `Window::TakeScreenshot()` 读回窗口最近一次呈现的像素 → `Bitmap::WritePNG`，在结果里记作 `capture=devtools`（harness 里「程序自带取图」的同义项）。1 万行首帧在 `BENCH ready` 之后还要约 1.3 s 才画出来，所以取图前先轮询读回像素，等到就绪标记（#00E676 的 16×16 方块，客户区 [1244, 20]）出现才写文件，最多等 60 s（`BENCH shot ok … marker=1 waitedMs=`）。这是 Ultralight 自己 GPU 渲染路径读回的窗口客户区 1280 × 800，**不含窗口边框，也不经屏幕合成**，与 KUI 的屏幕截图口径不同；首次实现时没有等标记，仪表盘截到空白帧，只找到 1/13 色块，已修（见下「第一版保真度的错误」） | 不能拿屏幕截图口径冒充 | 保真度的几何分可比，文字抗锯齿差异含在像素差占比里 |
| 9 | **日志与缓存**：库自己的日志写死在 `%APPDATA%\<developer>\<app>\ultralight.log`（环境变量 `APPDATA` 改了也没用）。解决：`Platform::set_logger`（官方接口）装一个自己的 Logger，写到 `<BENCH_DATA_DIR>/ultralight/ultralight.log`，在 `App::Create` **之前**设置；缓存 `Config::cache_path = <BENCH_DATA_DIR>/ultralight/cache`。**仍然残留**：`App::Create` 会在 `%APPDATA%\kui-bench\ultralight\` 建一个**空目录**（没有任何文件，官方没有关闭它的选项），每次测量后由收尾步骤删掉；C 盘用户目录本轮结束时核对：没有新增 Ultralight 的文件 | 数据盘、不污染系统盘 | 缓存跨轮保留 |
| 10 | **多进程**：进程树 = 1 个进程（`bench.exe`，约 38 个线程），没有子进程（进程内库，无 GPU 进程、无渲染进程） | 实测 `psutil` 递归 | 内存、CPU 不用合计多进程 |
| 11 | 屏幕类指标（首帧上屏、更新上屏、滚动帧间隔）：桌面画面不在合成，空着；测量命令 `bench.py measure ultralight --rounds 5 --desktop-wait 0 --no-desktop-ok`；保真度走程序自带取图 | §6.9 | 无数据的项不拿后备口径冒充。附组的「首帧画出」用读回像素探针（`--probe-firstframe 1`）测，口径是「读回的窗口像素里就绪标记第一次出现」，读回本身有开销，只在附组里开 |
| 12 | **分发体积**：`bench.exe`（宿主）+ `AppCore.dll` + `Ultralight.dll` + `UltralightCore.dll` + `WebCore.dll` + `assets/`（含官方 `resources/`：证书、ICU 数据；页面；字体），16 个文件，解压后 61.0 MiB，zip 23.9 MiB；默认目录与精简目录相同。宿主是 `/MD` 构建，需要系统有 VC++ 运行库（体积里不含，与 KUI 同口径）。**不能公开分发该目录**（Terms 4.7），这一行只是大小 | 数据 | 无 |
| 13 | **JavaScript 没有 JIT**（Free 档）。本机简单循环 500 万次 41 ms；这是引擎能力，不是页面改动。页面里的 1 万行建表在这个解释器里照样跑（建内容 107 ms） | 官方 pricing 脚注 | 日志流、建表的 CPU 里含脚本解释执行 |
| 14 | 能力项实测用的构建在 `.cache/build/ultralight-cap/`（同一个 `bench.exe` 外加 SDK 的 `inspector/` 资源放进 `assets/inspector/`）；实测脚本在会话临时目录，不进仓库。`bench.exe` 额外认的命令行参数（不属于契约）：`--ul-inspector 1`（开本地检查器窗口）、`--cpu-renderer 1`、`--probe-firstframe 1`、`--probe-layout 1`；stdin 额外命令 `reload`、`ishot PATH`、`eval JS` | — | 测量用的 exe 与能力项用的是同一个，只多了资源目录 |

- **第一版保真度的错误**：第一次跑保真度时 `shot` 命令在 `BENCH ready` 之后立刻读回窗口，1 万行首帧还没画出来，仪表盘截图是纯白，harness 只找到 1/13 色块、最大边误差 32。这是**测量方法的缺陷，不是 Ultralight 的缺陷**，修成「等就绪标记出现在读回像素里再写文件」后重测，结果在汇总里；原始的错误截图没有保留。
- **仪表盘与日志屏右边界偏 15 px**（`table-body`、`row-selected`、`log-body`：参考宽 997，测得 1012）：Ultralight 的滚动条是叠加式细条、不占版面宽度，Chrome 的经典滚动条占 15 px；这是 Ultralight 对同一份 CSS 的排版结果，不改 CSS 去掩盖。KUI 的同一项是 7 px（它的滚动条槽 7 px）。
- 日志屏 `pixelDiffRatio` 9.5%：文字整体比 Chrome 靠上，把图下移 2 px 后降到 6.2%（下移 1 px 8.8%）；仪表盘 2.3%（不用移）、设置屏 0.5%。这是文字排版 / 抗锯齿差异，不进几何分。

### 7.10 Qt 6.12.1（`impl/qt/`，C++ + QML，Qt Quick / Qt Quick Controls；2026-12-23）

工程结构照 Qt Creator 21.0.1 自带的「Qt Quick Application」CMake 模板（`qt_standard_project_setup`、`qt_add_executable`、`qt_add_qml_module`、`loadFromModule`），C++ 部分是数据模型与 QML 单例。Qt 由用户用官方在线安装器装好（`BENCH_QT_ROOT`；`mingw_64` 套件、Qt Creator 21.0.1、MinGW 15.1.0、CMake 3.30.5、Ninja 1.12.1），测评**只读使用**：不运行 MaintenanceTool、不写 Qt 目录、不读账号文件；`harness/qt_toolchain.py` 只在进程内设 PATH、TEMP、APPDATA / LOCALAPPDATA / USERPROFILE（指到 `.cache/appdata/qt`）与 `CMAKE_BUILD_PARALLEL_LEVEL=4`。构建：`cmake --build --parallel 4`（Ninja）；抽查一次增量重编，同时运行的 `cc1plus.exe` 最多 3 个（不超过 4）。`windeployqt --release --qmldir impl/qt/qml` 部署，整个目录是发给用户的目录。

| # | 改动 | 原因 | 对测量的影响 |
|---|---|---|---|
| 1 | **编译器是 GCC 15.1.0（MinGW-Builds，x86_64-posix-seh），不是 MSVC**：用户装的套件是 `mingw_64`；其他框架的 C++ 部分（KUI SDK、Slint 宿主、Ultralight 宿主、Flutter runner）都是 MSVC。运行时带 MinGW 运行库（`libgcc_s_seh-1`、`libstdc++-6`、`libwinpthread-1`），不依赖 VC++ 可再发行组件 | 用户的安装 | 启动、内存、体积里编译器与运行库的影响没有拆开，也没有用 MSVC 套件重测 |
| 2 | 设计稿用 QML 重写：调色板 `qml/Pal.qml` 是**单例**，由 `tools/gen_qt_palette.py` 从 `reference/bench.css` 生成（56 个颜色，浅 / 深两套，`--check` 核对；叫 `Pal` 因为 `Palette` 与 QtQuick 自带类型重名）；字体用 `QFontDatabase::addApplicationFont` 载入同一份 `assets/fonts/BenchSans-*.ttf`（构建时拷到 exe 旁），应用字体 14 px，家族 `Bench Sans`；窗口客户区 1280 × 800 固定（`ApplicationWindow` 的最小 = 最大）；文字用自写 `Txt.qml`：定高文字框 + `Text.AlignVCenter` 表达 CSS 的半行距；颜色方案用 `QStyleHints::setColorScheme` | Qt 没有 CSS；固定几何用显式 x / y / 尺寸最接近契约 | 无 |
| 3 | 表体：主实现 = `ListView`（`delegate: TableRow {}`，Qt 的长列表官方写法，只为可见行建委托并复用）；对照组 = `Flickable` + `Column` + `Repeater`（`--table-mode full`，每行都建委托，委托里 2 个 `Rectangle` + 6 个 `Text`）。数据在 C++：`TableModel : QAbstractListModel`（6 个角色） | 官方推荐写法；整表对照量化「不做懒创建」的代价 | `update-full`、`table10k` 的第二组、`update-plain10k` 用对照组；1 万行整表约 2.6 GiB、首帧约 8.9 s，能跑完但很重 |
| 4 | **更新路径**：stdin 后台线程（`std::thread` + `ReadFile`）读到命令（`recv`，线程内取 QPC）→ `QMetaObject::invokeMethod(bench, lambda, Qt::QueuedConnection)` 回 GUI 线程（`start` = lambda 开头）→ 改 `TableModel` 前 1000 行的值、**发一次批量 `dataChanged`**（只带 `ValueRole`）、翻转 `updateOdd`（界面里的标记方块与此绑定）→ `done` = 改数据并发出信号之后。**`done` 在场景图同步与渲染之前**，所以「改完 → 屏幕上看到」包含 Qt Quick 下一次同步、渲染线程渲一帧与 present | 契约：不阻塞 UI 线程、`done` 是「数据与界面状态已更新」 | 程序内各段（0.4～0.6 ms）与上屏数（约 31 ms）的差都在这一帧里，不是改数据慢 |
| 5 | **更新路径（对照，不同口径）**：`--update-path cell`：同样经 `QueuedConnection`，但**每个格子一次 `dataChanged`**（不批量），模拟逐格 `setData` 的写法。表里写作「更新路径对照」 | 任务要求单列 | 发命令 → 改完 0.644 ms（批量 0.57）、发命令 → 上屏 30.89 ms（批量 30.78），几乎没有差别（推断：1000 次 `dataChanged` 在同一次事件循环里，随后只有一次场景图同步） |
| 6 | **启动打点**：`init` = `QGuiApplication` 与字体就绪后；`window` = `QQmlApplicationEngine` 构造后；`loaded` = `loadFromModule` 返回；`built` = 首个 `beforeRendering`（场景图要开始渲染）；`ready` = 首个 `frameSwapped`（**已经 present 过一次**）。`ready` 靠 `visible: false` + 接好信号后 `window->show()`，否则简单的屏会在连接前就出完第一帧（修过一个竞态：`BENCH ready` 不出现） | 契约要求这些时间点；Qt 有「帧已交换」的信号，所以 ready 比 KUI / Flutter 的更接近屏幕 | `ready` 与「屏幕上出现首帧标记」只差一次合成，与 KUI 的 `ready`（页面载入后）口径不同，不直接比 |
| 7 | **`--probe-layout 1`**（`table10k` 用）：Qt 没有「只排版」的公开入口；起点 `tWindow`，终点 = 首个 `frameSwapped`，`scrollHeight` 读 QML 里名为 `tableView` 的探针对象的 `contentHeight`（应为 10 000 × 32 = 320 000，实测是）。**口径与 KUI、Slint、Avalonia、Flutter 都不同**：含建委托、布局、场景图同步与首次提交 | 契约里「首次整页布局」在 KUI 是同步排一次版；这里没有等价入口 | 只在 Qt 内部两种写法之间可比 |
| 8 | 后备取图 `shot PATH`：命令到 GUI 线程，`QQuickWindow::grabWindow()` 写 PNG，harness 标 `capture=devtools`（口径：框架自己渲染的窗口内容，不含窗口边框） | 桌面不在合成时的后备；这轮只用于 `fidelity-plain10k`、`fidelity-skin`，**主保真度用屏幕截图** | 与屏幕截图口径可能有亚像素差，不冒充 |
| 9 | **设置屏主实现用平台默认样式的官方控件**：Windows 10 上默认样式是 **Windows**（原生外观，不能定制；回退链 Fusion，且依赖 `QtQuick.Effects`），`TextField`、`ComboBox`、`Switch`、`Slider`、`Button` 只给位置与宽度；邮箱不合格用设计稿的提示条（面板整体矮 34 px）。控件外观与设计稿不同（输入框内边距、开关与滑块尺寸、按钮形状） | 用户用 Qt 的真实做法是用官方控件 | 保真度里设置屏的色块只找到 6/16：这是**官方控件与设计稿不同**，不是还原失败 |
| 10 | **对照组 `--skin design`**：`QQuickStyle::setStyle("Basic")`，按官方「自定义控件」写法覆盖 `background` / `contentItem` / `indicator` / `handle`（`DesignControls.qml`，107 行）。踩到的限制：① Windows 样式不能自定义（官方文档要求换用 Basic / Fusion 等样式）；② `clip: true` 只裁矩形，圆角容器的裁切只能给表头 / 日志头逐角设半径（`topLeftRadius` / `topRightRadius`），**下边的圆角不被裁**（表体矩形是直角，没有量化角上的差）；③ 文字行高没有「半行距」概念，要用 `Txt` 定高 + 垂直居中 | 量化「把官方控件改成设计稿」的代价 | 保真度 16/16、最大边误差 1 px，像素差 0.50 / 0.66% |
| 11 | **滚动条**：`ListView` / `Flickable` 挂 `ScrollBar.vertical: ScrollBar {}`（默认样式），列宽仍 1012，没有为贴参考缩窄；参考表体有 15 px 的经典滚动条（宽 997） | 默认行为 | 仪表盘与日志的表体 / 选中行有 2 px 的边误差（测得 995），不改写法去掩盖，没有深查原因 |
| 12 | **日志流**：`QTimer`（50 ms）在 GUI 线程向 `LogModel : QAbstractListModel` 末尾插入一行，超过上限从头部删，`ListView.positionViewAtEnd()`；预载 1000 行在 `ready` 之前放进模型 | 官方写法 | 到上限后 CPU 1.35%（低于 KUI），从空开始 3.07%（高于 KUI） |
| 13 | **缓存重定向**：Qt Quick 默认把 RHI 管线缓存写到 `%LOCALAPPDATA%\<应用名>\cache\`（C 盘）；`main()` 里用官方环境变量 `QSG_RHI_PIPELINE_CACHE_LOAD` / `QSG_RHI_PIPELINE_CACHE_SAVE` 指到 `BENCH_DATA_DIR`。`QStandardPaths` **不读** `LOCALAPPDATA` 环境变量，所以只改环境变量没用。**仍然残留**：着色器缓存 `qtshadercache-*`（OpenGL 后端用，对照组 `QSG_RHI_BACKEND=opengl` 才会写，写在 `%LOCALAPPDATA%\bench\cache`，是我们自己建的目录，收尾时删除）与显卡驱动自己的 `DXCache`（已指到 `.cache/appdata/qt/userprofile`） | 本机 C 盘空间紧 | 缓存冷热对内存没有影响（清缓存后复测与有缓存时相同） |
| 14 | **单进程**：进程树就是 `bench.exe`，没有子进程（没有 GPU 进程与渲染进程）；渲染循环是线程化的（`QSG_INFO`：`threaded render loop`） | 实测 `psutil` 递归 | 进程数 1 |
| 15 | **渲染器**：默认 RHI + Direct3D 11（`BENCH backend api=d3d11`，适配器是独立显卡）；附组（`harness/qt_renderer_probe.py`，不进主表）：`QSG_RHI_BACKEND=opengl` / `d3d12`、`QT_QUICK_BACKEND=software`，各 5 轮量启动与内存，结果 `results/raw/qt/2026-12-23/renderer-compare.json` | 主测量用默认配置；对照说明渲染后端的影响 | 软件渲染内存只有 34～36 MiB、启动更快，但**只测了启动与内存**，没测更新与滚动 |
| 16 | **分发体积**：`windeployqt --release --qmldir` 的默认目录 132.0 MiB、1415 个文件（zip 47.9 MiB），含 6 套 Quick Controls 样式、7.7 MiB 翻译、`opengl32sw.dll`（20 MB）、`dxcompiler.dll`（20 MB）、`qmltooling` 调试插件（**Release 部署里就带着**，应用没有 `QT_QML_DEBUG` 时不会开）、MinGW 运行库。精简目录（`harness/frameworks.py` 里 `exclude` 列表逐项写明）：去掉 `*.pdb`、翻译、软件 OpenGL、DXC、`qmltooling`、`tls` / `networkinformation` / `generic` / `iconengines` / `imageformats` 插件、`Qt6Svg`、`Qt6Quick3DUtils`、`Qt6QuickShapes`、`Qt6QuickLayouts`、Imagine / Material / Universal / FluentWinUI3 四套样式与一批用不到的 QML 模块，**保留** Windows、Fusion（Windows 样式的回退）、Basic、`QtQuick.Effects`、`Qt6Network`、`QmlWorkerScript`（去掉会 0xC0000135 缺 DLL，逐项二分试出来的），61.9 MiB、275 个文件，zip 22.2 MiB，三个屏都核对过能启动。`bench.exe` 本身 2.7 MiB | SPEC §6.1 | 默认目录与精简目录相差一倍多；精简靠逐项试错，官方没有「最小目录」工具 |
| 17 | **内存读数与输入法有关**：同一个 exe，会话里搜狗输入法被加载进进程（进程多载 `sgim_gd_trad_conv.bin` 等共 42 个模块，另有 `qt6opengl`）时，空闲设置屏私有提交约 123 MiB；没有加载时约 88 MiB（137 个模块）。正式两遍测量与最终复测都是 88 MiB；中间一段时间（渲染器附组第一次运行与几次复测）是 123 MiB。输入法状态没有写进测量脚本，**别的框架的内存读数同样可能受它影响**，没有逐项核对 | 排查「第一遍 87.6、中途 123、第二遍又 88」的差异 | 表里用 88 MiB 那一档；差 35 MiB 的原因**只确认了进程多载的模块不同，没有逐个模块量过** |
| 17a | **第十九轮查明并统一条件**（§6.3）：多载的是搜狗的 `sogoupy.ime`、`sogoutsf.ime` 与约 23 个映射的词库 / 数据文件，原生程序在窗口第一次取得键盘焦点时载入；Qt 在 `--ime-mode unfocused`（不取得焦点，搜狗未载入）下重测为 89.5 / 99.0 MiB，与此前的 88.1 / 97.2 一致 | 任务卡要求在统一条件下重测 | 表里的 88 MiB 一档就是「搜狗未载入」；取得焦点后约 123～125 MiB（探测，不是正式样本） |
| 18 | **两遍测量**：第一遍（`results/raw/qt/2026-12-23-desktop-off/`、`results/qt-2026-12-23-desktop-off.zh-CN.md`）桌面不在合成，屏幕类指标为空；第二遍（`results/raw/qt/2026-12-23/`）桌面在合成，其中保真度与滚动在修好 `set_topmost`（§6.9）后补跑，`update-eval` 也是补跑的；**整表 1 万行的滚动帧间隔（`scroll-plain10k`）补跑多次仍没有屏幕观测，记跳过**。程序内各段两遍一致 | §6.9 | 无数据的项不拿后备口径冒充 |
| 19 | 能力项实测用的构建在 `.cache/build/qt-cap/`（拷贝 `impl/qt` 并加 `QT_QML_DEBUG` 编译定义），热重载与 UI Automation 的实测脚本在会话临时目录，**都不是测量用的 exe**，不进仓库；`qmlpreview` 要用 CMake 生成的 `.rsp` 里的三个 `--resource` 才能把 qrc 路径映射回磁盘文件 | — | 无 |
| 20 | 许可证：开源许可下本工程用到的模块（Core、Gui、Qml、Quick、QuickControls2、QuickTemplates2、Network、OpenGL 等）是 LGPL-3.0；Quick 3D、Quick Timeline 等模块只有 GPL 或商业（本机 `licensing.html`）。本轮没有把 Qt 的库放进测评仓库（`.gitignore` 不收 `*.dll` / `*.exe`） | 条款见对照文件的「许可证」一行 | 无 |

- `check-data qt` 的初始与更新 1 次后两个哈希都与黄金摘要一致；`dump` 来自模型里的同一批数据（`TableModel` 的行），不是另存一份数组。
- 表里没有数据的项（`scroll-plain10k`、`update-virtual` 等）的原因记在汇总表末尾的「数据来源」表里。
- **第二十轮补记（2026-12-24，控制台）**：默认 D3D11 渲染在控制台会话里首帧之后屏幕画面不再更新（`update` 缺观测、`scroll` 0 帧变化，换 D3D12、basic 渲染循环、移动窗口都一样；OpenGL 后端屏幕上白）；`startup` / `fidelity` / `table10k` 等首帧类用默认配置测到，`update` / `scroll` 类用 `QT_QUICK_BACKEND=software` 变体测（§6.9）。控制台下桌面一直在合成，update / scroll 取不到数据是这个渲染路径取不到后续帧，不是桌面不在合成。
