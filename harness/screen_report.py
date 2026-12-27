"""第十九轮统一补测的总表：把 results/raw/<框架>/<date>/ 的截屏类指标与内存汇成 results/screen-remeasure-<date>.md。

    python harness/screen_report.py --date 2026-12-23-screen

输出都是中文记录（`.zh-CN.md`）：英文 `.md` 是 2026-12-27 的译文，重跑本脚本只更新中文（`harness/i18n.py`）。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import i18n

ROOT = Path(__file__).resolve().parent.parent
MiB = 2**20
ORDER = ["kui", "electron", "sciter", "tauri", "slint", "avalonia", "flutter", "wails", "ultralight", "qt"]
NAMES = {"kui": "KUI 3.62.1", "electron": "Electron 45.8.2", "sciter": "Sciter.JS v6.0.5.9", "tauri": "Tauri 2.13.1", "slint": "Slint 1.19.1",
         "avalonia": "Avalonia 12.2.2", "flutter": "Flutter 3.50.4", "wails": "Wails 3.1.0", "ultralight": "Ultralight 2.0.0-beta.3", "qt": "Qt 6.12.1",
         "avalonia-aot": "Avalonia 12.2.2（NativeAOT）"}


def load(fw: str, date: str, metric: str):
    p = ROOT / "results" / "raw" / fw / date / f"{metric}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def f(v, nd=1):
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "是" if v else "否"
    if isinstance(v, (int, float)):
        return f"{v:.{nd}f}"
    return str(v)


def res(fw, date, metric):
    d = load(fw, date, metric)
    return d["result"] if d else None


def screen_note(fw, date, metric) -> str | None:
    """没有数据时的原因（文件缺失 / 跳过 / 没有屏幕观测）。"""
    d = load(fw, date, metric)
    if d is None:
        return "没有测到（文件缺失）"
    r = d["result"]
    if "skipped" in r:
        return r["skipped"]
    return None


def missing_obs(fw, date, metric) -> tuple[int, int]:
    """(缺屏幕观测的样本数, 总样本数)：桌面画面中途掉线时个别样本没有上屏时刻 / 帧。"""
    r = res(fw, date, metric)
    if not r or "skipped" in r:
        return 0, 0
    sm = r.get("samples", [])
    if metric == "startup":
        bad = [x for x in sm if x.get("firstFrameMs") is None]
    elif metric.startswith("update"):
        bad = [x for x in sm if x.get("sendToVisibleMs") is None]
    elif metric.startswith("scroll"):
        bad = [x for x in sm if x.get("changedFrames", 0) < 5]
    elif metric == "table10k":
        sm = [x for c in r.get("cases", {}).values() for x in c["samples"]]
        bad = [x for x in sm if x.get("firstFrameMs") is None]
    else:
        return 0, 0
    return len(bad), len(sm)


def dag(fw, date, metric) -> str:
    """部分样本缺屏幕观测时的标记（中位数只取有观测的样本）。"""
    b, n = missing_obs(fw, date, metric)
    return f"†{n - b}/{n}" if b else ""


def med(fw, date, metric, key):
    r = res(fw, date, metric)
    if not r or "skipped" in r:
        return None
    return r.get("median", {}).get(key)


def latest_old(fw: str, date: str):
    """旧的内存数据目录：同框架里不带 -screen 的最近一个日期。"""
    base = ROOT / "results" / "raw" / fw
    cands = sorted(p.name for p in base.iterdir() if p.is_dir() and not p.name.endswith(("-screen", "-unfocused", "-desktop-off")) and (p / "memory.json").is_file())
    return cands[-1] if cands else None


def mem_cell(fw, date, metric, case):
    r = res(fw, date, metric)
    if not r or "skipped" in r:
        return None
    c = r.get("cases", {}).get(case)
    return c["median"]["privateBytes"] / MiB if c else None


def mem_main(fw: str, D: str, metric: str, case: str):
    """统一条件下的内存：两个目录（D 与 D-unfocused）里该场景的样本合并，原生程序取搜狗未载入的样本、Chromium 系（样本里搜狗一直载入）取全部，
    返回 (中位数 MiB, 样本数, 一直载入, 输入法载入后的中位数或 None, 载入样本数)；没有数据返回 None。"""
    import statistics
    ps = []
    for d in (D, D + "-unfocused"):
        r = res(fw, d, metric)
        if r and "skipped" not in r and case in r.get("cases", {}):
            ps += [x for x in r["cases"][case]["samples"] if "ime" in x]
    if not ps:
        return None
    unl = [x["privateBytes"] / MiB for x in ps if not x["ime"]["sogouLoaded"]]
    loa = [x["privateBytes"] / MiB for x in ps if x["ime"]["sogouLoaded"]]
    always = not unl
    return (statistics.median(loa if always else unl), len(loa) if always else len(unl), always, statistics.median(loa) if (loa and not always) else None, 0 if always else len(loa))


def ime_summary(fw, date, metric="memory"):
    """每个内存样本的输入法状态汇总：搜狗模块是否在进程里、被测窗口是否前台、进程树模块总数（中位数）。"""
    r = res(fw, date, metric)
    if not r or "skipped" in r:
        return None
    sam = [s for c in r["cases"].values() for s in c["samples"]]
    if not sam:
        return None
    sg = sum(1 for s in sam if s.get("ime", {}).get("sogouLoaded"))
    fg = sum(1 for s in sam if s.get("ime", {}).get("foreground", {}).get("isBench"))
    mods = sorted(s["ime"]["totalModules"] for s in sam if "ime" in s)
    return {"n": len(sam), "sogou": sg, "fg": fg, "modules": mods[len(mods) // 2] if mods else None}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    D = a.date
    DU = D + "-unfocused"
    out = Path(a.out) if a.out else ROOT / "results" / f"screen-remeasure-{D.replace('-screen', '')}.zh-CN.md"
    L = [f"# 统一补测：截屏类指标与统一输入法条件下的内存（`results/raw/<框架>/{D}/`）", "",
         "由 `python harness/screen_report.py --date " + D + "` 生成。各表都是 5 轮中位数（除注明外）；原始数据与每份 JSON 里的后台状态、输入法状态都在对应目录。", ""]

    # ---- 测量条件
    L += ["## 测量条件", "", "| 框架 | 开测前 VM 占 CPU（% 个逻辑核，原始状态） | 开测前系统 CPU % | 测完 VM 占 CPU | 桌面在合成（开测前 / 测完） |", "|---|---:|---:|---:|---|"]
    for fw in ORDER + ["avalonia-aot"]:
        p = ROOT / "results" / "raw" / fw / D / "background.json"
        if not p.is_file():
            continue
        b = json.loads(p.read_text(encoding="utf-8"))
        first, last = b[0], b[-1]
        L.append(f"| {NAMES[fw]} | {f(first.get('virtualBoxCpuPercentOfOneCore'), 0)}（{'、'.join(first.get('virtualBox') or ['没有'])}） | {f(first.get('cpuPercent'))} | "
                 f"{f(last.get('virtualBoxCpuPercentOfOneCore'), 0)} | {f(first.get('desktopDisplayed'))} / {f(last.get('desktopDisplayed'))} |")
    L.append("")

    # ---- 主指标
    L += ["## 截屏类主指标（主实现）", "",
          "| 框架 | 启动 → 窗口出现 ms | 启动 → 屏幕上首帧标记 ms | 更新 1000 格：发命令 → 屏幕上看到 ms | 滚动 p50 / p95 / p99 ms | 滚动 > 25 ms 次数 | 滚动帧数（40 格轮子） |",
          "|---|---:|---:|---:|---|---:|---:|"]
    for fw in ORDER:
        sc = res(fw, D, "scroll")
        sc_m = sc["median"] if sc and "skipped" not in sc else {}
        L.append(f"| {NAMES[fw]} | {f(med(fw, D, 'startup', 'windowMs'))} | {f(med(fw, D, 'startup', 'firstFrameMs'))}{dag(fw, D, 'startup')} | {f(med(fw, D, 'update', 'sendToVisibleMs'), 2)}{dag(fw, D, 'update')} | "
                 f"{f(sc_m.get('p50'), 2)} / {f(sc_m.get('p95'), 2)} / {f(sc_m.get('p99'), 2)}{dag(fw, D, 'scroll')} | {f(sc_m.get('over25ms'), 0)} | {f(sc_m.get('changedFrames'), 0)} |")
    L += ["", "† 后面是「有屏幕观测的样本数 / 总样本数」：桌面画面中途掉线，缺观测的样本没有上屏时刻，中位数只取有观测的；没有标记的项样本都完整（缺失不超过 10% 的在原始 JSON 里记数）。", ""]

    # ---- 保真度
    L += ["## 保真度（屏幕截图口径，主实现）", "",
          "| 框架 | 仪表盘浅 找到 / ≤1 px / 最大边误差 / 像素差 % | 设置浅 | 设置深 | 日志浅 |", "|---|---|---|---|---|"]
    for fw in ORDER:
        r = res(fw, D, "fidelity")
        cells = []
        for case in ("dashboard-light", "settings-light", "settings-dark", "log-light"):
            c = (r or {}).get("cases", {}).get(case) if r and "skipped" not in r else None
            cells.append(f"{c['found']}/{c['total']} / {c['within1px']} / {f(c['maxEdgeError'], 0)} / {f(None if c['pixelDiffRatio'] is None else c['pixelDiffRatio'] * 100, 2)}" if c else "—")
        cap = (r or {}).get("capture", "—")
        L.append(f"| {NAMES[fw]}（{cap}） | " + " | ".join(cells) + " |")
    L.append("")

    # ---- 对照组
    L += ["## 对照组与附加指标", "",
          "| 框架 | update-full 上屏 ms | update-plain10k 上屏 ms | scroll-plain10k p50 / p99 ms | update-virtual 上屏 ms | scroll-virtual p50 / p99 ms | update-eval 上屏 ms | table10k 首帧上屏 ms（主 / 对照） | 保真度 plain10k / skin |",
          "|---|---:|---:|---|---:|---|---:|---|---|"]
    for fw in ORDER:
        def sc2(m):
            r = res(fw, D, m)
            if not r or "skipped" in r:
                return "—"
            return f"{f(r['median'].get('p50'), 2)} / {f(r['median'].get('p99'), 2)}"
        t = res(fw, D, "table10k")
        if t and "skipped" not in t:
            cs = list(t["cases"].values())
            tcell = " / ".join(f(c["median"].get("firstFrameMs")) for c in cs)
        else:
            tcell = "—"

        def fid(m):
            r = res(fw, D, m)
            if not r or "skipped" in r:
                return "—"
            cs = r["cases"]
            return "；".join(f"{k}: {v['found']}/{v['total']}, ≤1px {v['within1px']}, {f(None if v['pixelDiffRatio'] is None else v['pixelDiffRatio'] * 100, 2)}%" for k, v in cs.items())
        L.append(f"| {NAMES[fw]} | {f(med(fw, D, 'update-full', 'sendToVisibleMs'), 2)}{dag(fw, D, 'update-full')} | {f(med(fw, D, 'update-plain10k', 'sendToVisibleMs'), 2)}{dag(fw, D, 'update-plain10k')} | {sc2('scroll-plain10k')} | "
                 f"{f(med(fw, D, 'update-virtual', 'sendToVisibleMs'), 2)}{dag(fw, D, 'update-virtual')} | {sc2('scroll-virtual')} | {f(med(fw, D, 'update-eval', 'sendToVisibleMs'), 2)}{dag(fw, D, 'update-eval')} | {tcell} | "
                 f"{fid('fidelity-plain10k')} / {fid('fidelity-skin')} |")
    L.append("")

    # ---- 没测到的
    L += ["## 没有数据的项与原因", ""]
    n_any = False
    for fw in ORDER:
        miss, why = [], {}
        for m in ("startup", "update", "update-full", "table10k", "update-plain10k", "scroll", "scroll-plain10k", "fidelity", "fidelity-plain10k", "fidelity-skin",
                  "update-virtual", "scroll-virtual", "update-eval"):
            n = screen_note(fw, D, m)
            if n:
                miss.append(m)
                why.setdefault(n.split("（")[0], []).append(m)
        if miss:
            n_any = True
            L.append(f"- {NAMES[fw]}：" + "；".join(f"{'、'.join('`%s`' % x for x in ms)} —— {w}" for w, ms in why.items()))
    L += ([] if n_any else ["无"]) + [""]

    # ---- 内存
    L += ["## 内存（统一输入法条件）", "",
          "**条件**：搜狗输入法的文本服务（`sogoupy.ime`、`sogoutsf.ime` 与约 23 个映射的词库 / 数据文件）在原生程序（KUI、Qt、Avalonia ……）里**第一次取得键盘焦点时**才载入，载入后私有提交多约 35～40 MiB；"
          "Chromium 系（Electron 主进程、WebView2 浏览器进程）创建窗口时就载入，与焦点无关，不改系统输入法设置就没法让它们不载入。"
          "所以**统一条件取「不取得焦点」**（harness 不把前台给被测窗口，原生程序里输入法未载入；Chromium 系照样载入，表里单独标出，是它们本身带的），"
          "用 `FocusHolder` 占住并锁住前台（`--ime-mode unfocused`），桌面不在合成时没有任何窗口取得前台，等价。每个样本都核对了进程树里有没有搜狗模块与被测窗口是否前台，"
          "**主列 = 样本里搜狗模块未载入的那些（原生程序）/ 全部样本（Chromium 系，一直载入）的中位数**；「输入法载入」列 = 同一框架里搜狗模块已载入的样本（取得过焦点，用户在场时系统的前台锁常让主动抢焦点失败，这些样本多是偶然取得的）。", "",
          "私有提交 MiB（进程树合计）。「旧值」是该框架此前一轮的 `memory.json`（输入法状态没有控制）。", "",
          "| 框架 | 场景 | 旧值 | **统一条件** | 样本数 | 输入法载入后 | 样本数 | 搜狗是否一直载入 |", "|---|---|---:|---:|---:|---:|---:|---|"]

    def pool(fw, metric, case):
        out = []
        for d in (D, DU):
            r = res(fw, d, metric)
            if r and "skipped" not in r and case in r.get("cases", {}):
                out += [x for x in r["cases"][case]["samples"] if "ime" in x]
        return out

    import statistics
    for fw in ORDER:
        old = latest_old(fw, D)
        for case, metric in (("idle (settings)", "memory"), ("dashboard 10k rows", "memory")):
            ps = pool(fw, metric, case)
            if not ps:
                L.append(f"| {NAMES[fw]} | {case} | {f(mem_cell(fw, old, 'memory', case)) if old else '—'}（{old}） | 没有测到 | 0 | — | 0 | — |")
                continue
            unl = [x["privateBytes"] / MiB for x in ps if not x["ime"]["sogouLoaded"]]
            loa = [x["privateBytes"] / MiB for x in ps if x["ime"]["sogouLoaded"]]
            always = not unl
            main = statistics.median(loa if always else unl)
            L.append(f"| {NAMES[fw]} | {case} | {f(mem_cell(fw, old, 'memory', case)) if old else '—'}（{old}） | **{main:.1f}** | {len(loa) if always else len(unl)} | "
                     f"{('—' if always else (f(statistics.median(loa)) if loa else '没有这样的样本'))} | {0 if always else len(loa)} | {'是（Chromium 系 / 一直载入）' if always else '否（取得焦点才载入）'} |")
        r = res(fw, D, "memory-virtual") or res(fw, DU, "memory-virtual")
        for d in (D, DU):
            r = res(fw, d, "memory-virtual")
            if r and "skipped" not in r:
                break
        else:
            r = None
        if r:
            for case in r["cases"]:
                ps = pool(fw, "memory-virtual", case)
                unl = [x["privateBytes"] / MiB for x in ps if not x["ime"]["sogouLoaded"]]
                loa = [x["privateBytes"] / MiB for x in ps if x["ime"]["sogouLoaded"]]
                always = not unl
                main = statistics.median(loa if always else unl)
                L.append(f"| {NAMES[fw]} | {case} | {f(mem_cell(fw, old, 'memory-virtual', case)) if old else '—'} | **{main:.1f}** | {len(loa) if always else len(unl)} | "
                         f"{('—' if always else (f(statistics.median(loa)) if loa else '没有这样的样本'))} | {0 if always else len(loa)} | {'是' if always else '否'} |")
    L.append("")
    L += ["### 进程树各进程的模块数与输入法模块（统一条件下第 1 个样本）", "",
          "| 框架 | 进程 | 模块数 | 搜狗 DLL | 搜狗映射文件 | 微软输入法 / TSF DLL |", "|---|---|---:|---:|---:|---:|"]
    for fw in ORDER:
        for d in (DU, D):
            r = res(fw, d, "memory")
            if r and "skipped" not in r:
                break
        else:
            continue
        s0 = next(iter(r["cases"].values()))["samples"][0].get("ime", {})
        for p in s0.get("processes", []):
            L.append(f"| {NAMES[fw]} | {p['name']} | {p['modules']} | {p['sogouModules']} | {p['sogouMappedFiles']} | {p['msImeModules']} |")
    L.append("")
    out.write_bytes(i18n.zh_record(L, out.name.removesuffix(i18n.SUFFIX['zh'])).encode("utf-8"))
    print(f"写入 {out}")


if __name__ == "__main__":
    main()
