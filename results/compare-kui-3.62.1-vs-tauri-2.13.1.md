# KUI 3.62.1 and Tauri 2.13.1 compared

English | [简体中文](compare-kui-3.62.1-vs-tauri-2.13.1.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/tauri/2026-12-24-console/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Tauri 2.13.1 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 60.4 |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 1197.2 |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 199.83 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 16.64 / 31.64 / 33.08; >25 ms 3 times |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 13, max edge error 0, pixel difference 0.00%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.00%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.00%; log light 6/6, ≤1 px 6, max edge error 0, pixel difference 6.12% |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | — (this framework's implementation already is a full table of real controls; the main update metric already…) |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Updating 1000 cells: hand-written windowing (ms) | — (no hand-written windowing control group) | 16.69 |
| Hand-written windowing scroll p50 / p95 / p99 (ms) | — (no hand-written windowing control group) | 16.60 / 17.88 / 33.65; >25 ms 2 times |
| Updating 1000 cells: update-path comparison (ms) | — (no update-path control group) | 200.15 |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | — (no separate 10k-row plain DOM control group) |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/tauri/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-22) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Tauri 2.13.1 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | 63.2 |
| Launch → first-frame marker on screen (ms) | 925.0 | 1248.0 |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | — (the desktop was not being composited) |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | — (the desktop was not being composited) |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | dashboard light 13/13, ≤1 px 13, pixel difference 0.00%; settings light 16/16, ≤1 px 16, pixel difference 0.00%; settings dark 16/16, ≤1 px 16, pixel difference 0.00%; log light 6/6, ≤1 px 6, pixel difference 6.12% (capture: devtools) |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 190.5 (5 samples; Chromium-based, Sogou always loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 510.6 (5 samples; Chromium-based, Sogou always loaded) |

<!-- /W19 -->
Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1); Tauri from `results/tauri-2026-12-22.md` (official create-tauri-app vanilla template, Tauri 2.13.1 / wry 0.58.2, system WebView2 159.0.4402.72, Rust 1.100.1, Release, unsigned); the Electron 45.8.2 column comes from `results/electron-2026-12-22.md` and is only for reference (also a Chromium engine, the same front end). All three were measured on 2026-12-22, with a VirtualBox VM running on the machine throughout (system CPU about 6 to 10%); each raw JSON has the background state before and after the measurement.

**Four things to know before reading this table:**

1. **The desktop was not being composited**: while Tauri was measured, the remote desktop session was not compositing the desktop stably (checked several times before and after the measurements; now and then it was composited for a few dozen seconds, but one metric takes several minutes, and no metric got complete screen observations), so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals, screen-capture fidelity) is empty on the Tauri side, left for the final uniform re-measurement. The "launch" and "update" rows below use the in-process segments both sides have; for KUI they come from the pass of the same day with the desktop not composited (`results/raw/kui/2026-12-22-desktop-off/`).
2. **The two sides write the table differently**: KUI's main implementation is `VirtualList` pool mode; Tauri's main implementation, like Electron's, is 10k real `div.row` elements (the way the reference implementation does it), with a hand-written windowing control group besides.
3. **The "native side" differs**: in KUI, C++ code changes the DOM directly; in Tauri, Rust has the page script in WebView2 change the DOM through a `Channel` (`spec/SPEC.md` §7.4 item 3). There is also a `webview.eval` comparison, which is not the same method.
4. **"`BENCH ready` received" means different things**: Tauri's page reports "content built" at about 466 ms (after launch), but `invoke` only reaches Rust after the page's first full-page layout (10k rows), so the harness sees the ready line at 979 ms; the table lists both figures (`spec/SPEC.md` §7.4 item 5).

| Metric | KUI 3.62.1 | Tauri 2.13.1 | Electron 45.8.2 (reference) | Who is better, and why |
|---|---|---|---|---|
| Distribution size: default directory / minimal directory (MiB) | 168.7 / 32.1 | **4.2 / 4.2** (only `bench.exe`, with the front end and fonts embedded in it; the size was re-measured on the final build, the other items used the previous build, which differs only in the icon) | 358.0 / 304.3 | **Tauri**. **The WebView2 runtime is not included**: it relies on the runtime already installed on the system (built in from Windows 10 1803 on; 159.0.4402.72 on this machine), which itself takes several hundred MB and is shared with Edge; it is not counted here |
| Distribution size: zip (deflate 9) default / minimal (MiB) | 69.8 / 13.5 | **1.7 / 1.7** | 150.7 / 138.2 | **Tauri** |
| Official installer (MiB) | None (KUI has no official installer; zip is used) | **NSIS `-setup.exe` 1.42; MSI 2.02** (the default bundle target of `tauri build` is all) | None (Squirrel failed on this machine; Forge zip 151.4) | **Tauri**. By default WebView2 is handled with `downloadBootstrapper` (downloads over the network only if the runtime is missing, +0 in the installer); `embedBootstrapper` is about +1.8 MB, `offlineInstaller` about +127 MB (official documentation, not rebuilt one by one) |
| Launch → window visible (ms, desktop not composited) | 649.0 | 58.4 (an empty native window; WebView2 is ready only about 375 ms later) | 331.5 | Not comparable: Tauri's window appears first and the content arrives later |
| Launch → page reports "content built" (ms) | 705.3 (KUI's ready line) | **about 466** (launch → main 24.1 + platform init 7.7 + creating the window and WebView2 375.6 + page load 11.0 + parsing and building the 10k-row DOM 46.6; in-process timing 442.2 plus launch 24.1) | 489.7 | **Tauri** (slightly faster than Electron's value measured the same way) |
| Launch → harness receives `BENCH ready` (ms) | 705.3 | 979.4 (plus an IPC delivery delay of 518.4: invoke only arrives after the first full-page layout) | 489.7 | **KUI**. This gap comes from "invoke queuing on the same page thread as the first layout of the 10k rows"; on the settings screen (no big table) the difference is only about 30 ms; it is not Rust being slow |
| Launch → first frame on screen | 892.9 (desktop composited) | Not measured (desktop not composited) | Not measured | — |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | **120.0 / 126.5** (VirtualList) | 185.2 / 514.6 (10k real DOM rows); hand-written windowing 193.0 | 185.4 / 493.2; windowing 191.1 | **KUI**; Tauri's memory is almost the same as Electron's: WebView2 is a full Chromium too, with 7 processes |
| Memory: working set (same, MiB) | **72.8 / 78.8** | 357.2 / 685.4 | 337.3 / 645.4 | **KUI** |
| Processes | 1 | 7 (host + WebView2 browser process + crashpad + GPU + network + storage + renderer; **all descendants of the host**) | 4 | **KUI** |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 0.10% | 0.05% | Comparable |
| CPU, log stream starting from empty (one line every 50 ms) | **1.35%** | 25.6% | 25.7% | **KUI**; with the same page code, Tauri suffers from the forced layout on every line just like Electron (see the limits) |
| CPU, log stream at its cap | **4.79%** | 49.7% | 46.6% | **KUI**, as above |
| Updating 1000 cells: received by the background thread → done (in process, ms) | **0.18** | ≈1.5 (Channel delivery + the page changing the DOM; `recv → start` 0.64, including a clock calibration error of ±0.4 ms; the page changing the DOM 0.90) | 1.51 | **KUI**: but with the desktop at 66 Hz, getting on screen takes one frame (about 15 ms), so this difference cannot be seen on screen; Tauri's on-screen time was not measured |
| Update-path comparison (Rust `webview.eval`, not the same method) | — | ≈1.6 (`recv → start` 0.61, the page changing the DOM 1.00): no distinguishable difference from Channel | — | Comparable |
| Updating 1000 cells (hand-written windowing, the same kind of approach), in process (ms) | 0.18 | ≈1.0 (`recv → start` 0.56, changing the DOM 0.40) | 0.94 | **KUI** |
| Whole-frame CPU cost of updating 1000 cells: 10k-row full table / 1000-row full table / windowing (seconds) | 1.391 / 0.203 / ≈0 (VirtualList) | **0.219 / 0.047 / 0.031** | 0.203 / 0.031 / 0.016 | **Tauri** (Chromium) is better with the full-table approach: 10k rows of plain DOM take about 0.2 s of CPU per frame, KUI about 1.4 s (registered as a known KUI issue). The CPU time granularity is 15.6 ms, so for small values only the order of magnitude counts |
| Fidelity: color blocks with edge error ≤ 1 px (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | **13/13, 16/16, 16/16, 6/6** | 13/13, 16/16, 16/16, 6/6 | **Tauri**: the geometry matches the Chrome 157 reference (max edge error 1 px). **Different capture**: Tauri used DevTools (CDP) screenshots, KUI screen captures |
| Fidelity: share of pixels differing from the reference by > 32 | 0.42 / 0.41 / 0.44 / 6.89% | 0.00 / 0.00 / 0.00 / 6.12% | Same as left | In the log case the text as a whole sits 1 px higher than the reference (the scroll position differs by 1 px), same as Electron; the color block geometry is not wrong |
| Table scroll frame interval | 15.2 ms (p50, VirtualList) | Not measured (desktop not composited) | Not measured | — |

## Where the other side is strong (data from this round and known facts)

- **Size**: exe 4.2 MiB, zip 1.7 MiB, NSIS installer 1.42 MiB: about 8 times smaller than KUI's minimal zip of 13.5 MiB, and about 80 times smaller than Electron (minimal zip 138.2 MiB). The price is depending on the system WebView2: built in from Windows 10 1803 on, it has to be installed on older systems; by default the installer downloads the bootstrapper over the network.
- **Fidelity to the design**: what renders is Chromium, and the same HTML/CSS matches the Chrome reference geometry; KUI has deviations in the scrollbar width and of 1 to 4 px in the settings page text.
- **Long tables work without writing a virtual list**: 10k real rows finish layout, and updating 1000 cells costs about 0.2 s of CPU per frame, an order of magnitude lower than KUI's 1.4 s (the price is 515 MiB of memory).
- **Backend and permission model**: a Rust backend, a capabilities / permission manifest (commands are allowed by default and can be tightened with the app manifest; plugin commands need explicit permission), an official plugin system; official support for Windows, macOS, Linux, iOS and Android, while KUI has no mobile support.
- **Ecosystem and community**: npm / front-end frameworks / Rust crates; about 114k GitHub stars, MIT or Apache-2.0.
- **The cost of building should be stated too**: the first build needs Rust (about 600 MB) and the Windows C++ build tools; `tauri build` takes about 3 and a half minutes on this machine (4 parallel jobs, lto, cold cache) and produces NSIS and MSI at the same time.

## When to choose Tauri

The team is on the web stack and wants Chromium-level rendering consistency, while caring about distribution size (an installer of 1 to 2 MiB) and a Rust backend, and can accept depending on the system WebView2 and multiple processes (7 processes, 185 MiB idle); you need mobile; the interface has complex web content (rich text, charting libraries).

## When to choose KUI

Memory and process count need to be smaller, by up to an order of magnitude (120 MiB idle, 1 process); native code should drive the DOM directly, without IPC; there are continuously refreshing interfaces (log streams, market data) and CPU should stay low (log stream 1.35% against 25.6%); Lua scripting and the C ABI multi-language bindings are useful to you; you do not want to depend on the system WebView.

## Limits

- Part of the log stream CPU gap comes from how the reference page is written (appending line by line + reading `scrollHeight` right away), not from WebView2's ceiling; this round did not optimize the page for Chromium specifically, nor make an equivalent "change of approach" for KUI.
- The 518 ms delivery delay in "launch → ready line" is the measured behavior of the official `invoke` channel during the first layout of the 10k rows; it was not covered up by switching to unofficial communication such as synchronous XHR, and its exact queuing point inside WebView2 / wry was not pinned down (inference: the request is held up by the first layout on the page thread).
- The clock calibration error is about ±0.4 ms and only affects the split segments; it essentially cancels out in `done − start`.
- Tauri's startup data is with a warm file cache and the WebView2 user data directory from the 2nd launch on; KUI has no persistent cache of this kind.
- Both sides were measured on only one machine, in one kind of remote desktop session; a directly connected display was not measured.
