# impl/flutter：Flutter 实现

[English](README.md) | 简体中文

Flutter 3.50.4（stable，Dart 3.14.4，引擎 `9cd60c2018`）。工程由官方 `flutter create --platforms=windows` 的模板起步：Dart 界面 + C++ runner（`windows/runner/`），Material 3（Material 在 3.50 里是独立的 pub 包 `material_ui`）。**没有 DOM、没有 HTML/CSS**，界面是 Dart widget。改动清单与原因见 `spec/SPEC.zh-CN.md` §7.7。

## 构建

```
python harness/bench.py build flutter
```

`harness/flutter_toolchain.py` 下载固定版本的 Flutter SDK（zip，SHA-256 核对）装到 `BENCH_FLUTTER_HOME`（默认 `.cache/tools/flutter`，SDK 约 1.9 GB，可改到空间大的数据盘），并只在进程内设置 `PUB_CACHE`、`APPDATA`、`LOCALAPPDATA`、`USERPROFILE` / `HOME`（Flutter 与 Dart 的分析配置、`.dartServer`、`.flutter` 默认写用户目录）、`FLUTTER_SUPPRESS_ANALYTICS`、`CMAKE_BUILD_PARALLEL_LEVEL=4`；不改系统或用户环境变量。`harness/frameworks.py` 的 `_build_flutter` 把本目录复制到 `.cache/build/flutter/impl/flutter`，拷入字体与模板图标，`flutter pub get --enforce-lockfile` + `flutter build windows --release`，把 `build\windows\x64\runner\Release\` 复制成 `.cache/build/flutter/dist/`（`bench.exe` + `flutter_windows.dll` + `data/`）。

**不在仓库里的东西**：

- 字体：`pubspec.yaml` 引用 `assets/fonts/BenchSans-*.ttf`，构建时从仓库的 `assets/fonts/` 拷进构建目录，不在本目录复制一份。
- `windows/runner/resources/app_icon.ico`：官方模板自带的图标是二进制，仓库不收；构建时 `flutter_toolchain.template_icon()` 从 pub 包 `flutter_template_images` 5.0.0（包 SHA-256 `0120589a…222fe`）取同一份（图标 SHA-256 `c098d3fc…69cbf8`，33 772 字节）。
- `build/`、`.dart_tool/`：构建产物。`pubspec.lock` 入库。

## 文件

| 文件 | 作用 |
|---|---|
| `lib/main.dart` | 入口、主题（主实现 = M3 种子色主题；`--skin design` = 按设计稿给组件主题）、首帧计时与 `BENCH ready` / `BENCH layout` 打点 |
| `lib/opts.dart` | 命令行（`--screen --theme --rows --log-preload --log-interval --log-max --dump-data --skin design --table-mode full --probe-layout --update-path dart`，另有 runner 追加的 `--bench-q-*`） |
| `lib/data.dart`、`lib/palette.dart` | 契约 §4 的确定性数据；设计稿调色板（来自 `reference/bench.css`） |
| `lib/model.dart`、`lib/host.dart` | `ChangeNotifier` 状态；测量契约的 Dart 一侧：`dart:ffi` 取 QPC、`MethodChannel('bench/host')`、`update` / `dump` / `shot`、对照路径的 `dart:io` stdin |
| `lib/shell.dart`、`lib/dashboard.dart`、`lib/settings.dart`、`lib/log.dart` | 公共框架与三个屏 |
| `windows/runner/bench_host.*` | runner 的测量契约一侧：QPC、stdout、读 stdin 的后台线程 |
| `windows/runner/flutter_window.*`、`main.cpp`、`win32_window.cpp` | 在官方模板上的改动：客户区 1280 × 800 不可缩放、标题 `Bench`、平台通道、`PostMessage` 回平台线程 |

## 要点

- 表体：主实现 = `ListView.builder`（`itemExtent: 32`，只为可见行建 widget）；对照组 = `SingleChildScrollView` + `Column`（`--table-mode full`）。
- 更新：C++ 后台线程读 stdin（`recv`）→ `PostMessage` 回平台线程 → 平台通道 `InvokeMethod("update")` → Dart `setMethodCallHandler` → 改前 1000 行数据、翻转更新标记、`notifyListeners()`（`start` / `done`）。对照路径 `--update-path dart`：Dart 自己读 stdin，不经平台通道。
- `shot PATH`：后备取图，根 `RepaintBoundary.toImage()` 写 PNG，harness 标 `capture=devtools`。
- `dump`：从界面读的同一批 Dart 对象（`RowData`）格式化。
- Release 只有 Impeller（OpenGLESSDF），引擎开关无效，没有 Skia 对照。
