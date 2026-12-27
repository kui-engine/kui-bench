# impl/tauri：Tauri 2 实现

[English](README.md) | 简体中文

Tauri 2.13.1（`tauri-build` 2.8.1、`wry` 0.58.2、`tao` 0.38.0、`@tauri-apps/cli` 2.13.1，版本都由 `package-lock.json` 与 `src-tauri/Cargo.lock` 固定），Windows 上渲染用系统自带的 WebView2。页面是 `impl/web/` 里与 Electron 共用的那一份，**原样复用，没有改动**。改动清单与原因见 `spec/SPEC.zh-CN.md` §7.4。

## 构建

```
python harness/bench.py build tauri
```

`harness/frameworks.py` 的 `_build_tauri` 做这几件事：`harness/rust_toolchain.py` 取固定版本的 rustup 装 Rust 1.100.1（MSVC）到数据盘；把本目录与 `impl/web`、`assets/fonts` 摆进 `.cache/build/tauri/`（前端放 `frontend/web` 与 `frontend/assets/fonts`，并列，`bench.css` 用 `../assets/fonts/`）；`npm ci`；`npm run tauri -- build`（官方模板的 Release 配置，默认 bundle 目标 all = NSIS + MSI，不签名）。编译并发 `CARGO_BUILD_JOBS=4`。

## 文件

| 文件 | 作用 |
|---|---|
| `package.json`、`package-lock.json` | 只有一个 devDependency：`@tauri-apps/cli`（官方 `create-tauri-app` 4.7.5 的 vanilla 模板生成） |
| `src-tauri/Cargo.toml`、`Cargo.lock` | 依赖只有 `tauri` 与 `tauri-build`；`[profile.release]` 是官方模板的（lto、strip、panic=abort） |
| `src-tauri/tauri.conf.json` | `frontendDist = ../frontend`，`withGlobalTauri = true`（模板默认），窗口不在配置里建（`windows: []`），在 Rust 里按命令行建 |
| `src-tauri/capabilities/default.json` | 权限清单为空：测量只用应用自己的命令与 Channel，不需要任何核心插件权限 |
| （图标） | 不在仓库里：模板图标是二进制，构建时 `_build_tauri` 用 PIL 画纯色占位图写进 `src-tauri/icons/` |
| `src-tauri/src/lib.rs` | 命令行、stdin 后台线程、`BENCH` 打点、窗口、命令与 Channel |
| `src-tauri/src/host_init.js` | 页面载入前注入的 `window.benchHost`（时钟标定、invoke、Channel） |

## 命令行

契约参数（`--screen`、`--theme`、`--rows`、`--log-preload`、`--log-interval`、`--log-max`、`--dump-data`）、`--table-mode full|virtual`（与 Electron 相同）、`--bench-cdp 1`（后备取图，WebView2 远程调试端口 9342）、`--update-path eval`（更新路径对照组：Rust 用 `webview.eval` 代替 `Channel`，不是同一口径）。环境变量 `BENCH_DATA_DIR`：WebView2 用户数据目录放到 `<BENCH_DATA_DIR>/tauri`。
