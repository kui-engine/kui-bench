# 统一补测：截屏类指标与统一输入法条件下的内存（`results/raw/<框架>/2026-12-23-screen/`）

[English](screen-remeasure-2026-12-23.md) | 简体中文

> 后续（2026-12-24，W20）：在控制台 / 本机显卡条件下补测了同一批截屏类指标，见 `results/screen-remeasure-2026-12-24-console.zh-CN.md`；两种条件（远程 66 Hz 与控制台约 74 Hz）的数字不可直接比，以控制台为准。

由 `python harness/screen_report.py --date 2026-12-23-screen` 生成。各表都是 5 轮中位数（除注明外）；原始数据与每份 JSON 里的后台状态、输入法状态都在对应目录。

## 测量条件

| 框架 | 开测前 VM 占 CPU（% 个逻辑核，原始状态） | 开测前系统 CPU % | 测完 VM 占 CPU | 桌面在合成（开测前 / 测完） |
|---|---:|---:|---:|---|
| KUI 3.62.1 | 113（VBoxSVC.exe、VirtualBoxVM.exe） | 9.8 | 103 | 是 / 是 |
| Electron 45.8.2 | 105（VBoxSVC.exe、VirtualBoxVM.exe） | 8.8 | 104 | 是 / 是 |
| Sciter.JS v6.0.5.9 | 104（VBoxSVC.exe、VirtualBoxVM.exe） | 8.1 | 104 | 是 / 是 |
| Tauri 2.13.1 | 104（VBoxSVC.exe、VirtualBoxVM.exe） | 11.0 | 104 | 是 / 是 |

## 截屏类主指标（主实现）

| 框架 | 启动 → 窗口出现 ms | 启动 → 屏幕上首帧标记 ms | 更新 1000 格：发命令 → 屏幕上看到 ms | 滚动 p50 / p95 / p99 ms | 滚动 > 25 ms 次数 | 滚动帧数（40 格轮子） |
|---|---:|---:|---:|---|---:|---:|
| KUI 3.62.1 | 661.7 | 925.0 | 16.77 | 15.31 / 31.37 / 32.91 | 9 | 34 |
| Electron 45.8.2 | 318.1 | 1122.2 | 212.20 | 16.42 / 32.53 / 41.96 | 13 | 29 |
| Sciter.JS v6.0.5.9 | 317.6 | 516.8 | 92.17 | 15.22 / 30.77 / 36.27 | 12 | 70 |
| Tauri 2.13.1 | 63.2 | 1248.0 | — | — / — / — | — | — |
| Slint 1.19.1 | — | — | — | — / — / — | — | — |
| Avalonia 12.2.2 | — | — | — | — / — / — | — | — |
| Flutter 3.50.4 | — | — | — | — / — / — | — | — |
| Wails 3.1.0 | — | — | — | — / — / — | — | — |
| Ultralight 2.0.0-beta.3 | — | — | — | — / — / — | — | — |
| Qt 6.12.1 | — | — | — | — / — / — | — | — |

† 后面是「有屏幕观测的样本数 / 总样本数」：桌面画面中途掉线，缺观测的样本没有上屏时刻，中位数只取有观测的；没有标记的项样本都完整（缺失不超过 10% 的在原始 JSON 里记数）。

## 保真度（屏幕截图口径，主实现）

| 框架 | 仪表盘浅 找到 / ≤1 px / 最大边误差 / 像素差 % | 设置浅 | 设置深 | 日志浅 |
|---|---|---|---|---|
| KUI 3.62.1（screen） | 13/13 / 11 / 7 / 0.42 | 16/16 / 16 / 0 / 0.41 | 16/16 / 16 / 0 / 0.44 | 6/6 / 5 / 7 / 6.89 |
| Electron 45.8.2（screen） | 13/13 / 13 / 0 / 0.00 | 16/16 / 16 / 0 / 0.00 | 16/16 / 16 / 0 / 0.00 | 6/6 / 6 / 0 / 6.12 |
| Sciter.JS v6.0.5.9（screen） | 13/13 / 13 / 1 / 3.28 | 16/16 / 16 / 1 / 0.88 | 16/16 / 16 / 1 / 0.95 | 6/6 / 6 / 1 / 9.02 |
| Tauri 2.13.1（devtools） | 13/13 / 13 / 0 / 0.00 | 16/16 / 16 / 1 / 0.00 | 16/16 / 16 / 1 / 0.00 | 6/6 / 6 / 0 / 6.12 |
| Slint 1.19.1（—） | — | — | — | — |
| Avalonia 12.2.2（—） | — | — | — | — |
| Flutter 3.50.4（—） | — | — | — | — |
| Wails 3.1.0（—） | — | — | — | — |
| Ultralight 2.0.0-beta.3（—） | — | — | — | — |
| Qt 6.12.1（—） | — | — | — | — |

## 对照组与附加指标

| 框架 | update-full 上屏 ms | update-plain10k 上屏 ms | scroll-plain10k p50 / p99 ms | update-virtual 上屏 ms | scroll-virtual p50 / p99 ms | update-eval 上屏 ms | table10k 首帧上屏 ms（主 / 对照） | 保真度 plain10k / skin |
|---|---:|---:|---|---:|---|---:|---|---|
| KUI 3.62.1 | 213.69 | 1380.04 | 122.25 / 137.71 | — | — | — | 901.9 / 4611.4 | dashboard-light: 13/13, ≤1px 11, 0.40% / — |
| Electron 45.8.2 | — | — | — | — | — | — | — | — / — |
| Sciter.JS v6.0.5.9 | — | — | — | — | — | — | — | — / — |
| Tauri 2.13.1 | — | — | — | — | — | — | — | — / — |
| Slint 1.19.1 | — | — | — | — | — | — | — | — / — |
| Avalonia 12.2.2 | — | — | — | — | — | — | — | — / — |
| Flutter 3.50.4 | — | — | — | — | — | — | — | — / — |
| Wails 3.1.0 | — | — | — | — | — | — | — | — / — |
| Ultralight 2.0.0-beta.3 | — | — | — | — | — | — | — | — / — |
| Qt 6.12.1 | — | — | — | — | — | — | — | — / — |

## 没有数据的项与原因

- KUI 3.62.1：`fidelity-skin` —— 没有设置屏皮肤对照组；`update-virtual`、`scroll-virtual` —— 没有手写窗口化对照组；`update-eval` —— 没有更新路径对照组
- Electron 45.8.2：`update-full`、`table10k`、`update-plain10k`、`scroll-plain10k`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Sciter.JS v6.0.5.9：`update-full`、`table10k`、`update-plain10k`、`scroll-plain10k`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Tauri 2.13.1：`update`、`scroll` —— 桌面画面没有在合成；`update-full`、`table10k`、`update-plain10k`、`scroll-plain10k`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Slint 1.19.1：`startup`、`update`、`update-full`、`table10k`、`update-plain10k`、`scroll`、`scroll-plain10k`、`fidelity`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Avalonia 12.2.2：`startup`、`update`、`update-full`、`table10k`、`update-plain10k`、`scroll`、`scroll-plain10k`、`fidelity`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Flutter 3.50.4：`startup`、`update`、`update-full`、`table10k`、`update-plain10k`、`scroll`、`scroll-plain10k`、`fidelity`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Wails 3.1.0：`startup`、`update`、`update-full`、`table10k`、`update-plain10k`、`scroll`、`scroll-plain10k`、`fidelity`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Ultralight 2.0.0-beta.3：`startup`、`update`、`update-full`、`table10k`、`update-plain10k`、`scroll`、`scroll-plain10k`、`fidelity`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到
- Qt 6.12.1：`startup`、`update`、`update-full`、`table10k`、`update-plain10k`、`scroll`、`scroll-plain10k`、`fidelity`、`fidelity-plain10k`、`fidelity-skin`、`update-virtual`、`scroll-virtual`、`update-eval` —— 没有测到

## 内存（统一输入法条件）

**条件**：搜狗输入法的文本服务（`sogoupy.ime`、`sogoutsf.ime` 与约 23 个映射的词库 / 数据文件）在原生程序（KUI、Qt、Avalonia ……）里**第一次取得键盘焦点时**才载入，载入后私有提交多约 35～40 MiB；Chromium 系（Electron 主进程、WebView2 浏览器进程）创建窗口时就载入，与焦点无关，不改系统输入法设置就没法让它们不载入。所以**统一条件取「不取得焦点」**（harness 不把前台给被测窗口，原生程序里输入法未载入；Chromium 系照样载入，表里单独标出，是它们本身带的），用 `FocusHolder` 占住并锁住前台（`--ime-mode unfocused`），桌面不在合成时没有任何窗口取得前台，等价。每个样本都核对了进程树里有没有搜狗模块与被测窗口是否前台，**主列 = 样本里搜狗模块未载入的那些（原生程序）/ 全部样本（Chromium 系，一直载入）的中位数**；「输入法载入」列 = 同一框架里搜狗模块已载入的样本（取得过焦点，用户在场时系统的前台锁常让主动抢焦点失败，这些样本多是偶然取得的）。

私有提交 MiB（进程树合计）。「旧值」是该框架此前一轮的 `memory.json`（输入法状态没有控制）。

| 框架 | 场景 | 旧值 | **统一条件** | 样本数 | 输入法载入后 | 样本数 | 搜狗是否一直载入 |
|---|---|---:|---:|---:|---:|---:|---|
| KUI 3.62.1 | idle (settings) | 120.0（2026-12-22） | **119.8** | 10 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| KUI 3.62.1 | dashboard 10k rows | 126.5（2026-12-22） | **126.5** | 10 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Electron 45.8.2 | idle (settings) | 185.4（2026-12-22） | **184.6** | 10 | — | 0 | 是（Chromium 系 / 一直载入） |
| Electron 45.8.2 | dashboard 10k rows | 493.2（2026-12-22） | **492.9** | 10 | — | 0 | 是（Chromium 系 / 一直载入） |
| Electron 45.8.2 | dashboard 10k rows (virtual window) | 191.1 | **192.9** | 10 | — | 0 | 是 |
| Sciter.JS v6.0.5.9 | idle (settings) | 83.8（2026-12-22） | **81.6** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Sciter.JS v6.0.5.9 | dashboard 10k rows | 95.5（2026-12-22） | **94.6** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Tauri 2.13.1 | idle (settings) | 185.2（2026-12-22） | **190.5** | 5 | — | 0 | 是（Chromium 系 / 一直载入） |
| Tauri 2.13.1 | dashboard 10k rows | 514.6（2026-12-22） | **510.6** | 5 | — | 0 | 是（Chromium 系 / 一直载入） |
| Tauri 2.13.1 | dashboard 10k rows (virtual window) | 193.0 | **198.9** | 5 | — | 0 | 是 |
| Slint 1.19.1 | idle (settings) | 91.0（2026-12-23） | **90.3** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Slint 1.19.1 | dashboard 10k rows | 112.8（2026-12-23） | **112.4** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Avalonia 12.2.2 | idle (settings) | 102.7（2026-12-23） | **102.7** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Avalonia 12.2.2 | dashboard 10k rows | 105.6（2026-12-23） | **105.5** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Flutter 3.50.4 | idle (settings) | 143.2（2026-12-23） | **143.3** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Flutter 3.50.4 | dashboard 10k rows | 146.9（2026-12-23） | **144.5** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Wails 3.1.0 | idle (settings) | 233.1（2026-12-23） | **233.1** | 5 | — | 0 | 是（Chromium 系 / 一直载入） |
| Wails 3.1.0 | dashboard 10k rows | 525.1（2026-12-23） | **526.8** | 5 | — | 0 | 是（Chromium 系 / 一直载入） |
| Wails 3.1.0 | dashboard 10k rows (virtual window) | 241.8 | **242.5** | 5 | — | 0 | 是 |
| Ultralight 2.0.0-beta.3 | idle (settings) | 156.9（2026-12-23） | **156.1** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Ultralight 2.0.0-beta.3 | dashboard 10k rows | 403.3（2026-12-23） | **434.5** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Ultralight 2.0.0-beta.3 | dashboard 10k rows (virtual window) | 170.7 | **169.9** | 5 | 没有这样的样本 | 0 | 否 |
| Qt 6.12.1 | idle (settings) | 88.1（2026-12-23） | **89.5** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |
| Qt 6.12.1 | dashboard 10k rows | 97.2（2026-12-23） | **99.0** | 5 | 没有这样的样本 | 0 | 否（取得焦点才载入） |

### 进程树各进程的模块数与输入法模块（统一条件下第 1 个样本）

| 框架 | 进程 | 模块数 | 搜狗 DLL | 搜狗映射文件 | 微软输入法 / TSF DLL |
|---|---|---:|---:|---:|---:|
| KUI 3.62.1 | kui_bench.exe | 78 | 0 | 0 | 0 |
| Electron 45.8.2 | bench.exe | 42 | 0 | 0 | 0 |
| Electron 45.8.2 | bench.exe | 29 | 0 | 0 | 0 |
| Electron 45.8.2 | bench.exe | 65 | 0 | 0 | 0 |
| Electron 45.8.2 | bench.exe | 103 | 2 | 23 | 0 |
| Sciter.JS v6.0.5.9 | sciter_bench.exe | 84 | 0 | 0 | 0 |
| Tauri 2.13.1 | msedgewebview2.exe | 22 | 0 | 0 | 0 |
| Tauri 2.13.1 | msedgewebview2.exe | 21 | 0 | 0 | 0 |
| Tauri 2.13.1 | msedgewebview2.exe | 121 | 2 | 23 | 0 |
| Tauri 2.13.1 | msedgewebview2.exe | 27 | 0 | 0 | 0 |
| Tauri 2.13.1 | msedgewebview2.exe | 44 | 0 | 0 | 0 |
| Tauri 2.13.1 | msedgewebview2.exe | 64 | 0 | 0 | 0 |
| Tauri 2.13.1 | bench.exe | 52 | 0 | 0 | 1 |
| Slint 1.19.1 | bench.exe | 72 | 0 | 0 | 0 |
| Avalonia 12.2.2 | bench.exe | 125 | 0 | 0 | 0 |
| Flutter 3.50.4 | bench.exe | 74 | 0 | 0 | 0 |
| Wails 3.1.0 | msedgewebview2.exe | 27 | 0 | 0 | 0 |
| Wails 3.1.0 | bench.exe | 50 | 0 | 0 | 1 |
| Wails 3.1.0 | msedgewebview2.exe | 22 | 0 | 0 | 0 |
| Wails 3.1.0 | msedgewebview2.exe | 120 | 2 | 23 | 0 |
| Wails 3.1.0 | msedgewebview2.exe | 21 | 0 | 0 | 0 |
| Wails 3.1.0 | msedgewebview2.exe | 64 | 0 | 0 | 0 |
| Wails 3.1.0 | msedgewebview2.exe | 44 | 0 | 0 | 0 |
| Ultralight 2.0.0-beta.3 | bench.exe | 70 | 0 | 0 | 0 |
| Qt 6.12.1 | bench.exe | 122 | 0 | 0 | 0 |
