// 前端「打包」：测评页面是 impl/web（与 Electron / Tauri 共用，不改），本来就是静态的 HTML / CSS / JS，不经 Vite。
// 构建脚本（harness/frameworks.py 的 _build_wails）把 impl/web 与 assets/fonts 并列放进 ./web_src/（web/ 与 assets/fonts/），
// 这里把它们原样拷进 ./dist/（官方模板的 `//go:embed all:frontend/dist` 嵌进 exe）。
import { cpSync, rmSync, mkdirSync, existsSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "web_src");
const dist = join(here, "dist");
if (!existsSync(join(src, "web", "bench.css"))) throw new Error("没有 web_src/web：请由 harness/frameworks.py 的 _build_wails 构建");
rmSync(dist, { recursive: true, force: true });
mkdirSync(dist, { recursive: true });
cpSync(src, dist, { recursive: true });
// Wails 的资源文件服务器（AssetFileServerFS）靠 index.html 的位置确定嵌入目录的根；测评页面是 web/ 下的三个屏，没有首页，
// 所以放一个最小的 index.html 当根标记（测量不会访问它）。
writeFileSync(join(dist, "index.html"), "<!doctype html><meta charset=utf-8><title>Bench</title>");
console.log("frontend/dist 已生成");
