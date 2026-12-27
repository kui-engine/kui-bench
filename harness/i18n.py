"""Bilingual output for generated reports.

Every report under results/ exists twice: `<name>.md` is English (the default GitHub shows),
`<name>.zh-CN.md` is Chinese. Both start with the title and a language switch line.

Recorded text inside the raw JSON (case names, variant names, skip reasons) was written in Chinese
during the runs and is never rewritten. `data_text(s, "en")` turns it into English through the table
below; recorded Chinese text without an entry stops the English report instead of leaking into it,
so add the translation here when a new case or variant appears.
"""
from __future__ import annotations

import re
from pathlib import Path

LANGS = ("en", "zh")
SUFFIX = {"en": ".md", "zh": ".zh-CN.md"}
CJK = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")


def report_paths(directory: Path, stem: str) -> dict[str, Path]:
    """{"en": <stem>.md, "zh": <stem>.zh-CN.md} in the given directory."""
    return {lang: directory / f"{stem}{SUFFIX[lang]}" for lang in LANGS}


def switch_line(lang: str, stem: str) -> str:
    """Language switch shown under the title; links point at the sibling file in the same directory."""
    if lang == "en":
        return f"English | [简体中文]({stem}{SUFFIX['zh']})"
    return f"[English]({stem}{SUFFIX['en']}) | 简体中文"


def tr(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


# Recorded Chinese text -> English. Keys are copied verbatim from results/raw/**.json and harness/frameworks.py.
DATA_EN = {
    # table and update case names
    "VirtualList 池模式 1 万行": "VirtualList pool mode, 10k rows",
    "普通 DOM 1 万行": "plain DOM, 10k rows",
    "普通 DOM 1 万行（主实现）": "plain DOM, 10k rows (main implementation)",
    "普通 DOM 1 万行（主实现，C++ DOM 接口）": "plain DOM, 10k rows (main implementation, C++ DOM API)",
    "普通 DOM 1000 行": "plain DOM, 1000 rows",
    "ListView 1 万行（主实现）": "ListView, 10k rows (main implementation)",
    "ListView.builder 1 万行（主实现）": "ListView.builder, 10k rows (main implementation)",
    "ListBox 虚拟化 1 万行（主实现）": "virtualized ListBox, 10k rows (main implementation)",
    "手写窗口化 1 万行": "hand-written windowing, 10k rows",
    "手写窗口化 1 万行（EvaluateScript）": "hand-written windowing, 10k rows (EvaluateScript)",
    "整表 Column + Repeater 1 万行": "full table, Column + Repeater, 10k rows",
    "整表 Column 1 万行": "full table, Column, 10k rows",
    "整表 Column 1000 行": "full table, Column, 1000 rows",
    "整表 ItemsControl 1 万行": "full table, ItemsControl, 10k rows",
    "整表 ItemsControl 1000 行": "full table, ItemsControl, 1000 rows",
    "整表 Repeater 1 万行": "full table, Repeater, 10k rows",
    "整表 Repeater 1000 行": "full table, Repeater, 1000 rows",
    "整表 for 1 万行": "full table, for, 10k rows",
    "整表 for 1000 行": "full table, for, 1000 rows",
    # variant names
    "主实现": "main implementation",
    "1 万行普通 DOM": "plain DOM, 10k rows",
    "1 万行手写窗口化": "hand-written windowing, 10k rows",
    "1000 行整表真实 DOM": "full table of 1000 real DOM rows",
    "设置屏用基本元素按设计稿画控件（对照组）": "settings screen with controls drawn from basic elements to the design (control group)",
    "更新路径对照：Dart 自己读 stdin（dart:io，不经平台通道）": "update-path comparison: Dart reads stdin itself (dart:io, no platform channel)",
    "更新路径对照：Go 用 window.ExecJS 直接执行脚本（不经事件系统）": "update-path comparison: Go runs the script directly with window.ExecJS (no event system)",
    "更新路径对照：Rust webview.eval（非 Channel）": "update-path comparison: Rust webview.eval (not a Channel)",
    "更新路径对照：View::EvaluateScript 调页面脚本 bench.update(seq)（不经 C++ DOM 接口）":
        "update-path comparison: View::EvaluateScript calls the page script bench.update(seq) (no C++ DOM API)",
    "更新路径对照：逐格 setData 式（每格一次 dataChanged，不批量；同样经 QueuedConnection 回 GUI 线程）":
        "update-path comparison: per-cell setData style (one dataChanged per cell, no batching; also back to the GUI thread through QueuedConnection)",
    # framework names (harness/frameworks.py AVALONIA_VARIANTS)
    "Avalonia（framework-dependent（要装 .NET 10 运行时））": "Avalonia (framework-dependent, needs the .NET 10 runtime installed)",
    "Avalonia（self-contained 单文件）": "Avalonia (self-contained, single file)",
    "Avalonia（self-contained 裁剪（PublishTrimmed））": "Avalonia (self-contained, trimmed with PublishTrimmed)",
    "Avalonia（NativeAOT）": "Avalonia (NativeAOT)",
    # skip reasons
    "没有手写窗口化对照组": "no hand-written windowing control group",
    "没有更新路径对照组": "no update-path control group",
    "没有设置屏皮肤对照组": "no settings-screen skin control group",
    "没有单独的 1 万行普通 DOM 对照组（主实现就是整表，或这个框架没登记）":
        "no separate 10k-row plain DOM control group (the main implementation already is the full table, or none is registered for this framework)",
    "这个框架的实现本身就是整表真实控件，主指标 update 已覆盖":
        "this framework's implementation already uses a full table of real controls; the main update metric covers it",
    "桌面画面没有在合成（远程桌面客户端最小化或锁屏），截屏测不了滚动帧":
        "the desktop was not being composited (remote desktop client minimized or screen locked), so scroll frames could not be captured",
}

DATA_EN_PATTERNS = [
    (re.compile(r"^桌面画面没有在合成（累计等了约 (\d+) s 仍不稳定）或测量中途掉线，多次都不完整$"),
     lambda m: f"the desktop was not being composited (still unstable after waiting about {m[1]} s in total) or the measurement dropped out; incomplete after several attempts"),
    (re.compile(r"^整个目录，去掉 (.*)（保留 (.*)）$"),
     lambda m: f"the whole directory without {m[1]} (keeping {'nothing' if m[2] == '无' else m[2]})"),
    (re.compile(r"^failed: 等不到 '(.*)'（退出码 (.*)）$"),
     lambda m: f"failed: no '{m[1]}' line (exit code {m[2]})"),
]


def data_text(text: str, lang: str) -> str:
    """Recorded text in the report language; raises for recorded Chinese text with no English entry."""
    if lang == "zh" or not isinstance(text, str) or not CJK.search(text):
        return text
    if text in DATA_EN:
        return DATA_EN[text]
    for pattern, render in DATA_EN_PATTERNS:
        m = pattern.match(text)
        if m:
            return render(m)
    raise SystemExit(f"no English for recorded text {text!r}: add it to harness/i18n.py DATA_EN")


# Docs that exist in both languages; Chinese text points at the Chinese copy.
ZH_DOC_REF = re.compile(r"(?<![\w/.:-])((?:spec|results|impl|assets/fonts)/[^\s`'\"()\[\]，。；、）]*?)(?<!\.zh-CN)\.md\b")


def zh_doc_refs(text: str) -> str:
    """In Chinese text, point references to bilingual docs (spec/, results/, impl/*/README, assets/fonts/) at their .zh-CN.md copies."""
    return ZH_DOC_REF.sub(r"\1.zh-CN.md", text)


# ---- Round-specific report scripts (screen_report.py, w19_compare_update.py, w20_report.py)
# They wrote the Chinese records of rounds 19 and 20. Their outputs now live in .zh-CN.md files; the English .md
# copies are translations made on 2026-12-27, so rerunning one of these scripts updates only the Chinese record.

def zh_record(lines: list[str], stem: str) -> str:
    """A Chinese record: the language switch line goes under the H1 title; doc references point at .zh-CN.md."""
    lines = list(lines)
    h1 = next(i for i, line in enumerate(lines) if line.startswith("# "))
    rest = lines[h1 + 1:]
    if rest and rest[0] == "":
        rest = rest[1:]
    return "\n".join(zh_doc_refs(line) for line in lines[:h1 + 1] + ["", switch_line("zh", stem), ""] + rest)


def write_zh_record(directory: Path, stem: str, lines: list[str]) -> Path:
    path = directory / f"{stem}{SUFFIX['zh']}"
    path.write_bytes((zh_record(lines, stem) + "\n").encode("utf-8"))  # the round scripts always added one newline
    return path


def insert_point(text: str) -> int:
    """Where a note block goes in an existing record: after the language switch line if there is one, else after the first line."""
    m = re.search(r"^\[English\]\([^)]*\) \| 简体中文\n", text, re.M)
    return m.end() if m else text.index("\n") + 1
