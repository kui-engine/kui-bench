# impl/web：Electron / Tauri / Wails / Ultralight 共用的前端

[English](README.md) | 简体中文

由 `reference/`（纯 HTML/CSS/JS 参考实现）复制而来，只做下面这几处改动；Electron、Tauri（第三轮）、Wails（第九轮）、Ultralight（第十轮，页面放进 AppCore 的 `assets/web/`，`window.benchHost` 由宿主用 JavaScriptCore C API 注入）都**原样使用，没有改动**，壳不同的只是桥接代码（Electron：`impl/electron/src/preload.js`；Tauri：`impl/tauri/src-tauri/src/host_init.js`；Wails：`impl/wails/host_init.js`，由资源服务器中间件注入）。

| 文件 | 与 `reference/` 的关系 |
|---|---|
| `bench.css` | **逐字节相同** |
| `dashboard.html` `settings.html` `log.html` | 相同，只在 `bench.js` 之后多一行 `<script src="host.js">` |
| `bench.js` | 数据、校验、日志、更新逻辑相同；新增地址参数 `table=virtual`（表体窗口化，对照组；默认 `table=full` 与参考实现相同，1 万个真实 `div.row`） |
| `host.js` | 新增：壳与页面之间的适配层（约定见文件头）。没有 `window.benchHost` 时什么都不做 |

目录布局要求：`web/`（本目录）与 `assets/fonts/`（`bench.css` 用 `../assets/fonts/` 引用字体）并列。构建脚本把两者一起放进应用目录。

各壳要提供的东西（`window.benchHost`）：`now()`、`ready(t)`、`onUpdate(fn)`、`updated(seq, start, done)`、`onDump(fn)`；`now()` 必须返回 Windows QueryPerformanceCounter 的原始计数（与测量脚本同一时钟）。
