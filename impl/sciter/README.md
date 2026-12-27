# impl/sciter: the Sciter.JS implementation

English | [简体中文](README.zh-CN.md)

The benchmark implementation for Sciter.JS v6.0.5.9 (Windows x64): a hand-written C++ host (`main.cpp`, in the official `sciter::window` style) plus pages in the Sciter dialect (`web/`).
The change log is in `spec/SPEC.md` §7.3; downloading and verifying the SDK is done by `harness/sciter_sdk.py` (neither the SDK nor `sciter.dll` is committed to this repository).

## Build

```
python harness/bench.py build sciter
```

Equivalent to: fetch the SDK (SHA-256 verified file by file) → `cmake -S impl/sciter -B .cache/build/sciter -DSCITER_SDK=<SDK root>` → `cmake --build` (MSVC Release, at most 4 `cl.exe`).
The output is in `.cache/build/sciter/Release/`: `sciter_bench.exe`, `sciter.dll`, `web/`, `assets/fonts/`.

## Command line (measurement contract in `spec/SPEC.md` §5.1, plus)

| Argument | Meaning |
|---|---|
| `--table-mode virtual\|full` | Dashboard table body: `virtual` (default) = the official `behavior:virtual-list` + the script class `Tape`; `full` = a full table of real DOM (built with `set_html` and changed with `set_text` from native C++) |
| `--sciter-gfx d2d\|skia-raster\|skia-gpu\|gdi\|warp` | Selects the graphics layer explicitly (not passed by default, so the engine's AUTO is used; only for the separate "other backend" comparison column) |
| `--sciter-debug 1\|2` | 1 = turn on Sciter debug mode; 2 = also send engine and script errors and `console.log` output to stderr |
| `--probe-layout 1` | After ready, read the scroll height of the table body once and print a `BENCH layout` line |

Besides `update` / `dump PATH` / `quit` from the contract, stdin has two commands for development and capture (not part of the contract): `shot PATH` (the engine renders the root element into a 1280 × 800 PNG on disk, used for the fidelity fallback capture) and `eval JS` (runs a script in the page and prints the result).

## Who does what

- Native C++: window, command line, stdin thread, measurement markers, the log stream (appending with `set_html`, removing the first line with `detach`, `set_scroll_pos`, driven by an element timer) and the full-table control group. When the stdin thread reads a command it switches back to the UI thread through `SciterPostCallback` (the official cross-thread entry point) and handles it in `on_posted_notification`.
- Script (`web/bench.js`, Sciter JS / QuickJS, no external libraries): data generation (the same xorshift32 as `harness/benchdata.py`), the dashboard's virtual list (`Tape extends Element` + `oncontentrequired`), the settings screen's interactions, and toggling the About attribution.

## About attribution

Section 1 of the Sciter engine EULA requires the application to show an attribution link "in the About dialog or a similar place". All three pages carry an `#about` overlay that is hidden by default (it appears when you click `帮助` (Help) in the sidebar; while hidden it is `display:none`, takes no part in layout and does not affect the design or the measurements); its content is the text the EULA prescribes.
