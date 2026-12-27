# impl/slint：Slint 实现

[English](README.md) | 简体中文

Slint 1.19.1（`slint`、`slint-build` 都用 `=1.19.1` 固定，传递依赖由 `Cargo.lock` 固定），Rust 1.100.1（MSVC），语言路线是 Slint 的主路线 Rust。工程结构照官方模板 [slint-rust-template](https://github.com/slint-ui/slint-rust-template)（`build.rs` + `slint-project.json` + `ui/*.slint` + `src/main.rs` + `.cargo/config.toml`，模板提交 `e41e4a22…`，2026-11-16），界面用 `.slint` 声明式语言按设计稿重写，**没有 DOM、没有 HTML/CSS**。改动清单与原因见 `spec/SPEC.zh-CN.md` §7.5。

## 构建

```
python harness/bench.py build slint
```

`harness/frameworks.py` 的 `_build_slint`：`harness/rust_toolchain.py` 取固定版本的 rustup 装 Rust 1.100.1（MSVC）到数据盘；在本目录里 `cargo build --release --locked`（官方模板的 Release 配置：`codegen-units = 1`、`lto = true`），`CARGO_BUILD_JOBS=4`，产物与 crates 缓存都在 `.cache/`；把 `bench.exe` 复制到 `.cache/build/slint/dist/`。`.slint` 里用相对路径 `../../../assets/fonts/` 引用同一份字体，所以源码就地构建（不像 Tauri 那样先复制）。Rust 输出的默认资源嵌入方式是把字体嵌进 exe，不设 `SLINT_EMBED_RESOURCES`。

## 文件

| 文件 | 作用 |
|---|---|
| `Cargo.toml`、`Cargo.lock` | 依赖只有 `slint`（默认特性）与构建依赖 `slint-build`；`[profile.release]` 是模板的 |
| `build.rs` | 模板原样：`slint_build::compile(".")`，从 `slint-project.json` 取入口 |
| `slint-project.json` | `edition = "1.19"`，入口 `ui/app-window.slint` |
| `.cargo/config.toml` | 模板原样：Windows 上加大默认栈（`/STACK:8000000`） |
| `ui/app-window.slint` | 窗口组件（三个屏共用，由 `screen` 选）、深浅色切换、「关于」对话框（`AboutSlint`，许可证署名） |
| `ui/theme.slint` | 设计稿全部颜色（`Theme` 全局，深浅两套） |
| `ui/chrome.slint` | 顶栏、侧栏、两个测量标记 |
| `ui/dashboard.slint` | 统计卡 + 表格：主实现 `ListView`；对照组 `ScrollView` + `for` 整表 |
| `ui/settings.slint` | 设置表单：主实现 std-widgets（`LineEdit` / `ComboBox` / `Switch` / `Slider` / `Button`）；`--skin design` 用基本元素按设计稿画控件（对照组） |
| `ui/log.slint` | 日志流：标题条 + `ListView` |
| `src/main.rs` | 命令行、数据、stdin 后台线程、`BENCH` 打点、模型更新、后备取图 `shot` |

## 命令行

契约参数（`--screen`、`--theme`、`--rows`、`--log-preload`、`--log-interval`、`--log-max`、`--dump-data`）；`--table-mode full`（整表对照组）、`--skin design`（设置屏另一套皮肤）、`--probe-layout 1`（第一帧渲染计时，见 `spec/SPEC.zh-CN.md` §7.5 第 9 条）。stdin 命令除契约的 `update` / `dump PATH` / `quit` 外有 `shot PATH`（`Window::take_snapshot` 写 PNG，桌面不在合成时的后备取图）。Slint 自己读的是环境变量（`SLINT_BACKEND`、`SLINT_STYLE` 等），不读命令行参数，所以不会与上面这些冲突。
