# impl/wails：Wails 3 实现

[English](README.md) | 简体中文

Wails v3.1.0（Go 1.26.12，Windows 上用系统 WebView2，纯 Go、没有 cgo），依赖由 `go.mod` / `go.sum` 固定。页面是 `impl/web/` 里与 Electron、Tauri 共用的那一份，**原样复用，没有改动**。改动清单与原因见 `spec/SPEC.zh-CN.md` §7.8。

## 构建

```
python harness/bench.py build wails
```

`harness/frameworks.py` 的 `_build_wails` 做这几件事：`harness/go_toolchain.py` 装固定版本的 Go 与 Wails CLI 到数据盘；在 `.cache/build/wails/` 里跑官方 `wails3 init -t vanilla` 取模板（模板自带的图标二进制不进仓库，核对固定的 SHA-256）；删掉模板的示例服务与前端，把本目录盖上去；把 `impl/web`、`assets/fonts` 放进 `frontend/web_src/`（并列），核对 `bench.css` 与参考实现逐字节相同；`wails3 build`（Release）；再 `wails3 package` 出 NSIS 安装包（需要 NSIS，由同一个脚本装到数据盘；失败不影响 exe）。

## 文件

| 文件 | 作用 |
|---|---|
| `main.go` | 命令行、`BenchService`（页面 → Go 的绑定：`Ready` / `Updated` / `DumpResult`）、stdin goroutine、资源服务器中间件（`/bench/clock`、`/bench/host_init.js`、HTML 注入）、窗口与 WebView2 选项 |
| `aastart/aastart.go` | 包初始化顺序最靠前的 QPC 取值（`start`） |
| `host_init.js` | 页面里的 `window.benchHost`：同步 XHR 标定时钟，经 `/wails/runtime.js` 的 `Events.On` 与 `Call.ByName` 与 Go 通信 |
| `frontend/build.mjs`、`package.json`、`package-lock.json` | 不经 Vite：把 `web_src/` 原样拷成 `dist/`（`go:embed` 的目录） |
| `go.mod`、`go.sum` | 固定依赖 |
