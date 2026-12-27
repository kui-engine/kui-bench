"""Chrome 一侧的日志追加开销对照（与 KUI 的同一写法比）。

    python harness/chrome_log_cost.py [--chrome <chrome.exe>] [--out results/reference/log_cost.json]

在参考页 `reference/log.html` 里用 `bench.js` 自己的 `appendLog()`（建一行、超上限删首行、
`scrollTop = scrollHeight`），量两件事：
1. 逐行预载 1000 行的总耗时（每行都读 `scrollHeight`，强制同步排版）；
2. 已到上限（1000 行）后再追加 200 行，每行的耗时（追加 + 删首行 + 强制排版），报中位数与 p95。
时间是页面里的 `performance.now()`，只含脚本与同步排版，不含绘制与合成。Playwright 无头、DPR 1。
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference_capture  # noqa: E402  复用静态服务器

ROOT = Path(__file__).resolve().parents[1]

JS = """() => {
  const api = window.bench;
  const t0 = performance.now();
  for (let i = 0; i < 1000; i++) api.appendLog();
  const preload = performance.now() - t0;
  const per = [];
  for (let i = 0; i < 200; i++) {
    const s = performance.now();
    api.appendLog();
    per.push(performance.now() - s);
  }
  return {preloadMs: preload, perAppendMs: per, lines: document.getElementById('log-body').children.length};
}"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chrome", type=Path, default=reference_capture.DEFAULT_CHROME)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "reference" / "log_cost.json")
    ap.add_argument("--rounds", type=int, default=5)
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    httpd, port = reference_capture.serve()
    rounds = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=str(a.chrome), headless=True,
                                        ignore_default_args=["--hide-scrollbars"], args=["--force-color-profile=srgb"])
            version = browser.version
            for _ in range(a.rounds):
                page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
                page.goto(f"http://127.0.0.1:{port}/reference/log.html?logPreload=0&logInterval=0&logMax=1000")
                page.wait_for_function("document.body.classList.contains('ready')")
                r = page.evaluate(JS)
                per = sorted(r["perAppendMs"])
                rounds.append({"preloadMs": round(r["preloadMs"], 2), "lines": r["lines"],
                               "perAppendMedianMs": round(statistics.median(per), 3),
                               "perAppendP95Ms": round(per[int(len(per) * 0.95) - 1], 3)})
                page.close()
            browser.close()
    finally:
        httpd.shutdown()
    out = {"chrome": version, "method": __doc__.strip().splitlines()[0], "rounds": rounds,
           "median": {k: statistics.median(r[k] for r in rounds) for k in ("preloadMs", "perAppendMedianMs", "perAppendP95Ms")}}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["median"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
