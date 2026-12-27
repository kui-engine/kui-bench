r"""Ultralight 渲染器对照与首帧探针（附加，不进主测量）：同一个 bench.exe，默认的 D3D11 GPU 渲染器（主测量用的）对
`--cpu-renderer 1`（Settings::force_cpu_renderer = true，官方 CPU 渲染器），各 5 轮：

- 启动：启动 → BENCH ready（readyMs）、窗口出现（windowMs，Win32 窗口枚举）；
- 首帧探针：`--probe-firstframe 1`，宿主在就绪后每约 5 ms 读回一次窗口像素（Window::TakeScreenshot），就绪标记（#00E676）第一次出现的时刻 =
  首帧真正画出来的时刻（桌面不在合成时的后备口径；读回本身有开销，只在这一组里开，主测量不开）。仪表盘 1 万行与设置屏各测；
- 内存：设置屏 / 仪表盘 1 万行，就绪后等 5 s，进程树私有提交 / 工作集 / 私有工作集；
- 一次「更新 1000 格」的整帧 CPU 代价（仪表盘 1 万行，C++ DOM 路径）与 UI 线程改 DOM 的时间；
- 日志流（已到上限，每 50 ms 一行）30 s 的 CPU。

不依赖桌面在合成。结果写 results/raw/ultralight/<日期>/renderer-compare.json。用法：python harness/ultralight_renderer_probe.py --date 2026-12-23
"""
import argparse, json, statistics as st, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frameworks, measure, win  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); ap.add_argument("--rounds", type=int, default=5)
a = ap.parse_args()
fw = frameworks.FRAMEWORKS["ultralight"]
work = HERE.parent / ".cache" / "work" / "ultralight" / "renderer"; work.mkdir(parents=True, exist_ok=True)
log = work / "l.txt"
med = lambda xs: st.median(xs) if xs else None
out = {"method": __doc__.strip(), "rounds": a.rounds, "cases": {}}
for label, extra in (("GPU（默认，D3D11）", []), ("CPU（--cpu-renderer 1）", ["--cpu-renderer", "1"])):
    case = {"extraArgs": extra, "startup": {}, "firstFrame": {}, "memory": {}, "updateCost": [], "logCpuAtCap": []}
    for scr, args in (("dashboard 10k", ["--screen", "dashboard", "--rows", "10000"]), ("settings", ["--screen", "settings"])):
        rows, ffs = [], []
        for _ in range(a.rounds):
            app = measure.App(fw.exe(), args + extra + ["--probe-firstframe", "1"], log=log)
            try:
                app.window(60)
                tw = win.qpc_ms(win.qpc() - app.t_launch)
                tr, line, _ = app.wait_line("BENCH ready", 60)
                tf, fl, _ = app.wait_line("BENCH firstframe", 90)
                v = measure.kv(fl)
                backend = [l for _, l in app.lines if l.startswith("BENCH backend")]
                rows.append({"windowMsAtPoll": round(tw, 1), "readyMs": round(win.qpc_ms(tr - app.t_launch), 1),
                             "firstFrameMs": round(win.qpc_ms(v["t"] - app.t_launch), 1) if "t" in v else None,
                             "readyToFirstFrameMs": round(win.qpc_ms(v["t"] - measure.kv(line)["ready"]), 1) if "t" in v else None,
                             "polls": v.get("polls"), "backend": backend[0] if backend else None})
            finally:
                app.quit(); time.sleep(0.8)
        case["firstFrame"][scr] = {"samples": rows, "median": {k: med([r[k] for r in rows if r.get(k) is not None]) for k in ("readyMs", "firstFrameMs", "readyToFirstFrameMs")}}
    for scr, args in (("idle (settings)", ["--screen", "settings"]), ("dashboard 10k rows", ["--screen", "dashboard", "--rows", "10000"])):
        rows = []
        for _ in range(a.rounds):
            app = measure.App(fw.exe(), args + extra, log=log); app.window(60); app.wait_line("BENCH ready", 60); time.sleep(5)
            rows.append(measure.tree_memory(app.tree())); app.quit(); time.sleep(0.8)
        case["memory"][scr] = {"samples": rows, "medianMiB": {k: round(st.median(r[k] for r in rows) / 1048576, 1) for k in ("privateBytes", "workingSet", "privateWorkingSet")}}
    for _ in range(a.rounds):
        app = measure.App(fw.exe(), ["--screen", "dashboard", "--rows", "10000"] + extra, log=log)
        try:
            app.window(60); app.wait_line("BENCH ready", 60); time.sleep(6)
            a0 = measure.tree_cpu(app.tree()); app.send("update")
            _, line, _ = app.wait_line("BENCH update seq=1 ", 30); v = measure.kv(line); time.sleep(8)
            b0 = measure.tree_cpu(app.tree())
            case["updateCost"].append({"frameCpuSeconds": round(sum(b0.get(p, 0) - a0.get(p, 0) for p in b0), 4), "updateWorkMs": round(win.qpc_ms(v["done"] - v["start"]), 2)})
        finally:
            app.quit(); time.sleep(0.8)
    for _ in range(a.rounds):
        app = measure.App(fw.exe(), ["--screen", "log", "--log-preload", "1000", "--log-interval", "50", "--log-max", "1000"] + extra, log=log)
        try:
            app.window(60); app.wait_line("BENCH ready", 60); time.sleep(3)
            c0 = measure.tree_cpu(app.tree()); t0 = time.perf_counter(); time.sleep(30); c1 = measure.tree_cpu(app.tree())
            dt = time.perf_counter() - t0
            cpu = sum(c1.get(p, 0) - c0.get(p, 0) for p in c1)
            case["logCpuAtCap"].append({"cpuSeconds": round(cpu, 3), "percentOfOneCore": round(100 * cpu / dt, 2)})
        finally:
            app.quit(); time.sleep(0.8)
    case["median"] = {"updateFrameCpuSeconds": med([r["frameCpuSeconds"] for r in case["updateCost"]]), "updateWorkMs": med([r["updateWorkMs"] for r in case["updateCost"]]),
                      "logCpuAtCapPercent": med([r["percentOfOneCore"] for r in case["logCpuAtCap"]])}
    out["cases"][label] = case
    print(label, json.dumps(case["median"]), {k: v["median"] for k, v in case["firstFrame"].items()}, {k: v["medianMiB"] for k, v in case["memory"].items()})
p = HERE.parent / "results" / "raw" / "ultralight" / a.date / "renderer-compare.json"
p.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
