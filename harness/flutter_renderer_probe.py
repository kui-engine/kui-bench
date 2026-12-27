r"""Flutter 渲染路径与进程探测（附加，不进主测量）：同一个 bench.exe（主实现，Release）。
记下 ① 进程树（有几个进程、各是什么）② 进程里实际加载的图形相关模块 ③ 启动时引擎写到 stderr 的渲染后端那一行
（「Using the Impeller rendering backend (…)」）④ 线程数 ⑤ 尝试用引擎开关把 Impeller 关掉是否有效（FLUTTER_ENGINE_SWITCH_n 环境变量，
Release 构建会不会听）。
结果写 results/raw/flutter/<日期>/renderer-probe.json。不依赖屏幕合成。
用法：python harness/flutter_renderer_probe.py --date 2026-12-23
"""
import argparse, json, os, sys, time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frameworks, measure  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--date", required=True)
a = ap.parse_args()
fw = frameworks.FRAMEWORKS["flutter"]
work = HERE.parent / ".cache" / "work" / "flutter" / "probe"; work.mkdir(parents=True, exist_ok=True)
KEYS = ("d3d11", "d3d9", "dxgi", "dcomp", "opengl32", "libegl", "libglesv2", "vulkan", "d3dcompiler", "windows.ui", "dwrite", "nvoglv", "nvwgf", "igd", "atio")
out = {"method": __doc__.strip(), "cases": {}}
for label, env in (("默认", {}),
                   ("FLUTTER_ENGINE_SWITCH_1=enable-impeller=false", {"FLUTTER_ENGINE_SWITCHES": "1", "FLUTTER_ENGINE_SWITCH_1": "enable-impeller=false"}),
                   ("FLUTTER_ENGINE_SWITCH_1=enable-software-rendering=true", {"FLUTTER_ENGINE_SWITCHES": "1", "FLUTTER_ENGINE_SWITCH_1": "enable-software-rendering=true"})):
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    log = work / "stderr.txt"
    app = measure.App(fw.exe(), ["--screen", "dashboard"], log=log)
    case = {"env": env}
    try:
        app.window(60); app.wait_line("BENCH ready", 30); time.sleep(3)
        pids = app.tree()
        case["processes"] = [{"pid": p, "name": psutil.Process(p).name()} for p in pids]
        names = sorted({m.path.split("\\")[-1].lower() for m in psutil.Process(app.proc.pid).memory_maps()})
        case["modulesTotal"] = len(names)
        case["graphicsModules"] = [n for n in names if any(k in n for k in KEYS)]
        case["threads"] = psutil.Process(app.proc.pid).num_threads()
        case["memory"] = measure.tree_memory(pids)
    finally:
        app.quit(); time.sleep(0.5)
        for k, v in old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    case["stderr"] = log.read_text(encoding="utf-8", errors="replace").strip()[:600]
    out["cases"][label] = case
    print(label, json.dumps({k: case.get(k) for k in ("graphicsModules", "threads", "stderr")}, ensure_ascii=False))
p = HERE.parent / "results" / "raw" / "flutter" / a.date / "renderer-probe.json"
p.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
