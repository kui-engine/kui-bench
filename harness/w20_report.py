"""第二十轮（W20）过夜补测的总表与各对照文件的 W20 块（只从原始 JSON 生成，不手写数字）。

    python harness/w20_report.py --date 2026-12-24-screen --prev 2026-12-23-screen

- results/screen-remeasure-2026-12-24.md：10 家截屏类指标与对照组总表。每个数字出自哪一夜：本夜（W20）测到且完整的用本夜数字，
  本夜没有的退回 W19（2026-12-23-screen），表里标「（W19）」；内存表引用 W19 的结果，不重测。
- results/<框架>-<date>.md：该框架本夜数字（含来源标注）。
- results/compare-kui-3.62.1-vs-*.md：在 W19 块之前插入（或更新）W20 块（标记 <!-- W20 --> … <!-- /W20 -->）。
- 各框架旧汇总文件开头补一句指向 W20 的说明。

输出都是中文记录（`.zh-CN.md`）：英文 `.md` 是 2026-12-27 的译文，重跑本脚本只更新中文（`harness/i18n.py`）。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bench  # noqa: E402
import screen_report as sr  # noqa: E402
import w19_compare_update as w19  # noqa: E402
import i18n  # noqa: E402

ROOT = sr.ROOT
BEGIN, END = "<!-- W20 -->", "<!-- /W20 -->"
ORDER = sr.ORDER
NAMES = sr.NAMES
D20 = D19 = None  # main() 里设置
# 控制台会话里原生 WGL OpenGL 窗口屏幕上是白的（KUI 默认 GPU、Slint 默认 femtovg），这两家只能测软件渲染变体，目录带后缀并在表里标注
SUFFIX = {"kui": "-cpu", "slint": "-sw", "sciter": "-raster"}
VARIANT = {"kui": "〔CPU 光栅变体〕", "slint": "〔软件渲染变体〕", "sciter": "〔skia-raster 变体〕"}
W19TAG = "〔W19 远程 66 Hz〕"


def d20(fw: str) -> str:
    return D20 + SUFFIX.get(fw, "")


# Qt：默认配置（D3D11）在控制台里首帧之后屏幕画面不再更新，startup / fidelity / table10k 用默认配置，update / scroll 类改测软件渲染变体（-sw）
QT_SW_TAG = "〔软件渲染变体〕"


def candidates(fw: str) -> list[tuple[str, str]]:
    """(目录, 标签)，按优先顺序。"""
    if fw == "qt":
        return [(D20, ""), (D20 + "-sw", QT_SW_TAG)]
    return [(d20(fw), VARIANT.get(fw, ""))]


def valid(fw: str, date: str, metric: str) -> bool:
    d = sr.load(fw, date, metric)
    if d is None:
        return False
    r = d["result"]
    if "skipped" in r:
        # 对照组不适用（没有这个对照）算有答案；桌面没等到的 skipped 不算
        return "桌面画面" not in r["skipped"] and "测量中途" not in r["skipped"]
    if metric in bench.SCREEN_METRICS:
        return bench.screen_problem(metric, r) is None
    return True


def pick(fw: str, metric: str) -> tuple[str | None, str | None]:
    """(采用的目录日期, 标签)：本夜完整用本夜，否则 W19 完整用 W19（标 W19），都没有则 (None, None)。"""
    for d, tag in candidates(fw):
        if valid(fw, d, metric):
            return d, tag
    if valid(fw, D19, metric):
        return D19, W19TAG
    return None, None


def res(fw, metric):
    d, _ = pick(fw, metric)
    return (sr.res(fw, d, metric), d) if d else (None, None)


BLANK_NOTE = {"flutter": "控制台下屏幕上是白的，本轮不测"}


def note_missing(fw: str, metric: str) -> str:
    """没有任何有效数据时的原因。"""
    if fw in BLANK_NOTE:
        return BLANK_NOTE[fw]
    for D in [c[0] for c in candidates(fw)] + [D19]:
        d = sr.load(fw, D, metric)
        if d and "skipped" in d["result"]:
            sk = d["result"]["skipped"]
            return "多次尝试样本都缺屏幕观测或变化帧数不足（不是桌面掉线：时间线里桌面一直在合成，见 measure.log）" if "桌面画面" in sk else sk.split("（")[0][:40]
    if sr.load(fw, d20(fw), metric) is None and sr.load(fw, D19, metric) is None:
        return "两夜都没有测到"
    return "数据不完整（桌面中途掉线 / 缺屏幕观测）"


def not_app(fw, metric) -> str | None:
    """没有对应对照组（skipped 且不是桌面原因）时的说明。"""
    for D in (d20(fw), D19):
        d = sr.load(fw, D, metric)
        if d and "skipped" in d["result"] and valid(fw, D, metric):
            return d["result"]["skipped"]
    return None


def medv(fw, metric, key, nd=1):
    r, d = res(fw, metric)
    if r is None:
        return f"—（{note_missing(fw, metric)}）"
    if "skipped" in r:
        return f"—（{r['skipped'].split('（')[0][:30]}）"
    v = r.get("median", {}).get(key)
    tag = pick(fw, metric)[1]
    return (sr.f(v, nd) + sr.dag(fw, d, metric) + tag) if v is not None else "—"


def scrollv(fw, metric):
    r, d = res(fw, metric)
    if r is None:
        return f"—（{note_missing(fw, metric)}）"
    if "skipped" in r:
        return "—（" + r["skipped"].split("（")[0][:30] + "）"
    m = r["median"]
    return f"{sr.f(m.get('p50'), 2)} / {sr.f(m.get('p95'), 2)} / {sr.f(m.get('p99'), 2)}；>25 ms {sr.f(m.get('over25ms'), 0)} 次{sr.dag(fw, d, metric)}{pick(fw, metric)[1]}"


def fidv(fw, metric="fidelity", cases=None):
    r, d = res(fw, metric)
    if r is None:
        # 本夜 / W19 屏幕截图口径都没有：退回任一夜的 DevTools 取图（标明）
        for D in (d20(fw), D19):
            x = sr.load(fw, D, metric)
            if x and "skipped" not in x["result"] and x["result"].get("capture") != "screen":
                return fidtxt(x["result"], "（取图：" + x["result"]["capture"] + "，不是屏幕截图口径；" + ("W20 控制台" if D == d20(fw) else "W19 远程") + "）")
        return f"—（{note_missing(fw, metric)}）"
    if "skipped" in r:
        return "—（" + r["skipped"].split("（")[0][:30] + "）"
    return fidtxt(r, pick(fw, metric)[1])


def fidtxt(r, tag):
    out = []
    for case, c in r["cases"].items():
        out.append(f"{case.replace('-light', '浅').replace('-dark', '深').replace('dashboard', '仪表盘').replace('settings', '设置').replace('log', '日志')} "
                   f"{c['found']}/{c['total']}，≤1 px {c['within1px']}，最大边误差 {sr.f(c['maxEdgeError'], 0)}，像素差 {sr.f(None if c['pixelDiffRatio'] is None else c['pixelDiffRatio'] * 100, 2)}%")
    return "；".join(out) + tag


def t10k(fw):
    r, d = res(fw, "table10k")
    if r is None:
        return f"—（{note_missing(fw, 'table10k')}）"
    if "skipped" in r:
        return "—（" + r["skipped"].split("（")[0][:30] + "）"
    return " / ".join(f"{sr.f(c['median'].get('firstFrameMs'))}（{sr.f((c['median'].get('privateBytes') or 0) / sr.MiB)} MiB）" for c in r["cases"].values()) + pick(fw, "table10k")[1]


def cells(fw: str) -> dict:
    return {
        "启动 → 窗口出现（ms）": medv(fw, "startup", "windowMs"),
        "启动 → 屏幕上出现首帧标记（ms）": medv(fw, "startup", "firstFrameMs"),
        "更新 1000 格：发命令 → 屏幕上看到（ms）": medv(fw, "update", "sendToVisibleMs", 2),
        "表格滚动帧间隔 p50 / p95 / p99（ms）": scrollv(fw, "scroll"),
        "保真度（屏幕截图口径）": fidv(fw, "fidelity"),
        "更新 1000 格：整表 1000 行真实控件（ms）": medv(fw, "update-full", "sendToVisibleMs", 2),
        "更新 1000 格：1 万行普通 DOM / 整表（ms）": medv(fw, "update-plain10k", "sendToVisibleMs", 2),
        "1 万行整表滚动 p50 / p95 / p99（ms）": scrollv(fw, "scroll-plain10k"),
        "保真度：1 万行整表（仪表盘浅）": fidv(fw, "fidelity-plain10k"),
        "保真度：设置屏皮肤对照组": fidv(fw, "fidelity-skin"),
        "更新 1000 格：手写窗口化（ms）": medv(fw, "update-virtual", "sendToVisibleMs", 2),
        "手写窗口化滚动 p50 / p95 / p99（ms）": scrollv(fw, "scroll-virtual"),
        "更新 1000 格：更新路径对照（ms）": medv(fw, "update-eval", "sendToVisibleMs", 2),
        "table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照": t10k(fw),
    }


def mem_cells(fw: str) -> dict:
    """内存取 W19（统一输入法条件）的结果，不重测。"""
    def mem(case):
        m = sr.mem_main(fw, D19, "memory", case)
        if not m:
            return "—（没有测到）"
        med_, n, always, loaded, nl = m
        return f"{med_:.1f}（{n} 个样本；" + ("Chromium 系，搜狗一直载入" if always else "搜狗未载入") + "；W19）"
    return {"内存：设置屏（私有提交 MiB），统一条件": mem("idle (settings)"), "内存：仪表盘 1 万行（私有提交 MiB），统一条件": mem("dashboard 10k rows")}


# ------------------------------ 时间线与条件 ------------------------------

def timeline() -> dict:
    p = ROOT / "results" / "raw" / "_w20" / "timeline-console.jsonl"
    recs = []
    if p.is_file():
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                recs.append(json.loads(ln))
    samples = [r for r in recs if "desktopOn" in r]
    notes = [r for r in recs if "note" in r]
    tasks = [r for r in recs if "task" in r and "exitCode" in r]

    def t(r):
        return dt.datetime.strptime(r["time"], "%Y-%m-%dT%H:%M:%S")
    on_min = elig_min = total_min = 0.0
    segs = []   # 桌面在合成的连续区间（本地时间）
    cur = None
    for a, b in zip(samples, samples[1:]):
        dtm = (t(b) - t(a)).total_seconds() / 60
        if dtm > 10:   # 调度停过（08:50～11:06 调度器按旧截止时间退出，期间会话切回过远程）：断开区间，间隔不计
            if cur is not None:
                segs.append((cur, t(a)))
                cur = None
            continue
        total_min += dtm
        if a["desktopOn"]:
            on_min += dtm
            if a["idleSeconds"] >= 180:
                elig_min += dtm
        if a["desktopOn"] and cur is None:
            cur = t(a)
        if not a["desktopOn"] and cur is not None:
            segs.append((cur, t(a)))
            cur = None
    if cur is not None and samples:
        segs.append((cur, t(samples[-1])))
    idle_segs = []
    cur = None
    prev = None
    for a in samples:
        if prev is not None and (t(a) - t(prev)).total_seconds() > 600 and cur is not None:
            idle_segs.append((cur, t(prev)))
            cur = None
        if a["idleSeconds"] >= 180 and cur is None:
            cur = t(a)
        if a["idleSeconds"] < 180 and cur is not None:
            idle_segs.append((cur, t(a)))
            cur = None
        prev = a
    if cur is not None and samples:
        idle_segs.append((cur, t(samples[-1])))
    return {"samples": samples, "notes": notes, "tasks": tasks, "onMin": on_min, "eligMin": elig_min, "totalMin": total_min, "onSegs": segs, "idleSegs": idle_segs,
            "start": t(samples[0]) if samples else None, "end": t(samples[-1]) if samples else None}


def fmt_segs(segs, limit=40):
    out = [f"{a:%H:%M}–{b:%H:%M}（{(b - a).total_seconds() / 60:.0f} 分）" for a, b in segs if (b - a).total_seconds() >= 60]
    if len(out) > limit:
        out = out[:limit] + [f"…共 {len(out)} 段"]
    return "、".join(out) if out else "没有"


def conditions_table() -> list[str]:
    L = ["| 框架 | 开测前 VM 占 CPU（% 个逻辑核） | 开测前系统 CPU % | 开测时用户空闲秒数 | 测量中用户输入次数 | 测完 VM 占 CPU | 桌面在合成（开测前 / 测完） |", "|---|---:|---:|---:|---:|---:|---|"]
    for fw in ORDER + ["avalonia-aot"]:
        p = ROOT / "results" / "raw" / fw / d20(fw) / "background.json"
        if not p.is_file():
            continue
        b = json.loads(p.read_text(encoding="utf-8"))
        starts = [x for x in b if "startIdleSeconds" in x]
        ends = [x for x in b if "userInputDuringTask" in x]
        if not starts:
            continue
        idle = [x["startIdleSeconds"] for x in starts]
        inputs = sum(x["userInputDuringTask"] for x in ends)
        L.append(f"| {NAMES[fw]} | {sr.f(starts[0].get('virtualBoxCpuPercentOfOneCore'), 0)}（{'、'.join(starts[0].get('virtualBox') or ['没有'])}） | {sr.f(starts[0].get('cpuPercent'))} | "
                 f"{min(idle):.0f}～{max(idle):.0f}（{len(idle)} 个任务） | {inputs} | {sr.f(ends[-1].get('virtualBoxCpuPercentOfOneCore') if ends else None, 0)} | "
                 f"{sr.f(starts[0].get('desktopDisplayed'))} / {sr.f(ends[-1].get('desktopDisplayed') if ends else None)} |")
    return L


def change_table() -> list[str]:
    """同一框架在 W19（远程会话，Remote Display Adapter 66 Hz）与 W20（控制台，GTX 1650 约 74 Hz）下的主指标，只列两夜都有完整数据的框架。
    KUI 与 Slint 两夜的渲染后端不同（W19 默认 GPU / W20 软件渲染变体），不列、也不用这张表换算它们的数字。"""
    rows = [("窗口出现 ms", "startup", "windowMs", 1), ("首帧上屏 ms", "startup", "firstFrameMs", 1), ("更新 1000 格上屏 ms", "update", "sendToVisibleMs", 2),
            ("滚动 p50 ms", "scroll", "p50", 2), ("滚动 p99 ms", "scroll", "p99", 2), ("滚动 > 25 ms 次数", "scroll", "over25ms", 0)]
    L = ["| 框架 | 指标 | W19 远程 66 Hz | W20 控制台 约 74 Hz | 变化 % |", "|---|---|---:|---:|---:|"]
    n = 0
    for fw in ORDER:
        if fw in SUFFIX:
            continue
        for label, m, k, nd in rows:
            if not (valid(fw, D19, m) and valid(fw, D20, m)):
                continue
            a_, b_ = sr.med(fw, D19, m, k), sr.med(fw, D20, m, k)
            if a_ is None or b_ is None:
                continue
            n += 1
            L.append(f"| {NAMES[fw]} | {label} | {sr.f(a_, nd)} | {sr.f(b_, nd)} | {(b_ - a_) / a_ * 100:+.1f} |" if a_ else f"| {NAMES[fw]} | {label} | {sr.f(a_, nd)} | {sr.f(b_, nd)} | — |")
    return L if n else ["两夜都有完整数据的框架还没有。"]


def build_summary() -> str:
    tl = timeline()
    day = D20
    L = [f"# 过夜补测：截屏类指标（W20，控制台 / 本机显卡条件，2026-12-24）", "",
         "本文件由 `python harness/w20_report.py --date " + D20 + " --prev " + D19 + "` 生成。"
         f"**每个数字出自哪一夜、哪个条件**：W20（本轮，会话切到控制台、本机显卡）测到且完整的用 W20 数字，目录 `results/raw/<框架>/{D20}/`（KUI、Slint、Sciter 及 Qt 的 update / scroll 类因下文原因用变体目录"
         f"`{D20}-cpu/`、`{D20}-sw/`（Slint、Qt）、`{D20}-raster/`，格子里标〔变体〕）；本轮没有而 W19（远程会话 66 Hz，`results/raw/<框架>/{D19}/`，总表 `results/screen-remeasure-{D19.replace('-screen', '')}.md`）有的"
         f"用 W19 数字并在格子里标「{W19TAG}」，**两种条件的数字不可直接比**。5 轮中位数。内存不重测，引用 W19 在统一输入法条件下的结果（表末）。", ""]
    # ---- 条件
    L += ["## 测量条件", "",
          "- **两种条件，不混在同一列里比**：W19 = 远程桌面会话，显示适配器 Microsoft Remote Display Adapter，2560 × 1440 / 66 Hz；W20 = 用户同意后，主会话用 `tscon <会话号> /dest:console` 把会话切到本机控制台"
          "，桌面改由 NVIDIA GeForce GTX 1650 输出，2560 × 1440，系统报告 75 Hz（主会话实测约 74 Hz），DPI 100%（`results/raw/<框架>/" + D20 + "/machine.json`、"
          "`results/raw/_w20/timeline-console.jsonl` 首条记录）。**以控制台为准**，远程只作补充。",
          "- **控制台会话里一部分框架的默认渲染路径屏幕上不可用**（W20 逐个核对，`harness/overnight.py` 开测前的可见性探测 `visible-probe.json` 与 `results/raw/kui/2026-12-24-console-gpu-blank/diagnosis.json`）："
          "KUI 默认 GPU 后端（Skia / WGL OpenGL）与 Slint 默认的 femtovg（WGL OpenGL）窗口屏幕上是**纯白**（GDI、`PrintWindow`、Windows Graphics Capture 三种取图都白；KUI 自己的 DevTools 截图有内容）；"
          "Flutter（Impeller / ANGLE）同样纯白且 Release 不能换渲染器；Qt 默认（D3D11；D3D12、basic 渲染循环同样）**首帧之后屏幕画面不再更新**（update 缺观测、scroll 0 帧变化，窗口移动也不刷新）；"
          "Sciter 默认（ANGLE D3D11 + Skia）屏幕上是**黑白乱块**。能正常取图的：Avalonia、Electron、Tauri、Wails、Ultralight。"
          "处理：KUI 测 `KUI_FORCE_CPU=1`（KUI 的正式开关）的 CPU 光栅变体，Slint 测 `SLINT_BACKEND=winit-software`，Sciter 测 `--sciter-gfx skia-raster`，Qt 的 update / scroll 类测 `QT_QUICK_BACKEND=software`"
          "（startup / fidelity / table10k 首帧类仍是默认配置，首帧能读到），表里用〔…变体〕标明，**不是默认配置，不能与别家的默认配置数字、也不能与 W19 的默认配置数字直接比**；Flutter 没有变体，本轮不测。"
          "这是 tscon 切出来的会话，不是在本机直接登录的会话，是否环境问题待在真实本机登录下复现（已作为 KUI 的已知问题登记）。",
          "- **开测条件**：截屏类任务只在同时满足两条时开跑：① 桌面在合成（连续 4 次、间隔 5 s 都读得出屏幕像素，且屏幕读得到非黑画面）；② 用户不在场（`GetLastInputInfo` 显示至少 180 s 没有键盘、鼠标输入）。"
          "测量中途用户回来了，当前任务照常跑完，之后等用户再次空闲满 3 分钟。调度器 `harness/overnight.py`（W20 新增）。",
          "- **开测前探测**：用户离开后桌面能否连续合成至少 10 分钟——" + probe_text(tl),
          "- 置顶与输入法条件与 W19 的截屏类任务一致：`set_topmost`（`SWP_NOACTIVATE`，只置顶不抢焦点）；`--ime-mode natural`（不干预前台，样本里记输入法状态）。",
          "- **会话历史**：01:45 主会话切到控制台；01:47 起用户空闲，探测通过后 01:58 开测；08:50 调度器按当时的截止时间退出；其后用户用远程桌面连回来过，会话回到远程（66 Hz，Microsoft Remote Display Adapter），"
          "**这段时间没有测任何任务**；11:03 主会话切回控制台（同一块 GTX 1650，2560 × 1440，75 Hz），11:06 续测，11:48 收尾。调度器停着的时间段不在下面的时间线里。",
          "- 远程阶段（切换前，01:14～01:45）：调度器已启动但从未满足开测条件（桌面不在合成，随后用户在场），**没有测任何任务**；时间线 `results/raw/_w20/timeline-remote.jsonl`。",
          (f"- 控制台阶段时间线（本地时间；`results/raw/_w20/timeline-console.jsonl`）：从 {tl['start']:%m-%d %H:%M} 到 {tl['end']:%m-%d %H:%M}，共约 {tl['totalMin']:.0f} 分钟；"
           f"桌面在合成累计约 {tl['onMin']:.0f} 分钟，其中用户空闲 ≥ 3 分钟（可开测）的约 {tl['eligMin']:.0f} 分钟。") if tl["start"] else "- 时间线：没有记录。",
          ("- 桌面在合成的区间（≥ 1 分钟的）：" + fmt_segs(tl["onSegs"])) if tl["start"] else "",
          ("- 用户空闲 ≥ 3 分钟的区间（≥ 1 分钟的）：" + fmt_segs(tl["idleSegs"])) if tl["start"] else "",
          "- 原始 JSON 里的时间已是本地时间（W19 的 `+0000` 问题是调度进程的 `TZ` 环境变量，本轮启动时去掉了）。", ""]
    L += conditions_table() + [""]
    # ---- 远程 → 控制台
    L += ["## 同一框架：远程 66 Hz（W19）→ 控制台约 74 Hz（W20）的变化", "",
          "只列两夜都有完整数据、且两夜渲染配置相同的框架（KUI、Slint、Sciter 两夜配置不同，Qt、Flutter、Wails 等 W19 没有屏幕数据，都不在表里）。这是**条件差**（显示适配器、刷新率、合成路径都不同），用来说明「只有远程数字」的项该怎么看；**不要用它换算 KUI / Slint 的数字**。", ""] + change_table() + [""]
    # ---- 主指标
    L += ["## 截屏类主指标（主实现）", "",
          "| 框架 | 启动 → 窗口出现 ms | 启动 → 屏幕上首帧标记 ms | 更新 1000 格：发命令 → 屏幕上看到 ms | 滚动 p50 / p95 / p99 ms；>25 ms 次数 |", "|---|---:|---:|---:|---|"]
    for fw in ORDER:
        L.append(f"| {NAMES[fw]} | {medv(fw, 'startup', 'windowMs')} | {medv(fw, 'startup', 'firstFrameMs')} | {medv(fw, 'update', 'sendToVisibleMs', 2)} | {scrollv(fw, 'scroll')} |")
    p = ROOT / "results" / "raw" / "avalonia-aot" / D20 / "startup.json"
    if p.is_file() and valid("avalonia-aot", D20, "startup"):
        L.append(f"| {NAMES['avalonia-aot']}（变体，只测 startup） | {medv('avalonia-aot', 'startup', 'windowMs') if False else sr.f(sr.med('avalonia-aot', D20, 'startup', 'windowMs'))} | {sr.f(sr.med('avalonia-aot', D20, 'startup', 'firstFrameMs'))}{sr.dag('avalonia-aot', D20, 'startup')} | — | — |")
    L += ["", "† 后面是「有屏幕观测的样本数 / 总样本数」；〔…变体〕= 不是默认配置的渲染变体（见测量条件）；〔W19 远程 66 Hz〕= 本轮没有完整数据、用 W19 的数字。", ""]
    L += ["## 默认配置的屏幕数字（控制台下取不到的，只有 W19 远程 66 Hz）", "",
          "KUI、Slint、Sciter、Qt 的默认渲染路径在控制台屏幕上不可用（见测量条件），它们**默认配置**的屏幕类数字只有 W19 的远程数字（Slint 与 Flutter 两夜都没有）。上表里这几家是变体数字，两张表不能混着比。", "",
          "| 框架 | 启动 → 窗口出现 ms | 启动 → 屏幕上首帧标记 ms | 更新 1000 格上屏 ms | 滚动 p50 / p95 / p99 ms；>25 ms 次数 |", "|---|---:|---:|---:|---|"]
    for fw in ("kui", "sciter"):
        sc = sr.res(fw, D19, "scroll")
        sm = sc["median"] if sc and "skipped" not in sc else {}
        L.append(f"| {NAMES[fw]}（默认配置，W19 远程 66 Hz，`results/raw/{fw}/{D19}/`） | {sr.f(sr.med(fw, D19, 'startup', 'windowMs'))} | {sr.f(sr.med(fw, D19, 'startup', 'firstFrameMs'))} | "
                 f"{sr.f(sr.med(fw, D19, 'update', 'sendToVisibleMs'), 2)} | {sr.f(sm.get('p50'), 2)} / {sr.f(sm.get('p95'), 2)} / {sr.f(sm.get('p99'), 2)}；>25 ms {sr.f(sm.get('over25ms'), 0)} 次 |")
    L.append("")
    L += ["## 保真度（屏幕截图口径，主实现）", "", "| 框架 | 保真度（找到 / ≤1 px / 最大边误差 / 与 Chrome 像素差 %） |", "|---|---|"]
    for fw in ORDER:
        L.append(f"| {NAMES[fw]} | {fidv(fw, 'fidelity')} |")
    L.append("")
    # ---- 对照组
    L += ["## 对照组与附加指标", "", "| 框架 | 指标 | 值 |", "|---|---|---|"]
    keys = ["更新 1000 格：整表 1000 行真实控件（ms）", "更新 1000 格：1 万行普通 DOM / 整表（ms）", "1 万行整表滚动 p50 / p95 / p99（ms）", "保真度：1 万行整表（仪表盘浅）",
            "保真度：设置屏皮肤对照组", "更新 1000 格：手写窗口化（ms）", "手写窗口化滚动 p50 / p95 / p99（ms）", "更新 1000 格：更新路径对照（ms）",
            "table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照"]
    for fw in ORDER:
        c = cells(fw)
        for k in keys:
            v = c[k]
            if v.startswith("—（") and ("没有设置屏" in v or "没有手写" in v or "没有更新路径" in v or "没有单独的 1 万行" in v or "这个框架的实现本身" in v or "没有这个对照" in v):
                continue   # 不适用的对照组不进表，原因在下一节
            L.append(f"| {NAMES[fw]} | {k} | {v} |")
    L.append("")
    # ---- 没有数据
    L += ["## 没有数据的项与原因", ""]
    anyone = False
    for fw in ORDER:
        miss = []
        for m in ("startup", "update", "scroll", "fidelity", "update-full", "table10k", "update-plain10k", "scroll-plain10k", "fidelity-plain10k", "fidelity-skin",
                  "update-virtual", "scroll-virtual", "update-eval"):
            d, _ = pick(fw, m)
            if d is None:
                miss.append(f"`{m}`（{note_missing(fw, m)}）")
            else:
                r = sr.res(fw, d, m)
                if "skipped" in r and m not in ("startup", "update", "scroll", "fidelity"):
                    pass
        if miss:
            anyone = True
            L.append(f"- {NAMES[fw]}：" + "、".join(miss))
    L += ([] if anyone else ["无（适用的项都测到了）"]) + [""]
    L += ["不适用的对照组（这个框架没有对应的对照实现）在上表里不列；各框架登记了哪些对照组见 `harness/frameworks.py`。", ""]
    # ---- 内存
    L += ["## 内存（引用 W19，统一输入法条件，不重测）", "", "| 框架 | 设置屏（私有提交 MiB） | 仪表盘 1 万行（私有提交 MiB） |", "|---|---|---|"]
    for fw in ORDER:
        mc = mem_cells(fw)
        v = list(mc.values())
        L.append(f"| {NAMES[fw]} | {v[0]} | {v[1]} |")
    L.append("")
    return "\n".join(L)


def probe_text(tl) -> str:
    for r in tl["notes"]:
        pass
    ns = [r["note"] for r in tl["notes"] if r["note"].startswith("探测")]
    if not ns:
        return "没有记录（调度器未跑到探测，或没有出现空闲且桌面在合成的时段）。"
    return "；".join(f"{r['time'][11:16]} {r['note']}" for r in tl["notes"] if r["note"].startswith("探测"))


# ------------------------------ 各文件 ------------------------------

def patch(path: Path, blk: str, before_marker: str | None = None) -> None:
    blk = i18n.zh_doc_refs(blk)
    s = path.read_text(encoding="utf-8")
    if BEGIN in s:
        s = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", lambda m: blk, s, flags=re.S)
    elif before_marker and before_marker in s:
        i = s.index(before_marker)
        s = s[:i] + blk + "\n" + s[i:]
    else:
        i = i18n.insert_point(s)
        s = s[:i] + "\n" + blk + s[i:].lstrip("\n")
    path.write_bytes(s.encode("utf-8"))


def compare_block(comp: str) -> str:
    a, b = cells("kui"), cells(comp)
    rows = ["| 指标 | KUI 3.62.1 | " + NAMES[comp] + " |", "|---|---|---|"]
    for k in a:
        if a[k].startswith("—（") and b[k].startswith("—（") and ("没有" in a[k] and "没有" in b[k]):
            continue
        rows.append(f"| {k} | {a[k]} | {b[k]} |")
    return "\n".join([
        BEGIN,
        "## 第二十轮过夜补测更新（2026-12-24）：控制台 / 本机显卡条件下的截屏类指标",
        "",
        f"W20 在用户不在场（`GetLastInputInfo` ≥ 3 分钟无输入）、会话切到本机控制台（GTX 1650，约 74 Hz）后补测截屏类指标（含对照组），5 轮中位数；数据在 `results/raw/{comp}/{d20(comp)}/` 与 "
        f"`results/raw/kui/{d20('kui')}/`。**KUI 这一列是 `KUI_FORCE_CPU=1` 的 CPU 光栅变体，不是默认配置**：控制台会话里 KUI 默认的 GPU(OpenGL) 窗口屏幕上是白的（诊断见 "
        "`results/raw/kui/2026-12-24-console-gpu-blank/`；Slint 的 WGL OpenGL 默认渲染器同样，所以 Slint 一列若出现是软件渲染变体），KUI 默认 GPU 路径的屏幕数字只有 W19 远程数字（标「" + W19TAG + "」）。"
        f"本轮没有完整数据的项退回 W19（`{D19}`，远程 66 Hz），两种条件的数字不可直接比。总表、测量条件、桌面合成时间线见 `results/screen-remeasure-{D20}.md`。"
        "下面 W19 块与更早的表原位保留，与本节不一致时以本节为准（注意本节 KUI 是 CPU 变体）。内存不重测，沿用 W19 块。",
        "",
        *rows,
        "",
        END,
        "",
    ])


def fw_summary(fw: str) -> None:
    c = cells(fw)
    day = D20
    L = [f"# {NAMES[fw]} 过夜补测汇总（W20，{day}）", "",
         f"由 `python harness/w20_report.py --date {D20} --prev {D19}` 从 `results/raw/{fw}/{d20(fw)}/` 生成{('（' + VARIANT[fw][1:-1] + '）') if fw in VARIANT else ''}；本轮没有完整数据的项退回 W19（`results/raw/{fw}/{D19}/`），"
         f"格子里标「（W19 远程 66 Hz）」。方法与条件见 `spec/SPEC.md` §6.9 与 `results/screen-remeasure-{day}.md`。内存不重测，见 `results/{fw}-{D19}.md`。", "",
         "| 指标 | 值 |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in c.items()]
    L += ["", "「—（…）」= 这一项没有数据，括号里是原因；† 后面是「有屏幕观测的样本数 / 总样本数」。"]
    i18n.write_zh_record(ROOT / "results", f"{fw}-{D20}", L)


def main() -> None:
    global D20, D19
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--prev", required=True)
    a = ap.parse_args()
    D20, D19 = a.date, a.prev
    day = D20
    out = i18n.write_zh_record(ROOT / "results", f"screen-remeasure-{day}", build_summary().split("\n"))
    print("写入", out.relative_to(ROOT).as_posix())
    for fw in ORDER:
        fw_summary(fw)
    for comp, tail in w19.PAIRS.items():
        hits = sorted((ROOT / "results").glob(f"compare-kui-3.62.1-vs-{tail}.zh-CN.md"))
        if hits:
            patch(hits[0], compare_block(comp), before_marker=w19.BEGIN)
            print("更新", hits[0].name)
    for fw, name in w19.OLD_SUMMARY.items():
        p = ROOT / "results" / name
        if p.is_file():
            note = "\n".join([BEGIN, f"> 第二十轮（2026-12-24）起：本文件里的**截屏类指标**已在用户不在场、控制台（本机显卡）会话下过夜补测，新数字见 `results/{fw}-{D20}.md`"
                              f"（原始数据 `results/raw/{fw}/{d20(fw)}/`；会话已切到本机控制台，KUI / Slint 是 CPU / 软件渲染变体），总表见 `results/screen-remeasure-{day}.md`；W19 的补测见 `results/{fw}-{D19}.md`。"
                              "本文件里的旧值保留原样，与新值不同时以新值为准。", END, ""])
            patch(p, note, before_marker=w19.BEGIN)
            print("更新", p.name)


if __name__ == "__main__":
    main()
