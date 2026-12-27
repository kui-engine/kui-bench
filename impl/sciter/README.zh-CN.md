# impl/sciter：Sciter.JS 实现

[English](README.md) | 简体中文

Sciter.JS v6.0.5.9（Windows x64）的测评实现：自己写的 C++ 宿主（`main.cpp`，官方 `sciter::window` 写法）+ Sciter 方言的页面（`web/`）。
改动记账见 `spec/SPEC.zh-CN.md` §7.3；SDK 的下载与校验见 `harness/sciter_sdk.py`（SDK 与 `sciter.dll` 都不进本仓库）。

## 构建

```
python harness/bench.py build sciter
```

等价于：取 SDK（逐文件核对 SHA-256）→ `cmake -S impl/sciter -B .cache/build/sciter -DSCITER_SDK=<SDK 根>` → `cmake --build`（MSVC Release，最多 4 个 `cl.exe`）。
产物在 `.cache/build/sciter/Release/`：`sciter_bench.exe`、`sciter.dll`、`web/`、`assets/fonts/`。

## 命令行（测量契约见 `spec/SPEC.zh-CN.md` §5.1，另加）

| 参数 | 含义 |
|---|---|
| `--table-mode virtual\|full` | 仪表盘表体：`virtual`（默认）= 官方 `behavior:virtual-list` + 脚本 `Tape` 类；`full` = 整表真实 DOM（原生 C++ 用 `set_html` 建、`set_text` 改） |
| `--sciter-gfx d2d\|skia-raster\|skia-gpu\|gdi\|warp` | 显式指定图形层（默认不传，用引擎的 AUTO；只用于单列的「其他后端」对照） |
| `--sciter-debug 1\|2` | 1 = 打开 Sciter 调试模式；2 = 同时把引擎与脚本的错误、`console.log` 输出到 stderr |
| `--probe-layout 1` | ready 之后读一次表体滚动高度并打 `BENCH layout` 行 |

stdin 除契约里的 `update` / `dump PATH` / `quit` 外有两条开发 / 取图用的命令（不属于契约）：`shot PATH`（引擎把根元素渲染成 1280 × 800 的 PNG 写盘，保真度后备取图用）与 `eval JS`（在页面里执行一段脚本并打印结果）。

## 谁做什么

- 原生 C++：窗口、命令行、stdin 线程、测量打点、日志流（`set_html` 追加、`detach` 删首行、`set_scroll_pos`，元素定时器驱动）、整表对照组。stdin 线程读到命令后经 `SciterPostCallback`（官方的跨线程入口）切回 UI 线程，在 `on_posted_notification` 里处理。
- 脚本（`web/bench.js`，Sciter JS / QuickJS，无外部库）：数据生成（与 `harness/benchdata.py` 同一个 xorshift32）、仪表盘的虚拟列表（`Tape extends Element` + `oncontentrequired`）、设置屏的交互、About 署名的开关。

## About 署名

Sciter 引擎 EULA 第 1 条要求应用在「About 对话框或类似位置」放署名链接。三个页面都带一个默认隐藏的 `#about` 浮层（点侧栏「帮助」显示，隐藏时 `display:none`，不参与排版，不影响设计稿与测量），内容是 EULA 规定的原文。
