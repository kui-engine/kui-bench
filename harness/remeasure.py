"""统一补测（第十九轮）：对一组框架依次测截屏类指标与内存，每个框架开测前后记一次后台状态（含 VirtualBox 虚拟机实际占的 CPU）。

    python harness/remeasure.py --date 2026-12-23-screen kui electron ...
    python harness/remeasure.py --date 2026-12-23-screen --metrics startup avalonia-aot

截屏类与 focused 条件下的内存写到 results/raw/<框架>/<date>/；unfocused 条件的内存对照写到 <date>-unfocused/（--unfocused-control）。
每个框架一个子进程跑 bench.py measure（所以每个框架的桌面等待预算独立），控制台输出存成同目录的 measure.log。
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent

import psutil  # noqa: E402
import win  # noqa: E402

SCREEN = "startup,update,update-full,table10k,update-plain10k,scroll,scroll-plain10k,fidelity,fidelity-plain10k,fidelity-skin,update-virtual,scroll-virtual,update-eval"
MEMORY = "memory,memory-virtual"
BENCH_EXES = {"bench.exe", "kui_bench.exe", "sciter_bench.exe"}


def stray_bench() -> list[str]:
    return [f"{p.info['name']}({p.info['pid']})" for p in psutil.process_iter(["name", "pid"]) if p.info["name"] and p.info["name"].lower() in BENCH_EXES]


def snap(path: Path, note: str) -> dict:
    env = win.environment(5.0)
    env["note"] = note
    env["strayBenchProcesses"] = stray_bench()
    path.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    old.append(env)
    path.write_bytes((json.dumps(old, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"  后台状态[{note}] cpu={env['cpuPercent']}% VM={env['virtualBox']} VM占CPU={env['virtualBoxCpuPercentOfOneCore']}% 桌面在合成={env['desktopDisplayed']} 前台={env['foreground']['process']}", flush=True)
    return env


def run(cmd: list[str], log: Path) -> int:
    with open(log, "ab") as f:
        f.write(f"\n===== {time.strftime('%Y-%m-%dT%H:%M:%S')} {' '.join(cmd[2:])}\n".encode("utf-8"))
        f.flush()
        return subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=str(ROOT))


def result_ok(key: str, date: str, metric: str, ime_mode: str | None = None) -> bool:
    """这项结果是否完整：文件在、没有 skipped、截屏类样本都有屏幕观测（bench.screen_problem）、内存样本的前台状态符合条件。"""
    import bench
    p = ROOT / "results" / "raw" / key / date / f"{metric}.json"
    if not p.is_file():
        return False
    r = json.loads(p.read_text(encoding="utf-8"))["result"]
    if "skipped" in r:
        # 没有对应对照组（not_applicable）的指标记的是「没有这个对照」，算完成；桌面没等到的 skipped 带「桌面画面」字样，不算
        return "桌面画面" not in r["skipped"]
    if metric in bench.SCREEN_METRICS:
        return bench.screen_problem(metric, r) is None
    if metric in ("memory", "memory-virtual") and ime_mode in ("focused", "unfocused"):
        return bench.memory_problem(r, ime_mode) is None
    return True


def schedule(a) -> None:
    """桌面时开时关（第 19 轮实际情况）：桌面在合成时测需要屏幕与前台的任务，桌面不在合成时测「不取得焦点」的内存对照
    （此时没有任何窗口取得前台，等价于 unfocused 条件，样本里的前台状态照记），不空等。"""
    import bench
    import measure
    rest = ("update-full,table10k,update-plain10k,scroll-plain10k,fidelity-plain10k,fidelity-skin,update-virtual,scroll-virtual,update-eval")
    # 桌面在合成的时间很零碎（第 19 轮实测约三分之一），所以先把每个框架最短的任务（focused 内存，约 3 min）测一遍，再测主指标，最后是对照组
    # 用户在场时（光标在动）系统不让被测窗口抢前台，focused 内存会失败；失败的任务排到后面，先做不受影响的屏幕类任务
    tier1 = [(k, "startup,update,scroll,fidelity", "natural", a.date) for k in a.frameworks]
    tier3 = [(k, MEMORY, "focused", a.date) for k in a.frameworks]   # 用户在场时前台锁让它必败，所以放在最后
    tier2 = [(k, rest, "natural", a.date) for k in a.frameworks]
    off_tasks = [(k, MEMORY, "unfocused", a.date + "-unfocused") for k in a.frameworks]
    attempts: dict = {}

    def pending(task):
        key, metrics, mode, date = task
        return [m for m in metrics.split(",") if not result_ok(key, date, m, mode if m.startswith("memory") else None)]

    def run_task(task) -> None:
        key, metrics, mode, date = task
        todo = pending(task)
        if not todo:
            return
        attempts[task] = attempts.get(task, 0) + 1
        out = ROOT / "results" / "raw" / key / date
        out.mkdir(parents=True, exist_ok=True)
        snap(out / "background.json", f"{key} {mode} {','.join(todo)} 开测前")
        py = sys.executable
        cmd = [py, str(HERE / "bench.py"), "measure", key, "--rounds", str(a.rounds), "--desktop-wait", "40", "--date", date,
               "--metrics", ",".join(todo), "--ime-mode", mode]
        rc = run(cmd, out / "measure.log")
        print(f"  [{key}] {mode} {','.join(todo)} 退出码 {rc}；仍缺 {pending(task)} {time.strftime('%H:%M:%S')}", flush=True)

    def next_task(tasks):
        cands = [t for t in tasks if pending(t) and attempts.get(t, 0) < a.max_attempts]
        if not cands:
            return None
        return min(cands, key=lambda t: (attempts.get(t, 0), tasks.index(t)))   # 尝试次数少的先做，同次数按顺序

    while True:
        on = False
        # 桌面连续 4 次（5 s 间隔）在合成才算开
        import measure as _m
        ok = 0
        for _ in range(4):
            ok = ok + 1 if _m.desktop_available() else 0
            if ok < 1:
                break
            time.sleep(5)
        on = ok >= 4
        t = None
        if on:
            t = next_task(tier1) or next_task(tier2) or next_task(tier3)
            if t is None:
                t = next_task(off_tasks)   # 桌面在合成时也可以测 unfocused（FocusHolder 占住前台）
        else:
            t = next_task(off_tasks)
        if t is None:
            if not any(pending(x) and attempts.get(x, 0) < a.max_attempts for x in tier1 + tier2 + tier3 + off_tasks):
                print("全部任务完成或已达重试上限", flush=True)
                return
            time.sleep(10)
            continue
        print(f"{time.strftime('%H:%M:%S')} 桌面{'在' if on else '不在'}合成 → 任务 {t[0]} {t[2]} {t[1]}", flush=True)
        run_task(t)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("frameworks", nargs="+")
    ap.add_argument("--date", required=True)
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--metrics", default=None, help="只测这些指标（默认：截屏类 + 内存）")
    ap.add_argument("--unfocused-control", action="store_true", help="另用 unfocused 条件测一遍内存，写到 <date>-unfocused/")
    ap.add_argument("--desktop-wait", type=float, default=600.0)
    ap.add_argument("--schedule", action="store_true", help="按桌面开关调度任务（桌面在合成时测屏幕类与 focused 内存，不在时测 unfocused 内存对照）")
    ap.add_argument("--max-attempts", type=int, default=12)
    a = ap.parse_args()
    if a.schedule:
        schedule(a)
        return
    for key in a.frameworks:
        out = ROOT / "results" / "raw" / key / a.date
        out.mkdir(parents=True, exist_ok=True)
        log = out / "measure.log"
        print(f"== {key} {time.strftime('%H:%M:%S')}", flush=True)
        snap(out / "background.json", f"{key} 开测前")
        py = sys.executable
        base = [py, str(HERE / "bench.py"), "measure", key, "--rounds", str(a.rounds), "--desktop-wait", str(a.desktop_wait)]
        if a.metrics:
            rc = run(base + ["--date", a.date, "--metrics", a.metrics, "--ime-mode", "focused"], log)
            print(f"  [{key}] 指定指标 退出码 {rc}", flush=True)
        else:
            rc = run(base + ["--date", a.date, "--metrics", SCREEN, "--ime-mode", "natural"], log)
            print(f"  [{key}] 截屏类 退出码 {rc} {time.strftime('%H:%M:%S')}", flush=True)
            snap(out / "background.json", f"{key} 截屏类测完、内存开测前")
            rc = run(base + ["--date", a.date, "--metrics", MEMORY, "--ime-mode", "focused"], log)
            print(f"  [{key}] 内存(focused) 退出码 {rc} {time.strftime('%H:%M:%S')}", flush=True)
            if a.unfocused_control:
                out2 = ROOT / "results" / "raw" / key / (a.date + "-unfocused")
                out2.mkdir(parents=True, exist_ok=True)
                rc = run(base + ["--date", a.date + "-unfocused", "--metrics", MEMORY, "--ime-mode", "unfocused"], out2 / "measure.log")
                print(f"  [{key}] 内存(unfocused) 退出码 {rc} {time.strftime('%H:%M:%S')}", flush=True)
        snap(out / "background.json", f"{key} 测完")
        time.sleep(3)


if __name__ == "__main__":
    main()
