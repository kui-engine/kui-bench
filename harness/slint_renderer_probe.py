r"""Slint 渲染器对照（附加，不进主测量）：同一个 bench.exe，环境变量 SLINT_BACKEND 选渲染器。
默认（femtovg / OpenGL）对 winit-software（CPU 软件渲染），各 5 轮：启动 → 窗口出现、启动 → BENCH ready、
空闲（settings）与 dashboard 1 万行的内存（就绪后等 5 s）。结果写 results/raw/slint/<日期>/renderer-compare.json。
不依赖屏幕合成（窗口出现用 Win32 窗口枚举）。用法：python harness/slint_renderer_probe.py --date 2026-12-23
"""
import argparse, json, os, statistics as st, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frameworks, measure, win  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); ap.add_argument("--rounds", type=int, default=5)
a = ap.parse_args()
fw = frameworks.FRAMEWORKS["slint"]
work = HERE.parent / ".cache" / "work" / "slint" / "renderer"; work.mkdir(parents=True, exist_ok=True)
out = {"method": __doc__.strip(), "rounds": a.rounds, "cases": {}}
for label, envx in (("default (femtovg/OpenGL)", {}), ("SLINT_BACKEND=winit-software", {"SLINT_BACKEND": "winit-software"})):
    os.environ.update(envx)
    case = {"startup": [], "memory": {}}
    for _ in range(a.rounds):
        app = measure.App(fw.exe(), ["--screen", "dashboard"], log=work / "l.txt")
        t0 = time.perf_counter(); app.window(60); tw = (time.perf_counter() - t0) * 1000
        t, _, _ = app.wait_line("BENCH ready", 30)
        case["startup"].append({"windowMsFromWait": round(tw, 1), "readyMs": round(win.qpc_ms(t - app.t_launch), 1)})
        app.quit(); time.sleep(0.5)
    for scr, args in (("idle (settings)", ["--screen", "settings"]), ("dashboard 10k rows", ["--screen", "dashboard", "--rows", "10000"])):
        rows = []
        for _ in range(a.rounds):
            app = measure.App(fw.exe(), args, log=work / "l.txt"); app.window(60); app.wait_line("BENCH ready", 30); time.sleep(5)
            rows.append(measure.tree_memory(app.tree())); app.quit(); time.sleep(0.5)
        case["memory"][scr] = {"samples": rows, "medianMiB": {k: round(st.median(r[k] for r in rows) / 1048576, 1) for k in ("privateBytes", "workingSet", "privateWorkingSet")}}
    case["median"] = {k: st.median(s[k] for s in case["startup"]) for k in ("windowMsFromWait", "readyMs")}
    out["cases"][label] = case
    for k in envx:
        os.environ.pop(k)
    print(label, json.dumps(case["median"]), {k: v["medianMiB"] for k, v in case["memory"].items()})
p = HERE.parent / "results" / "raw" / "slint" / a.date / "renderer-compare.json"
p.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
