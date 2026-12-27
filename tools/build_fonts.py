"""生成 assets/fonts/ 里的两个字体文件（Bench Sans 常规 400 / 半粗 600）。

来源：google/fonts 仓库固定提交里的 Noto Sans SC 可变字体（SIL OFL 1.1）。做三件事：
1. 用 fontTools.varLib.instancer 取 wght=400、wght=600 两个静态实例（各框架对可变字体轴的支持不一，静态文件最稳）；
2. 子集化：可打印 ASCII + 页面与数据里出现的全部非 ASCII 字符（扫 reference/ 与 harness/benchdata.py）；
3. 改名为 Bench Sans（OFL 允许修改后再分发；保留字体名 "Source" 没有用到），避免框架误用系统里装的同名字体。

    python tools/build_fonts.py          # 需要 fontTools（requirements.txt 里有）

输出是确定的：同一个源文件 + 同一版 fontTools 得到逐字节相同的结果（assets/fonts/FONTS.md 与 FONTS.zh-CN.md 记了版本与哈希）。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))
from fetch import DOWNLOADS, download, sha256_file  # noqa: E402
import i18n  # noqa: E402

COMMIT = "a85815a42757630ce188fdad368c2dfc444d4773"
BASE = f"https://raw.githubusercontent.com/google/fonts/{COMMIT}/ofl/notosanssc/"
SOURCE = ("NotoSansSC%5Bwght%5D.ttf", "NotoSansSC[wght].ttf", "a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da")
LICENSE = ("OFL.txt", "NotoSansSC-OFL.txt", "1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9")
OUT = ROOT / "assets" / "fonts"
# 页面之外用到的字符：省略号、全角标点（规格允许实现用到的提示文字）
EXTRA = "…·—：，。（）"


def charset() -> str:
    chars = {chr(c) for c in range(0x20, 0x7F)}
    for path in [*sorted((ROOT / "reference").glob("*.html")), *sorted((ROOT / "reference").glob("*.js")),
                 ROOT / "harness" / "benchdata.py"]:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".py":  # 只取字符串字面量里的字符，不收注释
            text = "".join(re.findall(r'"([^"\n]*)"', text))
        elif path.suffix == ".js":
            text = "".join(re.findall(r'"([^"\n]*)"', text))
        else:
            text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        chars.update(ch for ch in text if ord(ch) > 0x7E)
    chars.update(EXTRA)
    return "".join(sorted(chars))


def build(weight: int, style: str, chars: str, src: Path) -> Path:
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    from fontTools import subset

    font = TTFont(src)
    font = instancer.instantiateVariableFont(font, {"wght": weight}, updateFontNames=False)
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.glyph_names = False
    opts.drop_tables += ["STAT"]
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(font)

    name = font["name"]
    ps = f"BenchSans-{style}"
    family_legacy = "Bench Sans" if style == "Regular" else f"Bench Sans {style}"
    for rec in list(name.names):
        if rec.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25):
            name.removeNames(nameID=rec.nameID)
    values = {
        1: family_legacy,
        2: "Regular",
        3: f"kui-bench;{ps};Noto Sans SC {COMMIT[:10]}",
        4: f"Bench Sans {style}",
        6: ps,
        16: "Bench Sans",
        17: style,
    }
    for nid, val in values.items():
        name.setName(val, nid, 3, 1, 0x409)
    desc = ("Subset and renamed from Noto Sans SC (google/fonts " + COMMIT[:10] + ") for kui-bench; "
            "static instance wght=" + str(weight) + ". Licensed under the SIL Open Font License 1.1.")
    name.setName(desc, 10, 3, 1, 0x409)
    font["OS/2"].usWeightClass = weight
    if "fvar" in font:
        raise SystemExit("实例化后仍有 fvar")
    head = font["head"]
    head.created = head.modified = 0x00000000E0000000  # 固定时间戳，输出才确定
    out = OUT / f"{ps}.ttf"
    font.recalcTimestamp = False  # 否则 save() 把 head.modified 改成当前时间
    font.save(out)
    return out


def main() -> None:
    import fontTools

    src = download(BASE + SOURCE[0], DOWNLOADS / SOURCE[1], SOURCE[2])
    lic = download(BASE + LICENSE[0], DOWNLOADS / LICENSE[1], LICENSE[2])
    OUT.mkdir(parents=True, exist_ok=True)
    chars = charset()
    (OUT / "charset.txt").write_text(chars + "\n", encoding="utf-8", newline="\n")
    (OUT / "OFL.txt").write_bytes(lic.read_bytes())
    outs = [build(400, "Regular", chars, src), build(600, "SemiBold", chars, src)]
    rows = [f"| `{out.name}` | {w} | `{sha256_file(out)}` |" for out, w in zip(outs, (400, 600))]
    docs = {
        "zh": [
            "# 字体来源",
            "",
            i18n.switch_line("zh", "FONTS"),
            "",
            "`BenchSans-Regular.ttf` / `BenchSans-SemiBold.ttf` 由 `tools/build_fonts.py` 从 Noto Sans SC 生成（静态实例 + 子集 + 改名），许可证是 SIL Open Font License 1.1，原文见同目录 `OFL.txt`（上游原样）。",
            "",
            f"- 源文件：google/fonts `{COMMIT}` 的 `ofl/notosanssc/NotoSansSC[wght].ttf`，SHA-256 `{SOURCE[2]}`",
            f"- fontTools {fontTools.version}；字符集 `charset.txt`（{len(chars)} 个字符：可打印 ASCII + 页面与数据里的全部非 ASCII 字符）",
            "- 改名为 Bench Sans：保留字体名（Reserved Font Name）\"Source\" 没有用到；改名也让各框架不会误用系统里装的同名字体。",
            "",
            "| 文件 | 字重 | SHA-256 |",
            "|---|---:|---|",
            *rows,
        ],
        "en": [
            "# Font sources",
            "",
            i18n.switch_line("en", "FONTS"),
            "",
            "`BenchSans-Regular.ttf` / `BenchSans-SemiBold.ttf` are generated from Noto Sans SC by `tools/build_fonts.py` (static instance + subset + rename). The license is the SIL Open Font License 1.1; the full text is `OFL.txt` in the same directory (unchanged from upstream).",
            "",
            f"- Source file: `ofl/notosanssc/NotoSansSC[wght].ttf` at google/fonts `{COMMIT}`, SHA-256 `{SOURCE[2]}`",
            f"- fontTools {fontTools.version}; character set `charset.txt` ({len(chars)} characters: printable ASCII plus every non-ASCII character used in the pages and the data)",
            "- Renamed to Bench Sans: the Reserved Font Name \"Source\" is not used; the new name also keeps the frameworks from picking up a system font of the same name by mistake.",
            "",
            "| File | Weight | SHA-256 |",
            "|---|---:|---|",
            *rows,
        ],
    }
    for lang, path in i18n.report_paths(OUT, "FONTS").items():  # FONTS.md（英文）与 FONTS.zh-CN.md（中文）
        path.write_text("\n".join(docs[lang]) + "\n", encoding="utf-8", newline="\n")
    for out in outs:
        print(out, out.stat().st_size, sha256_file(out))


if __name__ == "__main__":
    main()
