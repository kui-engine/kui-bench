# impl/flutter: the Flutter implementation

English | [简体中文](README.zh-CN.md)

Flutter 3.50.4 (stable, Dart 3.14.4, engine `9cd60c2018`). The project starts from the template of the official `flutter create --platforms=windows`: a Dart UI + a C++ runner (`windows/runner/`), Material 3 (in 3.50, Material is a separate pub package, `material_ui`). **There is no DOM and no HTML/CSS**; the UI is Dart widgets. The change list and the reasons are in `spec/SPEC.md` §7.7.

## Build

```
python harness/bench.py build flutter
```

`harness/flutter_toolchain.py` downloads a pinned version of the Flutter SDK (zip, SHA-256 verified) into `BENCH_FLUTTER_HOME` (default `.cache/tools/flutter`; the SDK is about 1.9 GB, so it can be moved to a roomier data drive) and sets `PUB_CACHE`, `APPDATA`, `LOCALAPPDATA`, `USERPROFILE` / `HOME` (by default Flutter and Dart write their analysis settings, `.dartServer` and `.flutter` into the user directory), `FLUTTER_SUPPRESS_ANALYTICS` and `CMAKE_BUILD_PARALLEL_LEVEL=4` only inside its own process; system and user environment variables are not changed. `_build_flutter` in `harness/frameworks.py` copies this directory to `.cache/build/flutter/impl/flutter`, copies in the fonts and the template icon, runs `flutter pub get --enforce-lockfile` + `flutter build windows --release`, and copies `build\windows\x64\runner\Release\` to `.cache/build/flutter/dist/` (`bench.exe` + `flutter_windows.dll` + `data/`).

**Not in the repository**:

- Fonts: `pubspec.yaml` references `assets/fonts/BenchSans-*.ttf`; at build time they are copied from the repository's `assets/fonts/` into the build directory, with no copy kept in this directory.
- `windows/runner/resources/app_icon.ico`: the icon that comes with the official template is a binary, which the repository does not accept; at build time `flutter_toolchain.template_icon()` takes the same file from the pub package `flutter_template_images` 5.0.0 (package SHA-256 `0120589a…222fe`; icon SHA-256 `c098d3fc…69cbf8`, 33 772 bytes).
- `build/`, `.dart_tool/`: build output. `pubspec.lock` is committed.

## Files

| File | Purpose |
|---|---|
| `lib/main.dart` | Entry point, theme (main implementation = M3 seed-color theme; `--skin design` = component themes set to the design), first-frame timing and the `BENCH ready` / `BENCH layout` markers |
| `lib/opts.dart` | Command line (`--screen --theme --rows --log-preload --log-interval --log-max --dump-data --skin design --table-mode full --probe-layout --update-path dart`, plus the `--bench-q-*` arguments the runner appends) |
| `lib/data.dart`, `lib/palette.dart` | The deterministic data of contract §4; the design palette (from `reference/bench.css`) |
| `lib/model.dart`, `lib/host.dart` | `ChangeNotifier` state; the Dart side of the measurement contract: QPC through `dart:ffi`, `MethodChannel('bench/host')`, `update` / `dump` / `shot`, and `dart:io` stdin for the comparison path |
| `lib/shell.dart`, `lib/dashboard.dart`, `lib/settings.dart`, `lib/log.dart` | The common frame and the three screens |
| `windows/runner/bench_host.*` | The runner's side of the measurement contract: QPC, stdout, a background thread reading stdin |
| `windows/runner/flutter_window.*`, `main.cpp`, `win32_window.cpp` | Changes to the official template: a non-resizable 1280 × 800 client area, the title `Bench`, the platform channel, `PostMessage` back to the platform thread |

## Key points

- Table body: main implementation = `ListView.builder` (`itemExtent: 32`, widgets built only for visible rows); control group = `SingleChildScrollView` + `Column` (`--table-mode full`).
- Update: a C++ background thread reads stdin (`recv`) → `PostMessage` back to the platform thread → platform channel `InvokeMethod("update")` → Dart `setMethodCallHandler` → change the data of the first 1000 rows, flip the update marker, `notifyListeners()` (`start` / `done`). Comparison path `--update-path dart`: Dart reads stdin itself, without the platform channel.
- `shot PATH`: fallback capture; `RepaintBoundary.toImage()` on the root writes a PNG, and the harness marks it `capture=devtools`.
- `dump`: formatted from the same Dart objects (`RowData`) the UI reads.
- Release builds only have Impeller (OpenGLESSDF); the engine switch has no effect, so there is no Skia comparison.
