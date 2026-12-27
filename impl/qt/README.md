# impl/qt: the Qt 6 QML implementation

English | [简体中文](README.zh-CN.md)

Qt 6.12.1 (the `mingw_64` kit installed with the official online installer, GCC 15.1.0), Qt Quick + Qt Quick Controls, C++17. The project structure follows the "Qt Quick Application" CMake template that ships with Qt Creator 21.0.1 (`qt_standard_project_setup`, `qt_add_executable`, `qt_add_qml_module`, `loadFromModule`), plus a C++ data model. **There is no DOM and no HTML/CSS**; the UI is QML. The change list and the reasons are in `spec/SPEC.md` §7.10.

## Build

```
python harness/bench.py build qt
```

`harness/qt_toolchain.py` uses the Qt installation directory that `BENCH_QT_ROOT` points to (default `C:\Qt`) read only: it does not run MaintenanceTool and does not write into the Qt directory; PATH, TEMP, APPDATA and the like are set only inside its own process, and configuration and caches go into `.cache/`. `_build_qt` in `harness/frameworks.py`: CMake + Ninja Release, `cmake --build --parallel 4` (at most 4 compiler processes at a time), build directory `.cache/build/qt/build`; the official `windeployqt --release --qmldir impl/qt/qml` deploys the runtime libraries, QML modules and plugins into `.cache/build/qt/dist`, and that whole directory is what ships to users (including the MinGW runtime libraries `libgcc_s_seh-1`, `libstdc++-6` and `libwinpthread-1`).

## Files

| File | Purpose |
|---|---|
| `main.cpp` | Entry point: command line, QPC markers, fonts, color scheme, stdin background thread (`update` / `dump` / `shot` / `quit`), and the `BENCH backend` / `BENCH style` lines for the rendering backend and style |
| `bench.h` | `TableModel` / `LogModel` (`QAbstractListModel` subclasses) and the QML singleton `Bench` (`QML_ELEMENT` + `QML_SINGLETON`) |
| `data.h` | The deterministic data and formatting of contract §4 (plain C++, the same algorithm as the KUI implementation) |
| `qml/Main.qml` | A fixed-size 1280 × 800 `ApplicationWindow` |
| `qml/Shell.qml`, `Card.qml`, `Txt.qml`, `TableRow.qml` | Top bar / sidebar, cards, fixed-height text (a fixed-height text box with vertical centering expresses CSS half-leading), table rows |
| `qml/Dashboard.qml` | Dashboard: the main implementation is `ListView` (delegates created lazily); `--table-mode full` is the full-table control with `Flickable` + `Column` + `Repeater` |
| `qml/SettingsScreen.qml`, `SettingsState.qml` | Settings screen; `DefaultControls.qml` uses the official controls in the platform default style (Windows) (main implementation), `DesignControls.qml` is the control group with the Basic style plus custom background / contentItem / indicator / handle (`--skin design`) |
| `qml/LogScreen.qml` | Log stream |
| `qml/Pal.qml` | Palette singleton, **generated from `reference/bench.css` by `tools/gen_qt_palette.py`** (`--check` verifies it) |

The template's icon (`icon.png`) is not used; there are no binaries in the repository.
