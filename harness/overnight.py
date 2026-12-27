"""过夜补测（第二十轮，W20）：用户不在场且桌面在合成时才测截屏类指标。

    python harness/overnight.py --date 2026-12-24-screen --no-new-after 08:50 --hard-stop 09:00

开测条件（两条同时满足）：
  1. 桌面在合成（连续 4 次、间隔 5 s 都读得出屏幕像素）；
  2. 用户不在场：GetLastInputInfo 显示至少 --idle-min 秒（默认 180）没有键盘 / 鼠标输入。
测量中途用户回来了，当前任务照常跑完；之后等用户再次空闲满 idle-min 秒。
开测前先做一次「用户离开后桌面能连续合成 --probe-min 分钟」的确认，结果照实写进时间线。

只测截屏类指标，不测内存（W19 已在统一条件下测完）。每个任务一个 bench.py measure 子进程。
时间线（桌面是否在合成、空闲秒数）写到 results/raw/_w20/timeline-console.jsonl；每个任务的开测空闲秒数、测量中途是否有用户输入
写进 results/raw/<框架>/<date>/background.json（idleSeconds / userInputDuringTask）。

与第 19 轮的 remeasure.py 的差别：新增空闲条件与探测、任务表按「主指标 → 对照组 → 补测」分层、不测内存、有截止时间。
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes as wt
import datetime as dt
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent

import psutil  # noqa: E402
import remeasure  # noqa: E402
import measure  # noqa: E402
import win  # noqa: E402

MAIN = "startup,update,scroll,fidelity"
CTRL = "update-full,table10k,update-plain10k,scroll-plain10k,fidelity-plain10k,fidelity-skin,update-virtual,scroll-virtual,update-eval"


class _LII(ctypes.Structure):
    _fields_ = [("cbSize", wt.UINT), ("dwTime", wt.DWORD)]


def idle_seconds() -> float:
    """距离上一次键盘 / 鼠标输入的秒数（本会话；bench 的滚轮是 PostMessage，不算输入）。"""
    lii = _LII()
    lii.cbSize = ctypes.sizeof(lii)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    tick = ctypes.windll.kernel32.GetTickCount()
    return ((tick - lii.dwTime) & 0xFFFFFFFF) / 1000.0


def last_input_tick() -> int:
    lii = _LII()
    lii.cbSize = ctypes.sizeof(lii)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    return lii.dwTime


TASKS: list[tuple] = []   # (框架, 指标, 层, 额外环境变量, 目录日期后缀)


def build_tasks() -> None:
    """W20 第三段（11:50 起，控制台条件）：Sciter 默认后端（ANGLE D3D11）在控制台屏幕上是黑白乱块（读不到标记），只能测官方开关
    `--sciter-gfx skia-raster`（CPU 光栅，目录后缀 -raster，表里标注）。"""
    t = TASKS
    sr = ({"BENCH_EXTRA_ARGS": "--sciter-gfx skia-raster"}, "-raster")
    t.append(("sciter", MAIN, "3 Sciter（skia-raster 变体）：主指标", *sr))
    t.append(("sciter", CTRL, "3 Sciter（skia-raster 变体）：对照组", *sr))


def display_info() -> dict:
    """当前显示设置（分辨率、刷新率、DPI、显示适配器名称）与屏幕是否读得到非黑画面。"""
    import machine
    info = {"displays": machine.displays()}
    try:
        import mss
        import numpy as np
        with mss.mss() as sct:
            m = sct.monitors[1]
            sh = sct.grab(m)
            arr = np.frombuffer(sh.raw, dtype=np.uint8).reshape(sh.height, sh.width, 4)[::8, ::8, :3]
            info["screenMax"] = int(arr.max())
            info["screenMean"] = round(float(arr.mean()), 2)
            info["nonBlack"] = bool(arr.max() > 16)
    except Exception as e:   # noqa: BLE001
        info["nonBlack"] = False
        info["grabError"] = f"{type(e).__name__}"
    return info


def probe_visible(key: str, extra_env: dict, out_dir: Path) -> dict:
    """开测前探一下：这个框架的窗口在屏幕上读不读得到就绪标记（#00E676）。读不到（纯白 / 纯黑）就别花几十分钟重试，直接记下来跳过。"""
    import os
    import frameworks
    from measure import App, DESIGN, READY, wait_marker
    fw = frameworks.FRAMEWORKS[key]
    case = DESIGN["cases"]["dashboard-light"]
    old = {k: os.environ.get(k) for k in extra_env}
    os.environ.update(extra_env)
    rec: dict = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "extraEnv": extra_env}
    app = None
    try:
        app = App(fw.exe(), case["args"], log=ROOT / ".cache" / "work" / f"probe-{key}.stderr.txt")
        hwnd = app.window(30)
        win.set_topmost(hwnd, True)
        g = win.Grabber()
        t = wait_marker(g, lambda: win.client_rect(hwnd), READY["rect"], READY["color"], 10)
        cl = win.client_rect(hwnd)
        a = g.grab(*cl)
        rec.update({"markerSeen": t is not None, "clientMean": round(float(a.mean()), 1), "clientMax": int(a.max()), "clientMin": int(a.min())})
    except Exception as e:   # noqa: BLE001
        rec.update({"markerSeen": False, "error": f"{type(e).__name__}"})
    finally:
        if app is not None:
            app.quit()
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "visible-probe.json").write_bytes((json.dumps(rec, ensure_ascii=False, indent=2) + chr(10)).encode("utf-8"))
    return rec


def on_console() -> bool:
    import machine
    d = machine.displays()
    return bool(d) and "NVIDIA" in d[0]["adapter"]


def snap(path: Path, note: str, extra: dict | None = None) -> dict:
    env = win.environment(5.0)
    env["note"] = note
    env["idleSeconds"] = round(idle_seconds(), 1)
    env["strayBenchProcesses"] = remeasure.stray_bench()
    env["display"] = display_info()
    if extra:
        env.update(extra)
    path.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    old.append(env)
    path.write_bytes((json.dumps(old, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return env


def parse_hhmm(s: str, base: dt.datetime) -> dt.datetime:
    h, m = (int(x) for x in s.split(":"))
    d = base.replace(hour=h, minute=m, second=0, microsecond=0)
    return d


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--idle-min", type=float, default=180.0)
    ap.add_argument("--probe-min", type=float, default=10.0)
    ap.add_argument("--no-new-after", default="08:50", help="次日本地时间 HH:MM，之后不再开新任务")
    ap.add_argument("--hard-stop", default="09:00", help="次日本地时间 HH:MM，之后结束仍在跑的任务（只结束本调度启动的子进程）")
    ap.add_argument("--max-attempts", type=int, default=8)
    ap.add_argument("--skip-probe", action="store_true")
    a = ap.parse_args()

    now = dt.datetime.now()
    # 截止时间都落在「下一个这个钟点」：夜里 01 点启动时是今天的 08:50；若启动时已过该钟点则顺延一天
    def target(s: str) -> dt.datetime:
        d = parse_hhmm(s, now)
        return d if d > now else d + dt.timedelta(days=1)
    no_new = target(a.no_new_after)
    hard = target(a.hard_stop)

    build_tasks()
    tl_path = ROOT / "results" / "raw" / "_w20" / "timeline-console.jsonl"
    tl_path.parent.mkdir(parents=True, exist_ok=True)
    attempts: dict[int, int] = {}
    visible: dict = {}
    skipped: set = set()
    state = {"last_log": 0.0, "last_key": None}

    def log_tl(force: bool = False, note: str | None = None) -> tuple[bool, float]:
        avail = measure.desktop_available()
        di = display_info() if avail else {"nonBlack": False}
        on = avail and bool(di.get("nonBlack"))   # 控制台条件：能读到非黑画面才算在合成
        idle = idle_seconds()
        key = (on, idle >= a.idle_min)
        t = time.monotonic()
        if on and not state.get("confirmed"):
            state["confirmed"] = True
            note = (note + "；" if note else "") + "首次确认桌面在合成且读到非黑画面：" + json.dumps(di, ensure_ascii=False)
        if avail and not di.get("nonBlack") and not state.get("black_since"):
            state["black_since"] = time.monotonic()
            note = (note + "；" if note else "") + "桌面可读但画面全黑"
        if on:
            state["black_since"] = None
        if force or key != state["last_key"] or t - state["last_log"] >= 60 or note:
            rec = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "desktopOn": on, "desktopReadable": avail, "idleSeconds": round(idle, 1)}
            if note:
                rec["note"] = note
            with open(tl_path, "ab") as f:
                f.write((json.dumps(rec, ensure_ascii=False) + "\n").encode("utf-8"))
            state["last_log"] = t
            state["last_key"] = key
        return on, idle

    def pending(i: int) -> list[str]:
        key, metrics, _, _env, suf = TASKS[i]
        date = a.date + suf
        return [m for m in metrics.split(",") if not remeasure.result_ok(key, date, m, None)]

    def pick() -> int | None:
        cands = [i for i in range(len(TASKS)) if i not in skipped and pending(i) and attempts.get(i, 0) < a.max_attempts]
        if not cands:
            return None
        return min(cands, key=lambda i: (attempts.get(i, 0), i))

    def desktop_stable() -> bool:
        for _ in range(4):
            if not measure.desktop_available() or not display_info().get("nonBlack"):
                return False
            time.sleep(5)
        return True

    print(f"{time.strftime('%H:%M:%S')} 启动：不开新任务时间 {no_new:%m-%d %H:%M}，硬停止 {hard:%m-%d %H:%M}，任务 {len(TASKS)} 个", flush=True)

    # ---- 探测：用户离开后桌面能否连续合成 probe-min 分钟 ----
    probe_done = a.skip_probe
    probe_start: float | None = None
    probe_result = None
    while True:
        now = dt.datetime.now()
        if now >= no_new:
            print("到不开新任务的时间，停止", flush=True)
            break
        on, idle = log_tl()
        if not probe_done:
            if idle >= a.idle_min and on:
                if probe_start is None:
                    probe_start = time.monotonic()
                    log_tl(force=True, note="探测开始：用户已空闲且桌面在合成")
                elapsed = time.monotonic() - probe_start
                if elapsed >= a.probe_min * 60:
                    probe_done = True
                    probe_result = {"passed": True, "minutes": round(elapsed / 60, 1)}
                    log_tl(force=True, note=f"探测通过：连续 {elapsed/60:.1f} 分钟桌面在合成且用户空闲")
            elif probe_start is not None:
                elapsed = time.monotonic() - probe_start
                reason = "用户回来了" if idle < a.idle_min else "桌面停止合成"
                log_tl(force=True, note=f"探测中断（{reason}），已持续 {elapsed/60:.1f} 分钟")
                if idle >= a.idle_min:   # 用户仍空闲但桌面停止合成：照实记录结论，后面照常等条件满足再测
                    probe_done = True
                    probe_result = {"passed": False, "minutes": round(elapsed / 60, 1), "reason": reason}
                probe_start = None
            time.sleep(5)
            continue
        if on_console():
            state["was_console"] = True
        elif state.get("was_console"):
            log_tl(force=True, note="会话不再在控制台（显示适配器不是 NVIDIA，用户用远程桌面连回来了），不再开新的截屏任务，收尾")
            print("会话切回远程，停止", flush=True)
            break
        else:
            time.sleep(10)
            continue
        i = pick()
        if i is None:
            print("全部任务完成或已达重试上限", flush=True)
            break
        if not (on and idle >= a.idle_min):
            time.sleep(5)
            continue
        if not desktop_stable():
            continue
        idle0 = idle_seconds()
        if idle0 < a.idle_min:
            continue
        stray = remeasure.stray_bench()
        if stray:
            print(f"{time.strftime('%H:%M:%S')} 还有别的被测程序在跑 {stray}，等待", flush=True)
            time.sleep(20)
            continue
        key, metrics, tier, extra_env, suf = TASKS[i]
        date = a.date + suf
        if (key, suf) not in visible:
            vis = probe_visible(key, extra_env, ROOT / "results" / "raw" / key / date)
            visible[(key, suf)] = bool(vis.get("markerSeen"))
            log_tl(force=True, note=f"可见性探测 {key}{suf}：{'读到就绪标记' if visible[(key, suf)] else '读不到就绪标记（屏幕上白 / 黑），跳过该框架的全部截屏类任务'} {json.dumps(vis, ensure_ascii=False)}")
            time.sleep(2)
        if not visible[(key, suf)]:
            skipped.add(i)
            continue
        todo = pending(i)
        attempts[i] = attempts.get(i, 0) + 1
        out = ROOT / "results" / "raw" / key / date
        out.mkdir(parents=True, exist_ok=True)
        snap(out / "background.json", f"{key} {','.join(todo)} 开测前（{tier}）", {"startIdleSeconds": round(idle0, 1), "task": i, "extraEnv": extra_env})
        cmd = [sys.executable, str(HERE / "bench.py"), "measure", key, "--rounds", str(a.rounds), "--desktop-wait", "40",
               "--date", date, "--metrics", ",".join(todo), "--ime-mode", "natural"]
        print(f"{time.strftime('%H:%M:%S')} 任务 {i} [{tier}] {key} {','.join(todo)}（第 {attempts[i]} 次，开测空闲 {idle0:.0f} s）", flush=True)
        t0 = time.time()
        inputs = 0
        min_idle = idle0
        tick0 = last_input_tick()
        with open(out / "measure.log", "ab") as f:
            f.write(f"\n===== {time.strftime('%Y-%m-%dT%H:%M:%S')} {' '.join(cmd[2:])}\n".encode("utf-8"))
            f.flush()
            import os
            p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=str(ROOT), env={**os.environ, **extra_env})
            while p.poll() is None:
                time.sleep(3)
                tk = last_input_tick()
                if tk != tick0:
                    inputs += 1
                    tick0 = tk
                min_idle = min(min_idle, idle_seconds())
                if dt.datetime.now() >= hard:
                    print(f"{time.strftime('%H:%M:%S')} 到硬停止时间，结束本任务的子进程树", flush=True)
                    try:
                        parent = psutil.Process(p.pid)
                        for c in parent.children(recursive=True):
                            c.kill()
                        parent.kill()
                    except psutil.Error:
                        pass
                    break
                if time.monotonic() - state["last_log"] >= 30:   # 任务中只记便宜的读数（GetPixel + 空闲秒数），不另起截屏
                    state["last_log"] = time.monotonic()
                    with open(tl_path, "ab") as tf:
                        tf.write((json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "desktopOn": win.desktop_displayed(),
                                              "idleSeconds": round(idle_seconds(), 1), "inTask": key}) + "\n").encode("utf-8"))
        rc = p.poll()
        snap(out / "background.json", f"{key} 测完", {"taskSeconds": round(time.time() - t0, 1), "userInputDuringTask": inputs,
                                                     "minIdleSecondsDuringTask": round(min_idle, 1), "exitCode": rc, "task": i})
        with open(tl_path, "ab") as f:
            f.write((json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "task": f"{key} {','.join(todo)}", "exitCode": rc,
                                 "seconds": round(time.time() - t0), "userInputEvents": inputs, "minIdle": round(min_idle, 1),
                                 "stillPending": pending(i)}, ensure_ascii=False) + "\n").encode("utf-8"))
        print(f"  退出码 {rc}；仍缺 {pending(i)} {time.strftime('%H:%M:%S')}；测量中用户输入 {inputs} 次，最小空闲 {min_idle:.0f} s", flush=True)
        # 子进程树清理：只处理本调度启动的残留
        try:
            for c in psutil.Process().children(recursive=True):
                if c.name().lower() in remeasure.BENCH_EXES:
                    c.kill()
        except psutil.Error:
            pass
        time.sleep(3)
    with open(tl_path, "ab") as f:
        f.write((json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "note": "调度结束", "probe": probe_result,
                             "pendingTasks": [f"{TASKS[i][0]}{TASKS[i][4]}:{pending(i)}" for i in range(len(TASKS)) if pending(i)]},
                            ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
