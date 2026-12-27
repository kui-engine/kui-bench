# impl/electron：Electron 45.8.2 的壳

[English](README.md) | 简体中文

官方 Electron Forge 模板（`npm init electron-app@latest`，Forge 8.1.2）加主进程 / preload；页面用 `../web/`（共用前端）。构建、测量、改动记账见 `spec/SPEC.zh-CN.md` §7.2，一键入口 `python harness/bench.py all electron`（构建在 `.cache/build/electron/`，`node_modules` 与 `out/` 都不进仓库）。

- `package-lock.json` 固定全部依赖版本；其中两处 `deprecated` 提示（npm 对旧版 `glob` 的说明）里作者的邮箱被改成了 “the maintainer”，只是文字，`npm ci` 不读它。
- 开发时直接运行：`electron-forge start`，或把 `bench.exe` 的参数照 `spec/SPEC.zh-CN.md` §5 传给解压后的运行时。
