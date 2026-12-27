# KUI 3.62.1 and Slint 1.19.1 compared

English | [简体中文](compare-kui-3.62.1-vs-slint-1.19.1.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/slint/2026-12-24-console-sw/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Slint 1.19.1 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 107.6 [software-rendering variant] |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 346.6 [software-rendering variant] |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 16.72 [software-rendering variant] |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 16.69 / 17.92 / 25.26; >25 ms 1 time [software-rendering variant] |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 11, max edge error 15, pixel difference 3.47%; settings light 6/16, ≤1 px 6, max edge error 0, pixel difference 1.72%; settings dark 6/16, ≤1 px 6, max edge error 0, pixel difference 3.44%; log light 6/6, ≤1 px 5, max edge error 15, pixel difference 8.09% [software-rendering variant] |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | 33.37 [software-rendering variant] |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | 58.28 [software-rendering variant] |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | — (in every attempt the samples lacked screen observations or had too few changed frames (not a desktop dropout: the timeline shows the desktop composited throughout, see measure.log)) |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | dashboard light 13/13, ≤1 px 11, max edge error 15, pixel difference 3.47% [software-rendering variant] |
| Fidelity: settings screen skin control group | — (no settings-screen skin control group) | settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.68%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.74% [software-rendering variant] |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | — (in every attempt the samples lacked screen observations or had too few changed frames (not a desktop dropout: the timeline shows the desktop composited throughout, see measure.log)) |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/slint/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-23) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Slint 1.19.1 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | — (not measured) |
| Launch → first-frame marker on screen (ms) | 925.0 | — (not measured) |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | — (not measured) |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | — (not measured) |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | — (not measured) |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 90.3 (5 samples; Sogou not loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 112.4 (5 samples; Sogou not loaded) |

<!-- /W19 -->
Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1; the in-process segments come from the pass of the same day with the desktop not composited, `results/raw/kui/2026-12-22-desktop-off/`); Slint from `results/slint-2026-12-23.md` (Slint 1.19.1, Rust 1.100.1, structured like the official slint-rust-template, Release, default features, default renderer femtovg / OpenGL). A VirtualBox VM was running on the machine throughout (system CPU about 6 to 10%); each raw JSON has the background state before and after the measurement.

**Five things to know before reading this table:**

1. **The desktop was not being composited**: while Slint was measured, the remote desktop session was not compositing the desktop stably, so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals, screen-capture fidelity) is empty on the Slint side, left for the final uniform re-measurement. For fidelity, Slint's own `Window::take_snapshot()` was used for the capture (marked `capture=devtools`; what it captures is "the window content rendered by the framework itself"), while KUI's fidelity uses a screen capture, so the two are not quite the same method.
2. **Slint is not the web**: the interface was rewritten in the declarative `.slint` language, with no DOM / CSS; the main implementation of the settings screen uses the official std-widgets (fluent style), whose **control colors and corner radii cannot be changed item by item**, so part of the difference from the design is "the official controls are not this design"; there is also a comparison that draws the controls from basic elements to the design (`--skin design`), listed separately.
3. **Table approach**: both main implementations use their own official virtualized approach (KUI `VirtualList` pool mode, Slint `ListView`); there are also full-table comparisons "without a virtual list" (KUI plain DOM, Slint `ScrollView` + `for`).
4. **"First full-page layout" is measured differently**: KUI lays out once synchronously; Slint has no equivalent entry point, so what is recorded is the first frame rendered (including instantiating the visible rows, layout and issuing draw commands, not including presenting to the screen). The table lists it but does not compare the figures directly.
5. **Slint's default renderer has a high startup cost on this machine**: the window takes about 0.76 s to appear; the same exe with `SLINT_BACKEND=winit-software` (CPU software rendering) takes only about 65 ms, with 8 MiB of private memory against 90 MiB. The main table uses the default renderer (it is what users get); the software rendering figures are listed separately in the section below. This machine is a mixed environment of remote desktop plus a discrete GPU, where GL initialization may cost more than on a machine with a directly connected display; only this one machine was measured.

| Metric | KUI 3.62.1 | Slint 1.19.1 | Who is better, and why |
|---|---|---|---|
| Distribution size: default directory / minimal directory (MiB) | 168.7 / 32.1 | **14.0 / 14.0** (only `bench.exe`, with the fonts and the interface compiled in; it imports `VCRUNTIME140.dll` and needs the VC++ Redistributable, not included in this table) | **Slint**, about 2.3 times smaller (against the minimal directory) |
| Distribution size: zip (deflate 9) default / minimal (MiB) | 69.8 / 13.5 | **6.8 / 6.8** | **Slint**, about 2 times smaller |
| Launch → window visible (ms, desktop not composited) | 649.0 | 802.3 (software rendering 64.5) | **KUI** (against the default renderer); Slint with software rendering is an order of magnitude faster |
| Launch → `BENCH ready` received (ms) | 705.3 | **235.6** (software rendering 77.1) | **Slint**: the content is built before the window appears (the event loop has not started yet); ready does not mean the user sees the interface, so read it together with the previous row |
| Launch → first frame on screen | 892.9 (desktop composited) | Not measured (desktop not composited) | — |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | 120.0 / 126.5 (VirtualList) | **91.0 / 112.8** (ListView); software rendering 8.0 / 12.1 | **Slint** (about 25% less with the default renderer, an order of magnitude less with software rendering) |
| Memory: working set (same, MiB) | 72.8 / 78.8 | **56.5 / 66.6**; software rendering 24.3 / 27.8 | **Slint** |
| Processes | 1 | 1 | Comparable |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 0.00% | Comparable (Slint produces no frames when there is no activity) |
| CPU, log stream starting from empty (one line every 50 ms) | **1.35%** | 3.70% | **KUI** |
| CPU, log stream at its cap | 4.79% | **3.70%** | **Slint** slightly lower (5-round range: Slint 3.2 to 4.7%, KUI 4.2 to 5.1%; the ranges overlap, so do not read this as a significant difference) |
| Updating 1000 cells: received by the background thread → done (in process, ms) | **0.18** | 0.32 (`recv → start` 0.09 + UI thread changing the data and interface 0.24) | **KUI**, by 0.14 ms; with the desktop at 66 Hz getting on screen takes one frame (about 15 ms), so it cannot be seen on screen; on-screen time was not measured on either side |
| Updating 1000 cells, full-table comparison (in process, ms) | KUI plain DOM, 1000 rows: 1.07 | Slint `for`, 1000 rows: 1.27 (changed on the UI thread) | Comparable |
| Whole-frame CPU cost of updating 1000 cells: 10k-row full table / 1000-row full table / virtualized (seconds) | 1.391 / 0.203 / ≈0 | **0.047 / 0.031 / ≈0** | **Slint**: about 30 times lower for the 10k-row full table. The CPU time granularity is 15.6 ms, so for small values only the order of magnitude counts |
| 10k-row full table: first full page (ms, **measured differently**) / private commit (MiB) | 3 287.6 / 1 014 | 29.5 (first frame rendered) / **310** | **Slint**: usable without writing a virtual list, with about 1/3 of KUI's memory |
| 10k rows virtualized: first full page (ms, measured differently) / private commit (MiB) | 11.3 / 125.8 | 18.9 (first frame rendered) / 113.0 | Memory slightly lower for **Slint**; the times are measured differently and not compared |
| Fidelity: color blocks with edge error ≤ 1 px / blocks found (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | 11/13, 6/6 (only 6 found; the color blocks of the other 10 official controls differ from the design), 6/6 (same), 5/6; `--skin design` comparison: 16/16, 16/16 | **KUI** (against the official controls); Slint with self-drawn controls is level with KUI |
| Fidelity: share of pixels differing from the reference by > 32 (dashboard / settings light / settings dark / log, %) | **0.42 / 0.41 / 0.44 / 6.89** | 3.48 / 1.72 / 3.44 / 8.13; `--skin design` comparison 0.69 / 0.74 | **KUI**. Slint's dashboard table body is 15 px wider (the overlay scrollbar takes no layout width, while the reference implementation has a classic 15 px scrollbar; max edge error 15), and the log has the same cause; text antialiasing also differs from the reference |
| Table scroll frame interval | 15.2 ms (p50) | Not measured (desktop not composited) | — |

## Software rendering comparison (same exe, `SLINT_BACKEND=winit-software`, 5 rounds, `results/raw/slint/2026-12-23/renderer-compare.json`)

| Renderer | Launch → window visible ms | Launch → ready ms | Settings screen private commit MiB | Dashboard with 10k rows private commit MiB |
|---|---:|---:|---:|---:|
| Default (femtovg / OpenGL, NVIDIA driver) | 758.0 | 245.3 | 90.7 | 112.5 |
| winit-software (CPU) | 64.5 | 77.1 | 8.0 | 12.1 |

Fidelity, update and CPU were not measured with software rendering, so it cannot stand for "Slint is faster across the board"; it only shows that the startup and memory cost of the default renderer comes mainly from OpenGL initialization. Scroll / animation frame rates were not measured with software rendering.

## Capabilities (measured and official documentation)

| Item | KUI | Slint |
|---|---|---|
| Hot reload | In DevTools you can change the DOM / styles / reload the page; the page is HTML, `kui_reload` after editing | **The official `slint/live-preview` feature**: the application watches the `.slint` files at runtime, and the interface updates about 1.5 s after a file changes (debug build, capture polling included); in the test the row data and update marker set from Rust were kept, the scroll position went back to the top, and state the user had changed inside the interface (such as the text in an input box) went back to its initial value; **on a syntax error the last good version is kept**, the diagnostics go to stderr, and it reloads automatically once fixed. Changes to Rust code still need a recompile. There are also `slint-viewer --auto-reload` and the LSP live preview |
| AI debugging | The bundled DevTools MCP (`tools/devtools_mcp/`): DOM, styles, box model, screenshots, clicks, typing, performance | **The official embedded MCP** (`slint/mcp` feature + build with `SLINT_EMIT_DEBUG_INFO=1` + `SLINT_MCP_PORT`), 18 tools: windows / element tree / properties / find by id / screenshot / click / drag / hover / wheel / accessibility actions / set value / keyboard / event recording. Measured: trees of 89 to 196 elements, screenshots in 26 to 35 ms, `set_element_value` can trigger Rust callbacks in the application (after changing the email the validation hint disappears), and the wheel can scroll the `ListView`. **No DOM and style layer**: the element tree holds Slint element types / accessibility information, and there are no checks such as "computed style" |
| Cost of the MCP | — | Size +1.2 MiB (15.92 against 14.70 MB, `EMIT_DEBUG_INFO` included); with no port set, no distinguishable change in startup and memory; with a port set, about 1.5 MiB more; **binds 127.0.0.1 with no authentication**, so any local process can click your interface; enable it only in development builds |
| Plugins | `kuiext_*` C ABI extensions (editor / 3D / PDF), `kui_media_*` media backends | No runtime plugin mechanism; extension is through Rust crates and `.slint` component libraries (std-widgets has five styles: fluent / material / cupertino / cosmic / qt); cross-language APIs for C++, JavaScript and Python |
| Platforms | Windows / macOS / Linux | Windows / macOS / Linux desktop, **Android, iOS**, embedded Linux, **microcontrollers (STM32, ESP32, RP2040, no_std)**, browser (wasm) |
| License | Commercial source delivery, not free open source | One of three: GPLv3 (open-source applications, embedded included); **Royalty-free 2.0** (free for closed-source desktop / mobile / web applications, which must show `AboutSlint` (in an About dialog or on a splash screen) or a web badge; **does not cover embedded**); a commercial license (any platform including embedded, paid). This benchmark chose Royalty-free; in the implementation, `帮助` (Help) in the sidebar opens an overlay containing `AboutSlint` |

## Where the other side is strong (data from this round and known facts)

- **Size and memory**: exe 14 MiB, zip 6.8 MiB; idle 91 MiB with the default renderer and 8 MiB with software rendering, 113 MiB for the 10k-row `ListView` (12 MiB with software rendering). KUI: 32 MiB minimal / 13.5 MiB zip, 120 MiB idle.
- **Tolerance of the full-table approach**: 10k rows without a virtual list (`ScrollView` + `for`) take about 30 ms to the first screen, 310 MiB of memory and about 0.05 s of whole-frame CPU to update 1000 cells; KUI's plain DOM with 10k rows takes 3.3 s, 1 GiB and 1.4 s (registered as a known KUI issue). This comes from Slint compiling to native bindings instead of parsing a document.
- **Mobile and embedded**: Android / iOS, MCUs and wasm, none of which KUI has.
- **Hot reload and AI debugging are built in officially**: `.slint` hot reload keeps the model and properties, and bad syntax keeps the old interface; the embedded MCP comes with the library. KUI's DevTools can change the DOM and styles and reload the whole page; whether KUI has an equivalent of "reload automatically after the source file changes while keeping state" was not evaluated in this round, so no conclusion is drawn.
- **Content ready quickly at launch**: `BENCH ready` at 236 ms, and with software rendering the window appears at 65 ms.
- **The cost of building should be stated too**: the first build needs Rust and the Windows C++ build tools; a Release build (LTO, a single codegen unit) takes about 1 min 46 s to 1 min 52 s to rebuild after changing one file; a fresh target directory with the MCP feature takes 4 min 39 s, debug + live-preview 2 min 40 s (4 parallel jobs).

## When to choose Slint

You do not depend on web content, want a small size (around 14 MiB) and low memory, and can accept Rust (or C++ / JS / Python) and the `.slint` language; you need mobile or embedded; you want the official hot reload and embedded MCP; the interface is mainly standard controls and custom-drawn components and does not have to match an HTML design pixel for pixel; for a closed-source desktop application, you can accept putting the `AboutSlint` attribution in the About dialog.

## When to choose KUI

The interface already is HTML/CSS (a design, existing pages, CSS animations and CSS layout) and needs a high-fidelity reproduction; you need the DOM / CSS / DevTools workflow and Lua scripting; you want CSS-level typesetting and rich text (this round did not evaluate Slint's limits in this area); the C ABI multi-language bindings (Go / Rust / C) are already your route; you do not want to be limited to "only the look of the official controls", nor to draw the design yourself on every control.

## Limits

- The screen-based metrics (first frame on screen, update on screen, scroll frame intervals) have no data; Slint's real scrolling and first-frame experience, and how the OpenGL initialization delay behaves on a real display, were not measured.
- "First full-page layout" is measured differently on the two sides (item 4); it is only compared between the two approaches inside Slint.
- The fidelity capture methods differ (Slint `take_snapshot`, KUI screen capture), and the differences on the settings screen come mainly from the look of the official controls, so they should not be read as the quality of the layout engine; the `--skin design` comparison shows that self-drawn controls can get down to a 0.7% pixel difference.
- The two sets of log stream CPU figures each vary by 1 to 1.5 percentage points over the 5 rounds; do not draw conclusions on items where the gap is small.
- The MCP and hot reload were tested with separate builds, not with the exe used for the measurements; hot reload was only verified for three cases (changing `.slint` text, a syntax error, and recovery), and state retention after changing the layout structure was not tested.
- Only one machine and one kind of remote desktop session were measured; a directly connected display, macOS / Linux and renderers other than software rendering (the Skia feature) were not measured.
