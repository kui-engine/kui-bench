# KUI 3.62.0 and 3.62.1 compared

English | [简体中文](compare-kui-3.62.0-vs-3.62.1.zh-CN.md)

Same machine, same spec and program (`impl/kui/` only adds `--probe-layout`); the public C++ Wrapper SDK was 3.62.0 first (2026-12-19, `results/kui-2026-12-19.md`) and then 3.62.1 (2026-12-22, `results/kui-2026-12-22.md`). Medians of 5 rounds. The background state of the measurement machine was the same on both days (the VirtualBox VM was running throughout, system CPU about 6 to 10%).

The 3.62.1 rows marked "desktop not composited" come from the first full pass of the same day (`results/raw/kui/2026-12-22-desktop-off/`), which matches the desktop state of the 3.62.0 run, so they can be compared directly. Figures marked "desktop composited" exist only for 3.62.1, with no 3.62.0 counterpart.

| Metric | 3.62.0 | 3.62.1 | Change and cause |
|---|---|---|---|
| Distribution size (default directory / minimal directory, MiB) | 168.7 / 32.1 | 168.7 / 32.1 | Same |
| Launch → window visible (desktop not composited) | 655.7 ms | 649.0 ms | Within noise |
| Launch → `BENCH ready` (desktop not composited) | 710.8 ms | 705.3 ms | Within noise; window creation 643.4 → 634.7 ms, page load 45.3 → 47.0 ms |
| Launch → first-frame marker on screen (desktop composited) | Not measured | 892.9 ms | New data; with the desktop composited, `Window::create()` takes 749 ms and page load 89 ms, both more than when it is not composited |
| Idle memory (settings screen / dashboard with 10k rows, private commit MiB) | 120.2 / 125.8 | 120.0 / 126.5 | Same |
| CPU, idle (dashboard with 10k rows) | 0.05% | 0.00% | Same |
| CPU, log stream starting from empty (of one core) | **34.1%** | **1.35%** | 3.62.1 fixed "appending to the end of a long list relays out the whole list" (see the KUI 3.62.1 release notes) |
| CPU, log stream at its cap (of one core) | **100.4%** | **4.79%** | Same as above; 3.62.0 could not keep up with the 50 ms beat, 3.62.1 can |
| Updating 1000 cells (virtual list): UI thread handling / command sent → done | 0.083 / 0.211 ms | 0.077 / 0.181 ms (desktop not composited); 0.110 / 0.220 ms (composited) | Same |
| Updating 1000 cells: command sent → seen on screen | Not measured | 16.15 ms (48/50 samples; desktop at 66 Hz, about one frame) | New data; 2 samples were lost when the desktop dropped out |
| Updating 1000 cells (1000 rows of plain DOM): UI thread handling / command sent → done | 1.013 / 1.159 ms | 1.048 / 1.150 ms | Same |
| Whole-frame CPU cost of updating 1000 cells (VirtualList 10k rows / plain DOM 1000 rows / plain DOM 10k rows) | Not measured | ≈0 / 0.20 s / 1.39 s | New metric; the cost grows with the total number of table rows, not with the number of changed cells (1000 in every case) |
| Table scroll frame interval (VirtualList, p50 / p95 / count > 25 ms) | Not measured | 15.2 / 30.7 ms / 5 times (40 wheel notches) | New data; p50 is one frame at 66 Hz, p95 is an occasional dropped frame |
| Fidelity (color blocks with edge error ≤ 1 px / total, four cases) | 16/16, 16/16, 11/13, 5/6 | Same | Identical item by item; pixel differences 0.42 / 0.41 / 0.44 / 6.89%, also the same; the 3 blocks that miss are still the scrollbar width (right edge +7 px) |
| 10k rows of plain DOM: does layout finish? | Hits the layout guard, the page is incomplete (from about 1 200 rows) | Finishes, `scrollHeight` = 320 000, 0/5 rounds hit the guard | 3.62.1 scales the budget with the page size |
| 10k rows of plain DOM: first full-page layout | — | 3 288 ms (desktop composited) / 3 108 ms (not composited) | Against 11.3 ms for VirtualList; launch → first frame on screen 4 446 ms against 784 ms |
| 10k rows of plain DOM: private commit | — | 1 014 MiB | Against 126 MiB for VirtualList; registered as a known KUI issue |
| 10k rows of plain DOM: table scroll frame interval p50 | — | 129 ms (about 8 frames/s; 40 wheel notches produced only 9 frames) | Newly registered |

## Items without data

- "Command sent → seen on screen" for 1000 and 10k rows of plain DOM: the desktop was not being composited during the measurement and was still unstable after waiting about 40 min in total, so only the in-process segments exist.
- Screen-capture fidelity for 10k rows of plain DOM: same as above; a DevTools capture was used instead (13/13 color blocks, max edge error 7 px = the scrollbar width, pixel difference 0.40%), marked `capture=devtools`.
- PresentMon was not hooked up (the desktop was not composited stably, so it could not have been verified even if hooked up).
