# impl/avalonia：Avalonia 实现

[English](README.md) | 简体中文

Avalonia 12.2.2（`Avalonia`、`Avalonia.Desktop`、`Avalonia.Themes.Fluent2` 都固定 12.2.2，`CommunityToolkit.Mvvm` 8.4.2，调试用 `AvaloniaUI.DiagnosticsSupport` 2.2.3 只在 Debug 配置引用），.NET 10.0.405 SDK（运行时 10.0.16）。工程按官方 `avalonia.mvvm` 模板（Avalonia.Templates 12.2.2）起步：XAML + ViewModel、编译绑定（`AvaloniaUseCompiledBindingsByDefault`）、Fluent2 主题。**没有 DOM、没有 HTML/CSS**，界面是 XAML。改动清单与原因见 `spec/SPEC.zh-CN.md` §7.6。

## 构建

```
python harness/bench.py build avalonia          # 主实现：self-contained 多文件
python harness/bench.py build avalonia-fd       # framework-dependent（要装 .NET 10 运行时）
python harness/bench.py build avalonia-single   # self-contained 单文件
python harness/bench.py build avalonia-trim     # self-contained + PublishTrimmed
python harness/bench.py build avalonia-aot      # NativeAOT
```

`harness/dotnet_toolchain.py` 用官方 `dotnet-install.ps1` 把固定版本的 SDK 装到 `BENCH_DOTNET_HOME`（默认 `.cache/tools/avalonia`，可改到空间大的数据盘），并只在进程内设置 `DOTNET_ROOT`、`DOTNET_CLI_HOME`、`NUGET_PACKAGES`、`NUGET_HTTP_CACHE_PATH`、`NUGET_PLUGINS_CACHE_PATH`；不改系统或用户环境变量。`harness/frameworks.py` 的 `_build_avalonia` 把本目录复制到 `.cache/build/<key>/impl/avalonia`（字体在 `.cache/build/<key>/assets/fonts`，`.csproj` 里的 `BenchFontsDir` 指向它），`dotnet publish -c Release -r win-x64 -m:4 -nodeReuse:false`，产物在 `.cache/build/<key>/dist/`。主实现用提交的 `packages.lock.json` 锁定还原；对照变体不带锁文件。

**图标不在仓库里**：`Views/MainWindow.axaml` 引用的 `Assets/avalonia-logo.ico` 是官方模板自带的 Avalonia 标志（175 875 字节，SHA-256 `63bd34c6…ba203`），仓库规则是除 `.png` / `.ttf` 外不收二进制，所以已加进 `.gitignore`；`_build_avalonia` 在 `dotnet publish` 之前由 `harness/dotnet_toolchain.py` 的 `template_icon()` 从 NuGet 的 `Avalonia.Templates` 12.2.2 包（`content/templates/csharp/app-mvvm/Assets/avalonia-logo.ico`，包 SHA-256 `acd98793…eb4`）取出放进构建目录的 `Assets/`，包与图标都核 SHA-256，取出的与测量时用的是同一份、逐字节相同。不经 harness 手工构建时，自己从该包取这个文件放到 `Assets/`。

## 文件

| 文件 | 作用 |
|---|---|
| `bench.csproj` | net10.0 WinExe；字体作为 `AvaloniaResource`（`avares://bench/Assets/Fonts/…`，家族 `Bench Sans`） |
| `Opts.cs` | 命令行（`--screen --theme --rows --log-preload --log-interval --log-max --dump-data --skin design --table-mode full --probe-layout --render --composition --bench-probe`） |
| `Data.cs` | 契约 §4 的确定性数据与格式化 |
| `Host.cs` | 测量契约的宿主一侧：QPC、stdout 打点、stdin 后台线程、`update` / `dump` / `shot` / `quit`，渲染路径探测 |
| `Program.cs`、`App.axaml(.cs)` | 入口、两套主题字典（颜色来自设计稿）、`ready` 打点（窗口 `Opened`） |
| `Styles/Common.axaml` | 字体、侧栏导航项、去掉选中 / 悬停外观的 `ListBox.plain`（保留虚拟化） |
| `Styles/DesignSkin.axaml` | `--skin design` 对照组：按设计稿重写设置屏的五个 Fluent 控件（样式 + 模板） |
| `ViewModels/*` | `MainViewModel`、`DashboardViewModel`（`Rows` 是 dump 的来源）、`RowItem`（`INotifyPropertyChanged`）、`SettingsViewModel`、`LogViewModel` |
| `Views/*` | 主窗口与三个屏 |

## 要点

- 表体：主实现 = `ListBox`（默认面板 `VirtualizingStackPanel`，只实例化可见行；官方文档推荐的免费虚拟化写法）；对照组 = `ScrollViewer` + `ItemsControl`（默认 `StackPanel`，`--table-mode full`）。`DataGrid` 已标 Deprecated，`TreeDataGrid` 属付费档，都不用。
- 更新：stdin 后台线程 → `Dispatcher.UIThread.Post` → 改前 1000 行 `RowItem.Value`（属性通知）。
- `shot PATH`：桌面不在合成时的后备取图，`RenderTargetBitmap.Render(window)` 写 PNG，harness 标 `capture=devtools`。
- `--probe-layout 1`：把表体 `ItemsSource` 摘掉再绑回、同步 `UpdateLayout`，打 `BENCH layout`（口径见 SPEC §7.6）。
- `--render` / `--composition`：只在给了参数时才构造 `Win32PlatformOptions`；默认用 Avalonia 的默认渲染与合成模式。
