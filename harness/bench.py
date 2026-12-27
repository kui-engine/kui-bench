"""横评入口。

    python harness/bench.py all kui                  # 取 SDK → 构建 → 数据核对 → 全部测量 → 汇总
    python harness/bench.py fetch kui                # 只取 SDK 包（公开地址，或 BENCH_KUI_DIST 指向的本机目录）
    python harness/bench.py build kui
    python harness/bench.py reference                # 重拍 Chrome 参考截图与几何（需要本机 Chrome）
    python harness/bench.py check-data kui           # 表格数据与 spec/golden.json 逐字节核对
    python harness/bench.py measure kui --metrics size,startup --rounds 5
    python harness/bench.py summary kui              # 把某天的原始结果汇总成 results/<框架>-<日期>.md（英文）与 .zh-CN.md（中文）

原始结果写在 results/raw/<框架>/<日期>/<指标>.json，每份都带测量前后的后台状态与本机信息。
测量方法与局限见 spec/SPEC.md §6。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent
CACHE = ROOT / ".cache"

# 所有下载、缓存、临时文件都放在仓库的 .cache/ 下（已忽略），不落到系统盘
for var, sub in (("PLAYWRIGHT_BROWSERS_PATH", "ms-playwright"), ("PIP_CACHE_DIR", "pip"), ("npm_config_cache", "npm")):
    os.environ.setdefault(var, str(CACHE / sub))

import frameworks  # noqa: E402
import i18n  # noqa: E402
import machine  # noqa: E402
import measure  # noqa: E402
import win  # noqa: E402

METRICS = ("size", "startup", "memory", "cpu", "update", "update-full", "scroll", "fidelity",
           "table10k", "update-plain10k", "scroll-plain10k", "fidelity-plain10k", "update-cost",
           "memory-virtual", "update-virtual", "scroll-virtual", "update-eval", "fidelity-skin")
BUSY_CPU = 25.0  # 测量前系统 CPU 超过这个百分比就等一会再测


def git_state() -> dict:
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "harness", "impl", "reference", "spec"],
                               capture_output=True, text=True).stdout.strip()
        return {"commit": head or None, "dirty": bool(dirty)}
    except OSError:
        return {"commit": None, "dirty": None}


def wait_quiet(max_wait: float = 120.0) -> dict:
    """系统 CPU 低于 BUSY_CPU 再开始；等不到也照测，但把状态记下来。"""
    t0 = time.monotonic()
    env = win.environment(1.0)
    while env["cpuPercent"] > BUSY_CPU and time.monotonic() - t0 < max_wait:
        time.sleep(5)
        env = win.environment(1.0)
    env["waitedSeconds"] = round(time.monotonic() - t0, 1)
    return env


def outliers(result: dict) -> list:
    """标出超过中位数 1.5 倍的样本（只标不删；中位数本身对少量离群不敏感）。"""
    flagged = []
    med = result.get("median")
    for s in result.get("samples", []):
        if not isinstance(med, dict):
            break
        for k, m in med.items():
            v = s.get(k)
            if isinstance(v, (int, float)) and isinstance(m, (int, float)) and m > 0 and v > 1.5 * m:
                flagged.append({"round": s.get("round"), "seq": s.get("seq"), "key": k, "value": v, "median": m})
    return flagged


def run_metric(fw, metric: str, rounds: int, out_dir: Path, work: Path, ref_dir: Path, capture: str) -> dict:
    env_before = wait_quiet()
    t0 = time.time()
    if metric == "size":
        res = measure.m_size(fw, work)
    elif metric == "startup":
        res = measure.m_startup(fw, work, rounds)
    elif metric == "memory":
        res = measure.m_memory(fw, work, rounds)
    elif metric == "cpu":
        res = measure.m_cpu(fw, work, rounds)
    elif metric == "update":
        res = measure.m_update(fw, work, rounds)
    elif metric == "update-full":
        # 附加：1000 行全部是真实 DOM 时同样的更新（每次真改 1000 个格子）；只有提供了 full_table_args 的框架才测
        if not fw.full_table_args:
            res = {"skipped": "这个框架的实现本身就是整表真实控件，主指标 update 已覆盖"}
        else:
            res = measure.m_update(fw, work, rounds, args=fw.full_table_args, label="1000 行整表真实 DOM")
    elif metric == "scroll":
        res = measure.m_scroll(fw, work, rounds)
    elif metric == "fidelity":
        cap = capture
        if cap == "auto":
            cap = "screen" if measure.desktop_available() else ("devtools" if (fw.devtools_args or fw.shot_capture) else "screen")
        res = measure.m_fidelity(fw, out_dir / "fidelity", ref_dir, cap)
    elif metric == "table10k":
        # 1 万行：VirtualList 池模式与普通 DOM 的首次整页布局、内存、布局护栏与内容是否完整
        res = measure.m_table10k(fw, work, rounds) if fw.plain10k_args else {"skipped": "没有单独的 1 万行普通 DOM 对照组（主实现就是整表，或这个框架没登记）"}
    elif metric == "update-cost":
        res = measure.m_update_cost(fw, work, rounds)
    elif metric == "memory-virtual":
        res = (measure.m_memory(fw, work, rounds, cases={"dashboard 10k rows (virtual window)": fw.virtual_args})
               if fw.virtual_args else {"skipped": "没有手写窗口化对照组"})
    elif metric == "update-virtual":
        res = (measure.m_update(fw, work, rounds, args=fw.virtual_args, label="1 万行手写窗口化")
               if fw.virtual_args else {"skipped": "没有手写窗口化对照组"})
    elif metric == "scroll-virtual":
        res = (measure.m_scroll(fw, work, rounds, args=fw.virtual_args, label="1 万行手写窗口化")
               if fw.virtual_args else {"skipped": "没有手写窗口化对照组"})
    elif metric == "update-eval":
        res = (measure.m_update(fw, work, rounds, args=fw.eval_args, label=fw.eval_label or "更新路径对照：Rust webview.eval（非 Channel）")
               if fw.eval_args else {"skipped": "没有更新路径对照组"})
    elif metric == "fidelity-skin":
        cap = capture
        if cap == "auto":
            cap = "screen" if measure.desktop_available() else ("devtools" if (fw.devtools_args or fw.shot_capture) else "screen")
        (out_dir / "fidelity-skin").mkdir(parents=True, exist_ok=True)
        res = (measure.m_fidelity(fw, out_dir / "fidelity-skin", ref_dir, cap, only=["settings-light", "settings-dark"],
                                  extra_args=fw.skin_args, label="设置屏用基本元素按设计稿画控件（对照组）")
               if fw.skin_args else {"skipped": "没有设置屏皮肤对照组"})
    elif metric == "update-plain10k":
        res = (measure.m_update(fw, work, rounds, args=fw.plain10k_args, label="1 万行普通 DOM")
               if fw.plain10k_args else {"skipped": "没有单独的 1 万行普通 DOM 对照组（主实现就是整表，或这个框架没登记）"})
    elif metric == "scroll-plain10k":
        res = (measure.m_scroll(fw, work, rounds, args=fw.plain10k_args, label="1 万行普通 DOM")
               if fw.plain10k_args else {"skipped": "没有单独的 1 万行普通 DOM 对照组（主实现就是整表，或这个框架没登记）"})
    elif metric == "fidelity-plain10k":
        cap = capture
        if cap == "auto":
            cap = "screen" if measure.desktop_available() else ("devtools" if (fw.devtools_args or fw.shot_capture) else "screen")
        (out_dir / "fidelity-plain10k").mkdir(parents=True, exist_ok=True)
        res = (measure.m_fidelity(fw, out_dir / "fidelity-plain10k", ref_dir, cap, only=["dashboard-light"],
                                  extra_args=["--table-mode", "full"], label="1 万行普通 DOM")
               if fw.plain10k_args else {"skipped": "没有单独的 1 万行普通 DOM 对照组（主实现就是整表，或这个框架没登记）"})
    else:
        raise SystemExit(f"未知指标 {metric}")
    res["outliers"] = outliers(res)
    doc = {
        "framework": {"key": fw.key, "name": fw.name, "version": fw.version,
                      "packages": [{"name": p.name, "sha256": p.sha256} for p in fw.packages]},
        "metric": metric,
        "date": out_dir.name,
        "durationSeconds": round(time.time() - t0, 1),
        "bench": git_state(),
        "environmentBefore": env_before,
        "result": res,
        "environmentAfter": win.environment(1.0),
    }
    path = out_dir / f"{metric}.json"
    path.write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"[{fw.key}] {metric}: {json.dumps(res.get('median', res.get('skipped')), ensure_ascii=False)}")
    return doc


SCREEN_METRICS = ("startup", "update", "update-full", "table10k", "update-plain10k", "scroll", "scroll-plain10k", "fidelity", "fidelity-plain10k",
                  "fidelity-skin", "update-virtual", "scroll-virtual", "update-eval")


def kill_strays(exe_name: str) -> int:
    """测量抛错（桌面掉线时截屏失败）会让被测程序留在后台：结束本进程的所有 exe_name 子进程，免得干扰下一次测量。"""
    import psutil
    n = 0
    for c in psutil.Process().children(recursive=True):
        try:
            if c.name().lower() == exe_name.lower():
                c.kill()
                n += 1
        except psutil.NoSuchProcess:
            pass
    return n


_waited = 0.0  # 本次运行里累计等桌面的秒数（受 --desktop-budget 限制）
DESKTOP_BUDGET = float(os.environ.get("BENCH_DESKTOP_BUDGET", "2400"))


def wait_desktop(max_wait: float, stable_checks: int = 4) -> bool:
    """桌面画面连续 stable_checks 次（间隔 5 s）都在合成才返回 True：远程桌面会话会忽开忽关，只看一眼不够；
    单次最多等 max_wait 秒，累计等待不超过 DESKTOP_BUDGET。"""
    global _waited
    t0 = time.monotonic()
    ok = 0
    while True:
        ok = ok + 1 if measure.desktop_available() else 0
        if ok >= stable_checks:
            _waited += time.monotonic() - t0
            return True
        if time.monotonic() - t0 >= max_wait or _waited + (time.monotonic() - t0) >= DESKTOP_BUDGET:
            _waited += time.monotonic() - t0
            return False
        time.sleep(5)


def screen_problem(metric: str, res: dict) -> str | None:
    """截屏类指标的结果是否完整：桌面画面在测量中途掉线时，对应样本没有上屏时刻 / 帧，整项作废重测。"""
    if "skipped" in res:
        return "skipped"
    samples = res.get("samples", [])
    if metric == "startup":
        bad = [s for s in samples if s.get("firstFrameMs") is None]
    elif metric.startswith("update"):
        bad = [s for s in samples if s.get("sendToVisibleMs") is None]
    elif metric.startswith("scroll"):
        bad = [s for s in samples if s.get("changedFrames", 0) < 5]
    elif metric == "table10k":
        bad = [s for c in res.get("cases", {}).values() for s in c["samples"] if s.get("firstFrameMs") is None]
    elif metric.startswith("fidelity"):
        bad = [] if res.get("capture") == "screen" else ["capture!=screen"]
    else:
        bad = []
    # 桌面画面在测量最后几次掉线时只丢个别样本：缺失不超过 10% 视为完整（中位数不受影响），缺的数量记在结果里
    total = sum(len(c["samples"]) for c in res.get("cases", {}).values()) if metric == "table10k" else len(samples)
    if metric.startswith("fidelity"):
        return f"{len(bad)} 个样本缺屏幕上的观测" if bad else None
    return f"{len(bad)}/{total} 个样本缺屏幕上的观测" if bad and len(bad) > 0.1 * max(total, 1) else None


def valid_existing(out_dir: Path, metric: str) -> bool:
    p = out_dir / f"{metric}.json"
    if not p.is_file():
        return False
    res = json.loads(p.read_text(encoding="utf-8"))["result"]
    return metric not in SCREEN_METRICS or screen_problem(metric, res) is None


def cmd_measure(a) -> None:
    fw = frameworks.FRAMEWORKS[a.framework]
    if not fw.exe().is_file():
        frameworks.build(fw)
    out_dir = ROOT / "results" / "raw" / fw.key / a.date
    work = CACHE / "work" / fw.key / a.date
    (out_dir / "fidelity").mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    (out_dir / "machine.json").write_bytes((json.dumps(machine.info(), ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    ref_dir = sorted((ROOT / "results" / "reference").glob("chrome-*"))[-1]
    metrics = [m.strip() for m in a.metrics.split(",")]
    deferred = []
    global NO_DESKTOP_OK
    NO_DESKTOP_OK = a.no_desktop_ok
    measure.IME_MODE = a.ime_mode
    holder = win.FocusHolder() if a.ime_mode == "unfocused" else None
    try:
        _measure_metrics(a, fw, metrics, out_dir, work, ref_dir, deferred)
    finally:
        if holder:
            holder.close()


def _measure_metrics(a, fw, metrics, out_dir, work, ref_dir, deferred) -> None:
    for m in metrics:
        if m in SCREEN_METRICS and not_applicable(fw, m):
            run_metric(fw, m, a.rounds, out_dir, work, ref_dir, a.capture)
            continue
        if a.resume and valid_existing(out_dir, m):
            print(f"[{fw.key}] {m}: 已有完整结果，跳过（--resume）")
            continue
        if m in SCREEN_METRICS and not run_screen_metric(fw, m, a.rounds, out_dir, work, ref_dir, a.capture, a.desktop_wait):
            deferred.append(m)
        elif m in ("memory", "memory-virtual") and a.ime_mode != "natural":
            run_memory_metric(fw, m, a.rounds, out_dir, work, ref_dir, a.capture, a.desktop_wait, a.ime_mode)
        elif m not in SCREEN_METRICS:
            run_metric(fw, m, a.rounds, out_dir, work, ref_dir, a.capture)
        time.sleep(2)
    # 桌面没等到的截屏类指标，最后再等一轮
    for m in deferred:
        if not run_screen_metric(fw, m, a.rounds, out_dir, work, ref_dir, a.capture, a.desktop_wait):
            reason = f"桌面画面没有在合成（累计等了约 {_waited:.0f} s 仍不稳定）或测量中途掉线，多次都不完整"
            cap = "devtools" if m.startswith("fidelity") and (fw.devtools_args or fw.shot_capture) else a.capture
            if m.startswith("fidelity") and (fw.devtools_args or fw.shot_capture):
                run_metric(fw, m, a.rounds, out_dir, work, ref_dir, "devtools")
            else:
                doc = {"framework": {"key": fw.key, "name": fw.name, "version": fw.version}, "metric": m, "date": out_dir.name,
                       "environmentAfter": win.environment(1.0), "result": {"skipped": reason}}
                (out_dir / f"{m}.json").write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
                print(f"[{fw.key}] {m}: 跳过——{reason}")


def not_applicable(fw, metric: str) -> bool:
    """这个框架没有对应对照组的指标：直接记「没有测」与原因，不去等桌面。"""
    if metric == "update-full":
        return not fw.full_table_args
    if metric in ("table10k", "update-plain10k", "scroll-plain10k", "fidelity-plain10k"):
        return not fw.plain10k_args
    if metric in ("update-virtual", "scroll-virtual", "memory-virtual"):
        return not fw.virtual_args
    if metric == "fidelity-skin":
        return not fw.skin_args
    if metric == "update-eval":
        return not fw.eval_args
    return False


NO_DESKTOP_OK = False


def memory_problem(res: dict, ime_mode: str) -> str | None:
    """内存样本的输入法条件是否成立：focused 要求采样时被测窗口是前台窗口，unfocused 要求不是；不成立（用户动了机器、桌面掉线）整项重测。"""
    bad = 0
    total = 0
    for c in res.get("cases", {}).values():
        for smp in c["samples"]:
            total += 1
            is_bench = smp.get("ime", {}).get("foreground", {}).get("isBench")
            if (ime_mode == "focused" and not is_bench) or (ime_mode == "unfocused" and is_bench):
                bad += 1
    return f"{bad}/{total} 个样本的前台状态与 {ime_mode} 不符" if bad else None


def run_memory_metric(fw, metric, rounds, out_dir, work, ref_dir, capture, desktop_wait, ime_mode, attempts: int = int(os.environ.get("BENCH_MEM_ATTEMPTS", "4"))) -> bool:
    """内存指标在 focused / unfocused 条件下：桌面要在合成（否则没有前台窗口可言），样本的前台状态要符合条件，不符整项重测。"""
    log = []
    doc = None
    for n in range(1, attempts + 1):
        # unfocused：桌面不在合成时没有任何窗口取得前台，与 harness 占住前台等价，不必等桌面
        if ime_mode != "unfocused" and not wait_desktop(desktop_wait):
            log.append({"attempt": n, "problem": "桌面画面不在合成，等待超时"})
            continue
        try:
            doc = run_metric(fw, metric, rounds, out_dir, work, ref_dir, capture)
            problem = memory_problem(doc["result"], ime_mode)
        except Exception as e:
            problem = f"{type(e).__name__}: {e}"
            kill_strays(fw.exe_name)
        log.append({"attempt": n, "problem": problem})
        if problem is None:
            break
        print(f"[{fw.key}] {metric}: 第 {n} 次条件不成立（{problem}），重测")
    if doc is not None:
        doc["attempts"] = log
        (out_dir / f"{metric}.json").write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return doc is not None and log[-1]["problem"] is None


def run_screen_metric(fw, metric, rounds, out_dir, work, ref_dir, capture, desktop_wait, attempts: int = 6) -> bool:
    """等到桌面在合成再测；中途掉线（样本缺上屏观测）或抛错就重测，最多 attempts 次。返回是否得到完整结果。"""
    log = []
    for n in range(1, attempts + 1):
        if not wait_desktop(desktop_wait):
            log.append({"attempt": n, "problem": "桌面画面不在合成，等待超时"})
            print(f"[{fw.key}] {metric}: 第 {n} 次：桌面不在合成，等待超时")
            if NO_DESKTOP_OK and not metric.startswith(("scroll", "fidelity")):
                measure.FORCE_NO_SCREEN = True
                try:
                    doc = run_metric(fw, metric, rounds, out_dir, work, ref_dir, "auto" if capture == "auto" else capture)
                finally:
                    measure.FORCE_NO_SCREEN = False
                doc["attempts"] = log + [{"note": "--no-desktop-ok：桌面不在合成，只有程序内各段"}]
                (out_dir / f"{metric}.json").write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
                return True
            return False
        try:
            doc = run_metric(fw, metric, rounds, out_dir, work, ref_dir, "auto" if capture == "auto" else capture)
            problem = screen_problem(metric, doc["result"])
        except Exception as e:  # 桌面掉线时截屏会抛 ScreenShotError / TimeoutError
            problem = f"{type(e).__name__}: {e}"
            doc = None
            kill_strays(fw.exe_name)
        if problem is None:
            doc["attempts"] = log + [{"attempt": n, "problem": None}]
            (out_dir / f"{metric}.json").write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
            return True
        log.append({"attempt": n, "problem": problem})
        print(f"[{fw.key}] {metric}: 第 {n} 次不完整（{problem}），重测")
    return False


def cmd_check_data(a) -> None:
    fw = frameworks.FRAMEWORKS[a.framework]
    if not fw.exe().is_file():
        frameworks.build(fw)
    work = CACHE / "work" / fw.key / a.date
    work.mkdir(parents=True, exist_ok=True)
    res = measure.check_data(fw, work)
    out_dir = ROOT / "results" / "raw" / fw.key / a.date
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "check-data.json").write_bytes((json.dumps(res, indent=2) + "\n").encode("utf-8"))
    print(json.dumps(res, indent=2))
    if not (res["initialMatches"] and res["afterUpdate1Matches"]):
        raise SystemExit("数据与 spec/golden.json 不一致")


def _fmt(v, nd=1):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def _summary_lines(fw, date: str, lang: str) -> list[str]:
    """One summary in one language. Chinese output is the record the runs produced; English is the same tables."""
    raw = ROOT / "results" / "raw" / fw.key / date
    T = lambda zh, en: i18n.tr(lang, zh, en)  # noqa: E731
    D = lambda s: i18n.data_text(s, lang)  # noqa: E731
    def load(m):
        p = raw / f"{m}.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
    stem = f"{fw.key}-{date}"
    on_off = lambda on: T("在" if on else "不在", "was" if on else "was not")  # noqa: E731
    # 四段式版本号写成带 v 的形式（Sciter 的 v6.0.5.9）：Sciter 自己的发布标签就是这样，也不会被 tools/check_leaks.py 当成 IP 地址
    ver = f"v{fw.version}" if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", fw.version) else fw.version
    L = [T(f"# {fw.name} {ver} 测量汇总（{date}）", f"# {D(fw.name)} {ver} measurement summary ({date})"), "",
         i18n.switch_line(lang, stem), "",
         T(f"由 `python harness/bench.py summary {fw.key} --date {date}` 从 `results/raw/{fw.key}/{date}/` 生成；"
           "方法与局限见 `spec/SPEC.md` §6。表里都是中位数。",
           f"Generated by `python harness/bench.py summary {fw.key} --date {date}` from `results/raw/{fw.key}/{date}/`; "
           "methods and limits are in `spec/SPEC.md` §6. All figures are medians."), ""]
    MiB = 2**20
    d = load("size")
    if d:
        r = d["result"]
        contents = ", ".join(D(c) for c in r["minimalDir"]["contents"])
        L += [T("## 分发体积", "## Distribution size"), "",
              T("| 目录 | 文件数 | 解压后 MiB | zip MiB |", "| Directory | Files | Unpacked MiB | zip MiB |"), "|---|---:|---:|---:|",
              f"| {T('部署助手默认目录（含可选插件）', 'Deployment tool default directory (with optional plugins)')} | {r['fullDir']['files']} | {r['fullDir']['bytes']/MiB:.1f} | {r['fullDir']['zipBytes']/MiB:.1f} |",
              f"| {T(f'精简目录（{contents}）', f'Minimal directory ({contents})')} | {r['minimalDir']['files']} | {r['minimalDir']['bytes']/MiB:.1f} | {r['minimalDir']['zipBytes']/MiB:.1f} |",
              ""]
        if r.get("installers"):
            L += [T("官方安装器 / 打包产物：", "Official installers / packaging output:"), ""] + [f"- `{i['file']}`{T('：', ': ')}{i['bytes']/MiB:.1f} MiB" for i in r["installers"]] + [""]
        runs = {D(k): D(v) for k, v in r["minimalDir"]["runs"].items()}
        L += [T("精简目录启动核对：", "Minimal directory launch check: ") + json.dumps(runs, ensure_ascii=False), ""]
    d = load("startup")
    if d:
        r = d["result"]
        m, m2 = r["median"], r["medianExcludingFirst"]
        L += [T("## 冷启动（文件缓存是热的）", "## Cold start (file cache warm)"), "",
              T(f"{r['rounds']} 轮；桌面画面{on_off(r['desktopDisplayed'])}合成。",
                f"{r['rounds']} rounds; the desktop {on_off(r['desktopDisplayed'])} being composited."), "",
              T("| 指标 | 中位数 ms | 去掉第 1 轮 ms |", "| Metric | Median ms | Without round 1 ms |"), "|---|---:|---:|",
              f"| {T('启动 → 窗口出现', 'Launch → window visible')} | {_fmt(m['windowMs'])} | {_fmt(m2['windowMs'])} |",
              f"| {T('启动 → 屏幕上出现首帧标记', 'Launch → first-frame marker on screen')} | {_fmt(m['firstFrameMs'])} | {_fmt(m2['firstFrameMs'])} |",
              f"| {T('启动 → 收到 BENCH ready', 'Launch → BENCH ready received')} | {_fmt(m['readyLineMs'])} | {_fmt(m2['readyLineMs'])} |",
              f"| {T('程序 main() → 内容建好（程序内计时）', 'Program main() → content built (in-process timing)')} | {_fmt(m['appMainToReadyMs'])} | — |"]
        for key, zh, en in (("launchToMainMs", "　其中 启动 → main()", "&emsp;of which launch → main()"),
                            ("appInitMs", "　其中 平台初始化", "&emsp;of which platform init"),
                            ("appWindowCreateMs", "　其中 创建窗口", "&emsp;of which window creation"),
                            ("appLoadPageMs", "　其中 载入页面", "&emsp;of which page load"),
                            ("appBuildContentMs", "　其中 建内容（数据、表格、日志预载）", "&emsp;of which content build (data, table, log preload)")):
            if m.get(key) is not None:
                L.append(f"| {T(zh, en)} | {_fmt(m[key])} | — |")
        if m.get("appReadyIpcMs") is not None:
            L.append(f"| {T('　另：页面「内容已建好」→ 宿主进程收到（IPC 投递延迟，已含在启动 → ready 行里，不在上面的程序内计时里）', '&emsp;also: page “content built” → host process receives it (IPC delivery delay; included in the launch → ready row, not in the in-process timing above)')} | {_fmt(m['appReadyIpcMs'])} | — |")
        L.append("")
    d = load("memory")
    if d:
        L += [T("## 内存（进程树合计）", "## Memory (process tree total)"), "",
              T("| 场景 | 私有提交 MiB | 工作集 MiB | 私有工作集 MiB | 进程数 |", "| Scenario | Private commit MiB | Working set MiB | Private working set MiB | Processes |"),
              "|---|---:|---:|---:|---:|"]
        dv = load("memory-virtual")
        for k, v in list(d["result"]["cases"].items()) + (list(dv["result"].get("cases", {}).items()) if dv else []):
            m = v["median"]
            L.append(f"| {D(k)} | {m['privateBytes']/MiB:.1f} | {m['workingSet']/MiB:.1f} | {m['privateWorkingSet']/MiB:.1f} | {m['processes']:g} |")
        L.append("")
    d = load("cpu")
    if d:
        L += [T("## CPU（进程树 30 s 内的 CPU 时间）", "## CPU (process tree CPU time over 30 s)"), "",
              T("| 场景 | CPU 秒 | 占一个逻辑核 % |", "| Scenario | CPU seconds | % of one logical core |"), "|---|---:|---:|"]
        for k, v in d["result"]["cases"].items():
            m = v["median"]
            L.append(f"| {D(k)} | {_fmt(m['cpuSeconds'], 3)} | {_fmt(m['percentOfOneCore'], 2)} |")
        L.append("")
        lc = ROOT / "results" / "reference" / "log_cost.json"
        if lc.exists():
            c = json.loads(lc.read_text(encoding="utf-8"))
            L += [T(f"对照（`results/reference/log_cost.json`，Chrome {c['chrome']} 无头，同一页面同一写法，{len(c['rounds'])} 轮中位数）："
                    f"逐行预载 1000 行 {_fmt(c['median']['preloadMs'], 0)} ms；到上限后每次追加 {_fmt(c['median']['perAppendMedianMs'], 1)} ms"
                    f"（p95 {_fmt(c['median']['perAppendP95Ms'], 1)} ms）。只含脚本与同步排版，不是 CPU 占用，不能与上表直接比。",
                    f"For comparison (`results/reference/log_cost.json`, headless Chrome {c['chrome']}, same page and same code, median of {len(c['rounds'])} rounds): "
                    f"preloading 1000 lines one by one takes {_fmt(c['median']['preloadMs'], 0)} ms; each append after the cap takes {_fmt(c['median']['perAppendMedianMs'], 1)} ms "
                    f"(p95 {_fmt(c['median']['perAppendP95Ms'], 1)} ms). This covers script and synchronous layout only, not CPU usage, and cannot be compared with the table above directly."), ""]
    d = load("update-cost")
    if d:
        r = d["result"]
        L += [T("## 更新 1000 格的整帧 CPU 代价（不依赖屏幕截图）", "## Whole-frame CPU cost of updating 1000 cells (no screen capture needed)"), "",
              T(f"{r['rounds']} 轮；方法见 `spec/SPEC.md` §6.10。", f"{r['rounds']} rounds; method in `spec/SPEC.md` §6.10."), "",
              T("| 写法 | 程序自报改 DOM ms | 更新前后进程树 CPU 秒（含随后的帧） |", "| Approach | DOM change reported by the program ms | Process tree CPU seconds around the update (including the frames after it) |"),
              "|---|---:|---:|"]
        for k, v in r["cases"].items():
            L.append(f"| {D(k)} | {_fmt(v['median']['updateWorkMs'], 2)} | {_fmt(v['median']['frameCpuSeconds'], 3)} |")
        L.append("")
    not_measured = lambda reason: T(f"没有测：{reason}", f"Not measured: {D(reason)}")  # noqa: E731
    d = load("table10k")
    if d:
        r = d["result"]
        L += [T("## 1 万行：VirtualList 池模式与普通 DOM", "## 10k rows: VirtualList pool mode and plain DOM"), ""]
        if "skipped" in r:
            L += [not_measured(r["skipped"]), ""]
        else:
            L += [T(f"{r['rounds']} 轮；桌面画面{on_off(r['desktopDisplayed'])}合成。仪表盘 1 万行，参数见各行。",
                    f"{r['rounds']} rounds; the desktop {on_off(r['desktopDisplayed'])} being composited. Dashboard with 10k rows; arguments on each row."), "",
                  T("| 写法 | 解析与建 DOM ms | 首次整页布局 ms | scrollHeight | 私有提交 MiB | 工作集 MiB | 私有工作集 MiB | 撞布局护栏的轮数 | 启动 → 首帧上屏 ms |",
                    "| Approach | Parse and build DOM ms | First full-page layout ms | scrollHeight | Private commit MiB | Working set MiB | Private working set MiB | Rounds hitting the layout guard | Launch → first frame on screen ms |"),
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for k, v in r["cases"].items():
                m = v["median"]
                label = f"{D(k)}（`{' '.join(v['args'])}`）" if lang == "zh" else f"{D(k)} (`{' '.join(v['args'])}`)"
                L.append(f"| {label} | {_fmt(m['appBuildContentMs'], 1)} | {_fmt(m['firstLayoutMs'], 1)} | "
                         f"{_fmt(m['scrollHeight'], 0)} | {_fmt(None if m['privateBytes'] is None else m['privateBytes']/MiB, 1)} | "
                         f"{_fmt(None if m['workingSet'] is None else m['workingSet']/MiB, 1)} | "
                         f"{_fmt(None if m['privateWorkingSet'] is None else m['privateWorkingSet']/MiB, 1)} | {v['guardHits']}/{r['rounds']} | {_fmt(m['firstFrameMs'], 1)} |")
            L.append("")
    eval_zh = getattr(fw, "eval_label", "") or "Rust 用 webview.eval 代替 Channel"
    eval_en = i18n.data_text(getattr(fw, "eval_label", ""), "en") if getattr(fw, "eval_label", "") else "Rust uses webview.eval instead of a Channel"
    for metric, title in (("update", T("原生代码更新 1000 个单元格", "Native code updates 1000 cells")),
                          ("update-full", T("附加：1000 行整表真实控件时的同样更新", "Extra: the same update with a full table of 1000 real controls")),
                          ("update-plain10k", T("附加：1 万行普通 DOM 时的同样更新", "Extra: the same update with 10k rows of plain DOM")),
                          ("update-virtual", T("附加：手写窗口化（只渲染视口内的行）时的同样更新", "Extra: the same update with hand-written windowing (only rows in the viewport are rendered)")),
                          ("update-eval", T("附加：更新路径对照（" + eval_zh + "，不是同一口径）", "Extra: update-path comparison (" + eval_en + "; not the same measure)"))):
        d = load(metric)
        if not d:
            continue
        r = d["result"]
        if "skipped" in r:
            L += [f"## {title}", "", not_measured(r["skipped"]), ""]
            continue
        m = r["median"]
        L += [f"## {title}", "",
              T(f"{r['variant']}，参数 `{' '.join(r['args'])}`；{r['rounds']} 个进程 × {r['perRound']} 次；"
                f"桌面画面{on_off(r['desktopDisplayed'])}合成（不在时只有程序内各段）。",
                f"{D(r['variant'])}, arguments `{' '.join(r['args'])}`; {r['rounds']} processes × {r['perRound']} times; "
                f"the desktop {on_off(r['desktopDisplayed'])} being composited (when it was not, only the in-process segments exist)."), "",
              T("| 段 | 中位数 ms |", "| Segment | Median ms |"), "|---|---:|",
              f"| {T('发命令 → 屏幕上看到更新标记（主指标）', 'Command sent → update marker seen on screen (main metric)')} | {_fmt(m['sendToVisibleMs'], 2)} |",
              f"| {T('发命令 → 程序后台线程收到', 'Command sent → received by the program background thread')} | {_fmt(m['sendToRecvMs'], 3)} |",
              f"| {T('收到 → UI 线程开始处理', 'Received → UI thread starts handling')} | {_fmt(m['recvToStartMs'], 3)} |",
              f"| {T('UI 线程改数据与界面', 'UI thread changes data and UI')} | {_fmt(m['updateWorkMs'], 3)} |",
              f"| {T('改完 → 屏幕上看到', 'Done → seen on screen')} | {_fmt(m['doneToVisibleMs'], 2)} |",
              f"| {T('发命令 → 改完（程序内）', 'Command sent → done (in process)')} | {_fmt(m['sendToDoneMs'], 3)} |", ""]
    for metric, title in (("scroll", T("表格滚动帧间隔", "Table scroll frame interval")),
                          ("scroll-plain10k", T("附加：1 万行普通 DOM 的表格滚动帧间隔", "Extra: table scroll frame interval with 10k rows of plain DOM")),
                          ("scroll-virtual", T("附加：手写窗口化的表格滚动帧间隔", "Extra: table scroll frame interval with hand-written windowing"))):
        d = load(metric)
        if not d:
            continue
        r = d["result"]
        L += [f"## {title}", ""]
        if "skipped" in r:
            L += [not_measured(r["skipped"]), ""]
        else:
            m = r["median"]
            L += [T("| p50 ms | p95 ms | p99 ms | 最长 ms | >25 ms 次数 | >50 ms 次数 | 截屏采样间隔 ms |",
                    "| p50 ms | p95 ms | p99 ms | Max ms | Count >25 ms | Count >50 ms | Capture sampling interval ms |"), "|---:|---:|---:|---:|---:|---:|---:|",
                  f"| {_fmt(m['p50'], 2)} | {_fmt(m['p95'], 2)} | {_fmt(m['p99'], 2)} | {_fmt(m['max'], 2)} | {_fmt(m['over25ms'])} | {_fmt(m['over50ms'])} | {_fmt(m['samplePeriodMs'], 2)} |", ""]
    for metric, title in (("fidelity", T("保真度（对 Chrome 参考）", "Fidelity (against the Chrome reference)")),
                          ("fidelity-plain10k", T("附加：1 万行普通 DOM 的保真度（仪表盘浅色）", "Extra: fidelity with 10k rows of plain DOM (dashboard, light)")),
                          ("fidelity-skin", T("附加：设置屏用基本元素按设计稿画控件的保真度（对照组，不是主实现）", "Extra: fidelity of the settings screen with controls drawn from basic elements to the design (control group, not the main implementation)"))):
        d = load(metric)
        if not d:
            continue
        r = d["result"]
        L += [f"## {title}", ""]
        if "skipped" in r:
            L += [not_measured(r["skipped"]), ""]
            continue
        L += [T(f"取图方式：{r['capture']}；参考：{r['chrome']}。", f"Capture: {D(r['capture'])}; reference: {D(r['chrome'])}."), "",
              T("| 用例 | 找到色块 | 边误差 ≤1 px | 最大边误差 px | 平均边误差 px | 与 Chrome 像素差 >32 的像素 % |",
                "| Case | Blocks found | Edge error ≤1 px | Max edge error px | Mean edge error px | % of pixels differing from Chrome by >32 |"), "|---|---:|---:|---:|---:|---:|"]
        for k, v in r["cases"].items():
            L.append(f"| {D(k)} | {v['found']}/{v['total']} | {v['within1px']} | {_fmt(v['maxEdgeError'])} | {_fmt(v['meanEdgeError'], 2)} | {_fmt(None if v['pixelDiffRatio'] is None else v['pixelDiffRatio'] * 100, 2)} |")
        L.append("")
        bad = [(k, e) for k, v in r["cases"].items() for e in v["elements"] if not e["measured"] or e["edgeError"] > 1]
        if bad:
            L += [T("边误差 > 1 px 或没找到的色块：", "Blocks with an edge error > 1 px or not found:"), ""]
            for k, e in bad:
                if lang == "zh":
                    L.append(f"- {k} / {e['key']}：参考 {e['reference']}，测得 {e['measured']}" + (f"，边误差 {e['edgeError']}" if e["measured"] else ""))
                else:
                    L.append(f"- {D(k)} / {D(e['key'])}: reference {e['reference']}, measured {e['measured']}" + (f", edge error {e['edgeError']}" if e["measured"] else ""))
            L.append("")
    # 数据来源：每项测量时桌面画面是否在合成（决定屏幕上的观测有没有），以及整项是否有重测
    rows = []
    for m in METRICS:
        d = load(m)
        if not d:
            continue
        r = d["result"]
        on = r.get("desktopDisplayed", d["environmentBefore"]["desktopDisplayed"] if "environmentBefore" in d else None)
        if "skipped" in r:
            note = T("跳过：" + r["skipped"], "skipped: " + D(r["skipped"]))
        else:
            note = T("屏幕截图口径", "screen capture") if r.get("capture") == "screen" else (T("DevTools 取图", "DevTools capture") if r.get("capture") else "")
        rows.append(f"| {m} | {T('是' if on else '否', 'yes' if on else 'no')} | {note} |")
    L += [T("## 数据来源：各项测量时桌面画面是否在合成", "## Data source: whether the desktop was being composited during each measurement"), "",
          T("远程桌面会话的桌面画面时开时关（`spec/SPEC.md` §6.9），不在合成时屏幕截图类观测（首帧上屏、更新上屏）为空，只有程序内各段。",
            "In a remote desktop session the desktop comes and goes (`spec/SPEC.md` §6.9); while it is not being composited, the screen-capture observations (first frame on screen, update on screen) are empty and only the in-process segments exist."), "",
          T("| 指标 | 开始时桌面在合成 | 备注 |", "| Metric | Desktop composited at start | Note |"), "|---|---|---|", *rows, ""]
    if lang == "zh":
        L = [i18n.zh_doc_refs(line) for line in L]
    return L


def cmd_summary(a) -> None:
    """results/<框架>-<日期>.md（英文）与 .zh-CN.md（中文）：同一批原始 JSON，两种语言。"""
    fw = frameworks.FRAMEWORKS[a.framework]
    paths = i18n.report_paths(ROOT / "results", f"{fw.key}-{a.date}")
    texts = {lang: "\n".join(_summary_lines(fw, a.date, lang)) for lang in i18n.LANGS}  # 先都生成，英文缺译文时一份都不写
    for lang, out in paths.items():
        out.write_bytes(texts[lang].encode("utf-8"))
        print(f"写入 {out.relative_to(ROOT)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    today = dt.date.today().isoformat()
    for name in ("fetch", "build", "check-data", "measure", "summary", "all"):
        p = sub.add_parser(name)
        p.add_argument("framework", choices=sorted(frameworks.FRAMEWORKS))
        p.add_argument("--date", default=today, help="结果目录名（默认今天）")
        if name in ("measure", "all"):
            p.add_argument("--metrics", default=",".join(METRICS))
            p.add_argument("--rounds", type=int, default=5)
            p.add_argument("--resume", action="store_true", help="已有完整结果的指标跳过（截屏类要样本都有上屏观测）")
            p.add_argument("--desktop-wait", type=float, default=600.0, help="截屏类指标开测前最多等桌面画面稳定合成多少秒（默认 600；累计上限 DESKTOP_BUDGET = 2400）")
            p.add_argument("--ime-mode", choices=("natural", "focused", "unfocused"), default="natural",
                           help="输入法条件（SPEC §6.3）：natural = 不干预；focused = 就绪后把被测窗口设为前台（取得焦点）；"
                                "unfocused = harness 占住并锁住前台，被测窗口抢不到焦点")
            p.add_argument("--no-desktop-ok", action="store_true",
                           help="桌面不在合成时，截屏类指标也照测（只有程序内各段，没有「屏幕上看到」的观测；结果里 desktopDisplayed=false）")
            p.add_argument("--capture", choices=("auto", "screen", "devtools"), default="auto",
                           help="保真度取图：screen = 屏幕截图（跨框架口径），devtools = 框架自带调试接口（后备），auto = 桌面不可用时用后备")
    sub.add_parser("reference")
    a = ap.parse_args()
    if a.cmd == "reference":
        raise SystemExit(subprocess.call([sys.executable, str(HERE / "reference_capture.py")]))
    fw = frameworks.FRAMEWORKS[a.framework]
    if a.cmd == "fetch":
        frameworks.fetch(fw)
    elif a.cmd == "build":
        frameworks.build(fw)
    elif a.cmd == "check-data":
        cmd_check_data(a)
    elif a.cmd == "measure":
        cmd_measure(a)
    elif a.cmd == "summary":
        cmd_summary(a)
    elif a.cmd == "all":
        frameworks.build(fw)
        cmd_check_data(a)
        cmd_measure(a)
        cmd_summary(a)


if __name__ == "__main__":
    main()
