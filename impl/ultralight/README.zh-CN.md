# impl/ultralight：Ultralight 2.0.0-beta.3 实现

[English](README.md) | 简体中文

Ultralight 2.0 公测版（Free 档：60 FPS 封顶、无 JS JIT、无媒体播放），官方应用框架 AppCore，自写 C++ 宿主；页面是 `impl/web/`（与 Electron、Tauri、Wails 共用，**原样复用，没有改动**）。改动清单、许可结论与原因见 `spec/SPEC.zh-CN.md` §7.9。

**SDK 不在本仓库**：许可（网站 Terms 4.7）禁止再分发库、头文件与工具。`harness/ultralight_sdk.py` 只做下载与校验（官方接口，不需要注册），解压到 `.cache/tools/ultralight/`（`BENCH_UL_HOME` 可改）。

## 构建

```
set BENCH_PROXY=...        # 需要代理时
python harness/bench.py build ultralight
```

`harness/frameworks.py` 的 `_build_ultralight`：取 SDK（`ultralight_sdk.ensure()`）→ 核对 `impl/web/bench.css` 与参考实现逐字节相同 → `cmake -DCMAKE_PREFIX_PATH=<SDK>`（官方包 `find_package(Ultralight)`、`Ultralight::AppCore`、`ultralight_copy_runtime_files()`）→ MSBuild `/m:4`。产物在 `.cache/build/ultralight/Release/`，页面与字体由 CMake 拷进 `assets/web/` 与 `assets/assets/fonts/`。

## 文件

| 文件 | 作用 |
|---|---|
| `main.cpp` | 命令行、`BenchApp`（`WindowListener` / `LoadListener` / `ViewListener`）：窗口、`window.benchHost` 注入（`OnWindowObjectReady` + JavaScriptCore C API）、stdin 线程（经 `App::PostTask` 切回主线程）、更新 1000 格（C++ DOM 接口为主、`EvaluateScript` 为对照）、数据导出、`Window::TakeScreenshot` 后备取图、日志重定向 |
| `CMakeLists.txt` | 官方 CMake 包；拷贝页面与字体 |

## 命令行（契约之外的）

`--table-mode full|virtual`（默认 full）、`--update-path dom|eval`（默认 dom）、`--cpu-renderer 1`（官方 CPU 渲染器）、`--ul-inspector 1`（开本地检查器窗口，需要 `assets/inspector/`）、`--probe-layout 1`、`--probe-firstframe 1`；stdin 额外命令 `reload`（`View::Reload`）、`ishot PATH`（检查器窗口截图）、`eval JS`。这些只用于附组与能力项实测。

## 日志与缓存

库的日志默认写死在 `%APPDATA%\<developer>\<app>\`，所以宿主在 `App::Create` 之前用 `Platform::set_logger` 换成写到 `<BENCH_DATA_DIR>/ultralight/ultralight.log` 的 Logger；`Config::cache_path` 也在 `<BENCH_DATA_DIR>/ultralight/cache`。`App::Create` 仍会建一个空目录 `%APPDATA%\kui-bench\ultralight\`，没有官方选项可关，测量后需要手动删（SPEC §7.9 第 9 条）。
