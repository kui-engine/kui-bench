# KUI 3.62.1 and Wails 3.1.0 compared

English | [简体中文](compare-kui-3.62.1-vs-wails-3.1.0.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/wails/2026-12-24-console/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Wails 3.1.0 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 1284.9 |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 1517.1 |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 199.93 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 16.65 / 17.92 / 33.39; >25 ms 2 times |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 13, max edge error 0, pixel difference 0.00%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.00%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.00%; log light 6/6, ≤1 px 6, max edge error 0, pixel difference 6.12% |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | — (this framework's implementation already is a full table of real controls; the main update metric already…) |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | — (no separate 10k-row plain DOM control group) |
| Updating 1000 cells: hand-written windowing (ms) | — (no hand-written windowing control group) | 16.46 |
| Hand-written windowing scroll p50 / p95 / p99 (ms) | — (no hand-written windowing control group) | 16.61 / 31.93 / 33.60; >25 ms 3 times |
| Updating 1000 cells: update-path comparison (ms) | — (no update-path control group) | 199.88 |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | — (no separate 10k-row plain DOM control group) |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/wails/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-23) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Wails 3.1.0 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | — (not measured) |
| Launch → first-frame marker on screen (ms) | 925.0 | — (not measured) |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | — (not measured) |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | — (not measured) |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | — (not measured) |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 233.1 (5 samples; Chromium-based, Sogou always loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 526.8 (5 samples; Chromium-based, Sogou always loaded) |

<!-- /W19 -->
Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1); Wails from `results/wails-2026-12-23.md` (official `wails3 init -t vanilla` template, Wails v3.1.0, Go 1.26.12, system WebView2 159.0.4402.72, Release, unsigned); the Tauri 2.13.1 column comes from `results/tauri-2026-12-22.md`, as the closest reference (also "a system WebView2 shell + the same web page"). A VirtualBox VM was running on the machine throughout (system CPU about 6 to 10%); each raw JSON has the background state before and after the measurement.

**Five things to know before reading this table:**

1. **The desktop was not being composited**: while Wails was measured, the remote desktop session was not compositing the desktop (`desktopDisplayed=false`, checked before each metric started), so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals, screen-capture fidelity) is empty on the Wails side. The "launch" and "update" rows below use the in-process segments both sides have; for KUI they come from the pass of the same day with the desktop not composited (`results/raw/kui/2026-12-22-desktop-off/`). Fidelity used CDP screenshots instead (`capture=devtools`), a different method from KUI's screen capture.
2. **The two sides write the table differently**: KUI's main implementation is `VirtualList` pool mode; Wails's main implementation, like Tauri's and Electron's, is 10k real `div.row` elements, with a hand-written windowing control group besides.
3. **The "native side" differs**: in KUI, C++ code changes the DOM directly; in Wails, Go has the page script in WebView2 change the DOM through the event system (`app.Event.Emit`) (`spec/SPEC.md` §7.8 item 3). There is also a `window.ExecJS` comparison, which is not the same method.
4. **What "window visible" means**: Wails does not show the window before the first page load completes (`NavigationCompleted`) (the official workaround for the first paint; in the source it is `Hide` and then `Show`). The dashboard (10k rows) window appears at about 1285 ms, later than `BENCH ready` (about 514 ms), because the window waits for the 10k rows to finish layout; the settings screen window appears at the same time as ready (about 490 ms, measured with a probe). It cannot be compared with Tauri's "empty window at 58 ms".
5. **The delivery delay of ready is small**: Wails's `Call` (page → Go) is an HTTP request from the page to the asset server and does not wait for the first full-page layout, so `built → gorecv` is only 2.4 ms; Tauri's `invoke` waits for the first layout, and the same thing takes 518 ms. So for Wails "launch → ready received" essentially matches the time the page reports itself, and needs no explanation as for Tauri.

| Metric | KUI 3.62.1 | Wails 3.1.0 | Tauri 2.13.1 (reference) | Who is better, and why |
|---|---|---|---|---|
| Distribution size: default / minimal directory (MiB) | 168.7 / 32.1 | **9.81 / 9.81** (only `bench.exe`, with the front end and fonts embedded in it) | 4.2 / 4.2 | Against KUI: **Wails**. Against Tauri: Tauri is less than half the size (the Go runtime and Wails itself take about 6 MiB). **The WebView2 runtime is not included** (it relies on the one installed on the system, same as Tauri) |
| Distribution size: zip (deflate 9) (MiB) | 69.8 / 13.5 | **3.94 / 3.94** | 1.7 / 1.7 | As above |
| Official installer (MiB) | None (zip is used) | **NSIS `-installer.exe` 5.65** (`wails3 package`, NSIS must be installed separately; the package carries the WebView2 bootstrapper and installs the runtime if it is missing; no MSI) | NSIS 1.42; MSI 2.02 | **Tauri** |
| Launch → window visible (ms, desktop not composited) | 649.0 | 1285.0 (dashboard; the window is shown only after the page load completes, see above) | 58.4 (empty window) | Not comparable |
| Launch → `BENCH ready` received (ms) | 705.3 | **513.7** (launch → main 37.5 + platform init 20.1 + window creation 0.04 + page load 380.2 (creating the WebView2 environment and control included) + content build 70.2; in-process timing 471.5; delivery 2.4) | 979.4 (page's own report about 466) | **Wails** faster than KUI; comparable to Tauri's own page report (466) |
| Launch → first frame on screen | 892.9 (desktop composited) | Not measured (desktop not composited) | Not measured | — |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | **120.0 / 126.5** (VirtualList) | 233.1 / 525.1 (10k real DOM rows); hand-written windowing 241.8 | 185.2 / 514.6; windowing 193.0 | **KUI**. Wails uses about 48 MiB more than Tauri, almost all of it in the host process: Go host 52.1 MiB against Rust host 5.6 MiB (taken per process after the settings screen had been idle for 6 s, `memory_full_info().private`; the WebView2 child processes are the same on both sides) |
| Memory: working set (same, MiB) | **72.8 / 78.8** | 365.5 / 652.5 | 357.2 / 685.4 | **KUI** |
| Processes | 1 | 7 (host + WebView2 browser, crashpad, GPU, network, storage, renderer; all descendants of the host) | 7 | **KUI** |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 3.49% (see limit 1: occasional bursts of about 1 s of CPU in the window, not a sustained load) | 0.10% | Comparable (in these 5 rounds Wails hit one burst in every round; Tauri has them too, but its 5 rounds that time did not hit one) |
| CPU, log stream starting from empty (one line every 50 ms) | **1.35%** | 24.5% | 25.6% | **KUI**; same page code, Chromium forces a layout on every line |
| CPU, log stream at its cap | **4.79%** | 49.8% | 49.7% | **KUI**, as above |
| Updating 1000 cells: received by the background thread → done (in process, ms) | **0.18** | 1.80 (event system; `recv → start` 0.72, including a calibration error of ±0.4 ms; the page changing the DOM 1.00) | ≈1.5 | **KUI**; with the desktop at 66 Hz getting on screen takes one frame (about 15 ms), so this difference cannot be seen on screen; Wails's on-screen time was not measured |
| Update-path comparison (Go `window.ExecJS`, not the same method) | — | 1.77 (`recv → start` 0.63, changing the DOM 1.00) | ≈1.6 (`webview.eval`) | No distinguishable difference from the event system |
| Updating 1000 cells (hand-written windowing), in process (ms) | 0.18 | 1.20 (`recv → start` 0.69, changing the DOM 0.40) | ≈1.0 | **KUI** |
| Whole-frame CPU cost of updating 1000 cells: 10k-row full table / 1000-row full table / windowing (seconds) | 1.391 / 0.203 / ≈0 (VirtualList) | **0.188 / 0.078 / 0.062** | 0.219 / 0.047 / 0.031 | **Wails / Tauri** (Chromium) are better with the full-table approach (KUI's 10k rows of plain DOM take about 1.4 s, registered as a known KUI issue). The CPU time granularity is 15.6 ms, so for small values only the order of magnitude counts |
| Fidelity: color blocks with edge error ≤ 1 px (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | **13/13, 16/16, 16/16, 6/6** (max edge error 1 px) | 13/13, 16/16, 16/16, 6/6 | **Wails / Tauri**. **Different capture**: Wails used DevTools (CDP) screenshots, KUI screen captures |
| Fidelity: share of pixels differing from the reference by > 32 | 0.42 / 0.41 / 0.44 / 6.89% | 0.00 / 0.00 / 0.00 / 6.12% | Same as left | In the log case the text as a whole sits 1 px higher than the reference, same as Tauri and Electron |
| Table scroll frame interval | 15.2 ms (p50, VirtualList) | Not measured (desktop not composited) | Not measured | — |

## Capabilities (measured)

- **Hot reload (`wails3 dev`, with the template's Vite front end, Debug build, observed with the MCP's `js_eval` under `WAILS_MCP=1`)**:
  - changing `index.html`: full page refresh in about 80 ms, **page state lost**;
  - changing `main.js` (ts): full page refresh in about 123 ms, state lost;
  - changing CSS `import`ed in `src/`: about 70 ms, **Vite HMR, the state in the input box is kept**;
  - changing the template's `public/style.css`: no effect within 15 s (Vite does not watch `public/`; not a bug);
  - changing Go code: the old process exits at about 6.6 s, the new process appears at about 6.9 s and can be connected at about 7.4 s; **recompiled and restarted, state lost**;
  - `wails3 dev` cold start (the first time, with `npm install` and Vite starting up) 27.6 s, warm start 8 to 9 s.
  - Release builds have no hot reload (the front-end proxy and file watching of `dev` exist only in dev mode).
- **Official MCP (v3, Experimental, build tag `mcp`, enabled with the environment variable `WAILS_MCP=1`)**:
  - listens on `127.0.0.1:9099/mcp`, streamable HTTP; without a token, local processes can connect directly; with `WAILS_MCP_TOKEN` set, requests without the token get 401;
  - **16 tools**: `app_info`, `windows_list`, `window_control` (22 kinds of actions such as focus, show, resize, reload, open DevTools), `js_eval`, `dom_html`, `dom_query`, `mouse_move`, `mouse_click`, `mouse_drag`, `mouse_scroll`, `keyboard_type`, `keyboard_press`, `call_bound_method`, `emit_event`, `wait_for_event`, `screenshot_dom`;
  - tested and passing: listing the tools, `app_info`, `windows_list`, `dom_query`, `js_eval` (3 to 14 ms), `mouse_click` (about 300 ms), `keyboard_type` (170 to 510 ms), `window_control reload`, `wait_for_event`; `call_bound_method` and `emit_event` were called, but their effects in the application were not checked one by one;
  - **`screenshot_dom` returns a snapshot of the DOM structure, not a pixel screenshot**;
  - build prerequisite: `-tags mcp`, exe about +1.8 MiB (11.6 against 9.8 MiB); by default the MCP is not in Release builds;
  - also: the program can use WebView2's CDP (`--remote-debugging-port`, through `Windows.AdditionalBrowserArgs`); this benchmark uses it for the fallback capture.
- **Plugins and extensions**: Go packages and the Go ecosystem; `Services` (JS/TS bindings generated automatically for exported methods; this benchmark uses `Call.ByName`); built-in events, dialogs, tray, menus, system notifications and so on; there is no official capability system tightened by a permission manifest like Tauri's.
- **Platforms**: Windows, macOS, Linux; the official documentation also lists iOS and Android (v3, not tested in this round); macOS and Linux also have an experimental CGO-free backend (`WAILS_PUREGO=1`).
- **License**: MIT.

## Where the other side is strong (data from this round and known facts)

- **Size**: exe 9.8 MiB, zip 3.9 MiB: about 3.4 times smaller than KUI's minimal zip of 13.5 MiB, and about 35 times smaller than Electron (minimal zip 138.2 MiB); the price is depending on the system WebView2.
- **Fidelity to the design**: what renders is Chromium, and the same HTML/CSS matches the Chrome reference geometry; KUI has deviations in the scrollbar width and of 1 to 4 px in the settings page text.
- **Simple backend code**: Go's exported methods automatically become bindings the front end can call, the event system works on both sides, and the page code is no different from desktop web development; in this round one `main.go` of about 320 lines covered the contract.
- **Official built-in MCP**: it can list windows, query the DOM, run JS and simulate clicks and typing, and connects to AI tools out of the box (KUI's DevTools MCP is the counterpart, on another protocol; the two follow similar ideas).
- **Ready arrives fast at launch, and its delivery does not queue**: ready is received at 514 ms, about 190 ms faster than KUI (same screen, same machine; the window appears late because it waits for the page load to complete).
- **Long tables work without writing a virtual list**: with 10k real rows, updating 1000 cells costs about 0.19 s of whole-frame CPU, an order of magnitude lower than KUI's 1.4 s (the price is 525 MiB of memory).
- **Ecosystem**: npm / front-end frameworks / Go modules; MIT.
- **The cost of building should be stated too**: the first time you need Go (the official zip is about 75 MB) and the Wails CLI (`go install`, a module cache of about a few hundred MB); `wails3 package` also needs NSIS installed separately; no C compiler is needed on Windows. A warm-cache rebuild with `wails3 build` takes about 5.4 s (measured once on this machine; the first cold-cache build was not timed separately).

## When to choose Wails

The team is on a Go + web stack and wants Chromium-level rendering consistency, a small exe (zip about 4 MiB), a backend in Go and automatically generated bindings; can accept depending on the system WebView2 and multiple processes (7 processes, 233 MiB idle); wants an AI debugging entry point such as the official MCP; needs to run across Windows, macOS and Linux (plus the mobile platforms the official documentation lists).

## When to choose KUI

Memory and process count need to be smaller, by up to an order of magnitude (120 MiB idle, 1 process); there are continuously refreshing interfaces (log streams, market data) and CPU should stay low (log stream 1.35% against 24.5%); native code should drive the DOM directly, without IPC; Lua scripting and the C ABI multi-language bindings are useful to you; you do not want to depend on the system WebView.

## Limits

1. **The 3.49% idle CPU**: with the 10k-row dashboard, the renderer process has a burst of about 1 s of CPU every so often (sampling CPU in consecutive 5 s slices, most are 0, with an occasional slice of 0.5 to 1 s); both Wails and Tauri have it, and hitting one burst within the 30 s window gives about 3%. The JS side is idle according to CDP sampling (`Profiler`, and a `TaskDuration` increase of 0.0001 s in `Performance.getMetrics`); which thread inside WebView2 the bursts come from was not pinned down (reading the thread descriptions failed). Tauri's 0.10% is because its 5 rounds that time did not hit one, and should not be read as a stable difference between the two.
2. Part of the log stream CPU gap comes from how the reference page is written (appending line by line and reading `scrollHeight` right away), not from WebView2's ceiling; the page was not optimized for Chromium specifically, nor was an equivalent "change of approach" made for KUI.
3. The clock calibration error is about ±0.4 ms (synchronous XHR, shortest round trip) and only affects the split segments; it essentially cancels out in `done − start`.
4. Wails's data is with a warm file cache and the WebView2 user data directory from the 2nd launch on; KUI has no persistent cache of this kind.
5. Only one machine and one kind of remote desktop session were measured; a directly connected display was not measured; the screen-based metrics are left empty, and no fallback method is passed off as them.
6. Hot reload and the MCP were tested with temporary Debug / `mcp`-tagged builds (`.cache/build/wails-dev/`, `wails-cap/`), not with the exe used for the measurements.
