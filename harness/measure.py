"""与框架无关的测量（方法、轮数与局限写在 spec/SPEC.md §6，这里的注释只说实现细节）。

每个测量函数返回一个 dict：method（怎么量的）、samples（每轮原始值）、median（中位数）、environment（测量前后的后台状态）。
所有时刻都用 QueryPerformanceCounter（win.qpc），与被测程序写到 stdout 的 QPC 时刻是同一个时钟。
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import statistics
import subprocess
import threading
import time
import zipfile
from pathlib import Path

import numpy as np
import psutil

import ime
import segment
import win

ROOT = Path(__file__).resolve().parent.parent
DESIGN = json.loads((ROOT / "spec" / "design.json").read_text(encoding="utf-8"))
GOLDEN = json.loads((ROOT / "spec" / "golden.json").read_text(encoding="utf-8"))
READY = DESIGN["markers"]["ready"]
UPDATE = DESIGN["markers"]["update"]
TOL = DESIGN["colorTolerance"]


def median(values):
    vals = [v for v in values if v is not None]
    return statistics.median(vals) if vals else None


FORCE_NO_SCREEN = False  # --no-desktop-ok：桌面时开时关时，整项都按「没有屏幕观测」测，免得测到一半截屏失败


def desktop_available() -> bool:
    """会话的桌面画面是否在合成（远程桌面客户端最小化、锁屏时 GDI 截屏会失败）。"""
    if FORCE_NO_SCREEN:
        return False
    if not win.desktop_displayed():
        return False
    try:
        g = win.Grabber()
        g.grab(0, 0, 8, 8)
        g.close()
        return True
    except Exception:
        return False


# 第 19 轮：内存读数与会话输入法有关（搜狗的文本服务在窗口取得焦点时载入进程，Chromium 系在创建窗口时就载入；SPEC §6.3 / §7.10）。
# IME_MODE：natural = 不干预（桌面在合成且用户空闲时，被测窗口会自己抢到前台）；focused = 就绪后 harness 把被测窗口设为前台（取得焦点）；
# unfocused = harness 自己持一个小窗口占住前台并锁住前台（FocusHolder），被测窗口抢不到焦点。每次内存采样都记进程里输入法模块的状态。
IME_MODE = "natural"


def ime_prepare(hwnd: int) -> None:
    if IME_MODE == "focused":
        win.activate(hwnd)
        time.sleep(0.5)


def ime_record(app) -> dict:
    """被测进程树里输入法模块的状态（只读，EnumProcessModulesEx 与内存映射文件名）。"""
    st = ime.tree_state(app.tree())
    st["mode"] = IME_MODE
    st["foreground"] = win.foreground()
    return st


class App:
    """启动一个被测程序：stdin 发命令、stdout 收 BENCH 行（带收到时的 QPC）。"""

    def __init__(self, exe: Path, args: list[str], log: Path | None = None, cwd: Path | None = None):
        self.lines: list[tuple[int, str]] = []
        self._cv = threading.Condition()
        self.errlog = open(log, "wb") if log else subprocess.DEVNULL
        env = dict(os.environ, BENCH_QPC_FREQ=str(win.QPC_FREQ), BENCH_DATA_DIR=str(ROOT / ".cache" / "appdata"))  # Node 系实现的 hrtime 是纳秒，按这个频率换回 QPC 原始计数
        # W20：BENCH_EXTRA_ARGS（空格分隔）追加到每次启动的命令行，给「官方开关选出的渲染变体」用（如 Sciter 的 --sciter-gfx skia-raster）；默认不设
        extra = os.environ.get("BENCH_EXTRA_ARGS", "").split()
        self.t_launch = win.qpc()
        self.proc = subprocess.Popen([str(exe), *args, *extra], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=self.errlog, cwd=str(cwd or exe.parent), env=env)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for raw in self.proc.stdout:
            t = win.qpc()
            with self._cv:
                self.lines.append((t, raw.decode("utf-8", "replace").rstrip()))
                self._cv.notify_all()

    def wait_line(self, prefix: str, timeout: float = 30.0, after: int = 0):
        """等第一条以 prefix 开头、且在第 after 条之后的行；返回 (收到时的 qpc, 行, 序号)。"""
        deadline = time.monotonic() + timeout
        with self._cv:
            while True:
                for i in range(after, len(self.lines)):
                    if self.lines[i][1].startswith(prefix):
                        return self.lines[i][0], self.lines[i][1], i
                left = deadline - time.monotonic()
                if left <= 0 or self.proc.poll() is not None:
                    raise TimeoutError(f"等不到 {prefix!r}（退出码 {self.proc.poll()}）")
                self._cv.wait(min(left, 0.1))

    def send(self, line: str) -> int:
        t = win.qpc()
        self.proc.stdin.write((line + "\n").encode("utf-8"))
        self.proc.stdin.flush()
        return t

    def tree(self) -> set[int]:
        return win.tree_pids(self.proc.pid)

    def window(self, timeout: float = 30.0) -> int:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            hs = win.windows_of(self.tree())
            if hs:
                return hs[0]
            time.sleep(0.005)
        raise TimeoutError("找不到标题为 Bench 的窗口")

    def quit(self, timeout: float = 15.0) -> int | None:
        try:
            self.send("quit")
        except OSError:
            pass
        try:
            return self.proc.wait(timeout)
        except subprocess.TimeoutExpired:
            for pid in sorted(self.tree(), reverse=True):
                try:
                    psutil.Process(pid).kill()
                except psutil.NoSuchProcess:
                    pass
            return None
        finally:
            if self.errlog is not subprocess.DEVNULL:
                self.errlog.close()


def kv(line: str) -> dict[str, int]:
    out = {}
    for part in line.split():
        if "=" in part:
            k, v = part.split("=", 1)
            try:
                out[k] = int(v)
            except ValueError:
                pass
    return out


def marker_color(grabber: win.Grabber, client: tuple[int, int, int, int], rect) -> str:
    x, y, w, h = rect
    a = grabber.grab(client[0] + x + w // 2 - 2, client[1] + y + h // 2 - 2, 4, 4)
    r, g, b = (int(v) for v in a[2, 2])
    return f"#{r:02X}{g:02X}{b:02X}"


def wait_marker(grabber, client, rect, color, timeout=30.0) -> int | None:
    """client 可以是 (left, top, w, h) 元组，也可以是返回它的函数（每次轮询重取客户区：Sciter 在窗口出现后还会改窗口尺寸 / 位置，
    用窗口刚出现时取的客户区会一直盯着错误的屏幕位置，首帧永远等不到；第十九轮补测时发现）。"""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            cl = client() if callable(client) else client
            if segment.color_close(marker_color(grabber, cl, rect), color, TOL):
                return win.qpc()
        except Exception:
            time.sleep(0.01)
    return None


def tree_memory(pids: set[int]) -> dict:
    tot = {"privateBytes": 0, "workingSet": 0, "privateWorkingSet": 0, "processes": 0}
    for pid in pids:
        try:
            p = psutil.Process(pid)
            mi = p.memory_info()
            tot["privateBytes"] += mi.private
            tot["workingSet"] += mi.wset
            tot["privateWorkingSet"] += p.memory_full_info().uss
            tot["processes"] += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return tot


def tree_cpu(pids: set[int]) -> dict[int, float]:
    out = {}
    for pid in pids:
        try:
            t = psutil.Process(pid).cpu_times()
            out[pid] = t.user + t.system
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return out


def dir_size(path: Path) -> tuple[int, int]:
    files = [p for p in path.rglob("*") if p.is_file()]
    return sum(p.stat().st_size for p in files), len(files)


def zip_size(path: Path, dest: Path) -> int:
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(path.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(path).as_posix())
    return dest.stat().st_size


# ---------------------------------------------------------------- 各项测量

def m_size(fw, work: Path) -> dict:
    run_dir = fw.run_dir()
    full_bytes, full_files = dir_size(run_dir)
    mini = work / "size-min"
    if mini.exists():
        shutil.rmtree(mini)
    if fw.required:
        mini.mkdir(parents=True)
        for name in fw.required:
            src = run_dir / name
            (shutil.copytree if src.is_dir() else shutil.copy2)(src, mini / name)
    else:
        # 没有「必需文件」清单的框架（Electron）：整个目录去掉 exclude 里的文件（glob，相对程序目录）
        import fnmatch
        def _skip(d, names):
            rel = lambda n: (Path(d) / n).relative_to(run_dir).as_posix()
            return [n for n in names if any(fnmatch.fnmatch(rel(n), g) for g in fw.exclude)
                    and not any(fnmatch.fnmatch(rel(n), k) for k in fw.exclude_keep)]
        shutil.copytree(run_dir, mini, ignore=_skip)
    min_bytes, min_files = dir_size(mini)
    # 精简目录能不能跑：三个屏都要打出 ready 行
    runs = {}
    for case in ("dashboard-light", "settings-light", "log-light"):
        app = App(mini / fw.exe_name, DESIGN["cases"][case]["args"], log=work / f"size-min-{case}.stderr.txt")
        try:
            app.wait_line("BENCH ready", 30)
            runs[case] = "ready"
        except TimeoutError as e:
            runs[case] = f"failed: {e}"
        finally:
            app.quit()
    installers = []
    for g in fw.installer_globs:
        for p in sorted(fw.build_dir().glob(g)):
            if p.is_file():
                installers.append({"file": p.relative_to(fw.build_dir()).as_posix(), "bytes": p.stat().st_size})
    zfull = zip_size(run_dir, work / "size-full.zip")
    zmin = zip_size(mini, work / "size-min.zip")
    return {
        "method": "程序目录逐个文件大小求和；精简目录只放应用必需的文件（required 列表）并实际启动三个屏确认能跑；"
                  "安装包：框架有官方安装器 / 打包器的另列其产物（installers），都用 zip（deflate 9）压缩目录作为统一口径（KUI 没有官方安装器）。不含系统自带的 VC++ 运行库。",
        "fullDir": {"bytes": full_bytes, "files": full_files, "zipBytes": zfull,
                    "note": "kui_c_copy_runtime_dlls() 默认部署的全部运行库（含 FFmpeg、PDF、3D、编辑器等可选插件）"},
        "minimalDir": {"bytes": min_bytes, "files": min_files, "zipBytes": zmin,
                       "contents": fw.required or [f"整个目录，去掉 {', '.join(fw.exclude)}（保留 {', '.join(fw.exclude_keep) or '无'}）"], "runs": runs},
        "installers": installers,
        "median": {"fullDirMiB": round(full_bytes / 2**20, 2), "minimalDirMiB": round(min_bytes / 2**20, 2),
                   "fullZipMiB": round(zfull / 2**20, 2), "minimalZipMiB": round(zmin / 2**20, 2)},
    }


def m_startup(fw, work: Path, rounds: int) -> dict:
    case = DESIGN["cases"]["dashboard-light"]
    samples = []
    screen = desktop_available()
    for r in range(rounds):
        g = win.Grabber() if screen else None
        app = App(fw.exe(), case["args"], log=work / f"startup-{r}.stderr.txt")
        rec = {"round": r}
        try:
            hwnd = app.window(30)
            rec["windowMs"] = win.qpc_ms(win.qpc() - app.t_launch)
            if g:
                win.set_topmost(hwnd, True)   # 第十九轮：用户在场时新窗口会落在前台窗口（如浏览器）后面，盖住的像素读不到首帧标记；置顶不抢焦点（SWP_NOACTIVATE）
                t = wait_marker(g, lambda: win.client_rect(hwnd), READY["rect"], READY["color"], 30)
                rec["firstFrameMs"] = win.qpc_ms(t - app.t_launch) if t else None
            t_line, line, _ = app.wait_line("BENCH ready", 30)
            rec["readyLineMs"] = win.qpc_ms(t_line - app.t_launch)
            v = kv(line)
            if "start" in v and "ready" in v:
                rec["appMainToReadyMs"] = win.qpc_ms(v["ready"] - v["start"])
                rec["launchToMainMs"] = win.qpc_ms(v["start"] - app.t_launch)
            # 页面自报「内容已建好」到宿主进程收到的投递延迟（Tauri 的 invoke、Wails 的 Call 要等页面首次排版后才送达；可选）
            for recv_key in ("rustrecv", "gorecv"):   # Tauri 的 Rust 侧叫 rustrecv，Wails 的 Go 侧叫 gorecv
                if recv_key in v and "built" in v:
                    rec["appReadyIpcMs"] = win.qpc_ms(v[recv_key] - v["built"])
            # 实现自报的分段（可选，不属于契约）：KUI 报 init / window / loaded / built
            for a, b, key in (("start", "init", "appInitMs"), ("init", "window", "appWindowCreateMs"),
                              ("window", "loaded", "appLoadPageMs"), ("loaded", "built", "appBuildContentMs")):
                if a in v and b in v:
                    rec[key] = win.qpc_ms(v[b] - v[a])
            rec["ime"] = ime_record(app)   # 计时都取完之后再探，不影响读数
        except TimeoutError as e:
            rec["error"] = str(e)
        finally:
            rec["exitCode"] = app.quit()
            if g:
                g.close()
        samples.append(rec)
        time.sleep(1.0)
    key = "firstFrameMs" if screen else "readyLineMs"
    return {
        "method": "每轮新起进程（文件缓存是热的：没有管理员权限，清不掉系统缓存；第 1 轮单独看）。启动前记 QPC；"
                  "外部每轮询一次找进程树里标题为 Bench 的可见窗口（windowMs），再截客户区里首帧标记的中心 4×4 像素，"
                  "变成就绪色 #00E676 的时刻是 firstFrameMs。readyLineMs 是收到程序 stdout「BENCH ready」的时刻（只作参考，不代表上屏）。",
        "desktopDisplayed": screen,
        "primary": key,
        "rounds": rounds,
        "samples": samples,
        "median": {k: median([s.get(k) for s in samples]) for k in ("windowMs", "firstFrameMs", "readyLineMs", "appMainToReadyMs",
                                                                     "launchToMainMs", "appInitMs", "appWindowCreateMs",
                                                                     "appLoadPageMs", "appBuildContentMs", "appReadyIpcMs")},
        "medianExcludingFirst": {k: median([s.get(k) for s in samples[1:]]) for k in ("windowMs", "firstFrameMs", "readyLineMs")},
    }


def _launch_ready(fw, args, log: Path):
    app = App(fw.exe(), args, log=log)
    try:
        app.window(30)
        app.wait_line("BENCH ready", 30)
    except BaseException:
        app.quit()   # 起不来 / 等不到窗口时也要收掉进程，否则它会留在后台污染后面的测量（framework-dependent 变体缺运行时时出现过）
        raise
    return app


def m_memory(fw, work: Path, rounds: int, settle: float = 5.0, cases=None) -> dict:
    cases = cases or {"idle (settings)": DESIGN["cases"]["settings-light"]["args"],
                      "dashboard 10k rows": DESIGN["cases"]["dashboard-light"]["args"]}
    out = {}
    for label, args in cases.items():
        samples = []
        for r in range(rounds):
            app = _launch_ready(fw, args, work / f"memory-{r}.stderr.txt")
            ime_prepare(app.window())
            time.sleep(settle)
            m = tree_memory(app.tree())
            m["round"] = r
            m["ime"] = ime_record(app)
            samples.append(m)
            app.quit()
            time.sleep(1.0)
        out[label] = {"samples": samples,
                      "median": {k: median([s[k] for s in samples]) for k in ("privateBytes", "workingSet", "privateWorkingSet", "processes")}}
    return {
        "imeMode": IME_MODE,
        "method": f"就绪（BENCH ready 且窗口出现）后再等 {settle:.0f} s，按进程树（psutil 递归子进程）求和："
                  "privateBytes = 私有提交（PROCESS_MEMORY_COUNTERS_EX.PrivateUsage），workingSet = 工作集，"
                  "privateWorkingSet = 只属于本进程的工作集页（psutil uss）。",
        "rounds": rounds, "cases": out,
    }


def m_cpu(fw, work: Path, rounds: int, window_s: float = 30.0, settle: float = 5.0) -> dict:
    cases = {"idle (dashboard 10k)": (DESIGN["cases"]["dashboard-light"]["args"], settle),
             "log stream 50 ms": (["--screen", "log", "--log-interval", "50", "--log-max", "1000"], 3.0),
             # 已到上限：先预载 1000 行，之后每加一行就删最早的一行
             "log stream 50 ms at cap": (["--screen", "log", "--log-interval", "50", "--log-max", "1000", "--log-preload", "1000"], 3.0)}
    out = {}
    for label, (args, st) in cases.items():
        samples = []
        for r in range(rounds):
            app = _launch_ready(fw, args, work / f"cpu-{r}.stderr.txt")
            time.sleep(st)
            pids = app.tree()
            a = tree_cpu(pids)
            t0 = time.perf_counter()
            time.sleep(window_s)
            pids2 = app.tree()
            b = tree_cpu(pids2)
            wall = time.perf_counter() - t0
            cpu_s = sum(b.get(p, 0) - a.get(p, 0) for p in b)  # 期间新起的子进程从 0 算
            mem = tree_memory(pids2)
            samples.append({"round": r, "cpuSeconds": round(cpu_s, 4), "wallSeconds": round(wall, 3),
                            "percentOfOneCore": round(100 * cpu_s / wall, 3), "processes": len(pids2),
                            "privateBytesAtEnd": mem["privateBytes"]})
            app.quit()
            time.sleep(1.0)
        out[label] = {"samples": samples,
                      "median": {k: median([s[k] for s in samples]) for k in ("cpuSeconds", "percentOfOneCore", "privateBytesAtEnd")}}
    return {
        "method": f"就绪后等待（空闲 {settle:.0f} s、日志流 3 s），读进程树每个进程的 user+system CPU 时间，{window_s:.0f} s 后再读，"
                  "差值求和；percentOfOneCore = CPU 秒 / 墙钟秒 × 100（100 = 占满一个逻辑核）。",
        "rounds": rounds, "windowSeconds": window_s, "cases": out,
    }


def m_update(fw, work: Path, rounds: int, per_round: int = 10, args=None, label="dashboard 10k") -> dict:
    args = args or DESIGN["cases"]["dashboard-light"]["args"]
    screen = desktop_available()
    samples = []
    for r in range(rounds):
        app = _launch_ready(fw, args, work / f"update-{r}.stderr.txt")
        hwnd = app.window()
        client = win.client_rect(hwnd)
        g = win.Grabber() if screen else None
        if g:
            win.set_topmost(hwnd, True)
            wait_marker(g, client, READY["rect"], READY["color"], 30)
        time.sleep(2.0)
        after = len(app.lines)
        for k in range(1, per_round + 1):
            want = UPDATE["odd"] if k % 2 else UPDATE["even"]
            # 第 1 行的数值格（表格体左上 + 数值列），用来确认单元格与标记在同一帧上屏
            cell = (client[0] + 244 + 580, client[1] + 240, 160, 32)
            before = g.grab(*cell).copy() if g else None
            t_send = app.send("update")
            t_vis = wait_marker(g, client, UPDATE["rect"], want, 10) if g else None
            changed = None
            if g and t_vis:
                changed = bool(np.any(g.grab(*cell) != before))
            t_line, line, idx = app.wait_line(f"BENCH update seq={k} ", 10, after)
            after = idx + 1
            v = kv(line)
            rec = {"round": r, "seq": k,
                   "sendToVisibleMs": win.qpc_ms(t_vis - t_send) if t_vis else None,
                   "cellChangedWithMarker": changed,
                   "sendToRecvMs": win.qpc_ms(v["recv"] - t_send) if "recv" in v else None,
                   "recvToStartMs": win.qpc_ms(v["start"] - v["recv"]) if "start" in v else None,
                   "updateWorkMs": win.qpc_ms(v["done"] - v["start"]) if "done" in v else None,
                   "doneToVisibleMs": win.qpc_ms(t_vis - v["done"]) if t_vis and "done" in v else None,
                   "sendToDoneMs": win.qpc_ms(v["done"] - t_send) if "done" in v else None}
            samples.append(rec)
            time.sleep(0.3)
        if g:
            win.set_topmost(hwnd, False)
            g.close()
        app.quit()
        time.sleep(1.0)
    keys = ("sendToVisibleMs", "sendToRecvMs", "recvToStartMs", "updateWorkMs", "doneToVisibleMs", "sendToDoneMs")
    return {
        "method": "就绪后 2 s 开始，每轮 10 次：harness 记 QPC 后往 stdin 写一行 update；程序在后台线程收到（recv）、"
                  "交回 UI 线程（start）、改完 1000 行数据与对应界面（done），三个 QPC 写到 stdout；外部轮询截取更新标记的中心像素，"
                  "变成这次的奇偶色的时刻是 visible，同时比较第 1 行数值格的像素确认单元格与标记一起上屏。"
                  "sendToVisibleMs 是主指标；截屏轮询的分辨率见 scroll 测量的采样间隔。",
        "desktopDisplayed": screen, "variant": label, "args": args, "rounds": rounds, "perRound": per_round,
        "samples": samples, "median": {k: median([s[k] for s in samples]) for k in keys},
    }


TABLE10K_CASES = {
    "VirtualList 池模式 1 万行": ["--screen", "dashboard", "--rows", "10000", "--probe-layout", "1"],
    "普通 DOM 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full", "--probe-layout", "1"],
}
GUARD_MARK = "[KUI-LAYOUT-GUARD]"


def m_table10k(fw, work: Path, rounds: int, settle: float = 5.0) -> dict:
    """1 万行：VirtualList 池模式与普通 DOM 的首次整页布局、内存、布局护栏与内容是否完整（SPEC §6.10）。"""
    screen = desktop_available()
    out = {}
    for label, args in (fw.table10k_cases or TABLE10K_CASES).items():
        samples = []
        for r in range(rounds):
            log = work / f"table10k-{r}.stderr.txt"
            g = win.Grabber() if screen else None
            app = App(fw.exe(), args, log=log)
            rec = {"round": r}
            try:
                hwnd = app.window(60)
                if g:
                    win.set_topmost(hwnd, True)
                    t = wait_marker(g, lambda: win.client_rect(hwnd), READY["rect"], READY["color"], 60)
                    rec["firstFrameMs"] = win.qpc_ms(t - app.t_launch) if t else None
                t_line, line, _ = app.wait_line("BENCH ready", 60)
                v = kv(line)
                rec["appMainToReadyMs"] = win.qpc_ms(v["ready"] - v["start"])
                rec["appLoadPageMs"] = win.qpc_ms(v["loaded"] - v["window"])
                rec["appBuildContentMs"] = win.qpc_ms(v["built"] - v["loaded"])
                _, lline, _ = app.wait_line("BENCH layout", 120)
                lv = kv(lline)
                rec["firstLayoutMs"] = win.qpc_ms(lv["done"] - lv["start"])
                rec["scrollHeight"] = lv["scrollHeight"]
                rec["clientHeight"] = lv["clientHeight"]
                ime_prepare(hwnd)
                time.sleep(settle)
                rec.update(tree_memory(app.tree()))
                rec["ime"] = ime_record(app)
            except TimeoutError as e:
                rec["error"] = str(e)
            finally:
                rec["exitCode"] = app.quit()
                if g:
                    g.close()
            try:
                rec["layoutGuardHit"] = GUARD_MARK in log.read_text(encoding="utf-8", errors="replace")
            except OSError:
                rec["layoutGuardHit"] = None
            samples.append(rec)
            time.sleep(1.0)
        keys = ("appMainToReadyMs", "appLoadPageMs", "appBuildContentMs", "firstLayoutMs", "firstFrameMs",
                "privateBytes", "workingSet", "privateWorkingSet", "scrollHeight", "clientHeight")
        out[label] = {"args": args, "samples": samples,
                      "median": {k: median([s.get(k) for s in samples]) for k in keys},
                      "guardHits": sum(1 for s in samples if s.get("layoutGuardHit"))}
    return {
        "method": "每个场景每轮新起进程（仪表盘，1 万行）：程序在 ready 行之后于 UI 线程读一次表体 scrollHeight（同步排一次版），"
                  "QPC 前后差 = 首次整页布局耗时（firstLayoutMs；不含解析与建 DOM，那部分是 appBuildContentMs）；"
                  "scrollHeight 应为 10000 × 32 = 320000，否则内容不完整（VirtualList 池模式下是它的总高度）。"
                  f"就绪后再等 {settle:.0f} s 记进程树私有提交 / 工作集 / 私有工作集；读 stderr 里有没有 {GUARD_MARK}（布局护栏）。"
                  "桌面在合成时另记启动 → 首帧标记上屏（firstFrameMs）。",
        "desktopDisplayed": screen, "rounds": rounds, "cases": out,
    }


UPDATE_COST_CASES = {
    "VirtualList 池模式 1 万行": ["--screen", "dashboard", "--rows", "10000"],
    "普通 DOM 1000 行": ["--screen", "dashboard", "--rows", "1000", "--table-mode", "full"],
    "普通 DOM 1 万行": ["--screen", "dashboard", "--rows", "10000", "--table-mode", "full"],
}


def m_update_cost(fw, work: Path, rounds: int, settle: float = 6.0, after: float = 8.0) -> dict:
    """一次「更新 1000 格」带来的整帧 CPU 代价：程序自报的 UI 线程处理只含改 DOM，之后的样式 / 排版 / 绘制在下一帧里，
    这里用进程树 CPU 时间在更新前后之差把它量出来（不依赖屏幕截图，桌面不在合成时也能测）。"""
    out = {}
    for label, args in (fw.update_cost_cases or UPDATE_COST_CASES).items():
        samples = []
        for r in range(rounds):
            app = _launch_ready(fw, args, work / f"updatecost-{r}.stderr.txt")
            try:
                time.sleep(settle)
                pids = app.tree()
                a = tree_cpu(pids)
                t_send = app.send("update")
                t_line, line, _ = app.wait_line("BENCH update seq=1 ", 30)
                v = kv(line)
                time.sleep(after)
                b = tree_cpu(app.tree())
                cpu = sum(b.get(p, 0) - a.get(p, 0) for p in b)
                samples.append({"round": r, "frameCpuSeconds": round(cpu, 4),
                                "updateWorkMs": win.qpc_ms(v["done"] - v["start"]) if "done" in v else None})
            finally:
                app.quit()
            time.sleep(1.0)
        out[label] = {"args": args, "samples": samples,
                      "median": {k: median([x[k] for x in samples]) for k in ("frameCpuSeconds", "updateWorkMs")}}
    return {
        "method": f"就绪后等 {settle:.0f} s（让首帧与空闲稳定），记进程树 CPU 时间；发一次 update（改前 1000 行的数值格），等程序打出 done 行再等 {after:.0f} s"
                  "（让随后的样式 / 排版 / 绘制帧跑完），再记 CPU 时间，差值 = 这次更新的整帧 CPU 代价（秒，含改 DOM 与之后的帧；"
                  "多线程时可能大于墙钟时间）。",
        "rounds": rounds, "cases": out,
    }


def m_scroll(fw, work: Path, rounds: int, notches: int = 40, interval_ms: float = 16.0, args=None, label="dashboard 10k") -> dict:
    if not desktop_available():
        return {"skipped": "桌面画面没有在合成（远程桌面客户端最小化或锁屏），截屏测不了滚动帧"}
    samples = []
    for r in range(rounds):
        app = _launch_ready(fw, args or DESIGN["cases"]["dashboard-light"]["args"], work / f"scroll-{r}.stderr.txt")
        hwnd = app.window()
        win.set_topmost(hwnd, True)
        client = win.client_rect(hwnd)
        g = win.Grabber()
        wait_marker(g, client, READY["rect"], READY["color"], 30)
        time.sleep(1.5)
        # 采样条：表格体里「#」列那一竖条（文字随滚动变化），1 px 宽
        strip = (client[0] + 244 + 24, client[1] + 240, 24, 536)
        cx, cy = client[0] + 244 + 400, client[1] + 240 + 268
        target = win.child_at(hwnd, 244 + 400, 240 + 268)
        frames = []
        prev = g.grab(*strip).copy()
        stop = threading.Event()

        def inject():
            for _ in range(notches):
                win.post_wheel(target, cx, cy, -120)
                time.sleep(interval_ms / 1000)
            time.sleep(0.6)
            stop.set()

        t_start = win.qpc()
        th = threading.Thread(target=inject)
        th.start()
        grabs = 0
        while not stop.is_set():
            cur = g.grab(*strip)
            t = win.qpc()
            grabs += 1
            if np.any(cur != prev):
                frames.append(t)
                prev = cur.copy()
        th.join()
        t_end = win.qpc()
        win.set_topmost(hwnd, False)
        g.close()
        app.quit()
        iv = [win.qpc_ms(b - a) for a, b in zip(frames, frames[1:])]
        sample_period = win.qpc_ms(t_end - t_start) / max(grabs, 1)
        rec = {"round": r, "changedFrames": len(frames), "grabs": grabs, "samplePeriodMs": round(sample_period, 3),
               "firstChangeMs": win.qpc_ms(frames[0] - t_start) if frames else None,
               "activeMs": win.qpc_ms(frames[-1] - frames[0]) if len(frames) > 1 else None,
               "intervalsMs": [round(x, 3) for x in iv]}
        if iv:
            a = np.array(iv)
            rec.update({"p50": float(np.percentile(a, 50)), "p95": float(np.percentile(a, 95)),
                        "p99": float(np.percentile(a, 99)), "max": float(a.max()),
                        "over25ms": int((a > 25).sum()), "over50ms": int((a > 50).sum())})
        samples.append(rec)
        time.sleep(1.0)
    keys = ("changedFrames", "samplePeriodMs", "p50", "p95", "p99", "max", "over25ms", "over50ms", "activeMs")
    return {
        "method": f"就绪后把窗口置顶，向表格中央下最深的子窗口 PostMessage {notches} 次 WM_MOUSEWHEEL（每次 -120，间隔 {interval_ms:g} ms，"
                  "不移动用户的光标）；同时用 GDI 截屏不停截取表格「#」列一竖条，画面变化的时刻记为一帧上屏，"
                  "统计相邻两次变化的间隔。分辨率受截屏采样间隔（samplePeriodMs）与桌面合成频率限制。",
        "variant": label, "args": args or DESIGN["cases"]["dashboard-light"]["args"],
        "rounds": rounds, "samples": samples, "median": {k: median([s.get(k) for s in samples]) for k in keys},
    }


def capture_client(app: App, devtools_port: int | None = None, shot_path: Path | None = None) -> np.ndarray:
    hwnd = app.window()
    if shot_path:
        # 程序自己渲染：stdin `shot PATH` → 引擎把根元素画到 1280×800 位图写成 PNG（Sciter）
        from PIL import Image
        n = len(app.lines)
        app.send(f"shot {shot_path}")
        app.wait_line("BENCH shot ", 20, after=n)
        return np.asarray(Image.open(shot_path).convert("RGB"))
    if devtools_port:
        import base64
        import io
        from PIL import Image
        import cdp
        data = cdp.screenshot(devtools_port)
        return np.asarray(Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB"))
    client = win.client_rect(hwnd)
    win.set_topmost(hwnd, True)
    time.sleep(0.3)
    g = win.Grabber()
    img = g.grab(*client).copy()
    g.close()
    win.set_topmost(hwnd, False)
    return img


def m_fidelity(fw, work: Path, ref_dir: Path, capture: str = "screen", only=None, extra_args=None, label="") -> dict:
    from PIL import Image
    ref = json.loads((ref_dir / "geometry.json").read_text(encoding="utf-8"))
    out = {}
    margin = DESIGN["searchMargin"]
    for name, case in DESIGN["cases"].items():
        if only and name not in only:
            continue
        args = list(case["args"]) + list(extra_args or [])
        port = None
        if capture == "devtools":
            args += fw.devtools_args
        shot = work / f"shot-{name}.png" if (capture == "devtools" and fw.shot_capture) else None
        app = _launch_ready(fw, args, work / f"fidelity-{name}.stderr.txt")
        try:
            if capture == "devtools" and shot:
                pass
            elif capture == "devtools":
                port = kv(app.wait_line("BENCH devtools port=", 10)[1])["port"]
            else:
                # 屏幕截图口径：先等首帧标记上屏再计 1.5 s（1 万行普通 DOM 的首帧要几秒，固定等 1.5 s 会截到没排完的半成品）
                g0 = win.Grabber()
                try:
                    wait_marker(g0, win.client_rect(app.window()), READY["rect"], READY["color"], 60)
                finally:
                    g0.close()
            time.sleep(1.5)
            img = capture_client(app, port, shot)
        finally:
            app.quit()
        png = work / f"fidelity-{name}.png"
        Image.fromarray(img).save(png)
        ref_img = segment.load(ref_dir / ref["cases"][name]["png"])
        cur = img.astype(np.int16)
        h, w = cur.shape[:2]
        elements = []
        for el in case["elements"]:
            ref_rect = ref["cases"][name]["segmented"][el["key"]]
            region = segment.search_region(ref_rect, margin, w, h)
            got = segment.segment(cur, [el["color"], *el.get("alsoColors", [])], region, TOL)
            rect = got["rect"] if got else None
            e = {"key": el["key"], "reference": ref_rect, "measured": rect}
            if rect:
                e["dx"], e["dy"] = rect[0] - ref_rect[0], rect[1] - ref_rect[1]
                e["dw"], e["dh"] = rect[2] - ref_rect[2], rect[3] - ref_rect[3]
                e["edgeError"] = segment.edge_error(rect, ref_rect)
            elements.append(e)
        found = [e for e in elements if e["measured"]]
        diff = np.abs(cur[:ref_img.shape[0], :ref_img.shape[1]] - ref_img[:h, :w]).max(axis=2) if cur.shape == ref_img.shape else None
        out[name] = {
            "png": png.name, "size": [w, h], "elements": elements,
            "found": len(found), "total": len(elements),
            "maxEdgeError": max((e["edgeError"] for e in found), default=None),
            "meanEdgeError": round(sum(e["edgeError"] for e in found) / len(found), 3) if found else None,
            "within1px": sum(1 for e in found if e["edgeError"] <= 1),
            "pixelDiffRatio": round(float((diff > 32).mean()), 5) if diff is not None else None,
        }
    return {
        "method": "每个用例起一次程序，（屏幕截图口径下先等首帧标记上屏，）就绪后 1.5 s 截客户区 1280×800；按 spec/design.json 的颜色在 Chrome 参考色块外扩 "
                  f"{margin} px 的范围里分割色块，与 Chrome 截图同法分割的结果逐边比较（edgeError = 四条边的最大偏差，px）。"
                  "pixelDiffRatio = 与 Chrome 截图任一通道差 > 32 的像素占比（含文字，文字差异另行描述，不进几何分）。",
        "capture": capture, "reference": str(ref_dir.relative_to(ROOT)).replace("\\", "/"), "chrome": ref["chrome"],
        "variant": label or "主实现", "extraArgs": list(extra_args or []),
        "cases": out,
    }


def check_data(fw, work: Path) -> dict:
    """数据逐字节核对：初始表格（--dump-data）、第 1 次更新后（stdin dump）与 spec/golden.json 的 SHA-256 比。"""
    p0, p1 = work / "dump-initial.tsv", work / "dump-after-1.tsv"
    app = _launch_ready(fw, [*DESIGN["cases"]["dashboard-light"]["args"], "--dump-data", str(p0)], work / "check.stderr.txt")
    app.send("update")
    app.wait_line("BENCH update seq=1 ", 10)
    app.send(f"dump {p1}")
    app.wait_line("BENCH dumped", 10)
    app.quit()
    h0 = hashlib.sha256(p0.read_bytes()).hexdigest()
    h1 = hashlib.sha256(p1.read_bytes()).hexdigest()
    return {"initial": h0, "initialMatches": h0 == GOLDEN["table_initial_sha256"],
            "afterUpdate1": h1, "afterUpdate1Matches": h1 == GOLDEN["table_after_update_1_sha256"]}
