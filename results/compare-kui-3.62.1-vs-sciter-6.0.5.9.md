# KUI 3.62.1 and Sciter.JS v6.0.5.9 compared

English | [简体中文](compare-kui-3.62.1-vs-sciter-6.0.5.9.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/sciter/2026-12-24-console-raster/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Sciter.JS v6.0.5.9 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 164.0 [skia-raster variant] |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 417.3 [skia-raster variant] |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 99.20†45/50 [skia-raster variant] |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 16.78 / 33.30 / 35.46; >25 ms 9 times [skia-raster variant] |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 13, max edge error 1, pixel difference 3.72%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.97%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 1.02%; log light 6/6, ≤1 px 6, max edge error 1, pixel difference 9.40% [skia-raster variant] |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | 382.96 [skia-raster variant] |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | 1349.82 [skia-raster variant] |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | 16.99 / 33.47 / 34.12; >25 ms 10 times [skia-raster variant] |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | dashboard light 13/13, ≤1 px 13, max edge error 1, pixel difference 3.72% [skia-raster variant] |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | 416.8 (33.8 MiB) / 5578.6 (947.2 MiB) [skia-raster variant] |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/sciter/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-22) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Sciter.JS v6.0.5.9 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | 317.6 |
| Launch → first-frame marker on screen (ms) | 925.0 | 516.8 |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | 92.17 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | 15.22 / 30.77 / 36.27; >25 ms 12 times |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | dashboard light 13/13, ≤1 px 13, pixel difference 3.28%; settings light 16/16, ≤1 px 16, pixel difference 0.88%; settings dark 16/16, ≤1 px 16, pixel difference 0.95%; log light 6/6, ≤1 px 6, pixel difference 9.02% |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 81.6 (5 samples; Sogou not loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 94.6 (5 samples; Sogou not loaded) |

<!-- /W19 -->
Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1) and from the pass of the same day with the desktop not composited in `results/compare-kui-3.62.1-vs-electron-45.8.2.md`; Sciter from `results/sciter-2026-12-22.md`, with the raw data in `results/raw/sciter/2026-12-22/`. The Sciter implementation and its change log are in `spec/SPEC.md` §7.3.

**Four things to know before reading this table:**

1. **The desktop was not being composited**: while Sciter was measured, the remote desktop session was not compositing the desktop, so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals, screen-capture fidelity) is empty; we neither waited idly nor passed off another capture method as these. For fidelity, Sciter's own off-screen rendering of the root element to PNG (the `shot` command, written in the results as a synonym of `capture=devtools`) serves as the fallback; it does not include the window frame and differs from KUI's screen capture.
2. **The two sides write the table differently**: KUI's main implementation is `VirtualList` pool mode; Sciter's main implementation is the official `behavior:virtual-list` (a `Tape` class written in script). Both sides also have control groups with full tables of 1000 and 10k real DOM rows (on separate rows of the table). **Under Sciter's virtual list `scrollHeight` is not the total height** (5120, not 320000), so it cannot serve as the criterion for "the content finished layout".
3. **The "native-side update" measures different paths**: KUI's C++ code changes the DOM directly; Sciter's full-table control group also changes the DOM directly from C++ with `set_text` (same method, comparable); but in Sciter's **main implementation (virtual list), the data lives in the script, following the official approach**: the native side only calls the script function `benchUpdate(seq)`, and the script changes the data and `patch`es the rows in the viewport, so only the few dozen cells in the viewport (buffer included) are actually changed, not 1000. The main metric `update` therefore cannot be compared directly with KUI's `update` (`spec/SPEC.md` §7.3 item 9).
4. **Graphics backend**: default settings; `Window.this.graphicsBackend` reads `windows-dx11-angle-skia` (Skia running on ANGLE / D3D11, a GPU path). A separate group with "another backend" (software raster) is listed after the table and is not in the main table; the backend was not switched to improve scores either.

| Metric | KUI 3.62.1 | Sciter.JS v6.0.5.9 | Who is better, and why |
|---|---|---|---|
| Distribution size: default directory / minimal directory (MiB) | 168.7 / 32.1 | **19.0 / 19.0** (`sciter.dll` 18.7 + host exe 0.3 + page + fonts) | **Sciter**: the engine is one DLL. `sciter.dll` only imports Windows system DLLs and needs no VC++ runtime; the host exe of this benchmark is a `/MD` build and needs the VC++ runtime on the system (not included in the size, same as for KUI) |
| Distribution size: zip (deflate 9) default / minimal (MiB) | 69.8 / 13.5 | **8.1 / 8.1** | **Sciter** |
| Launch → window visible (ms, desktop not composited) | 649.0 | **333.1** | **Sciter**: window creation 186 ms, against about 635 ms for KUI's `Window::create()` (registered) |
| Launch → `BENCH ready` received (ms, same) | 705.3 | **375.7** | **Sciter**: of which platform init 33.9, window creation 185.7, page load 94.2, content build (data and the first rows) 52.8 |
| Launch → first frame on screen (ms) | 892.9 (desktop composited) | Not measured (desktop not composited) | — |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | 120.0 / 126.5 | **83.8 / 95.5** | **Sciter**; 1 process on both sides. Per round 82.8 to 86.5 / 93.9 to 96.1, stable |
| Memory: working set (same, MiB) | 72.8 / 78.8 | **57.5 / 74.7** | **Sciter** |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 0.05% | Comparable (15.6 ms granularity) |
| CPU, log stream starting from empty (one line every 50 ms) | **1.35%** | 15.9% | **KUI**. Here Sciter is lower than Electron (25.7%) and an order of magnitude higher than KUI; two other scrolling approaches were tried (`scroll_to_view`, and `set_scroll_pos` without forcing layout), with CPU at the cap of 17.8% / 17.1%, the same as the main implementation's 17.7%, which shows that the cost is not in that one scroll call (it is the cost of appending + removing the first line + repainting itself, not broken down further) |
| CPU, log stream at its cap | **4.79%** | 17.8% | **KUI**, as above |
| Updating 1000 cells (main implementation): received by the background thread → done (in process, ms) | **0.18** (UI thread handling 0.08) | 19.2 (received → UI thread starts handling 4.9, the script changing the data and patching the viewport rows 15.0) | **KUI**, but **not the same method** (see item 3 above): for Sciter this is "native code calls the script, the script changes the rows in the viewport"; received → starts handling is spread evenly over 0.1 to 7.6 ms, which looks like the callback waiting for the next idle point of the event loop (an inference; the source was not checked) |
| Updating 1000 cells (full table of 1000 real DOM rows, native code calls `set_text` directly, same method): received → done (ms) | **1.15** (UI thread handling 1.05) | 56.2 (received → starts handling 33.6, changing 22.2) | **KUI**: both change 1000 real cells directly from native code; Sciter's `set_text` takes about 22 µs per cell, KUI's about 1 µs. The 33.6 ms of received → starts handling is presumably the UI thread still rendering the frame of the previous update (with this approach the frame after an update takes 0.36 s of CPU, see the next row) |
| Whole-frame CPU cost of updating 1000 cells: virtual list / 1000-row full table / 10k-row full table (seconds) | ≈0 / 0.203 / 1.391 | 0.078 / 0.359 / 6.000 | **KUI**: the frame after a full-table update is more expensive in Sciter (6.0 s of CPU for 10k rows, about 4 times KUI's); on both sides it grows with the total number of table rows |
| 10k rows of plain DOM: first full-page layout (ms) / private commit (MiB) | 3287.6 / 1014.0 | 5217.6 / 1009.7 | Memory comparable, **KUI** finishes the first layout faster; Sciter is very stable over 5 rounds at 5199 to 5280 ms. First layout of the virtual list: Sciter 89.0 ms (buffer rows included), KUI 11.3 ms |
| Fidelity: color blocks with edge error ≤ 1 px (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | **13/13, 16/16, 16/16, 6/6** (off-screen rendering capture) | **Sciter**: every color block is within ≤ 1 px edge error of the Chrome reference (max 1); KUI has the scrollbar width (right edge +7 px) |
| Fidelity: share of pixels differing from the reference by > 32 | **0.42 / 0.41 / 0.44 / 6.89%** | 3.72 / 0.97 / 1.02 / 9.40% | **KUI**, but with different captures (KUI screen capture, Sciter off-screen rendering). Sciter's differences are in the text: the dashboard text as a whole sits about 1 px higher (2.86% after moving the image down 1 px), the log text about 2 px higher (5.47% after moving it down 2 px), and the rest is glyph antialiasing; the settings page text almost matches Chrome (0.97%) |
| Processes | 1 | 1 | Same |
| Scroll frame interval, update on screen | 15.2 ms, 16.15 ms | Not measured | Desktop not composited |

### Separate group: default graphics backend vs software raster (alternating in the same period, medians of 5 rounds each; not in the main table)

`--sciter-gfx skia-raster` gives the actual backend `windows-raster-skia` (`gdi` also ends up at this layer; `d2d` / `warp` report `windows-unknown` with this `sciter.dll` on this machine, not investigated further).

| Metric | Default (`windows-dx11-angle-skia`) | `skia-raster` |
|---|---:|---:|
| Launch → `BENCH ready` (ms) | 352.3 | 178.8 |
| Private commit: settings screen / dashboard with 10k rows (MiB) | 82.2 / 94.2 | 15.1 / 33.9 |
| CPU: log stream at its cap (% of one core) | 18.2 | 40.0 |
| CPU: idle (dashboard with 10k rows) | 0.0 | 0.0 |

The default GPU path uses about 67 MiB more private commit than software raster and starts about 170 ms slower, in exchange for half the CPU usage on continuous repainting such as the log stream. This group only shows how the choice of backend affects the results; **the main table always uses the default backend**.

## Where the other side is strong (data from this round and known facts)

- **Size and startup**: zip 8.1 MiB, window at 333 ms, against KUI's 13.5 MiB and 649 ms. The engine is one 19 MB DLL, usable as soon as it is unpacked, with no runtime needed beyond the host.
- **Memory**: settings screen private commit 84 MiB (KUI 120), 10k-row dashboard 95.5 MiB (KUI 126.5); with software raster only 15 / 34 MiB.
- **Geometric fidelity**: the 13/13, 16/16, 16/16, 6/6 color blocks all have an edge error ≤ 1 px, closer to Chrome than KUI (11/13, 5/6), but the layout has to be rewritten with Sciter's own `flow` / `*` units instead of using the web CSS as is (`spec/SPEC.md` §7.3 lists 16 changes in total, 4 of them layout dialect).
- **Native code operates the DOM directly**: the same kind as KUI, which Electron / Tauri / Wails do not have; `SciterPostCallback` is the official cross-thread entry point, and `element::set_text` / `set_html` change the interface directly.
- **History and users**: since 2006; the official website lists users such as Norton, Avast, ESET, BitDefender, TeamViewer, Samsung, HP and VMWare (Sciter website home page, retrieved 2026-12-22; only official sources are quoted).
- **Built-in inspector**: `inspector.exe` comes with the SDK, and an application in debug mode connects to it to look at the DOM / logs / breakpoints; KUI's DevTools are CDP-style and programmable.

## When to choose Sciter

You want a small size (a zip of ten-odd MiB), low memory and a single process, you have a C++ host, you can accept Sciter's CSS dialect (`flow` / `*` units) and QuickJS scripting, and you do not need "fully consistent with the web"; you can accept that the engine binary is closed source (EULA: free for commercial use, attribution in About) and that the source costs money.

## When to choose KUI

You want native code to update the interface fast (1000 cells in 0.2 ms against 19 ms, or 1.2 ms against 56 ms), low CPU for continuously refreshing log streams (4.8% against 17.8%) and a faster first layout of long plain DOM tables; you want a programmable debugging interface (CDP-style DevTools + the bundled MCP); you want one public SDK across Windows / macOS / Linux with C / C++ / Go / Rust bindings.

## Limits

- The desktop was not being composited: first frame on screen, update on screen, scroll frame intervals and screen-capture fidelity are empty, left for the uniform re-measurement (`python harness/bench.py measure sciter --resume --metrics startup,update,update-full,update-plain10k,scroll,scroll-plain10k,fidelity,fidelity-plain10k,table10k --rounds 5 --date 2026-12-22`, after deleting the corresponding old JSON).
- Sciter's main update path is "native code calls the script", not native code changing the DOM directly; a same-method comparison can only use the full-table control groups.
- The log stream is native C++ driving the DOM (same as KUI), not script; Sciter's script version of the log stream was not measured.
- Only the default graphics backend was measured; software raster is a separate group. The `d2d` / `warp` layers did not take effect with this `sciter.dll` on this machine.
- One machine, one kind of remote desktop session; the cause of the 0.1 to 7.6 ms posting delay of `SciterPostCallback` was not investigated.
- The KUI data comes from the same day but was not measured alternately with Sciter in the same period (only the "separate group" is an A/B in the same period).
