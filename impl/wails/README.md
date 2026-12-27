# impl/wails: the Wails 3 implementation

English | [简体中文](README.zh-CN.md)

Wails v3.1.0 (Go 1.26.12; on Windows it uses the system WebView2; pure Go, no cgo), with dependencies pinned by `go.mod` / `go.sum`. The pages are the copy in `impl/web/` shared with Electron and Tauri, **reused as is, unchanged**. The change list and the reasons are in `spec/SPEC.md` §7.8.

## Build

```
python harness/bench.py build wails
```

`_build_wails` in `harness/frameworks.py` does the following: `harness/go_toolchain.py` installs pinned versions of Go and the Wails CLI on the data drive; it runs the official `wails3 init -t vanilla` in `.cache/build/wails/` to get the template (the icon binaries that come with the template are not committed; their pinned SHA-256 is verified); it deletes the template's sample service and front end and puts this directory over it; it puts `impl/web` and `assets/fonts` into `frontend/web_src/` (side by side) and verifies that `bench.css` is byte-for-byte identical to the reference implementation; it runs `wails3 build` (Release); then `wails3 package` produces the NSIS installer (this needs NSIS, which the same script installs on the data drive; a failure here does not affect the exe).

## Files

| File | Purpose |
|---|---|
| `main.go` | Command line, `BenchService` (page → Go bindings: `Ready` / `Updated` / `DumpResult`), stdin goroutine, asset server middleware (`/bench/clock`, `/bench/host_init.js`, HTML injection), window and WebView2 options |
| `aastart/aastart.go` | The QPC reading taken earliest in package initialization order (`start`) |
| `host_init.js` | `window.benchHost` in the page: calibrates the clock with a synchronous XHR and talks to Go through `Events.On` and `Call.ByName` from `/wails/runtime.js` |
| `frontend/build.mjs`, `package.json`, `package-lock.json` | No Vite: copies `web_src/` to `dist/` as is (the directory used by `go:embed`) |
| `go.mod`, `go.sum` | Pinned dependencies |
