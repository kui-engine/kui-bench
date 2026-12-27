# Avalonia 12.2.2 publishing modes compared (2026-12-23)

English | [简体中文](avalonia-variants-2026-12-23.zh-CN.md)

Same source code, same machine, same scripts; only the `dotnet publish` arguments change (`AVALONIA_VARIANTS` in `harness/frameworks.py`); medians of 5 rounds each. **Only size, startup and memory were measured**; the other metrics were not. The main tables (`results/avalonia-2026-12-23.md` and the comparison files) use the first row, self-contained with multiple files. The desktop was not being composited, so startup only has "window visible / ready" and no first frame on screen. The full summary of each variant is in `results/avalonia-<fd|single|trim|aot>-2026-12-23.md`, and the raw data is in `results/raw/avalonia*/2026-12-23/`.

| Publishing mode | Default directory (with pdb) MiB | Minimal directory (no pdb) MiB / files / zip MiB | Launch → window visible ms | Launch → ready ms | Settings screen / dashboard with 10k rows, private commit MiB | Working set MiB (same) | Notes |
|---|---:|---|---:|---:|---|---|---|
| **self-contained, multiple files (main tables)** | 204.9 | 104.7 / 221 / 44.9 | 1132.2 | 1140.5 | 102.7 / 105.6 | 119.5 / 125.3 | Recommended by the official Linux deployment page; users need not install a runtime |
| framework-dependent | 128.2 | **28.0** / 34 / **10.9** | 1205.4 | 1208.0 | 102.8 / 105.9 | 119.6 / 125.2 | **Users must install the .NET 10 runtime (Windows does not ship it)**; without it on this machine the exe does not start (in the size pass, the launch check of all three screens never got ready); startup and memory were measured afterwards with `DOTNET_ROOT` set in-process to a runtime on the data drive |
| self-contained, single file | 198.2 | 98.1 / 1 / 41.2 | 1220.6 | 1222.2 | 102.7 / 104.9 | 120.1 / 125.8 | One exe; the runtime and native libraries unpack themselves at startup; launch → `main()` 83 ms, 28 ms slower than multiple files |
| self-contained, trimmed (`PublishTrimmed`) | 143.9 | 43.8 / 66 / 18.3 | 1458.0 | 1470.1 | 101.7 / 104.1 | 111.2 / 117.5 | The build has IL2026 warnings (the `StyleInclude` used by `--skin design` is not guaranteed to work after trimming; the launch check of the three main screens passes); **startup is actually slower** (launch → `main()` 190 ms, against 55 ms for multiple files); the cause was not investigated (a guess: trimming removes the runtime's precompiled code, so more methods need JIT; not verified) |
| NativeAOT | 204.9 (including about 168 MiB of debug symbols) | **36.5** / 4 / 14.4 | **280.9** | **280.2** | **81.0 / 84.8** | **69.9 / 77.6** | One exe + three native libraries; the launch check of all three screens passes, and `check-data` passes; needs the MSVC linker and `vswhere.exe` on PATH; under `PublishAot` all XAML uses compiled bindings and this project uses no reflection bindings, so no AOT compatibility problems came up; the other features (hot reload, DevTools) are not on this path anyway |

How to read it:

- **Size**: framework-dependent is the smallest (28 MiB) but leaves installing the .NET 10 runtime to the user; NativeAOT is 36.5 MiB and needs no runtime install, the smallest of the "runtime included" modes; trimmed is 43.8 MiB but starts more slowly.
- **NativeAOT pays off in startup and memory**: window at 281 ms (1132 ms in the main tables, about 4 times as fast), about 20 MiB less private commit and about 50 MiB less working set. Platform initialization (Skia / ANGLE / window) still takes 211 ms; the rest of the saving is in runtime startup and JIT.
- All of the above are "launch → window visible / ready", with no first frame on screen; updates, scrolling and fidelity were not measured for NativeAOT.
- Memory was only measured "5 s after ready"; the private commit of the four runtime-included variants does not differ (about 102 to 106 MiB).
