# impl/slint: the Slint implementation

English | [简体中文](README.zh-CN.md)

Slint 1.19.1 (`slint` and `slint-build` both pinned with `=1.19.1`, transitive dependencies pinned by `Cargo.lock`), Rust 1.100.1 (MSVC); the language route is Rust, Slint's main route. The project structure follows the official template [slint-rust-template](https://github.com/slint-ui/slint-rust-template) (`build.rs` + `slint-project.json` + `ui/*.slint` + `src/main.rs` + `.cargo/config.toml`, template commit `e41e4a22…`, 2026-11-16), and the UI is rewritten to the design in the declarative `.slint` language. **There is no DOM and no HTML/CSS**. The change list and the reasons are in `spec/SPEC.md` §7.5.

## Build

```
python harness/bench.py build slint
```

`_build_slint` in `harness/frameworks.py`: `harness/rust_toolchain.py` takes a pinned version of rustup and installs Rust 1.100.1 (MSVC) on the data drive; it runs `cargo build --release --locked` in this directory (the Release configuration of the official template: `codegen-units = 1`, `lto = true`) with `CARGO_BUILD_JOBS=4`, and both the output and the crates cache live in `.cache/`; it copies `bench.exe` to `.cache/build/slint/dist/`. The `.slint` files reference the same fonts through the relative path `../../../assets/fonts/`, so the sources are built in place (rather than copied first, as for Tauri). Rust output embeds resources by default, which puts the fonts into the exe; `SLINT_EMBED_RESOURCES` is not set.

## Files

| File | Purpose |
|---|---|
| `Cargo.toml`, `Cargo.lock` | The only dependencies are `slint` (default features) and the build dependency `slint-build`; `[profile.release]` is the template's |
| `build.rs` | Unchanged from the template: `slint_build::compile(".")`, taking the entry point from `slint-project.json` |
| `slint-project.json` | `edition = "1.19"`, entry point `ui/app-window.slint` |
| `.cargo/config.toml` | Unchanged from the template: a larger default stack on Windows (`/STACK:8000000`) |
| `ui/app-window.slint` | The window component (shared by the three screens, chosen by `screen`), light/dark switching, and the About dialog (`AboutSlint`, the license attribution) |
| `ui/theme.slint` | Every color of the design (the `Theme` global, a light set and a dark set) |
| `ui/chrome.slint` | Top bar, sidebar and the two measurement markers |
| `ui/dashboard.slint` | Stat cards + table: the main implementation is `ListView`; the control group is `ScrollView` + a full table with `for` |
| `ui/settings.slint` | Settings form: the main implementation uses std-widgets (`LineEdit` / `ComboBox` / `Switch` / `Slider` / `Button`); `--skin design` draws the controls from basic elements to the design (control group) |
| `ui/log.slint` | Log stream: title bar + `ListView` |
| `src/main.rs` | Command line, data, stdin background thread, `BENCH` markers, model updates, fallback capture `shot` |

## Command line

Contract arguments (`--screen`, `--theme`, `--rows`, `--log-preload`, `--log-interval`, `--log-max`, `--dump-data`); `--table-mode full` (the full-table control group), `--skin design` (another skin for the settings screen), `--probe-layout 1` (first-frame render timing, see `spec/SPEC.md` §7.5 item 9). Besides `update` / `dump PATH` / `quit` from the contract, stdin has `shot PATH` (writes a PNG with `Window::take_snapshot`; the fallback capture while the desktop is not being composited). Slint itself reads environment variables (`SLINT_BACKEND`, `SLINT_STYLE` and so on), not command-line arguments, so there is no clash with the arguments above.
