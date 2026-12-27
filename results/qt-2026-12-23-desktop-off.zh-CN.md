# Qt 6.12.1 测量汇总（2026-12-23-desktop-off）

[English](qt-2026-12-23-desktop-off.md) | 简体中文

由 `python harness/bench.py summary qt --date 2026-12-23-desktop-off` 从 `results/raw/qt/2026-12-23-desktop-off/` 生成；方法与局限见 `spec/SPEC.zh-CN.md` §6。表里都是中位数。

## 分发体积

| 目录 | 文件数 | 解压后 MiB | zip MiB |
|---|---:|---:|---:|
| 部署助手默认目录（含可选插件） | 1415 | 132.0 | 47.9 |
| 精简目录（整个目录，去掉 *.pdb, translations, opengl32sw.dll, dxcompiler.dll, qmltooling, tls, networkinformation, generic, iconengines, imageformats, Qt6Svg.dll, Qt6Quick3DUtils.dll, Qt6QuickShapes.dll, Qt6QuickLayouts.dll, Qt6QuickControls2Imagine*.dll, Qt6QuickControls2Material*.dll, Qt6QuickControls2Universal*.dll, Qt6QuickControls2FluentWinUI3*.dll, qml/QtQuick/Controls/Imagine, qml/QtQuick/Controls/Material, qml/QtQuick/Controls/Universal, qml/QtQuick/Controls/FluentWinUI3, qml/QtQuick/Dialogs, qml/QtQuick/LocalStorage, qml/QtQuick/Particles, qml/QtQuick/Shapes, qml/QtQuick/Timeline, qml/QtQuick/VectorImage, qml/QtQuick/tooling, qml/QtQuick/Layouts, qml/QtQml/DesignSupport, qml/QtQml/XmlListModel, qml/QML（保留 无）） | 275 | 61.9 | 22.2 |

精简目录启动核对：{"dashboard-light": "ready", "settings-light": "ready", "log-light": "ready"}

## 冷启动（文件缓存是热的）

5 轮；桌面画面不在合成。

| 指标 | 中位数 ms | 去掉第 1 轮 ms |
|---|---:|---:|
| 启动 → 窗口出现 | 258.6 | 257.2 |
| 启动 → 屏幕上出现首帧标记 | — | — |
| 启动 → 收到 BENCH ready | 441.3 | 441.2 |
| 程序 main() → 内容建好（程序内计时） | 415.2 | — |
| 　其中 启动 → main() | 26.5 | — |
| 　其中 平台初始化 | 26.0 | — |
| 　其中 创建窗口 | 4.5 | — |
| 　其中 载入页面 | 74.3 | — |
| 　其中 建内容（数据、表格、日志预载） | 294.4 | — |

## 内存（进程树合计）

| 场景 | 私有提交 MiB | 工作集 MiB | 私有工作集 MiB | 进程数 |
|---|---:|---:|---:|---:|
| idle (settings) | 87.6 | 74.1 | 25.2 | 1 |
| dashboard 10k rows | 98.0 | 80.7 | 32.3 | 1 |

## CPU（进程树 30 s 内的 CPU 时间）

| 场景 | CPU 秒 | 占一个逻辑核 % |
|---|---:|---:|
| idle (dashboard 10k) | 0.000 | 0.00 |
| log stream 50 ms | 0.531 | 1.77 |
| log stream 50 ms at cap | 0.344 | 1.15 |

对照（`results/reference/log_cost.json`，Chrome 157.0.8103.80 无头，同一页面同一写法，5 轮中位数）：逐行预载 1000 行 5032 ms；到上限后每次追加 10.2 ms（p95 14.3 ms）。只含脚本与同步排版，不是 CPU 占用，不能与上表直接比。

## 更新 1000 格的整帧 CPU 代价（不依赖屏幕截图）

5 轮；方法见 `spec/SPEC.zh-CN.md` §6.10。

| 写法 | 程序自报改 DOM ms | 更新前后进程树 CPU 秒（含随后的帧） |
|---|---:|---:|
| ListView 1 万行（主实现） | 0.40 | 0.000 |
| 整表 Repeater 1000 行 | 9.22 | 0.094 |
| 整表 Repeater 1 万行 | 9.41 | 1.047 |

## 1 万行：VirtualList 池模式与普通 DOM

5 轮；桌面画面不在合成。仪表盘 1 万行，参数见各行。

| 写法 | 解析与建 DOM ms | 首次整页布局 ms | scrollHeight | 私有提交 MiB | 工作集 MiB | 私有工作集 MiB | 撞布局护栏的轮数 | 启动 → 首帧上屏 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ListView 1 万行（主实现）（`--screen dashboard --rows 10000 --probe-layout 1`） | 303.6 | 394.5 | 320000 | 97.1 | 80.7 | 32.3 | 0/5 | — |
| 整表 Column + Repeater 1 万行（`--screen dashboard --rows 10000 --table-mode full --probe-layout 1`） | 707.6 | 9011.1 | 320000 | 2598.8 | 2430.3 | 2382.1 | 0/5 | — |

## 原生代码更新 1000 个单元格

dashboard 10k，参数 `--screen dashboard --theme light`；5 个进程 × 10 次；桌面画面不在合成（不在时只有程序内各段）。

| 段 | 中位数 ms |
|---|---:|
| 发命令 → 屏幕上看到更新标记（主指标） | — |
| 发命令 → 程序后台线程收到 | 0.059 |
| 收到 → UI 线程开始处理 | 0.063 |
| UI 线程改数据与界面 | 0.349 |
| 改完 → 屏幕上看到 | — |
| 发命令 → 改完（程序内） | 0.495 |

## 附加：1000 行整表真实控件时的同样更新

1000 行整表真实 DOM，参数 `--screen dashboard --rows 1000 --table-mode full`；5 个进程 × 10 次；桌面画面不在合成（不在时只有程序内各段）。

| 段 | 中位数 ms |
|---|---:|
| 发命令 → 屏幕上看到更新标记（主指标） | — |
| 发命令 → 程序后台线程收到 | 0.054 |
| 收到 → UI 线程开始处理 | 0.068 |
| UI 线程改数据与界面 | 9.250 |
| 改完 → 屏幕上看到 | — |
| 发命令 → 改完（程序内） | 9.501 |

## 附加：1 万行普通 DOM 时的同样更新

1 万行普通 DOM，参数 `--screen dashboard --rows 10000 --table-mode full`；5 个进程 × 10 次；桌面画面不在合成（不在时只有程序内各段）。

| 段 | 中位数 ms |
|---|---:|
| 发命令 → 屏幕上看到更新标记（主指标） | — |
| 发命令 → 程序后台线程收到 | 0.072 |
| 收到 → UI 线程开始处理 | 638.646 |
| UI 线程改数据与界面 | 13.294 |
| 改完 → 屏幕上看到 | — |
| 发命令 → 改完（程序内） | 653.267 |

## 附加：手写窗口化（只渲染视口内的行）时的同样更新

没有测：没有手写窗口化对照组

## 附加：更新路径对照（更新路径对照：逐格 setData 式（每格一次 dataChanged，不批量；同样经 QueuedConnection 回 GUI 线程），不是同一口径）

更新路径对照：逐格 setData 式（每格一次 dataChanged，不批量；同样经 QueuedConnection 回 GUI 线程），参数 `--screen dashboard --rows 10000 --update-path cell`；5 个进程 × 10 次；桌面画面不在合成（不在时只有程序内各段）。

| 段 | 中位数 ms |
|---|---:|
| 发命令 → 屏幕上看到更新标记（主指标） | — |
| 发命令 → 程序后台线程收到 | 0.070 |
| 收到 → UI 线程开始处理 | 0.039 |
| UI 线程改数据与界面 | 0.404 |
| 改完 → 屏幕上看到 | — |
| 发命令 → 改完（程序内） | 0.525 |

## 表格滚动帧间隔

没有测：桌面画面没有在合成（累计等了约 0 s 仍不稳定）或测量中途掉线，多次都不完整

## 附加：1 万行普通 DOM 的表格滚动帧间隔

没有测：桌面画面没有在合成（累计等了约 0 s 仍不稳定）或测量中途掉线，多次都不完整

## 附加：手写窗口化的表格滚动帧间隔

没有测：没有手写窗口化对照组

## 保真度（对 Chrome 参考）

取图方式：devtools；参考：157.0.8103.80。

| 用例 | 找到色块 | 边误差 ≤1 px | 最大边误差 px | 平均边误差 px | 与 Chrome 像素差 >32 的像素 % |
|---|---:|---:|---:|---:|---:|
| dashboard-light | 13/13 | 12 | 2 | 0.23 | 1.97 |
| settings-light | 6/16 | 6 | 0 | 0.00 | 1.60 |
| settings-dark | 6/16 | 6 | 0 | 0.00 | 2.95 |
| log-light | 6/6 | 5 | 2 | 0.33 | 11.65 |

边误差 > 1 px 或没找到的色块：

- dashboard-light / row-selected：参考 [244, 304, 997, 32]，测得 [244, 304, 995, 32]，边误差 2
- settings-light / input-name：参考 [269, 179, 590, 34]，测得 None
- settings-light / input-email：参考 [269, 261, 590, 34]，测得 None
- settings-light / select：参考 [269, 377, 278, 34]，测得 None
- settings-light / switch：参考 [817, 432, 42, 24]，测得 None
- settings-light / knob：参考 [841, 437, 14, 14]，测得 None
- settings-light / slider-rest：参考 [573, 514, 287, 6]，测得 None
- settings-light / slider-fill：参考 [269, 514, 286, 6]，测得 None
- settings-light / slider-thumb：参考 [555, 509, 17, 16]，测得 None
- settings-light / btn-primary：参考 [268, 546, 96, 36]，测得 None
- settings-light / btn-secondary：参考 [376, 546, 96, 36]，测得 None
- settings-dark / input-name：参考 [269, 179, 590, 34]，测得 None
- settings-dark / input-email：参考 [269, 261, 590, 34]，测得 None
- settings-dark / select：参考 [269, 377, 278, 34]，测得 None
- settings-dark / switch：参考 [816, 432, 44, 24]，测得 None
- settings-dark / knob：参考 [841, 437, 14, 14]，测得 None
- settings-dark / slider-rest：参考 [573, 514, 287, 6]，测得 None
- settings-dark / slider-fill：参考 [269, 514, 286, 6]，测得 None
- settings-dark / slider-thumb：参考 [555, 509, 17, 16]，测得 None
- settings-dark / btn-primary：参考 [268, 546, 96, 36]，测得 None
- settings-dark / btn-secondary：参考 [376, 546, 96, 36]，测得 None
- log-light / log-body：参考 [244, 116, 997, 660]，测得 [244, 116, 995, 660]，边误差 2

## 附加：1 万行普通 DOM 的保真度（仪表盘浅色）

取图方式：devtools；参考：157.0.8103.80。

| 用例 | 找到色块 | 边误差 ≤1 px | 最大边误差 px | 平均边误差 px | 与 Chrome 像素差 >32 的像素 % |
|---|---:|---:|---:|---:|---:|
| dashboard-light | 13/13 | 12 | 2 | 0.23 | 1.97 |

边误差 > 1 px 或没找到的色块：

- dashboard-light / row-selected：参考 [244, 304, 997, 32]，测得 [244, 304, 995, 32]，边误差 2

## 附加：设置屏用基本元素按设计稿画控件的保真度（对照组，不是主实现）

取图方式：devtools；参考：157.0.8103.80。

| 用例 | 找到色块 | 边误差 ≤1 px | 最大边误差 px | 平均边误差 px | 与 Chrome 像素差 >32 的像素 % |
|---|---:|---:|---:|---:|---:|
| settings-light | 16/16 | 16 | 1 | 0.12 | 0.50 |
| settings-dark | 16/16 | 16 | 1 | 0.19 | 0.66 |

## 数据来源：各项测量时桌面画面是否在合成

远程桌面会话的桌面画面时开时关（`spec/SPEC.zh-CN.md` §6.9），不在合成时屏幕截图类观测（首帧上屏、更新上屏）为空，只有程序内各段。

| 指标 | 开始时桌面在合成 | 备注 |
|---|---|---|
| size | 是 |  |
| startup | 否 |  |
| memory | 是 |  |
| cpu | 是 |  |
| update | 否 |  |
| update-full | 否 |  |
| scroll | 否 | 跳过：桌面画面没有在合成（累计等了约 0 s 仍不稳定）或测量中途掉线，多次都不完整 |
| fidelity | 是 | DevTools 取图 |
| table10k | 否 |  |
| update-plain10k | 否 |  |
| scroll-plain10k | 否 | 跳过：桌面画面没有在合成（累计等了约 0 s 仍不稳定）或测量中途掉线，多次都不完整 |
| fidelity-plain10k | 是 | DevTools 取图 |
| update-cost | 是 |  |
| memory-virtual | 是 | 跳过：没有手写窗口化对照组 |
| update-virtual | 是 | 跳过：没有手写窗口化对照组 |
| scroll-virtual | 是 | 跳过：没有手写窗口化对照组 |
| update-eval | 否 |  |
| fidelity-skin | 是 | DevTools 取图 |
