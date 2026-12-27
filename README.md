# kui-bench

English | [简体中文](README.zh-CN.md)

One design (three screens: a dashboard, a settings form and a log stream) implemented once in each of several desktop GUI frameworks, and measured with one set of scripts: distribution size, cold start, memory, CPU, native-side update latency, scroll frame intervals and fidelity against a Chrome reference.

Round 1 (2026-12-19) produced the spec, the reference implementation, the measurement scripts, the KUI implementation and the first data (public SDK 3.62.0). Round 2 (2026-12-22) re-measured KUI with the public 3.62.1 package and added a 10k-row plain DOM control group and part of the screen-based metrics. Round 3 (2026-12-22) added the first competitor, Electron 45.8.2 (with a shared front end, `impl/web/`, which Tauri and Wails reuse). Each later round added one competitor (Slint, Avalonia, Flutter, Wails and Ultralight in turn); round 11 (2026-12-23) added Qt 6.12.1 (QML, `mingw_64` kit). All 9 competitors are now in, and the comparison tables are in `results/compare-*.md`.

**Who made this**: this repository is maintained by the developers of [KUI](https://k-ui.cc), a native desktop GUI engine where you write the UI in HTML/CSS and drive it from C / C++ / Go / Rust (it is not a browser and does not run JavaScript). The public SDK and examples are at [github.com/kui-engine/kui](https://github.com/kui-engine/kui), and the benchmark article on the website, [k-ui.cc/en/compare/benchmark-2026](https://k-ui.cc/en/compare/benchmark-2026/), uses the data here. Since we are one of the parties being measured, the spec, every framework's implementation, the measurement scripts and all raw data are published for review. Every framework starts from its official template and follows its officially recommended approach; each deviation is recorded in `spec/SPEC.md` §7 (KUI's own problems included). If you find that a framework is not used idiomatically or that a measurement is wrong, please tell us (raw data or reproduction steps help).

**Results first**: each competitor's item-by-item comparison with KUI is in `results/compare-kui-3.62.1-vs-<framework>-<version>.md`. The summary tables of the uniform re-measurement of the screen-based metrics (launch to first frame on screen, update on screen, scroll frame intervals, fidelity) are `results/screen-remeasure-2026-12-24-console.md` (console session, desktop output by the local GPU) and `results/screen-remeasure-2026-12-23.md` (remote desktop session).

**Limits**: all data comes from one machine (`spec/MACHINE.md`: Windows 10 22H2, i7-11700K, GTX 1650, used over remote desktop in most rounds) and has not been re-measured on other machines or systems. Absolute values only describe this machine; read the relative differences on the same machine first. The method and limits of each measurement are in `spec/SPEC.md` §6.

**Before reading the records**: `spec/` and `results/` are records written round by round during the benchmark and keep the wording of the time. "The maintainer" is the person who maintains this repository (makes the decisions and uses the measurement machine). "Round N" is the round in which a framework was added or a re-measurement was made; W19 = the round 19 uniform re-measurement (2026-12-23, remote desktop session), W20 = the round 20 overnight re-measurement (2026-12-24, console session).

**Languages**: every document exists in English (`X.md`, shown by default) and Chinese (`X.zh-CN.md`). The records were written in Chinese during the runs; the English documents are translations made on 2026-12-27, and where the two differ, the Chinese record applies. Case names and skip reasons inside the raw JSON stay in Chinese as recorded; the English summaries render them through the table in `harness/i18n.py`.

## Layout

| Path | Contents |
|---|---|
| `spec/SPEC.md` | Spec: window and fonts, every size and color of the three screens, the data algorithm, the measurement contract, the method and limits of each measurement, and the change log of each implementation |
| `spec/design.json` / `spec/golden.json` | Machine-readable color blocks and expected geometry / SHA-256 digests of the data |
| `spec/FRAMEWORKS.md` | Versions, licenses, toolchains and measurement hookups of the 9 competitor frameworks, plus their official statements on hot reload and AI debugging (with sources and dates checked) |
| `spec/MACHINE.md` | The measurement machine |
| `reference/` | Reference implementation: plain HTML/CSS plus a little JS (`bench.js`); web-based frameworks can reuse it as is |
| `assets/fonts/` | The benchmark font, Bench Sans (a Noto Sans SC subset, SIL OFL 1.1) |
| `harness/` | Python measurement scripts. `bench.py` is the entry point; the round 19 uniform re-measurement also has `remeasure.py` (scheduling by desktop state), `ime.py` (read-only input method detection) and `screen_report.py` / `w19_compare_update.py` (summary tables and comparison blocks from the raw data); `i18n.py` holds the bilingual output helpers |
| `impl/kui/` | KUI 3.62.1 implementation (public C++ Wrapper SDK) |
| `impl/web/` | Front end shared by Electron / Tauri / Wails / Ultralight (a copy of `reference/` plus an adapter layer; the change list is in that directory's README) |
| `impl/electron/` | Electron 45.8.2 shell: the official Forge template plus main process and preload; `package-lock.json` pins dependencies, `node_modules` is not committed |
| `impl/slint/` | Slint 1.19.1 implementation (round 6): Rust + `.slint`, structured like the official slint-rust-template; `Cargo.lock` pins dependencies, build output is not committed |
| `impl/avalonia/` | Avalonia 12.2.2 implementation (round 7): C# + XAML, structured like the official `avalonia.mvvm` template; `packages.lock.json` pins dependencies, build output is not committed; also compares four publishing modes: framework-dependent, single file, trimmed and NativeAOT |
| `impl/flutter/` | Flutter 3.50.4 implementation (round 8): Dart + Material 3, structured like the Windows template of the official `flutter create` (a stdin reader thread and a platform channel were added to the C++ runner); `pubspec.lock` pins dependencies, template icons and build output are not committed; Release builds only have Impeller; also a styled `--skin design` control group and an update-path control group where Dart reads stdin itself |
| `impl/wails/` | Wails 3.1.0 implementation (round 9): Go + the system WebView2, structured like the official `wails3 init -t vanilla` template; `go.mod` / `go.sum` pin dependencies, template icons and build output are not committed; the page is `impl/web/`, with the bridge script injected by asset server middleware |
| `impl/ultralight/` | Ultralight 2.0.0-beta.3 implementation (round 10, Free tier of the public beta): a hand-written C++ host plus the official AppCore; the page is `impl/web/`; the SDK is not committed (license section 4.7), `harness/ultralight_sdk.py` only downloads and verifies it |
| `impl/qt/` | Qt 6.12.1 implementation (round 11): C++ + QML (Qt Quick / Qt Quick Controls), structured like the Qt Creator template (`qt_add_qml_module`); uses the `mingw_64` kit installed with the official online installer (GCC 15.1; location set with `BENCH_QT_ROOT`, default `C:\Qt`), read only (`harness/qt_toolchain.py`); `Pal.qml` is generated from `reference/bench.css` by `tools/gen_qt_palette.py`; template icons and build output are not committed |
| `results/reference/chrome-<version>/` | Chrome reference screenshots and geometry |
| `results/raw/<framework>/<date>/` | Raw JSON of every measurement (per-round data, background state, machine info) and fidelity screenshots; the `commit` in the JSON is a commit of the development history, which is not published (see `results/commit-map.md`) |
| `results/<framework>-<date>.md` | Summary tables generated from the raw JSON (`bench.py summary` writes the English `.md` and the Chinese `.zh-CN.md` together) |
| `results/compare-*.md` | Comparison tables between two implementations / two versions |
| `tools/build_fonts.py` | Regenerates the font subset |
| `tools/gen_qt_palette.py` | Generates `impl/qt/qml/Pal.qml` from `reference/bench.css` (`--check` verifies it) |
| `tools/check_leaks.py` | Pre-commit self-check: no binaries, no KUI engine source paths, no IPs / tokens / email addresses |
| `tools/check_i18n.py` | Bilingual check: every document has both language copies, the switch links and cross references point at the right language, and no Chinese is left in English prose |

## Rerun the KUI side with one command

Prerequisites: Windows 10 / 11 x64; Visual Studio 2022 (or the Build Tools) with "Desktop development with C++" and CMake 3.20+; Python 3.11+. For the window-based metrics the desktop must be visible (the remote desktop client must not be minimized and the screen must not be locked). `measure --resume` skips metrics that already have complete results, and `--desktop-wait` sets how long to wait for the desktop.

```powershell
python -m pip install -r harness/requirements.txt
python harness/bench.py all kui          # fetch SDK → build → data check → all measurements (5 rounds each) → summary
```

There are two ways to get the KUI SDK; both verify the SHA-256 (hardcoded in `harness/frameworks.py`):

- **Public URL** (default): `https://github.com/kui-engine/kui/releases/download/v3.62.1/kui-cpp-wrapper-sdk-3.62.1-windows-x64.zip`. Set `BENCH_PROXY=http://host:port` if you need a proxy.
- **Local directory**: set `BENCH_KUI_DIST=<directory containing the zip of the same name>` (for example the `dist/` of a KUI release build) to copy it from there.

Step by step: `fetch kui`, `build kui`, `check-data kui`, `measure kui --metrics size,startup,memory,cpu,update,update-full,scroll,fidelity --rounds 5`, `summary kui`. `reference` re-captures the Chrome reference (needs a local Chrome, or set its path with `BENCH_CHROME`).

Downloaded SDKs, build output and temporary measurement files all go into the repository's `.cache/` (ignored); `harness/bench.py` also points the Playwright, pip and npm caches there, so nothing is written to the system drive.

## Where the data is

- Summaries: `results/kui-2026-12-22.md` (3.62.1, current), `results/kui-2026-12-19.md` (3.62.0, round 1); before and after: `results/compare-kui-3.62.0-vs-3.62.1.md`
- Raw: `results/raw/kui/2026-12-22/*.json` (`size` / `startup` / `memory` / `cpu` / `update` / `update-full` / `update-plain10k` / `update-cost` / `table10k` / `scroll` / `scroll-plain10k` / `fidelity` / `fidelity-plain10k` / `check-data` / `machine`); `results/raw/kui/2026-12-22-desktop-off/` is the first full pass of the same day (the desktop was not being composited during some of its measurements; kept for comparison)
- Reference: `results/reference/chrome-157.0.8103.80/`
- Log append cost on the Chrome side (compared with the KUI log stream): `results/reference/log_cost.json`, generated by `python harness/chrome_log_cost.py`

In a remote desktop session the desktop comes and goes. Each summary ends with a table showing whether the desktop was being composited when each measurement started; when it was not, the screen-capture observations are empty and no fallback measure stands in for them. The cause and how it is handled are in `spec/SPEC.md` §6.9.

## License

- Scripts, reference implementation, framework implementations and documents: MIT (`LICENSE`).
- Fonts `assets/fonts/*.ttf`: SIL Open Font License 1.1 (`assets/fonts/OFL.txt`); source and generation method in `assets/fonts/FONTS.md`.
- Third-party SDKs and runtimes (KUI and each competitor framework) are **not in the repository**: only their download URLs, versions and SHA-256 are recorded, and the scripts download them into `.cache/`. The repository does not accept any `.dll` / `.exe` / `.lib` or other binaries (`.gitignore`), nor the icons that come with official templates (taken from the official packages by SHA-256 at build time).
- Files that come from official templates (each README says which are unchanged template files and which were modified):
  - `impl/flutter/`: the CMake and runner skeleton under `windows/`, `analysis_options.yaml`, `.gitignore` and most of `.metadata` come from the `flutter create` template of Flutter 3.50.4 (BSD-3-Clause, Copyright 2014 The Flutter Authors);
  - `impl/avalonia/`: the project skeleton comes from the official `avalonia.mvvm` template (Avalonia.Templates 12.2.2, MIT);
  - `impl/electron/`: the Electron Forge template (`npm init electron-app`, MIT);
  - `impl/tauri/`: the vanilla template of `create-tauri-app` 4.7.5 (MIT / Apache-2.0);
  - `impl/wails/`: the `wails3 init -t vanilla` template (Wails, MIT);
  - `impl/slint/`: the project structure, `build.rs` and `.cargo/config.toml` of [slint-rust-template](https://github.com/slint-ui/slint-rust-template) (MIT);
  - `impl/qt/`: only the same CMake structure as the Qt Creator "Qt Quick Application" wizard (a few lines such as `qt_standard_project_setup` / `qt_add_qml_module`); the code is our own.
- The About overlay in `impl/sciter/web/`, hidden by default, is the attribution text required by section 1 of the Sciter engine EULA.
- When you build and run the frameworks yourself, each framework's own license applies: for example the Ultralight SDK license (accepted by downloading; the Free tier has eligibility conditions, see the official pricing page; neither the SDK nor the built program directory may be redistributed), the Sciter engine EULA (About attribution), Slint's Royalty-free 2.0 (the UI must include `AboutSlint`, which this implementation does), and Qt's choice of LGPL-3.0 / GPL-3.0 / commercial. Summaries of the terms and their sources are in `spec/FRAMEWORKS.md` and `spec/SPEC.md` §7.

## Rerun the Electron side

Same prerequisites as above, plus Node.js 22.13+ (22.16.0 on the measurement machine) and npm. Toolchains and caches all go under the ignored `.cache/` (`npm_config_cache`, `ELECTRON_CACHE`), and no global configuration is changed. Put the runtime zip into `.cache/downloads/` first (or let `fetch` download it; set `BENCH_PROXY` if you need a proxy); the script verifies its SHA-256 (matching `SHASUMS256.txt` of the Electron 45.8.2 release).

```powershell
python harness/bench.py all electron     # fetch runtime → npm ci + electron-forge package/make → data check → all measurements → summary
python harness/bench.py measure electron --metrics startup,update,update-virtual --no-desktop-ok --rounds 5   # only the in-process segments while the desktop is not being composited
```

## Rerun the other frameworks

The entry point is the same for all: `python harness/bench.py all <framework>` (fetch toolchain / SDK → build → data check → all measurements → summary). Framework names: `kui`, `electron`, `sciter`, `tauri`, `slint`, `avalonia` (plus the publishing-mode variants `avalonia-fd` / `-single` / `-trim` / `-aot`), `flutter`, `wails`, `ultralight`, `qt`. On top of the prerequisites in "Rerun the KUI side", add what the table below lists. Everything the scripts fetch is verified against a SHA-256 or a lock file and goes into `.cache/` (or the directory set by the environment variables below); no system-wide or user-wide configuration is changed.

| Framework | Fetched by the scripts | Install / confirm yourself |
|---|---|---|
| KUI 3.62.1 | The public C++ Wrapper SDK package | Visual Studio 2022 C++, CMake |
| Electron 45.8.2 | Electron runtime zip; npm dependencies (lock file) | Node.js 22.13+ and npm |
| Sciter.JS v6.0.5.9 | SDK (pinned GitLab commit, verified file by file) | Visual Studio 2022 C++, CMake; the Sciter engine EULA |
| Tauri 2.13.1 | Rust 1.100.1 (official rustup-init); crates and `@tauri-apps/cli` (lock files); when packaging, tauri-bundler fetches NSIS / WiX itself | Visual Studio 2022 C++ (MSVC linker), Node.js and npm, the system WebView2 runtime |
| Slint 1.19.1 | Rust as above; crates (lock file) | Visual Studio 2022 C++ |
| Avalonia 12.2.2 | .NET SDK 10.0.405 (official `dotnet-install.ps1`); NuGet packages (lock file); template icons | Visual Studio 2022 C++ for the NativeAOT variant |
| Flutter 3.50.4 | Flutter SDK (about 1.9 GB); pub packages (lock file); template icons | Visual Studio 2022 C++ (needed by `flutter build windows`) |
| Wails 3.1.0 | Go 1.26.12, the `wails3` CLI, Go modules (`go.sum`), NSIS 3.11 | Node.js and npm (the official Taskfile runs the front-end build), the system WebView2 runtime |
| Ultralight 2.0.0-beta.3 | The Free tier SDK (downloaded from the official API, no registration), `7zr.exe` from 7-Zip | Visual Studio 2022 C++, CMake; downloading means accepting the Ultralight SDK license, so first confirm that you meet the Free tier conditions |
| Qt 6.12.1 | Nothing is installed automatically | Use the official Qt online installer to install the `mingw_64` kit of Qt 6.12.1 and, under Tools, MinGW 15.1.0, CMake 3.30.5 and Ninja 1.12.1 (the scripts check these versions), then set `BENCH_QT_ROOT` |

Every toolchain location can be changed with an environment variable (point them at a data drive when disk space is tight):

| Environment variable | Controls | Default |
|---|---|---|
| `BENCH_PROXY` | Proxy for downloads and package managers, e.g. `http://host:port` | No proxy |
| `BENCH_KUI_DIST` | Take the KUI package from a local directory (it must contain the zip of the same name) | Download from the public URL |
| `BENCH_CHROME` | The Chrome used to re-capture the Chrome reference | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| `BENCH_RUST_HOME` | Rust toolchain (shared by Tauri and Slint) | `.cache/tools/tauri` |
| `BENCH_DOTNET_HOME` | .NET SDK and NuGet cache (Avalonia) | `.cache/tools/avalonia` |
| `BENCH_FLUTTER_HOME` | Flutter SDK and pub cache | `.cache/tools/flutter` |
| `BENCH_GO_HOME` | Go, `wails3`, NSIS and the Go caches (Wails) | `.cache/tools/wails` |
| `BENCH_UL_HOME` | Ultralight SDK | `.cache/tools/ultralight` |
| `BENCH_SLINT_TOOLS` | `slint-viewer` / `slint-lsp` (only for hands-on checks of capabilities such as hot reload) | `.cache/tools/slint` |
| `BENCH_QT_ROOT` | Qt installation directory (read only) | `C:\Qt` |
| `BENCH_TMP` | Temporary directory for build subprocesses | `.cache/tmp` |

Build details, extra command-line arguments and the change log of each framework are in `impl/<framework>/README.md` and `spec/SPEC.md` §7. The screen-based metrics are sensitive to the desktop state (remote desktop client minimized, screen locked, some GPU paths not reaching the screen in a console session), see `spec/SPEC.md` §6.9; the entry point for overnight scheduling on "desktop composited and the maintainer idle" is `harness/overnight.py`.
