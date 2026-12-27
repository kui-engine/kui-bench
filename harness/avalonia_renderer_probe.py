r"""Avalonia 渲染 / 合成路径对照（附加，不进主测量）：同一个 bench.exe（主实现），启动参数 --render / --composition 选路径。
默认配置（不传参数）对 软件渲染（--render software）、重定向表面合成（--composition redirection），各 5 轮：
启动 → 窗口出现、启动 → BENCH ready、空闲（settings）与 dashboard 1 万行的内存（就绪后等 5 s），
并用 --bench-probe 记下实际加载的图形模块（libEGL / av_libglesv2 / dcomp 等）。
结果写 results/raw/avalonia/<日期>/renderer-compare.json。不依赖屏幕合成（窗口出现用 Win32 窗口枚举）。
用法：python harness/avalonia_renderer_probe.py --date 2026-12-23
"""
import argparse, json, statistics as st, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frameworks, measure, win  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); ap.add_argument("--rounds", type=int, default=5)
a = ap.parse_args()
fw = frameworks.FRAMEWORKS["avalonia"]
work = HERE.parent / ".cache" / "work" / "avalonia" / "renderer"; work.mkdir(parents=True, exist_ok=True)
out = {"method": __doc__.strip(), "rounds": a.rounds, "cases": {}}
CASES = (("default（Avalonia 默认配置）", []),
         ("--render software（CPU 软件渲染）", ["--render", "software"]),
         ("--composition redirection（重定向表面）", ["--composition", "redirection"]))
for label, extra in CASES:
    case = {"args": extra, "startup": [], "memory": {}, "probe": None}
    app = measure.App(fw.exe(), ["--screen", "dashboard", "--bench-probe", "1", *extra], log=work / "l.txt")
    try:
        app.window(60); app.wait_line("BENCH ready", 30)
        try:
            case["probe"] = app.wait_line("BENCH probe", 10)[1]
        except TimeoutError:
            pass
    finally:
        app.quit(); time.sleep(0.5)
    for _ in range(a.rounds):
        app = measure.App(fw.exe(), ["--screen", "dashboard", *extra], log=work / "l.txt")
        try:
            t0 = time.perf_counter(); app.window(60); tw = (time.perf_counter() - t0) * 1000
            t, _, _ = app.wait_line("BENCH ready", 30)
            case["startup"].append({"windowMsFromWait": round(tw, 1), "readyMs": round(win.qpc_ms(t - app.t_launch), 1)})
        finally:
            app.quit(); time.sleep(0.5)
    for scr, args in (("idle (settings)", ["--screen", "settings"]), ("dashboard 10k rows", ["--screen", "dashboard", "--rows", "10000"])):
        rows = []
        for _ in range(a.rounds):
            app = measure.App(fw.exe(), [*args, *extra], log=work / "l.txt")
            try:
                app.window(60); app.wait_line("BENCH ready", 30); time.sleep(5)
                rows.append(measure.tree_memory(app.tree()))
            finally:
                app.quit(); time.sleep(0.5)
        case["memory"][scr] = {"samples": rows, "medianMiB": {k: round(st.median(r[k] for r in rows) / 1048576, 1) for k in ("privateBytes", "workingSet", "privateWorkingSet")}}
    case["median"] = {k: st.median(s[k] for s in case["startup"]) for k in ("windowMsFromWait", "readyMs")}
    out["cases"][label] = case
    print(label, json.dumps(case["median"]), {k: v["medianMiB"] for k, v in case["memory"].items()}, case["probe"])
p = HERE.parent / "results" / "raw" / "avalonia" / a.date / "renderer-compare.json"
p.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
