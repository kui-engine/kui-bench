# KUI 3.62.1 and Electron 45.8.2 compared

English | [简体中文](compare-kui-3.62.1-vs-electron-45.8.2.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/electron/2026-12-24-console/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Electron 45.8.2 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 306.5 |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 1119.2 |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 200.17 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 16.60 / 17.73 / 26.71; >25 ms 1 time |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 13, max edge error 0, pixel difference 0.00%; settings light 16/16, ≤1 px 16, max edge error 0, pixel difference 0.00%; settings dark 16/16, ≤1 px 16, max edge error 0, pixel difference 0.00%; log light 6/6, ≤1 px 6, max edge error 0, pixel difference 6.12% |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | — (this framework's implementation already is a full table of real controls; the main update metric already…) |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Updating 1000 cells: hand-written windowing (ms) | — (no hand-written windowing control group) | 16.67 |
| Hand-written windowing scroll p50 / p95 / p99 (ms) | — (no hand-written windowing control group) | 16.61 / 17.77 / 33.35; >25 ms 2 times |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | — (no separate 10k-row plain DOM control group) |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/electron/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-22) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Electron 45.8.2 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | 318.1 |
| Launch → first-frame marker on screen (ms) | 925.0 | 1122.2 |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | 212.20 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | 16.42 / 32.53 / 41.96; >25 ms 13 times |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | dashboard light 13/13, ≤1 px 13, pixel difference 0.00%; settings light 16/16, ≤1 px 16, pixel difference 0.00%; settings dark 16/16, ≤1 px 16, pixel difference 0.00%; log light 6/6, ≤1 px 6, pixel difference 6.12% |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 184.6 (10 samples; Chromium-based, Sogou always loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 492.9 (10 samples; Chromium-based, Sogou always loaded) |

<!-- /W19 -->
Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1); Electron from `results/electron-2026-12-22.md` (official Forge template, runtime 45.8.2 = Chromium 156, Release, unsigned). Both sides were measured on 2026-12-22, with a VirtualBox VM running on the machine throughout (system CPU about 6 to 10%); each raw JSON has the background state before and after the measurement.

**Three things to know before reading this table:**

1. **The desktop was not being composited**: while Electron was measured, the remote desktop session was not compositing the desktop (`desktopDisplayed=false`), so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals, screen-capture fidelity) is empty on the Electron side, left for the final uniform re-measurement. The "launch" and "update" rows below use the in-process segments both sides have; for KUI they come from the pass of the same day with the desktop not composited (`results/raw/kui/2026-12-22-desktop-off/`).
2. **The two sides write the table differently**: KUI's main implementation is `VirtualList` pool mode; Electron's main implementation is 10k real `div.row` elements (the way the reference implementation does it), with a hand-written windowing control group besides. The table lists them separately.
3. **The "native side" differs**: in KUI, C++ code changes the DOM directly; in Electron, the main process (Node) has the page script in the renderer process change the DOM over IPC (`spec/SPEC.md` §7.2 item 3).

| Metric | KUI 3.62.1 | Electron 45.8.2 | Who is better, and why |
|---|---|---|---|
| Distribution size: default directory / minimal directory (MiB) | 168.7 / 32.1 | 358.0 / 304.3 | **KUI**: Electron brings the whole of Chromium along; even minimized it is still about 10 times as large |
| Distribution size: zip (deflate 9) default / minimal (MiB) | 69.8 / 13.5 | 150.7 / 138.2 | **KUI**. Electron's official Forge zip is 151.4 MiB; the Squirrel installer could not be built on this machine (`spec/SPEC.md` §7.2 item 12) |
| Launch → window visible (ms, desktop not composited) | 649.0 | 331.5 | **Electron**: KUI's `Window::create()` takes the bulk at about 635 ms (only measured under remote desktop; registered as a known KUI issue) |
| Launch → `BENCH ready` received (ms, desktop not composited) | 705.3 | 489.7 | **Electron**: of which launch → `main.js` 95.7, app ready 168.9, window creation 78.6, page load 103.7, parsing and building the 10k-row DOM 48.5 |
| Launch → first frame on screen (ms) | 892.9 (desktop composited) | Not measured (desktop not composited) | — |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | 120.0 / 126.5 (VirtualList) | 185.4 / **493.2** (10k real DOM rows); hand-written windowing 191.1 | **KUI**; with the same windowing approach Electron is only about 65 MiB more (4 processes against 1) |
| Memory: working set (same, MiB) | 72.8 / 78.8 | 337.3 / 645.4 | **KUI** |
| Processes | 1 | 4 (main + GPU + renderer + network service) | — |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 0.05% | Comparable |
| CPU, log stream starting from empty (one line every 50 ms) | 1.35% | **25.7%** | **KUI**; the reference page reads `scrollHeight` and scrolls to the bottom right after appending each line, which forces a synchronous layout; in headless Chrome each append takes about 10 ms (`results/reference/log_cost.json`), and Electron's figure (about 5 to 23 ms of CPU per append, GPU and renderer processes included) is of the same order. The page was not optimized for Chromium specifically; see the limits below |
| CPU, log stream at its cap | 4.79% | **46.6%** | **KUI**, as above |
| Updating 1000 cells: received by the background thread → done (in process, ms) | 0.18 (UI thread handling 0.08) | 1.51 (of which received → page starts handling 0.42, i.e. main process → IPC → renderer process; the page changing the DOM 1.00) | **KUI**: but with the desktop at 66 Hz, getting on screen takes one frame (about 15 ms), so this difference cannot be seen on screen; KUI measured 16.15 ms on screen, Electron was not measured |
| Updating 1000 cells (hand-written windowing / VirtualList, the same kind of approach), in process (ms) | 0.18 | 0.94 | **KUI** |
| Whole-frame CPU cost of updating 1000 cells: 10k-row full table / 1000-row full table / windowing (seconds) | 1.391 / 0.203 / ≈0 (KUI's VirtualList) | **0.203 / 0.031 / 0.016** | **Electron** is better with the full-table approach: for the same 10k rows of plain DOM, Chromium takes about 0.2 s of CPU per frame, KUI about 1.4 s (registered as a known KUI issue). The granularity of CPU time is 15.6 ms, so for small values only the order of magnitude counts |
| Fidelity: color blocks with edge error ≤ 1 px (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | **13/13, 16/16, 16/16, 6/6** | **Electron**: it is Chromium, and its geometry matches the Chrome 157 reference pixel for pixel; KUI's 3 misses are the scrollbar width. **Different capture**: Electron used DevTools (CDP) screenshots, KUI screen captures |
| Fidelity: share of pixels differing from the reference by > 32 | 0.42 / 0.41 / 0.44 / 6.89% | 0.00 / 0.00 / 0.00 / 6.12% | In the log case Electron's log text as a whole sits 1 px higher than the reference (the scroll position differs by 1 px; after shifting the whole block by 1 px the difference is 0.02%); the color block geometry is not wrong |
| Table scroll frame interval | 15.2 ms (p50, VirtualList) | Not measured (desktop not composited) | — |

## Where the other side is strong (data from this round and known facts)

- **Fidelity to the design**: Electron is Chromium, and the same HTML/CSS matches the Chrome reference geometry pixel for pixel; KUI is its own layout engine and mostly matches, with deviations in the scrollbar width and the settings page text. When it has to look "exactly like in the browser", Electron carries no risk.
- **Long tables work without writing a virtual list**: 10k real rows finish layout in Chromium (`scrollHeight` = 320 000), and updating 1000 cells costs about 0.2 s of CPU per frame, an order of magnitude lower than KUI's 1.4 s. The price is 493 MiB of memory (KUI's VirtualList: 126 MiB).
- **Faster cold start to the window** (this machine, desktop not composited): about 330 ms to the window, against about 650 ms for KUI.
- **Ecosystem and tools**: npm, the mature Chrome DevTools, Playwright's experimental support for Electron, and teams widely familiar with the web stack (based on each project's official material as of 2026-12). KUI has none of these.
- What this table did not measure, which should also be stated plainly: there is no data yet on Electron's scrolling and on-screen latency (desktop not composited), so no claim about which one is smoother can be made from it.

## When to choose Electron

The team is already on the web stack, depends on the npm ecosystem or needs rendering that is fully consistent with the browser; it is not sensitive to installer size (a zip of about 150 MiB) or memory (185 MiB idle, 4 processes); the interface contains a lot of complex web content (rich text, charting libraries).

## When to choose KUI

Size and memory need to be an order of magnitude smaller (zip about 14 MiB, private commit about 120 MiB); native code should drive the DOM directly, without IPC round trips; there are continuously refreshing interfaces (log streams, market data) and CPU should stay low; Lua scripting and the C ABI multi-language bindings are useful to you.

## Limits

- Part of the log stream CPU gap comes from how the reference page is written (appending line by line + reading `scrollHeight` right away), not from Chromium's ceiling; KUI 3.62.1 suffered from the same pattern too (100% in 3.62.0). A page optimized for Chromium specifically (batched appends, `contain`, merging scrolls with `requestAnimationFrame`) would be much lower; this round did not do that, nor an equivalent "change of approach" for KUI.
- Electron's startup data is with a warm file cache and the user data directory (cache, GPU shader cache) from the 2nd launch on; KUI has no persistent cache of this kind.
- Both sides were measured on only one machine, in one kind of remote desktop session; a directly connected display was not measured.
