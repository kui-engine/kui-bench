"""在 Chrome 里拍参考截图并记录关键元素几何（spec/SPEC.md §6.7）。

    python harness/reference_capture.py [--chrome <chrome.exe>] [--out results/reference]

- 用本机已装的 Chrome（默认 C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe，或环境变量 BENCH_CHROME），
  经 Playwright 无头启动（不下载 Playwright 自带的浏览器）；视口 1280×800、DPR 1；去掉 Playwright 默认的
  --hide-scrollbars，让表格的滚动条照常占位（与有窗口的 Chrome 一样）。
- 页面由本进程起的 127.0.0.1 静态服务器提供（字体走 http，不受 file:// 限制）。
- 每个用例存 PNG 与 geometry.json：getBoundingClientRect（DOM 几何）、截图色块分割的结果、与 spec/design.json
  写的期望色块逐项对照（滚动条宽度从 offsetWidth - clientWidth 读）。对不上就以非零退出。
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import hashlib
import http.server
import json
import os
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))
import segment  # noqa: E402

DESIGN = json.loads((ROOT / "spec" / "design.json").read_text(encoding="utf-8"))
DEFAULT_CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve() -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def expected_block(el: dict, scrollbar: float) -> list[float]:
    x, y, w, h = el["block"]
    return [x, y, w - scrollbar if el.get("scrollbarRight") else w, h]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chrome", type=Path, default=Path(os.environ.get("BENCH_CHROME", DEFAULT_CHROME)))
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "reference")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright

    httpd, port = serve()
    client = DESIGN["client"]
    tol = DESIGN["colorTolerance"]
    margin = DESIGN["searchMargin"]
    failures = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(a.chrome), headless=True,
                                    ignore_default_args=["--hide-scrollbars"],
                                    args=["--force-color-profile=srgb"])
        version = browser.version
        outdir = a.out / f"chrome-{version}"
        outdir.mkdir(parents=True, exist_ok=True)
        report = {"chrome": version, "chromePath": str(a.chrome), "date": dt.date.today().isoformat(),
                  "viewport": [client["width"], client["height"]], "dpr": client["dpr"],
                  "launch": "Playwright headless, --force-color-profile=srgb, no --hide-scrollbars", "cases": {}}
        for name, case in DESIGN["cases"].items():
            ctx = browser.new_context(viewport={"width": client["width"], "height": client["height"]},
                                      device_scale_factor=client["dpr"])
            page = ctx.new_page()
            page.goto(f"http://127.0.0.1:{port}/{case['page']}?{case['query']}")
            page.wait_for_function("document.body.classList.contains('ready') && document.fonts.status === 'loaded'")
            page.evaluate("document.fonts.ready")
            fonts = page.evaluate("Array.from(document.fonts).map(f => f.family + ' ' + f.weight + ' ' + f.status)")
            page.wait_for_timeout(200)
            png = outdir / f"{name}.png"
            page.screenshot(path=str(png))
            sels = {el["key"]: el["selector"] for el in case["elements"]}
            dom = page.evaluate("""(sels) => { const out = {}; for (const [k, s] of Object.entries(sels)) {
                const e = document.querySelector(s); if (!e) { out[k] = null; continue; }
                const r = e.getBoundingClientRect(); out[k] = [r.x, r.y, r.width, r.height]; } return out; }""", sels)
            scrollbar = page.evaluate("""() => { const e = document.querySelector('.table-body, .log-body');
                return e ? e.offsetWidth - e.clientWidth : 0; }""")
            data = None
            if case["page"].endswith("dashboard.html"):
                # 参考实现的数据也与 spec/golden.json 逐字节核对（截图之后再改，不影响截图）
                golden = json.loads((ROOT / "spec" / "golden.json").read_text(encoding="utf-8"))
                h0 = hashlib.sha256(page.evaluate("bench.dump()").encode("utf-8")).hexdigest()
                page.evaluate("bench.update(1)")
                h1 = hashlib.sha256(page.evaluate("bench.dump()").encode("utf-8")).hexdigest()
                data = {"initialMatches": h0 == golden["table_initial_sha256"],
                        "afterUpdate1Matches": h1 == golden["table_after_update_1_sha256"]}
                if not all(data.values()):
                    failures.append(f"{name}: 数据与 spec/golden.json 不一致 {data}")
            ctx.close()
            img = segment.load(png)
            seg, checks = {}, []
            for el in case["elements"]:
                exp = expected_block(el, scrollbar)
                region = segment.search_region(exp, margin, client["width"], client["height"])
                got = segment.segment(img, [el["color"], *el.get("alsoColors", [])], region, tol)
                seg[el["key"]] = got["rect"] if got else None
                inset = el.get("inset", 0)
                d = dom[el["key"]]
                dom_block = [d[0] + inset, d[1] + inset, d[2] - 2 * inset, d[3] - 2 * inset] if d else None
                if el.get("scrollContainer") and dom_block:
                    dom_block[2] -= scrollbar
                # 圆角 / 圆形最外一圈是抗锯齿过渡色，分割结果允许差 1 px；被别的元素盖住一部分的（partial）不比 DOM
                seg_tol = 1.0 if el.get("round") else 0.5
                ok_seg = got is not None and segment.edge_error(got["rect"], exp) <= seg_tol
                ok_dom = el.get("partial") or (dom_block is not None and segment.edge_error(dom_block, exp) <= 0.5)
                checks.append({"key": el["key"], "expected": exp, "segmented": seg[el["key"]], "domBlock": dom_block,
                               "segmentedMatches": ok_seg, "domMatches": bool(ok_dom)})
                if not (ok_seg and ok_dom):
                    failures.append(f"{name}/{el['key']}: 期望 {exp}，分割 {seg[el['key']]}，DOM {dom_block}")
            report["cases"][name] = {"png": png.name, "scrollbarWidth": scrollbar, "fonts": fonts, "data": data,
                                     "dom": dom, "segmented": seg, "checks": checks}
        browser.close()
    httpd.shutdown()
    (outdir / "geometry.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Chrome {version} → {outdir}")
    for f in failures:
        print("不符：", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
