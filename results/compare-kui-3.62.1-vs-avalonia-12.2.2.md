# KUI 3.62.1 and Avalonia 12.2.2 compared

English | [简体中文](compare-kui-3.62.1-vs-avalonia-12.2.2.zh-CN.md)

<!-- W20 -->
## Round 20 overnight re-measurement update (2026-12-24): screen-based metrics under console / local GPU conditions

W20 re-measured the screen-based metrics (control groups included) with the maintainer away (no input for ≥ 3 minutes according to `GetLastInputInfo`) and the session switched to the local console (GTX 1650, about 74 Hz), medians of 5 rounds; the data is in `results/raw/avalonia/2026-12-24-console/` and `results/raw/kui/2026-12-24-console-cpu/`. **The KUI column is the CPU raster variant with `KUI_FORCE_CPU=1`, not the default configuration**: in the console session KUI's default GPU (OpenGL) window is white on screen (diagnosis in `results/raw/kui/2026-12-24-console-gpu-blank/`; Slint's default WGL OpenGL renderer behaves the same, so a Slint column, where present, is the software-rendering variant), and the screen figures of KUI's default GPU path exist only as the W19 remote figures (marked "(W19 remote 66 Hz)"). Items without complete data in this round fall back to W19 (`2026-12-23-screen`, remote 66 Hz); figures from the two conditions cannot be compared directly. The summary table, the measurement conditions and the desktop compositing timeline are in `results/screen-remeasure-2026-12-24-console.md`. The W19 block below and the older tables are kept in place; where they differ from this section, this section applies (note that KUI in this section is the CPU variant). Memory was not re-measured; the W19 block still applies.

| Metric | KUI 3.62.1 | Avalonia 12.2.2 |
|---|---|---|
| Launch → window visible (ms) | 48.1 [CPU raster variant] | 1076.9 |
| Launch → first-frame marker on screen (ms) | 234.2 [CPU raster variant] | 1325.3 |
| Updating 1000 cells: command sent → seen on screen (ms) | 32.76 [CPU raster variant] | 16.83 |
| Table scroll frame interval p50 / p95 / p99 (ms) | 16.75 / 33.81 / 34.35; >25 ms 6 times [CPU raster variant] | 16.58 / 17.68 / 18.03; >25 ms 0 times |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.42%; settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.44%; log light 6/6, ≤1 px 5, max edge error 7, pixel difference 6.89% [CPU raster variant] | dashboard light 13/13, ≤1 px 11, max edge error 15, pixel difference 1.45%; settings light 6/16, ≤1 px 6, max edge error 0, pixel difference 1.63%; settings dark 6/16, ≤1 px 6, max edge error 0, pixel difference 3.43%; log light 6/6, ≤1 px 5, max edge error 15, pixel difference 10.47% |
| Updating 1000 cells: full table of 1000 real controls (ms) | 216.58 [CPU raster variant] | 49.26 |
| Updating 1000 cells: 10k rows of plain DOM / full table (ms) | 1299.94 [CPU raster variant] | 49.03 |
| 10k-row full table scroll p50 / p95 / p99 (ms) | 124.75 / 150.97 / 151.47; >25 ms 8 times [CPU raster variant] | 16.67 / 17.54 / 17.79; >25 ms 0 times |
| Fidelity: 10k-row full table (dashboard light) | dashboard light 13/13, ≤1 px 11, max edge error 7, pixel difference 0.40% [CPU raster variant] | dashboard light 13/13, ≤1 px 11, max edge error 15, pixel difference 1.45% |
| Fidelity: settings screen skin control group | — (no settings-screen skin control group) | settings light 16/16, ≤1 px 16, max edge error 1, pixel difference 0.62%; settings dark 16/16, ≤1 px 16, max edge error 1, pixel difference 0.59% |
| table10k launch → first frame on screen ms (private commit): main / control | 123.5 (23.8 MiB) / 3553.0 (911.5 MiB) [CPU raster variant] | 1343.2 (105.6 MiB) / 8124.4 (2198.4 MiB) |

<!-- /W20 -->

<!-- W19 -->
## Round 19 uniform re-measurement update (2026-12-23): this section applies for the screen-based metrics and memory

The **screen-based metrics** (launch to on screen, update on screen, scroll frame intervals, fidelity, control groups included) and **memory** of both frameworks were re-measured uniformly in the same period in round 19: `set_topmost` had been fixed (§6.9), medians of 5 rounds, data in `results/raw/kui/2026-12-23-screen/` and `results/raw/avalonia/2026-12-23-screen/`; the measurement conditions, the input method condition and the items without data are in `results/screen-remeasure-2026-12-23.md`. **The old values of these metrics in the tables below (left empty because the desktop was not being composited at the time, or taken from the measurements of the time) are kept in place; where they differ from this section, this section applies**; memory was re-measured under the uniform input method condition, and the old values (2026-12-22 / 2026-12-23) are in the git history and in each framework's old summary. Size, CPU, update-cost and other metrics that depend on neither the screen nor the input method were not re-measured; the table below still applies.

| Metric | KUI 3.62.1 | Avalonia 12.2.2 |
|---|---|---|
| Launch → window visible (ms) | 661.7 | — (not measured) |
| Launch → first-frame marker on screen (ms) | 925.0 | — (not measured) |
| Updating 1000 cells: command sent → seen on screen (ms) | 16.77 | — (not measured) |
| Table scroll frame interval p50 / p95 / p99 (ms) | 15.31 / 31.37 / 32.91; >25 ms 9 times | — (not measured) |
| Fidelity (screen capture) | dashboard light 13/13, ≤1 px 11, pixel difference 0.42%; settings light 16/16, ≤1 px 16, pixel difference 0.41%; settings dark 16/16, ≤1 px 16, pixel difference 0.44%; log light 6/6, ≤1 px 5, pixel difference 6.89% | — (not measured) |
| Updating 1000 cells, full table of 1000 real controls / 10k rows of plain DOM (ms) | 213.69 / 1380.04 | — (not measured) / — (not measured) |
| 10k-row full table scroll frame interval p50 / p95 / p99 (ms) | 122.25 / 137.35 / 137.71; >25 ms 8 times | — (not measured) |
| table10k launch → first frame on screen ms (private commit): main / control | 901.9 (161.4 MiB) / 4611.4 (1049.6 MiB) | — (not measured) |
| Memory: settings screen (private commit MiB), uniform condition (the window under test does not take focus) | 119.8 (10 samples; Sogou not loaded) | 102.7 (5 samples; Sogou not loaded) |
| Memory: dashboard with 10k rows (private commit MiB), uniform condition | 126.5 (10 samples; Sogou not loaded) | 105.5 (5 samples; Sogou not loaded) |

<!-- /W19 -->
Same machine (`spec/MACHINE.md`), same spec (`spec/SPEC.md`), same measurement scripts, medians of 5 rounds. KUI comes from `results/kui-2026-12-22.md` of 2026-12-22 (public C++ Wrapper SDK 3.62.1; the in-process segments come from the pass of the same day with the desktop not composited, `results/raw/kui/2026-12-22-desktop-off/`); Avalonia from `results/avalonia-2026-12-23.md` (Avalonia 12.2.2, .NET 10.0.405, structured like the official `avalonia.mvvm` template, Release, published **self-contained, multiple files**, default rendering / compositing configuration). A VirtualBox VM was running on the machine throughout (system CPU about 6 to 10%); each raw JSON has the background state before and after the measurement.

**Six things to know before reading this table:**

1. **The desktop was not being composited**: while Avalonia was measured, the remote desktop session was not compositing the desktop stably (`remoteSession=True`), so every "seen on screen" metric (first frame on screen, update on screen, scroll frame intervals, screen-capture fidelity) is empty on the Avalonia side, left for the final uniform re-measurement. For fidelity, Avalonia's own `RenderTargetBitmap.Render(window)` was used for the capture (marked `capture=devtools`; what it captures is "the window content rendered by the framework itself"), while KUI's fidelity uses a screen capture, so the two are not quite the same method.
2. **Avalonia is not the web**: the interface was rewritten in XAML, with no DOM / CSS; the main implementation of the settings screen uses the official Fluent2 controls, whose **default look differs from the design**, so part of the difference from the design is "the official controls are not this design"; there is also a comparison that changes them to the look of the design with styles / templates / theme resources (`--skin design`), listed separately.
3. **Table approach**: both main implementations use their own official virtualized approach (KUI `VirtualList` pool mode, Avalonia `ListBox` + `VirtualizingStackPanel`); there are also full-table comparisons "without a virtual list" (KUI plain DOM, Avalonia `ScrollViewer` + `ItemsControl`).
4. **"First full-page layout" is measured differently**: KUI lays out once synchronously; for Avalonia, what is recorded is the time to detach the table body's `ItemsSource`, bind it back and run `UpdateLayout()` synchronously (re-instantiating the row containers included). The table lists it but does not compare the figures directly. The memory of the 10k-row full table was re-measured with runs without the probe (the probe inflates memory, see `spec/SPEC.md` §7.6 item 12).
5. **Publishing mode**: the main table uses self-contained multiple files (recommended by the official Linux deployment page; users do not have to install a runtime). Framework-dependent is much smaller but needs users to install the .NET 10 runtime (not built into Windows); NativeAOT is clearly better on startup and memory; both are listed separately in the section below and in `results/avalonia-variants-2026-12-23.md`.
6. **Avalonia's log stream CPU is clearly higher** (8.7 to 13.3%, KUI 1.35 to 4.79%); which part causes it was not investigated; see the table below.

| Metric | KUI 3.62.1 | Avalonia 12.2.2 | Who is better, and why |
|---|---|---|---|
| Distribution size: default directory / minimal directory (MiB) | 168.7 / 32.1 | 204.9 / 104.7 (self-contained, 221 files); framework-dependent 128.2 / 28.0; NativeAOT 204.9 (about 168 MiB of symbols included) / 36.5 | **KUI** (against self-contained); Avalonia's framework-dependent and NativeAOT builds, minimized, are of the same order as KUI, at the price of users installing the runtime and of the AOT restrictions respectively |
| Distribution size: zip (deflate 9) default / minimal (MiB) | 69.8 / 13.5 | 69.9 / 44.9; framework-dependent 35.9 / 10.9; NativeAOT 52.6 / 14.4 | **KUI** |
| Launch → window visible (ms, desktop not composited) | **649.0** | 1132.2 (NativeAOT 280.9) | **KUI** (against the main table); Avalonia with NativeAOT is about 2.3 times faster |
| Launch → `BENCH ready` received (ms) | **705.3** | 1140.5 (NativeAOT 280.2) | **KUI** (against the main table); Avalonia's ready is in the `Opened` event, almost at the same time as the window |
| Launch milestones (Avalonia, in process): launch → `main()` / platform init / window creation / content build (ms) | — | 55.1 / 480.4 / 163.9 / 21.3 | Platform init (Skia, ANGLE, the windowing system) takes the bulk |
| Launch → first frame on screen | 892.9 (desktop composited) | Not measured (desktop not composited) | — |
| Memory: settings screen / dashboard with 10k rows (private commit, MiB) | 120.0 / 126.5 (VirtualList) | **102.7 / 105.6** (virtualized ListBox); NativeAOT 81.0 / 84.8 | **Avalonia** (about 17% less; NativeAOT about 33% less) |
| Memory: working set (same, MiB) | **72.8 / 78.8** | 119.5 / 125.3; NativeAOT 69.9 / 77.6 | **KUI** (against the main table); NativeAOT level |
| Processes | 1 | 1 | Comparable |
| CPU idle (dashboard with 10k rows, of one core) | 0.00% | 0.05% | Comparable |
| CPU, log stream starting from empty (one line every 50 ms) | **1.35%** | 13.33% | **KUI**, about 10 times; the cause was not measured separately; a guess is that it relates to instantiating list items and `ScrollIntoView` after each appended line, not verified |
| CPU, log stream at its cap | **4.79%** | 8.70% | **KUI** |
| Updating 1000 cells: received by the background thread → done (in process, ms) | **0.18** | 0.39 (UI thread changing the data and interface 0.22) | **KUI**, by 0.2 ms; with the desktop at 66 Hz getting on screen takes one frame (about 15 ms), so it cannot be seen on screen; on-screen time was not measured on either side |
| Updating 1000 cells, full-table comparison (in process, ms) | KUI plain DOM, 1000 rows: **1.07** | Avalonia `ItemsControl`, 1000 rows: 3.27 | **KUI** |
| Whole-frame CPU cost of updating 1000 cells: 10k-row full table / 1000-row full table / virtualized (seconds) | 1.391 / 0.203 / ≈0 | **0.125 / 0.141 / 0.172** | For the 10k-row full table **Avalonia** is about 11 times lower (property notifications only change the bindings of the first 1000 cells and do not relayout the whole table); for virtualized and the 1000-row full table KUI is lower. The CPU time granularity is 15.6 ms, so for small values only the order of magnitude counts |
| 10k-row full table: first full page (ms, **measured differently**) / private commit (MiB) | 3 287.6 / 1 014 | 5 796.5 (detach, bind back + `UpdateLayout`; from the window first showing to ready about 6 800) / 1 266 (without the probe) | **KUI**: better on both time and memory; Avalonia's full-table approach is barely usable at 10k rows (launch 6.8 s, 1.27 GiB) |
| 10k rows virtualized: first full page (ms, measured differently) / private commit (MiB) | 11.3 / 125.8 | 40.4 / 106.8 | Memory slightly lower for **Avalonia**; the times are measured differently and not compared |
| Fidelity: color blocks with edge error ≤ 1 px / blocks found (dashboard / settings light / settings dark / log) | 11/13, 16/16, 16/16, 5/6 | 11/13, 6/6 (only 6 found; the color blocks of the other 10 official controls differ from the design), 6/6 (same), 5/6; `--skin design` comparison: **16/16, 16/16** | **KUI** (against the official controls); styled, Avalonia reaches the same 16/16 |
| Fidelity: share of pixels differing from the reference by > 32 (dashboard / settings light / settings dark / log, %) | **0.42 / 0.41 / 0.44 / 6.89** | 1.45 / 1.63 / 3.42 / 10.49; `--skin design` comparison 0.62 / 0.59 | **KUI**. Avalonia's dashboard and log table bodies are 15 px wider (the overlay scrollbar takes no layout width, while the reference implementation has a classic 15 px scrollbar; max edge error 15) |
| Table scroll frame interval | 15.2 ms (p50) | Not measured (desktop not composited) | — |

## Publishing modes (`results/avalonia-variants-2026-12-23.md`)

| Mode | Minimal directory MiB | Launch → window visible ms | Private commit (settings screen) MiB | Notes |
|---|---:|---:|---:|---|
| self-contained, multiple files (main table) | 104.7 | 1132.2 | 102.7 | |
| framework-dependent | 28.0 | 1205.4 | 102.8 | Users must install the .NET 10 runtime; without it the program does not start |
| self-contained, single file | 98.1 | 1220.6 | 102.7 | Extracts itself at startup |
| trimmed | 43.8 | 1458.0 | 101.7 | Slower startup, IL2026 warnings |
| NativeAOT | 36.5 | **280.9** | **81.0** | One exe + three native libraries |

## Rendering path comparison (same exe, `harness/avalonia_renderer_probe.py`, 5 rounds, `results/raw/avalonia/2026-12-23/renderer-compare.json`)

| Configuration | Launch → window visible ms | Launch → ready ms | Settings screen private commit MiB | Dashboard with 10k rows private commit MiB | Graphics modules loaded in the process |
|---|---:|---:|---:|---:|---|
| Default (AngleEgl, default order of compositing modes) | 1194.2 | 1199.1 | 102.1 | 104.9 | `av_libglesv2`, `d3d11`, `dxgi`, `dcomp`, `Windows.UI` |
| `--render software` (CPU software rendering) | 966.1 | 973.4 | **41.4** | **48.5** | No `av_libglesv2`, otherwise as above |
| `--composition redirection` (redirection surface) | 1172.5 | 1180.2 | 111.5 | 114.1 | Same as the default |

In the default configuration ANGLE (GL backend) is indeed in use; software rendering saves about 220 ms of startup and about 60 MiB of private commit. **Which compositing mode it actually ends up in (WinUI / DirectComposition / redirection surface) cannot be read through any public API**; that `Windows.UI.dll` and `dcomp.dll` are loaded is a clue, not proof. Fidelity, update and CPU were not measured with software rendering, so this does not mean it is faster overall.

## Capabilities (measured and official documentation)

| Item | KUI | Avalonia |
|---|---|---|
| Hot reload | In DevTools you can change the DOM / styles / reload the page; the page is HTML, `kui_reload` after editing | **The official Hot Reload is a paid feature** (Plus tier, €299 per seat per year; not in Community; the official site offers a 30-day Pro trial; needs Avalonia 12+, a license key and the `AvaloniaUI.DiagnosticsSupport.HotReload` package, driven by `dotnet watch` / Visual Studio / VS Code): **not tested, because it is paid; no trial was requested**. **The free route, tested** (Debug build, `dotnet watch run`, .NET 10.0.405): after changing a C# method body, `dotnet watch` reports `C# and Razor changes applied in 632ms`, the process does not restart (same pid), and the new return value shows up in the next timed output; **after changing `.axaml` text, `dotnet watch` reports `No managed code changes to apply` and the interface does not update** (the XAML is compiled into the assembly, which the free .NET Hot Reload cannot reach; a restart is needed). The third-party **HotAvalonia 3.1.5** (its NuGet page only declares `Avalonia.Markup.Xaml.Loader >= 11.0.0` and does not say it supports 12): compiles and runs on 12.2.2, but **after changing `.axaml` the interface did not update within 40 s**; the cause was not investigated, so no "not supported" conclusion can be drawn |
| AI debugging | The bundled DevTools MCP (`tools/devtools_mcp/`): DOM, styles, box model, screenshots, clicks, typing, performance | **The official DevTools MCP is a paid feature** (the documentation states that the Free and Community licenses do not include it; it needs a Plus license and the environment variable `AVALONIA_TOOLS_LICENSE_KEY`, plus the `avdt` tool and the `AvaloniaUI.DiagnosticsSupport` package): it can connect to a running application or the XAML previewer, look at the visual tree / logical tree, find elements by type or name, read and change properties, take screenshots and send input events; **not tested, because it is paid**. **The official Build MCP is free** (a remote HTTP service, no license needed); it only looks up documentation, rules and migration hints and **does not connect to a running application**. The old free F12 `Avalonia.Diagnostics` stopped being updated at 11.3.24; the developer tool for 12 is `avdt`, and the documentation requires activation with an account / license (the Community license is free but requires registration, which was not done in this round). **Third-party community MCPs** (only recorded from search results, not tried): `AvaloniaMcp` (open source, discovers running applications automatically; visual tree / properties / styles / resources), `XamlMcp`, `Declarative.Avalonia.AgentTools`, `InProcess.DevTools` |
| Accessibility / UI Automation reading the tree and clicking | DevTools can read the DOM, `kui_accessibility`, click and type | **Tested and working, free**: Windows UIA (`System.Windows.Automation`, the same layer FlaUI is built on) can read 30 elements of the window (`Button` / `Edit` / `ComboBox` / `Slider` / `Thumb` / `Text`; `x:Name` becomes the AutomationId); `ValuePattern.SetValue` changed the input box from `Ada Lovelace` to `Grace Hopper` and `InvokePattern.Invoke` clicked the `保存` (Save) button, both successfully; `ToggleSwitch` is exposed as a `Button` (reading the switch state was not looked into). FlaUI itself was not installed |
| Plugins | `kuiext_*` C ABI extensions (editor / 3D / PDF), `kui_media_*` media backends | The NuGet ecosystem (control libraries, MVVM, charts, etc.) and all .NET libraries; native interop through P/Invoke (this project uses it to read QPC); paid controls sold separately (TreeDataGrid, Charts, Media Player, PDF Viewer and others are in the Pro tier) |
| Platforms | Windows / macOS / Linux | Windows (11 24H2 is Tier 1; **Windows 10 22H2 x64 is Tier 2**, i.e. best effort, and this machine runs Windows 10), macOS, Linux (X11; Wayland optional since 12.1.0), iOS, Android, WebAssembly, embedded Linux (framebuffer / DRM; Raspberry Pi OS is Tier 1). Desktop needs at least .NET 8, mobile needs .NET 10 |
| License | Commercial source delivery, not free open source | The framework is **MIT** (free for commercial use, no attribution needed); the developer tools come in tiers: Free (MIT framework + VS Code Community), Plus €299 / seat / year (Visual Studio integration, DevTools, Parcel, Hot Reload), Pro €899 (adds Media Player, TreeDataGrid, Markdown Viewer, rich text editor, on-screen keyboard, PDF Viewer, 70+ charts), Enterprise from €21 000 / year (3 seats, 5-year LTS, support with response times); prices from the official pricing page, excluding VAT, subject to change |

## Where the other side is strong (data from this round and known facts)

- **One set of XAML runs on desktop, mobile, browser and embedded Linux**: KUI has only the three desktop platforms.
- **Control templates can be changed deeply**: the five official controls of the settings screen were changed to the design with styles + templates + theme resources, reaching 16/16 color blocks in fidelity, all with edge error ≤ 1 px; the controls do not have to be redrawn, and their behavior (focus, keyboard, accessibility) stays the official one. Slint's std-widgets cannot change colors item by item.
- **Easy to pick up for the .NET ecosystem and WPF developers**: C# + XAML + MVVM + compiled bindings, and the most libraries on NuGet.
- **Data-binding updates of long tables are very cheap**: updating 1000 cells in the 10k-row full table costs about 0.13 s of whole-frame CPU, against 1.4 s for KUI; virtualized, its memory of 107 MiB is lower than KUI's 126 MiB.
- **NativeAOT**: window visible at 281 ms, private commit 81 MiB, minimal directory 36.5 MiB (zip 14.4 MiB), better than the KUI of the main table on both startup and memory; the price is the AOT restrictions on reflection and needing the MSVC linker for the build.
- **Free UI Automation**: external tools can read the tree, write values and click buttons.
- **Community and commercial support**: Tier 1/2/3 support levels, enterprise LTS and support with response times are all stated on the official pages.
- The **paywall**, stated plainly: the official hot reload (from Plus), the DevTools MCP (from Plus) and TreeDataGrid / charts (from Pro) are not available for free; on the free route, `dotnet watch` hot-updates C# changes but not XAML changes, and the third-party HotAvalonia did not work on 12.2.2 in this round; the free AI debugging is the official Build MCP (documentation lookup only) and the third-party community MCPs (not tried).

## When to choose Avalonia

The team has a .NET / WPF background and wants one code base covering desktop, mobile and browser; the interface is mainly standard controls and can accept "reproducing the design through styles and templates"; you want the NuGet ecosystem and a mature MVVM toolchain; you are willing to pay a subscription for the official hot reload and DevTools (or to accept the gaps of the free route); you can trade NativeAOT for startup and memory.

## When to choose KUI

The interface already is HTML/CSS (a design, existing pages, CSS animations and CSS layout), needs a high-fidelity reproduction, and you do not want to write styles / templates for every control; you want a small self-contained runtime (32 MiB minimal, no dependency on installing the .NET runtime); you need the DOM / CSS / DevTools workflow and Lua scripting; you want CSS-level typesetting and rich text; CPU-sensitive scenarios such as log streams and frequent incremental updates (in this round Avalonia's log stream CPU was about 2 to 10 times KUI's); the C ABI multi-language bindings (Go / Rust / C) are already your route.

## Limits

- The screen-based metrics (first frame on screen, update on screen, scroll frame intervals) have no data; Avalonia's real scrolling and first-frame experience, and how the ANGLE initialization delay behaves on a real display, were not measured.
- "First full-page layout" is measured differently on the two sides (item 4); the memory of the 10k-row full table has been corrected (the probe inflates it).
- The fidelity capture methods differ (Avalonia `RenderTargetBitmap`, KUI screen capture), and the differences on the settings screen come mainly from the look of the official controls, so they should not be read as the quality of the layout engine.
- The cause of the high log stream CPU was not broken down; only one machine and one kind of remote desktop session were measured; a directly connected display and macOS / Linux were not measured.
- Hot reload and UI Automation were tested with a Debug build (.NET 10.0.405), not with the exe used for the measurements; the official Hot Reload, DevTools and DevTools MCP were not tested (paid). For the community MCPs and FlaUI only the search results or tests of the underlying UIA were recorded; they were not installed and used.
- The publishing-mode variants were only measured for size, startup and memory; NativeAOT additionally only got `check-data` and a launch check of the three screens.
