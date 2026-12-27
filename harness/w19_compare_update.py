"""第十九轮：把统一补测的数字写进各份对照文件与各框架汇总（只拷贝 / 生成，不手写数字）。

    python harness/w19_compare_update.py --date 2026-12-23-screen

- results/compare-kui-3.62.1-vs-<框架>.md：在第一行标题后插入（或更新）一个 W19 块（标记 <!-- W19 --> … <!-- /W19 -->），
  里面是 KUI 与该框架的截屏类指标与内存（取自 results/raw/<框架>/<date>/），旧表保留原位。
- results/<框架>-<旧日期>.md：在标题后插入一句说明（标记同上），指向补测的汇总。

输出都是中文记录（`.zh-CN.md`）：英文 `.md` 是 2026-12-27 的译文，重跑本脚本只更新中文（`harness/i18n.py`）。
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import i18n
import screen_report as sr

ROOT = sr.ROOT
PAIRS = {"electron": "electron-45.8.2", "sciter": "sciter-*", "tauri": "tauri-2.13.1", "slint": "slint-1.19.1", "avalonia": "avalonia-12.2.2",
         "flutter": "flutter-3.50.4", "wails": "wails-3.1.0", "ultralight": "ultralight-2.0.0-beta.3", "qt": "qt-6.12.1"}
OLD_SUMMARY = {"kui": "kui-2026-12-22.zh-CN.md", "electron": "electron-2026-12-22.zh-CN.md", "sciter": "sciter-2026-12-22.zh-CN.md", "tauri": "tauri-2026-12-22.zh-CN.md",
               "slint": "slint-2026-12-23.zh-CN.md", "avalonia": "avalonia-2026-12-23.zh-CN.md", "flutter": "flutter-2026-12-23.zh-CN.md", "wails": "wails-2026-12-23.zh-CN.md",
               "ultralight": "ultralight-2026-12-23.zh-CN.md", "qt": "qt-2026-12-23.zh-CN.md"}
BEGIN, END = "<!-- W19 -->", "<!-- /W19 -->"


def cells(fw: str, D: str, DU: str) -> dict:
    """一个框架的截屏类指标与内存，每项是字符串（没有数据写原因）。"""
    def val(metric, key, nd=1):
        n = sr.screen_note(fw, D, metric)
        if n:
            return f"—（{'没有测到' if n.startswith('没有测到') else n.split('（')[0][:24]}）"
        v = sr.med(fw, D, metric, key)
        return (sr.f(v, nd) + sr.dag(fw, D, metric)) if v is not None else "—"

    def scroll(metric):
        n = sr.screen_note(fw, D, metric)
        if n:
            return "—（" + n.split("（")[0][:24] + "）"
        r = sr.res(fw, D, metric)["median"]
        return f"{sr.f(r.get('p50'), 2)} / {sr.f(r.get('p95'), 2)} / {sr.f(r.get('p99'), 2)}；>25 ms {sr.f(r.get('over25ms'), 0)} 次"

    def fid(metric="fidelity"):
        n = sr.screen_note(fw, D, metric)
        if n:
            return "—（" + n.split("（")[0][:24] + "）"
        r = sr.res(fw, D, metric)
        out = []
        for case, c in r["cases"].items():
            out.append(f"{case.replace('-light', '浅').replace('-dark', '深').replace('dashboard', '仪表盘').replace('settings', '设置').replace('log', '日志')} "
                       f"{c['found']}/{c['total']}，≤1 px {c['within1px']}，像素差 {sr.f(None if c['pixelDiffRatio'] is None else c['pixelDiffRatio'] * 100, 2)}%")
        return "；".join(out) + ("" if r.get("capture") == "screen" else f"（取图：{r.get('capture')}）")

    def t10k():
        n = sr.screen_note(fw, D, "table10k")
        if n:
            return "—（" + n.split("（")[0][:24] + "）"
        r = sr.res(fw, D, "table10k")["cases"]
        return " / ".join(f"{sr.f(c['median'].get('firstFrameMs'))}（{sr.f((c['median'].get('privateBytes') or 0) / sr.MiB)} MiB）" for c in r.values())

    def mem(case):
        m = sr.mem_main(fw, D, "memory", case)
        if not m:
            return "—（没有测到）"
        med_, n, always, loaded, nl = m
        txt = f"{med_:.1f}（{n} 个样本；" + ("Chromium 系，搜狗一直载入" if always else "搜狗未载入") + "）"
        if loaded is not None:
            txt += f"；偶然取得焦点、搜狗载入的 {nl} 个样本 {loaded:.1f}"
        return txt

    return {
        "启动 → 窗口出现（ms）": val("startup", "windowMs"),
        "启动 → 屏幕上出现首帧标记（ms）": val("startup", "firstFrameMs"),
        "更新 1000 格：发命令 → 屏幕上看到（ms）": val("update", "sendToVisibleMs", 2),
        "表格滚动帧间隔 p50 / p95 / p99（ms）": scroll("scroll"),
        "保真度（屏幕截图口径）": fid("fidelity"),
        "更新 1000 格，整表 1000 行真实控件 / 1 万行普通 DOM（ms）": val("update-full", "sendToVisibleMs", 2) + " / " + val("update-plain10k", "sendToVisibleMs", 2),
        "1 万行整表滚动帧间隔 p50 / p95 / p99（ms）": scroll("scroll-plain10k"),
        "table10k 启动 → 首帧上屏 ms（私有提交）：主 / 对照": t10k(),
        "内存：设置屏（私有提交 MiB），统一条件（被测窗口不取得焦点）": mem("idle (settings)"),
        "内存：仪表盘 1 万行（私有提交 MiB），统一条件": mem("dashboard 10k rows"),
    }


def block(comp: str, D: str, DU: str) -> str:
    a, b = cells("kui", D, DU), cells(comp, D, DU)
    old = sr.latest_old(comp, D)
    rows = ["| 指标 | KUI 3.62.1 | " + sr.NAMES[comp] + " |", "|---|---|---|"]
    for k in a:
        rows.append(f"| {k} | {a[k]} | {b[k]} |")
    return "\n".join([
        BEGIN,
        f"## 第十九轮统一补测更新（2026-12-23）：截屏类指标与内存以本节为准",
        "",
        f"两个框架的**截屏类指标**（启动上屏、更新上屏、滚动帧间隔、保真度，含对照组）与**内存**在第十九轮于同一时段统一重测：`set_topmost` 已修好（§6.9），5 轮中位数，"
        f"数据在 `results/raw/kui/{D}/` 与 `results/raw/{comp}/{D}/`，测量条件、输入法条件与没有数据的项见 `results/screen-remeasure-{D.replace('-screen', '')}.md`。"
        "**下面各表里这些指标的旧值（当时桌面不在合成而留空，或取自当时的测量）保留在原位，与本节不一致时以本节为准**；"
        f"内存在统一输入法条件下重测，旧值（{sr.latest_old('kui', D)} / {old}）见 git 历史与各框架旧汇总。体积、CPU、update-cost 等不依赖屏幕与输入法的指标没有重测，沿用下表。",
        "",
        *rows,
        "",
        END,
        "",
    ])


def patch(path: Path, blk: str) -> None:
    blk = i18n.zh_doc_refs(blk)
    s = path.read_text(encoding="utf-8")
    if BEGIN in s:
        s = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", lambda m: blk, s, flags=re.S)
    else:
        i = i18n.insert_point(s)
        s = s[:i] + "\n" + blk + s[i:].lstrip("\n")
    path.write_bytes(s.encode("utf-8"))


def summary_file(fw: str, D: str, DU: str) -> None:
    """results/<框架>-<date>.md：该框架第十九轮补测的全部数字（截屏类、内存与输入法状态），数据来源写明。"""
    c = cells(fw, D, DU)
    day = D.replace("-screen", "")
    L = [f"# {sr.NAMES[fw]} 第十九轮统一补测汇总（{day}）", "",
         f"由 `python harness/w19_compare_update.py --date {D}` 从 `results/raw/{fw}/{D}/`（截屏类、聚焦条件内存的尝试）与 `results/raw/{fw}/{DU}/`（统一条件 unfocused 内存）生成；"
         f"方法与局限见 `spec/SPEC.md` §6.3（输入法条件）、§6.9（本轮桌面的实际情况）。表里是 5 轮中位数。"
         f"体积、CPU、update-cost 等不依赖屏幕与输入法的指标没有重测，见 `results/{OLD_SUMMARY.get(fw, '')}`。"
         "内存已在统一输入法条件下重测，旧值见 git 历史与该文件；总表与测量条件见 `results/screen-remeasure-" + day + ".md`。", "",
         "| 指标 | 值 |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in c.items()]
    L += ["", "「—（…）」= 这一项没有数据，括号里是原因；† 后面是「有屏幕观测的样本数 / 总样本数」。"]
    out = i18n.write_zh_record(ROOT / "results", f"{fw}-{D}", L)
    print("写入", out.relative_to(ROOT).as_posix())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    D = a.date
    DU = D + "-unfocused"
    for comp, tail in PAIRS.items():
        p = ROOT / "results" / f"compare-kui-3.62.1-vs-{tail.split('-', 1)[1] if False else tail.replace(tail.split('-')[0] + '-', '', 1)}.md"
        hits = sorted((ROOT / "results").glob(f"compare-kui-3.62.1-vs-{tail}.zh-CN.md"))  # 条目里带通配符的（Sciter 的四段版本号会被泄露检查当成 IP）
        p = hits[0] if hits else None
        if p is not None and p.is_file():
            patch(p, block(comp, D, DU))
            print("更新", p.name)
    for fw in sr.ORDER:
        summary_file(fw, D, DU)
    for fw, name in OLD_SUMMARY.items():
        p = ROOT / "results" / name
        if not p.is_file():
            continue
        note = "\n".join([BEGIN, f"> 第十九轮（2026-12-23）起：本文件里的**截屏类指标**（上屏、滚动、保真度及对照组）与**内存**已在统一条件下重测，新数字见 "
                          f"`results/{fw}-{D}.md`（原始数据 `results/raw/{fw}/{D}/`），总表与测量条件见 `results/screen-remeasure-{D.replace('-screen', '')}.md`；"
                          "本文件里这些指标的旧值保留原样，与新值不同时以新值为准（旧内存值也可在 git 历史里找到）。体积、CPU 等没有重测。", END, ""])
        patch(p, note)
        print("更新", p.name)


if __name__ == "__main__":
    main()
