# impl/qt：Qt 6 QML 实现

[English](README.md) | 简体中文

Qt 6.12.1（官方在线安装器装的 `mingw_64` 套件，GCC 15.1.0）、Qt Quick + Qt Quick Controls、C++17。工程结构照 Qt Creator 21.0.1 自带的「Qt Quick Application」CMake 模板（`qt_standard_project_setup`、`qt_add_executable`、`qt_add_qml_module`、`loadFromModule`），再加 C++ 数据模型。**没有 DOM、没有 HTML/CSS**，界面是 QML。改动清单与原因见 `spec/SPEC.zh-CN.md` §7.10。

## 构建

```
python harness/bench.py build qt
```

`harness/qt_toolchain.py` 只读使用 `BENCH_QT_ROOT` 指向的 Qt 安装目录（默认 `C:\Qt`），不运行 MaintenanceTool、不写 Qt 目录；PATH、TEMP、APPDATA 等只在本进程内设置，配置与缓存都放 `.cache/`。`harness/frameworks.py` 的 `_build_qt`：CMake + Ninja Release，`cmake --build --parallel 4`（同时最多 4 个编译进程），构建目录 `.cache/build/qt/build`；官方 `windeployqt --release --qmldir impl/qt/qml` 把运行库、QML 模块、插件部署到 `.cache/build/qt/dist`，整个目录就是发给用户的目录（含 MinGW 运行库 `libgcc_s_seh-1`、`libstdc++-6`、`libwinpthread-1`）。

## 文件

| 文件 | 作用 |
|---|---|
| `main.cpp` | 入口：命令行、QPC 打点、字体、颜色方案、stdin 后台线程（`update` / `dump` / `shot` / `quit`）、渲染后端与样式的 `BENCH backend` / `BENCH style` 行 |
| `bench.h` | `TableModel` / `LogModel`（`QAbstractListModel` 子类）与 QML 单例 `Bench`（`QML_ELEMENT` + `QML_SINGLETON`） |
| `data.h` | 契约 §4 的确定性数据与格式化（纯 C++，与 KUI 实现同一份算法） |
| `qml/Main.qml` | 1280 × 800 不可改大小的 `ApplicationWindow` |
| `qml/Shell.qml`、`Card.qml`、`Txt.qml`、`TableRow.qml` | 顶栏 / 侧栏、卡片、定高文字（用定高文字框加垂直居中表达 CSS 半行距）、表格行 |
| `qml/Dashboard.qml` | 仪表盘：主实现 `ListView`（懒创建委托）；`--table-mode full` 为 `Flickable` + `Column` + `Repeater` 的整表对照 |
| `qml/SettingsScreen.qml`、`SettingsState.qml` | 设置屏；`DefaultControls.qml` 是平台默认样式（Windows）的官方控件（主实现），`DesignControls.qml` 是 Basic 样式加自定义 background / contentItem / indicator / handle 的对照组（`--skin design`） |
| `qml/LogScreen.qml` | 日志流 |
| `qml/Pal.qml` | 调色板单例，**由 `tools/gen_qt_palette.py` 从 `reference/bench.css` 生成**（`--check` 核对） |

模板里的图标（`icon.png`）没有使用，仓库里没有任何二进制。
