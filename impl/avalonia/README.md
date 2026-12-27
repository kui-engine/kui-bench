# impl/avalonia: the Avalonia implementation

English | [简体中文](README.zh-CN.md)

Avalonia 12.2.2 (`Avalonia`, `Avalonia.Desktop` and `Avalonia.Themes.Fluent2` all pinned to 12.2.2, `CommunityToolkit.Mvvm` 8.4.2; `AvaloniaUI.DiagnosticsSupport` 2.2.3 for debugging is referenced only in the Debug configuration), .NET 10.0.405 SDK (runtime 10.0.16). The project starts from the official `avalonia.mvvm` template (Avalonia.Templates 12.2.2): XAML + ViewModel, compiled bindings (`AvaloniaUseCompiledBindingsByDefault`), the Fluent2 theme. **There is no DOM and no HTML/CSS**; the UI is XAML. The change list and the reasons are in `spec/SPEC.md` §7.6.

## Build

```
python harness/bench.py build avalonia          # main implementation: self-contained, multiple files
python harness/bench.py build avalonia-fd       # framework-dependent (needs the .NET 10 runtime installed)
python harness/bench.py build avalonia-single   # self-contained, single file
python harness/bench.py build avalonia-trim     # self-contained + PublishTrimmed
python harness/bench.py build avalonia-aot      # NativeAOT
```

`harness/dotnet_toolchain.py` uses the official `dotnet-install.ps1` to install a pinned SDK version into `BENCH_DOTNET_HOME` (default `.cache/tools/avalonia`; it can be moved to a roomier data drive) and sets `DOTNET_ROOT`, `DOTNET_CLI_HOME`, `NUGET_PACKAGES`, `NUGET_HTTP_CACHE_PATH` and `NUGET_PLUGINS_CACHE_PATH` only inside its own process; system and user environment variables are not changed. `_build_avalonia` in `harness/frameworks.py` copies this directory to `.cache/build/<key>/impl/avalonia` (the fonts go to `.cache/build/<key>/assets/fonts`, which `BenchFontsDir` in the `.csproj` points to) and runs `dotnet publish -c Release -r win-x64 -m:4 -nodeReuse:false`; the output is in `.cache/build/<key>/dist/`. The main implementation restores against the committed `packages.lock.json`; the comparison variants have no lock file.

**The icon is not in the repository**: `Assets/avalonia-logo.ico`, referenced by `Views/MainWindow.axaml`, is the Avalonia logo that comes with the official template (175 875 bytes, SHA-256 `63bd34c6…ba203`). The repository accepts no binaries other than `.png` / `.ttf`, so it is in `.gitignore`. Before `dotnet publish`, `_build_avalonia` has `template_icon()` in `harness/dotnet_toolchain.py` take it from the NuGet package `Avalonia.Templates` 12.2.2 (`content/templates/csharp/app-mvvm/Assets/avalonia-logo.ico`, package SHA-256 `acd98793…eb4`) and put it into `Assets/` in the build directory. Both the package and the icon are SHA-256 verified, and the file taken out is byte-for-byte the one used in the measurements. When building by hand without the harness, take this file from that package yourself and put it into `Assets/`.

## Files

| File | Purpose |
|---|---|
| `bench.csproj` | net10.0 WinExe; fonts as `AvaloniaResource` (`avares://bench/Assets/Fonts/…`, family `Bench Sans`) |
| `Opts.cs` | Command line (`--screen --theme --rows --log-preload --log-interval --log-max --dump-data --skin design --table-mode full --probe-layout --render --composition --bench-probe`) |
| `Data.cs` | The deterministic data and formatting of contract §4 |
| `Host.cs` | The host side of the measurement contract: QPC, stdout markers, stdin background thread, `update` / `dump` / `shot` / `quit`, rendering path probe |
| `Program.cs`, `App.axaml(.cs)` | Entry point, two theme dictionaries (colors from the design), the `ready` marker (window `Opened`) |
| `Styles/Common.axaml` | Fonts, sidebar navigation items, and `ListBox.plain` without the selected / hover look (virtualization kept) |
| `Styles/DesignSkin.axaml` | The `--skin design` control group: the five Fluent controls of the settings screen rewritten to the design (styles + templates) |
| `ViewModels/*` | `MainViewModel`, `DashboardViewModel` (`Rows` is the source of the dump), `RowItem` (`INotifyPropertyChanged`), `SettingsViewModel`, `LogViewModel` |
| `Views/*` | The main window and the three screens |

## Key points

- Table body: main implementation = `ListBox` (default panel `VirtualizingStackPanel`, only visible rows are instantiated; the free virtualization approach the official docs recommend); control group = `ScrollViewer` + `ItemsControl` (default `StackPanel`, `--table-mode full`). `DataGrid` is marked Deprecated and `TreeDataGrid` belongs to the paid tier, so neither is used.
- Update: stdin background thread → `Dispatcher.UIThread.Post` → change `RowItem.Value` of the first 1000 rows (property notifications).
- `shot PATH`: the fallback capture while the desktop is not being composited; `RenderTargetBitmap.Render(window)` writes a PNG, and the harness marks it `capture=devtools`.
- `--probe-layout 1`: detaches the table body's `ItemsSource` and binds it again, runs `UpdateLayout` synchronously and prints `BENCH layout` (measure described in SPEC §7.6).
- `--render` / `--composition`: `Win32PlatformOptions` is constructed only when these arguments are given; by default Avalonia's default rendering and composition modes are used.
