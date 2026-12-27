# impl/electron: the Electron 45.8.2 shell

English | [简体中文](README.zh-CN.md)

The official Electron Forge template (`npm init electron-app@latest`, Forge 8.1.2) plus a main process and a preload script; the pages come from `../web/` (the shared front end). Build, measurement and change log are in `spec/SPEC.md` §7.2; the one-command entry point is `python harness/bench.py all electron` (the build goes to `.cache/build/electron/`; neither `node_modules` nor `out/` is committed).

- `package-lock.json` pins every dependency version. In two of its `deprecated` notices (npm's note on old versions of `glob`) the author's email address was replaced with "the maintainer"; this is text only, and `npm ci` does not read it.
- To run during development: `electron-forge start`, or pass the `bench.exe` arguments from `spec/SPEC.md` §5 to the unpacked runtime.
