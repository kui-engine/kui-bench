# KUI 3.62.1 and Ultralight 2.0.0-beta.3 compared

English | [简体中文](compare-kui-3.62.1-vs-ultralight-2.0.0-beta.3.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/ultralight/2026-12-24-console/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Ultralight 2.0.0-beta.3 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 930.4 |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 2617.1 |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 50.87 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 32.11 / 34.18 / 43.10; >25 ms 22 times |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 11, max edge error 15, pixel difference 2.30%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.51%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.48%; log light 6/6, ≤1 px 5, max edge error 15, pixel difference 9.52% |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | — (this framework's implementation already is a full table of real controls; the main update metric already…) |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Updating 1000 cells: hand-written windowing (ms) | — (no hand-written windowing control group) | 16.62 |
| Hand-written windowing scroll p50 / p95 / p99 (ms) | — (no hand-written windowing control group) | 16.74 / 33.73 / 34.50; >25 ms 13 times |
| Updating 1000 cells: update-path comparison (ms) | — (no update-path control group) | 50.79 |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | — (no separate 10k-row plain DOM control group) |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/ultralight/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-23) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Ultralight 2.0.0-beta.3 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | — (not measured) |
| Launch → first-frame marker on screen (ms) | 925.0 | — (not measured) |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | — (not measured) |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | — (not measured) |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | — (not measured) |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 156.1 (5 samples; Sogou not loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 434.5 (5 samples; Sogou not loaded) |

<!-- /W19 -->
> **License**: the Ultralight SDK license has no clause forbidding the publication of performance test results (no benchmark / DeWitt clause), but Terms 1.1.6 and chapter 9 count "any builds, files or documentation provided through the website or download services" as confidential information, and the development license of 2.1 does not include public display. The data consists of measurements of our own program and contains no SDK files; the maintainer confirmed on 2026-12-24 that it may be published (`spec/SPEC.md` §7.9).
>
> **About the version**: Ultralight 2.0 is still a **public beta** (2.0.0-beta.3, library 2.0.0, WebKit 615.1.18.100.1), and what was measured is the **Free tier: capped at 60 FPS, no JS JIT, no media playback**, so the results for JS-heavy work and continuous repainting do not represent the paid tiers.

Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1); Ultralight from `results/ultralight-2026-12-23.md`, with the raw data in `results/raw/ultralight/2026-12-23/`. The Sciter / Tauri / Wails columns come from their own comparison files and are only for reference. The implementation and its change log are in `spec/SPEC.md` §7.9.

**Five things to know before reading this table:**

1. **The desktop was not being composited**: during the measurements the remote desktop session was not compositing the desktop, so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals) is empty; we neither waited idly nor passed off another capture method as these. Fidelity uses Ultralight's built-in capture (`Window::TakeScreenshot` reads back the pixels of the window's client area), which does not include the window frame and differs from KUI's screen capture.
2. **The table approaches differ**: KUI's main implementation is `VirtualList` pool mode; Ultralight's main implementation, like Electron / Tauri / Wails, is 10k real `div.row` elements, with a hand-written windowing control group besides (on separate rows of the table).
3. **The path the "native-side update" measures**: KUI's C++ changes the DOM directly; Ultralight's main implementation also **changes 1000 real DOM nodes directly from C++ through the 2.0 DOM API** (`dom::Element::textContent`). This is the item in this round closest to KUI: the same kind of approach, comparable. The control group `View::EvaluateScript` calls the page script, which is not the same method.
4. **Capped at 60 FPS**: the page's `requestAnimationFrame` measured 57 to 60 fps (the display was at 66 Hz, so this is the library's cap); KUI has no such limit. Scroll frame intervals were not measured in this round.
5. **Graphics backend**: the default AppCore GPU renderer (`BENCH backend gpu`, D3D11 on Windows); a separate group lists the CPU renderer, which is not in the main table.

| Metric | KUI 3.62.1 | Ultralight 2.0.0-beta.3 (Free) | Reference: Sciter / Tauri / Wails | Who is better, and why |
|---|---|---|---|---|
| Distribution size: default / minimal directory (MiB) | 168.7 / 32.1 | 61.0 / 61.0 (`bench.exe` + 4 DLLs + `assets`, ICU / certificate resources included) | 19.0 / 4.2 / 9.81 | Against KUI's default directory: **Ultralight**; against KUI's minimal directory: **KUI** (about half the size). **This directory may not be distributed publicly** (Terms 4.7); only its size is given here |
| Distribution size: zip (MiB) | 69.8 / 13.5 | 23.9 / 23.9 | 8.1 / 1.7 / 3.94 | As above |
| Launch → `BENCH ready` received (ms, desktop not composited) | 705.3 | 762.0 | 375.7 / — / 513.7 | **KUI** (slightly). Ultralight: `main()` → ready 745 ms; in-process segments: platform init 172, window creation 18, content build 107; the rest is the page's first layout and so on (not broken down further) |
| Launch → window visible (ms) | 649.0 | 989.0 | 333.1 / — / 1285.0 | **KUI** |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | **120.0 / 126.5** (VirtualList) | 156.9 / 403.3 (10k real DOM rows); windowing 170.7 | 83.8 / 95.5; 185.2 / 514.6; 233.1 / 525.1 | **KUI**. Ultralight's 10k-row full table is only 40% of KUI's with the same approach (1014 MiB), and also lower than Tauri / Wails. 1 process on both sides (Ultralight is single-process, about 38 threads) |
| Memory: working set (same, MiB) | **72.8 / 78.8** | 111.7 / 360.4 | — | **KUI** |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 0.21% | 0.05% / 0.10% / 3.49% | Comparable (15.6 ms granularity) |
| CPU, log stream starting from empty (one line every 50 ms) | **1.35%** | 4.58% | 15.9% / 25.6% / 24.5% | **KUI**; with the same page code Ultralight is much lower than the Chromium-based frameworks and Sciter, and **the 60 FPS cap also helps it** (at most 60 repaints per second) |
| CPU, log stream at its cap | **4.79%** | 6.46% | 17.8% / 49.7% / 49.8% | **KUI**, as above |
| Updating 1000 cells (main implementation): received by the background thread → done (in process, ms) | **0.22** (UI thread handling 0.11; VirtualList, 10k-row table) | **5.31** (UI thread 5.20; C++ DOM API, **10k-row full table**); windowing 0.94 | 56.2 / ≈1.5 / 1.80 | **KUI**. Both are "native code changing 1000 real DOM nodes directly": KUI takes 1.15 ms on the 1000-row full table, Ultralight 5.3 ms, about 4.6 times; about 5.2 µs per cell, against about 1 µs for KUI and about 22 µs for Sciter. Received → starts handling is only 0.02 ms (switching back to the main thread with `App::PostTask` has almost no delay) |
| Updating 1000 cells (comparison, `View::EvaluateScript` calling the page script): received → done (ms) | — | 5.90 (UI thread 5.72) | Wails `ExecJS` 1.77 | Only 0.6 ms from the C++ DOM API path: **the C++ DOM API is not faster than calling the page script**; this shows the cost is in "changing 1000 nodes + triggering style invalidation", not in the C++ ↔ JS call |
| Whole-frame CPU cost of updating 1000 cells: 10k-row full table / 1000-row full table / windowing (seconds) | 1.391 / 0.203 / ≈0 | **0.062 / 0.031 / 0.047** | Wails 0.188 / 0.078 / 0.062; Tauri 0.219 / 0.047 / 0.031; Sciter 6.000 / 0.359 / 0.078 | **Ultralight**: with the full-table approach, the cost of the frame after an update is 1.4 s for KUI with 10k rows and 0.06 s for Ultralight, about 22 times (registered as a known KUI issue). The CPU time granularity is 15.6 ms, so for small values only the order of magnitude counts |
| 10k rows of plain DOM: first full-page layout (ms) / private commit (MiB) | 3287.6 / 1014.0 | **about 940** / 403.3 (3 runs: 952 / 894 / 940; windowing 9 ms) | Sciter 5217.6 / 1009.7 | **Ultralight**: WebKit lays out 10k real rows about 3.5 times faster than KUI, with only 40% of the memory. This is a KUI weakness, registered |
| Fidelity: color blocks with edge error ≤ 1 px (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | 11/13, 16/16, 16/16, 5/6 (all found; max edge error on the settings screen 1 px) | Sciter / Tauri / Wails 13/13, 16/16, 16/16, 6/6 | **Level**, but for different reasons: KUI's right edge is off by 7 px, Ultralight's by **15 px** (`table-body`, `row-selected`, `log-body`). The cause: Ultralight's scrollbar is a thin overlay that takes no layout width, while Chrome's classic scrollbar takes 15 px; this is the layout result of the same CSS, and the CSS was not changed to hide it |
| Fidelity: share of pixels differing from the reference by > 32 | **0.42 / 0.41 / 0.44 / 6.89%** | 2.30 / 0.51 / 0.48 / 9.52% | Sciter 3.72 / 0.97 / 1.02 / 9.40%; Wails 0.00 / 0.00 / 0.00 / 6.12% | **KUI**, with different captures (KUI screen capture, Ultralight reading back the window pixels). The differences are in the text: the log screen text sits about 2 px higher than Chrome (6.2% after moving the image down 2 px), and the dashboard's 2.3% includes the 15 px strip at the right edge |
| Processes | 1 | 1 (measured: the process tree contains only `bench.exe`, no GPU / renderer child processes) | 1 / 7 / 7 | Same as KUI; an advantage over the Chromium-based frameworks |
| Scroll frame interval, update on screen | 15.2 ms, 16.15 ms | Not measured (desktop not composited; the Free tier is capped at 60 FPS) | — | — |

### Separate group: GPU renderer (default) and CPU renderer (same `bench.exe`, `--cpu-renderer 1`, medians of 5 rounds each; not in the main table)

`harness/ultralight_renderer_probe.py`, data in `results/raw/ultralight/2026-12-23/renderer-compare.json`. "First frame painted" is measured as the first appearance of the ready marker in the window pixels read back (reading back has a cost, so it is only enabled for this group).

| Metric | GPU (default, D3D11) | CPU (`force_cpu_renderer`) |
|---|---:|---:|
| Private commit: settings screen / dashboard with 10k rows (MiB) | 156.1 / 400.2 | **61.6 / 315.2** |
| Settings screen: launch → ready / first frame painted (ms) | 206.5 / 563.7 | **45.0 / 278.1** |
| Dashboard with 10k rows: launch → ready / first frame painted (ms) | 761.8 / 2006.5 | **593.8 / 1901.4** |
| CPU: log stream at its cap (% of one core) | **5.88** | 11.66 |
| Whole-frame CPU cost of updating 1000 cells (seconds) / changing the DOM (ms) | **0.047** / 5.31 | 0.063 / 5.64 |

The GPU renderer uses about 95 MiB more private commit than the CPU renderer and starts the settings screen about 160 ms slower, in exchange for half the CPU on continuous repainting (log stream). The main table always uses the default (GPU). For the 10k-row dashboard it takes about 1.3 s from "ready" to "actually painted": `BENCH ready` is printed after the content is built and before the page's first layout; it is not the first frame.

## Capabilities (measured)

- **Inspector**: the SDK comes with `inspector/` resources (WebKit Web Inspector: Elements, Console, Sources, Network, Timelines, Storage, Graphics, Layers, Audit). **The local inspector works in the Free tier**: `View::CreateLocalInspectorView()`; the host has to handle `ViewListener::OnCreateInspectorView` and give it a View, and the resources have to be at `file:///inspector/Main.html` (in this round it was opened and tested in a second window, "Bench Inspector", and the Timelines page had data). **Remote inspector**: for `Renderer::StartRemoteInspectorServer(address, port)` the header file states "always returns false in the Free tier"; the protocol is loading `inspector://<address>:<port>` in another Ultralight, **not CDP**, with no HTTP / WebSocket debugging port, so it **cannot be driven as a debugging interface by external programs (AI tools included)**; the remote part was **not tested separately** in this round, and the basis is the header file. What the host can do itself: run scripts with `View::EvaluateScript`, read back screenshots, read and write through the C++ DOM API.
- **Hot reload**: **none**. There is no official mechanism that watches files and refreshes; the host has to reload the page itself. `View::Reload()` was tested and works: the whole page reloads and the page state is lost (values changed in input boxes go back to the defaults); reloading the settings screen until it is ready again takes about 10 ms (in-process marker); `window.benchHost` is injected again because `OnWindowObjectReady` fires again. Changing C++ requires recompiling.
- **AI debugging / MCP**: **none found**, official or community (two web searches on 2026-12-23; this only represents the scope of the searches). There is no CDP, so ready-made tools such as the Chrome DevTools MCP cannot connect either.
- **Plugins and extensions**: JavaScriptCore C API bindings (used in this round to inject `window.benchHost`); the C++ DOM API of 2.0 (`dom::Document` / `Element`, used in this round to update the 1000 cells); `View::EvaluateScript`; the FileSystem / FontLoader / Logger of Platform can be replaced (this round used Logger); the SDK also has schemas for data binding and the JS API, and a script that generates TypeScript declarations (`tools/scripts`, not used in this round).
- **Platforms**: the official releases list 2.0.0-beta.3 for Windows x64, macOS arm64 / x64 and Linux x64; the pricing page says "Desktop ×3", and console platforms (Xbox, PlayStation, Switch) are only in the Enterprise tier. Game engine integration was not checked in this round.
- **Web compatibility (one `CSS.supports` test)**: `display:grid`, `container-type` and `:has()` are all supported; `selector(&)` (CSS nesting) returns false, not looked into; `WebAssembly` is undefined; `fetch` and `Intl` exist. The UA is Safari 16.4 / WebKit 615.1.18.
- **License and price (the official pricing page applies, 2026-12-23)**: proprietary. **Free $0**: perpetual and usable commercially, on condition that the company's annual revenue and funding are **both** below $200,000; no royalties, community support, capped at 60 FPS, no JIT, no media playback, a limited inspector; **Indie $395 / per project** (revenue below $1 million, 12 months of updates included, renewal $99/year); **Pro $4,500 / per project** (below $10 million, renewal $1,000/year, email support); **Enterprise** on request (console platforms, source code, SLA).

## Where the other side is strong (data from this round and known facts)

- **Real WebKit + JavaScriptCore**: the same HTML/CSS/JS works unchanged, page compatibility is far better than KUI's (grid, container queries and `:has()` are all there), and web front-end assets can be reused directly; the Free tier has no JIT, so JS-heavy pages will be slow; the paid tiers were not measured.
- **A 10k-row full table of real DOM**: first layout about 0.94 s (KUI 3.3 s), private memory 403 MiB (KUI 1014 MiB), 0.06 s of CPU for the frame after updating 1000 cells (KUI 1.4 s). For scenarios that need "big tables that hold up without writing a virtual list", this is where KUI currently falls short of it.
- **Single process, an in-process library**: 1 process, no GPU / renderer child processes, a size of 61 MiB (much smaller than the Chromium-based frameworks), and no dependency on the system WebView.
- **Very low CPU on continuous repainting**: log stream 4.6 to 6.5%, much lower than Sciter (15.9 to 17.8%) and the Chromium-based frameworks (25 to 50%) (partly thanks to the 60 FPS cap).
- **Can be embedded in game engines, GPU rendering, the C++ DOM API of 2.0**, with an official CMake package and samples; the local inspector is the full WebKit Web Inspector.

## When to choose Ultralight

You want to embed existing web pages (with newer CSS and front-end frameworks) in a C++ application or game, with full WebKit compatibility; the pages have a lot of real DOM (big tables, long lists) and you do not want to write a virtual list; the team knows web front-end work and can accept a proprietary license (Free tier condition: revenue and funding both below $200,000). **But be clear: 2.0 is still a public beta; the Free tier is capped at 60 FPS with no JIT; there is no hot reload and no debugging protocol a program can call.**

## When to choose KUI

Memory should be small (120 MiB idle against 157 MiB; windowing 126 against 171 MiB), startup fast, and updating many nodes at once fast (1000 cells in 0.22 ms against 5.3 ms); you want a debugging entry point a program can drive, such as DevTools and MCP (CDP-style); you want Lua scripting and the C ABI multi-language bindings; you do not want the eligibility and feature limits of the Free tier; you want source delivery.

## Limits

1. None of the screen-based metrics (first frame on screen, update on screen, scroll frame intervals) were measured, so this round cannot compare actual scrolling under the 60 FPS cap.
2. Fidelity uses Ultralight's own reading back of the window pixels, which does not include the window frame and differs from KUI's screen capture; the geometry scores are comparable, and the pixel difference shares are only for reference. The first version captured the dashboard blank because it did not wait for the first frame to be painted; this was fixed and re-measured (`spec/SPEC.md` §7.9), and the wrong screenshots were not kept.
3. This round used the Free tier of the public beta: JS has no JIT, and data for the paid tiers and the final release may differ; 1.4 was not measured.
4. Part of the log stream CPU gap comes from how the reference page is written (appending line by line and reading `scrollHeight` right away), and part from the 60 FPS cap; the approach was not changed for either side.
5. That the remote inspector always returns false in the Free tier is based on the header file and was not tested separately; no legal judgment was made on how the Ultralight license affects publishing measurement data (see the beginning).
6. `App::Create` creates an empty directory at `%APPDATA%\kui-bench\ultralight\` (there is no official option to turn it off), which was deleted by hand after the measurements; all other logs and caches were moved to the data drive with the official `Platform::set_logger` and `Config::cache_path`.
