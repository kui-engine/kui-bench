"""Bilingual documents check: every Markdown document exists in English (X.md) and Chinese (X.zh-CN.md).

Checks, over the Markdown files git tracks (plus untracked ones that are not ignored):
1. pairs: each X.md has X.zh-CN.md and the other way round;
2. switch line: the first non-empty line after the H1 title is the language switch pointing at the sibling;
3. links: relative Markdown links `](path)` point at files that exist;
4. cross references: English text refers to English docs (no spec/ results/ impl/ assets/fonts/ ….zh-CN.md),
   Chinese text refers to Chinese docs (no plain ….md for those directories);
5. English text has no Chinese outside inline code and code blocks (quote Chinese UI text or recorded data in backticks).

    python tools/check_i18n.py          # exit 1 and list the problems if any
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))
import i18n  # noqa: E402

ZH = i18n.SUFFIX["zh"]
EN_TO_ZH_REF = re.compile(r"(?<![\w/.:-])(?:spec|results|impl|assets/fonts)/[^\s`'\"()\[\]，。；、）]*\.zh-CN\.md\b")
LINK = re.compile(r"\]\(([^)\s]+)\)")
FENCE = re.compile(r"^\s*```")
INLINE_CODE = re.compile(r"`[^`]*`")


def docs() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return sorted({ROOT / p for p in out if (ROOT / p).is_file()})


def prose(text: str):
    """(line number, line) outside code blocks, with inline code removed."""
    fenced = False
    for n, line in enumerate(text.split("\n"), 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield n, INLINE_CODE.sub("``", line)


def main() -> int:
    problems: list[str] = []
    files = docs()
    names = {p.relative_to(ROOT).as_posix() for p in files}
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        lang = "zh" if rel.endswith(ZH) else "en"
        stem = p.name[: -len(ZH)] if lang == "zh" else p.name[: -len(".md")]
        sibling = (p.parent / (stem + (".md" if lang == "zh" else ZH))).relative_to(ROOT).as_posix()
        if sibling not in names:
            problems.append(f"{rel}: missing the {'English' if lang == 'zh' else 'Chinese'} copy {sibling}")
        text = p.read_bytes().decode("utf-8")
        lines = text.split("\n")
        h1 = next((i for i, line in enumerate(lines) if line.startswith("# ")), None)
        if h1 is None:
            problems.append(f"{rel}: no H1 title")
        else:
            after = next((line for line in lines[h1 + 1:] if line.strip()), "")
            if after != i18n.switch_line(lang, stem):
                problems.append(f"{rel}: the line after the title should be {i18n.switch_line(lang, stem)!r}, found {after[:80]!r}")
        for n, line in enumerate(lines, 1):
            for target in LINK.findall(line):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                path = target.split("#", 1)[0]
                if path and not (p.parent / path).exists():
                    problems.append(f"{rel}:{n}: link target does not exist: {target}")
        if lang == "en":
            for n, line in enumerate(lines, 1):
                for m in EN_TO_ZH_REF.finditer(line):
                    problems.append(f"{rel}:{n}: English text refers to a Chinese doc: {m.group(0)}")
            for n, line in prose(text):
                if line == i18n.switch_line("en", stem):
                    continue
                if i18n.CJK.search(line):
                    problems.append(f"{rel}:{n}: Chinese outside code in English text: {line.strip()[:100]}")
        else:
            for n, line in enumerate(lines, 1):
                if i18n.zh_doc_refs(line) != line:
                    problems.append(f"{rel}:{n}: Chinese text refers to an English doc: {line.strip()[:100]}")
    for line in problems:
        print(line)
    print(f"{len(files)} documents, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
