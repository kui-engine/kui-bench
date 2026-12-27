# impl/ultralight: the Ultralight 2.0.0-beta.3 implementation

English | [简体中文](README.zh-CN.md)

The Ultralight 2.0 public beta (Free tier: capped at 60 FPS, no JS JIT, no media playback), the official application framework AppCore and a hand-written C++ host; the pages are `impl/web/` (shared with Electron, Tauri and Wails, **reused as is, unchanged**). The change list, the license conclusion and the reasons are in `spec/SPEC.md` §7.9.

**The SDK is not in this repository**: the license (website Terms 4.7) forbids redistributing the libraries, headers and tools. `harness/ultralight_sdk.py` only downloads and verifies it (official API, no registration) and unpacks it into `.cache/tools/ultralight/` (changeable with `BENCH_UL_HOME`).

## Build

```
set BENCH_PROXY=...        # if you need a proxy
python harness/bench.py build ultralight
```

`_build_ultralight` in `harness/frameworks.py`: fetch the SDK (`ultralight_sdk.ensure()`) → verify that `impl/web/bench.css` is byte-for-byte identical to the reference implementation → `cmake -DCMAKE_PREFIX_PATH=<SDK>` (the official package's `find_package(Ultralight)`, `Ultralight::AppCore`, `ultralight_copy_runtime_files()`) → MSBuild `/m:4`. The output is in `.cache/build/ultralight/Release/`; CMake copies the pages and fonts into `assets/web/` and `assets/assets/fonts/`.

## Files

| File | Purpose |
|---|---|
| `main.cpp` | Command line and `BenchApp` (`WindowListener` / `LoadListener` / `ViewListener`): window, `window.benchHost` injection (`OnWindowObjectReady` + the JavaScriptCore C API), stdin thread (back to the main thread through `App::PostTask`), updating 1000 cells (the C++ DOM API as the main path, `EvaluateScript` as the control), data export, `Window::TakeScreenshot` fallback capture, log redirection |
| `CMakeLists.txt` | Official CMake package; copies the pages and fonts |

## Command line (beyond the contract)

`--table-mode full|virtual` (default full), `--update-path dom|eval` (default dom), `--cpu-renderer 1` (the official CPU renderer), `--ul-inspector 1` (opens the local inspector window; needs `assets/inspector/`), `--probe-layout 1`, `--probe-firstframe 1`; extra stdin commands `reload` (`View::Reload`), `ishot PATH` (screenshot of the inspector window) and `eval JS`. These are only used for the extra groups and the hands-on capability checks.

## Logs and cache

The library's log location is hardcoded to `%APPDATA%\<developer>\<app>\` by default, so before `App::Create` the host uses `Platform::set_logger` to switch to a Logger that writes to `<BENCH_DATA_DIR>/ultralight/ultralight.log`; `Config::cache_path` is also under `<BENCH_DATA_DIR>/ultralight/cache`. `App::Create` still creates an empty directory `%APPDATA%\kui-bench\ultralight\`; there is no official option to turn this off, so it has to be deleted by hand after measuring (SPEC §7.9 item 9).
