# impl/web: the front end shared by Electron / Tauri / Wails / Ultralight

English | [简体中文](README.zh-CN.md)

Copied from `reference/` (the plain HTML/CSS/JS reference implementation) with only the changes below. Electron, Tauri (round 3), Wails (round 9) and Ultralight (round 10; the pages go into AppCore's `assets/web/`, and the host injects `window.benchHost` through the JavaScriptCore C API) all use it **as is, unchanged**; the only thing that differs between shells is the bridge code (Electron: `impl/electron/src/preload.js`; Tauri: `impl/tauri/src-tauri/src/host_init.js`; Wails: `impl/wails/host_init.js`, injected by asset server middleware).

| File | Relation to `reference/` |
|---|---|
| `bench.css` | **Byte-for-byte identical** |
| `dashboard.html` `settings.html` `log.html` | Identical, except for one extra line `<script src="host.js">` after `bench.js` |
| `bench.js` | Same data, validation, log and update logic; adds the URL parameter `table=virtual` (windowed table body, a control group; the default `table=full` matches the reference implementation, with 10k real `div.row` elements) |
| `host.js` | New: the adapter layer between the shell and the page (the contract is in the file header). Does nothing when there is no `window.benchHost` |

Directory layout: `web/` (this directory) and `assets/fonts/` (`bench.css` references the fonts as `../assets/fonts/`) sit side by side. The build scripts put both into the application directory.

What each shell must provide (`window.benchHost`): `now()`, `ready(t)`, `onUpdate(fn)`, `updated(seq, start, done)`, `onDump(fn)`; `now()` must return the raw Windows QueryPerformanceCounter count (the same clock as the measurement scripts).
