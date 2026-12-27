r"""Qt Quick 渲染后端对照（附加，不进主测量）：同一个 bench.exe，环境变量选后端。
默认（RHI + Direct3D 11）对 QSG_RHI_BACKEND=opengl（RHI + 系统 OpenGL）、QSG_RHI_BACKEND=d3d12、QT_QUICK_BACKEND=software（Qt Quick Software 适配，CPU 渲染），
各 5 轮：启动 → 窗口出现、启动 → BENCH ready（首帧已 present）、空闲（settings）与 dashboard 1 万行的内存（就绪后等 5 s）。
另用 QSG_INFO=1 记一次启动日志（渲染循环、RHI 后端、适配器），写进 JSON 的 info 字段。
结果写 results/raw/qt/<日期>/renderer-compare.json。不依赖屏幕合成（窗口出现用 Win32 窗口枚举）。
用法：python harness/qt_renderer_probe.py --date 2026-12-23
"""
import argparse, json, os, statistics as st, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frameworks, measure, win  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True); ap.add_argument("--rounds", type=int, default=5)
a = ap.parse_args()
fw = frameworks.FRAMEWORKS["qt"]
work = HERE.parent / ".cache" / "work" / "qt" / "renderer"; work.mkdir(parents=True, exist_ok=True)
CASES = (
    ("default (RHI + Direct3D 11)", {}),
    ("QSG_RHI_BACKEND=opengl (RHI + 系统 OpenGL)", {"QSG_RHI_BACKEND": "opengl"}),
    ("QSG_RHI_BACKEND=d3d12 (RHI + Direct3D 12)", {"QSG_RHI_BACKEND": "d3d12"}),
    ("QT_QUICK_BACKEND=software (CPU 渲染)", {"QT_QUICK_BACKEND": "software"}),
)
out = {"method": __doc__.strip(), "rounds": a.rounds, "cases": {}}
os.environ["QT_ASSUME_STDERR_HAS_CONSOLE"] = "1"   # 窗口子系统的程序默认不把 qDebug 写到管道里的 stderr


def info_run(args):
    os.environ["QSG_INFO"] = "1"
    log = work / "info.txt"
    app = measure.App(fw.exe(), args, log=log)
    try:
        app.window(60); app.wait_line("BENCH ready", 30); time.sleep(1.0)
        backend = [l for _, l in app.lines if l.startswith("BENCH backend") or l.startswith("BENCH style")]
    except TimeoutError as e:
        backend = [f"没有 ready：{e}"]
    app.quit()
    os.environ.pop("QSG_INFO", None)
    txt = log.read_text(encoding="utf-8", errors="replace").splitlines() if log.is_file() else []
    keep = [l for l in txt if any(k in l for k in ("render loop", "Creating QRhi", "Adapter 0", "using this adapter", "software", "Software", "backend"))][:8]
    return {"stdout": backend, "stderr": keep}


for label, envx in CASES:
    os.environ.update(envx)
    case = {"startup": [], "memory": {}}
    case["info"] = info_run(["--screen", "dashboard"])
    for _ in range(a.rounds):
        app = measure.App(fw.exe(), ["--screen", "dashboard"], log=work / "l.txt")
        try:
            t0 = time.perf_counter(); app.window(60); tw = (time.perf_counter() - t0) * 1000
            t, _, _ = app.wait_line("BENCH ready", 30)
            case["startup"].append({"windowMsFromWait": round(tw, 1), "readyMs": round(win.qpc_ms(t - app.t_launch), 1)})
        except TimeoutError as e:
            case["startup"].append({"error": str(e)})
        app.quit(); time.sleep(0.5)
    for scr, args in (("idle (settings)", ["--screen", "settings"]), ("dashboard 10k rows", ["--screen", "dashboard", "--rows", "10000"])):
        rows = []
        for _ in range(a.rounds):
            app = measure.App(fw.exe(), args, log=work / "l.txt")
            try:
                app.window(60); app.wait_line("BENCH ready", 30); time.sleep(5)
                rows.append(measure.tree_memory(app.tree()))
            except TimeoutError as e:
                rows.append({"error": str(e)})
            app.quit(); time.sleep(0.5)
        good = [r for r in rows if "privateBytes" in r]
        case["memory"][scr] = {"samples": rows, "medianMiB": ({k: round(st.median(r[k] for r in good) / 1048576, 1) for k in ("privateBytes", "workingSet", "privateWorkingSet")} if good else None)}
    ok = [s for s in case["startup"] if "readyMs" in s]
    case["median"] = {k: st.median(s[k] for s in ok) for k in ("windowMsFromWait", "readyMs")} if ok else None
    out["cases"][label] = case
    for k in envx:
        os.environ.pop(k)
    print(label, json.dumps(case["median"]), {k: (v["medianMiB"] or {}).get("privateBytes") for k, v in case["memory"].items()}, case["info"]["stdout"])
p = HERE.parent / "results" / "raw" / "qt" / a.date / "renderer-compare.json"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
