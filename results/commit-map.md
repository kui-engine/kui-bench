# Commit ids in the raw data

English | [简体中文](commit-map.zh-CN.md)

This public repository starts from a single initial version (2026-12-27). The development history before it, from round 1 on, is not published.

The `commit` field (under `bench`) of each raw JSON in `results/raw/` records the development-history commit the code was at when the measurement ran; raw data is never changed, so these ids stay as recorded, and they are not in this repository. The table lists every id that occurs in the raw data, with its date, the number of raw JSONs that reference it and what that commit contained, so you can tell which round's code produced a piece of data.

The code in this repository is the version of 2026-12-27. The measurement scripts changed over the rounds; the changes that affect results are recorded in `spec/SPEC.md` §7 and in the round notes under `results/`. `python harness/bench.py summary` regenerates the summaries from the raw JSON with the current scripts.

The commit messages were written in Chinese; the table gives English renderings.

| # | Date | Commit id in the raw data | Raw JSONs referencing it | Commit message |
|---:|---|---|---:|---|
| 1 | 2026-12-19 | `1fb2e133c47b` | 8 | Round 1: spec data, reference implementation, measurement scripts and the KUI implementation |
| 2 | 2026-12-19 | `3e3db85a0a9a` | 25 | Summary tables: process counts shown as integers (with an even number of rounds the median is a fraction) |
| 3 | 2026-12-22 | `8fa35bd0ba46` | 14 | Round 2: KUI switches to the public 3.62.1 package, adds a 10k-row plain DOM control group, fills in part of the screen-based metrics |
| 4 | 2026-12-23 | `17251249c4c5` | 14 | Round 3: add Electron 45.8.2 (shared front end impl/web, official Forge template shell, 5-round measurement, comparison with KUI 3.62.1) |
| 5 | 2026-12-23 | `60fbfefc13e3` | 15 | Round 4: add Sciter.JS v6.0.5.9 (hand-written C++ host, page in the Sciter dialect, official virtual-list, 5-round measurement, comparison with KUI 3.62.1) |
| 6 | 2026-12-23 | `2e09eee4037d` | 16 | Round 5: add Tauri 2.13.1 (official vanilla template shell, shared front end impl/web used as is, Rust 1.100.1 installed on the data drive, 5-round measurement, comparison with KUI 3.62.1) |
| 7 | 2026-12-23 | `d56b79f38e73` | 28 | Round 6: add Slint 1.19.1 (official slint-rust-template structure, std-widgets main implementation, Rust 1.100.1, 5-round measurement, hands-on embedded MCP and hot reload, comparison with KUI 3.62.1) |
| 8 | 2026-12-23 | `7ec1021e4875` | 16 | Round 7: add Avalonia 12.2.2 (official avalonia.mvvm template structure, official Fluent2 controls as the main implementation, .NET 10.0.405, 5-round measurement, four publishing modes and NativeAOT compared, software rendering compared, hands-on hot reload / UI Automation, comparison with KUI 3.62.1) |
| 9 | 2026-12-23 | `06dddd32af2c` | 16 | Round 8: add Flutter 3.50.4 (Windows template structure of the official flutter create, official Material 3 controls as the main implementation, Dart 3.14.4 and the SDK installed on the data drive, platform channel update path, 5-round measurement, Impeller rendering probe, hands-on hot reload / official dart mcp-server, comparison with KUI 3.62.1) |
| 10 | 2026-12-23 | `c22b2f0de4bc` | 16 | Round 9: add Wails 3.1.0 (Go + system WebView2, the same web page) |
| 11 | 2026-12-23 | `5dc6492c2609` | 33 | Round 10: add Ultralight 2.0.0-beta.3 (Free tier of the public beta) |
| 12 | 2026-12-23 | `424d32ebf662` | 47 | Round 11: add Qt 6.12.1 (QML, mingw_64 kit) |
| 13 | 2026-12-24 | `e26101429c45` | 119 | Uniform re-measurement: screen-based metrics of 10 frameworks and memory under a uniform input method condition |

Full commit ids:

```
1fb2e133c47b3429e61e0d989001afccac6e24d5
3e3db85a0a9ab214124b0358f68ab580d4820fa5
8fa35bd0ba4670919eb5edaa74b31d0fb4bd5fe0
17251249c4c54fff7d14fce3f4808123edfeac8a
60fbfefc13e341800d6acaf70e02d932ab2d18fd
2e09eee4037dfd0ae5529a7ebb27c76c00e849bc
d56b79f38e73392be62d7418466bd66ab9cb555c
7ec1021e487551f254ae6364ce7e099412b9eddf
06dddd32af2c4ac270f232990ed2002ddc64a69c
c22b2f0de4bce04c069b04047705376f8e4ff9cd
5dc6492c2609e17825865d669b134996b7a57df0
424d32ebf6628df615b11739303f8e66fe9fd294
e26101429c456039c45f474a2fe0b1707f87be8e
```
