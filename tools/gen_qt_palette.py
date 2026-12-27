"""由 reference/bench.css 的 :root 与 :root[data-theme="dark"] 一次性生成 impl/qt/qml/Pal.qml（QML 单例，浅 / 深两套；字段名 = 变量名的小驼峰）。

用法：python tools/gen_qt_palette.py [--check]   （--check 只核对仓库里的文件与现生成的一致）
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / "reference" / "bench.css"
OUT = ROOT / "impl" / "qt" / "qml" / "Pal.qml"


def parse() -> tuple[dict, dict]:
    text = CSS.read_text(encoding="utf-8")
    light = re.search(r"^:root\s*\{(.*?)^\}", text, re.S | re.M).group(1)
    dark = re.search(r'^:root\[data-theme="dark"\]\s*\{(.*?)^\}', text, re.S | re.M).group(1)
    pick = lambda s: dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", s))
    return pick(light), pick(dark)


def camel(name: str) -> str:
    p = name.split("-")
    return p[0] + "".join(x[:1].upper() + x[1:] for x in p[1:])


def build() -> str:
    light, dark = parse()
    lines = [
        "// 设计稿调色板（单例名 Pal：Palette 与 QtQuick 自带的 Palette 类型重名）：由 tools/gen_qt_palette.py 从 reference/bench.css 生成（:root 浅色、:root[data-theme=\"dark\"] 深色），不要手改。",
        "// 字段名 = 变量名的小驼峰；深色里没有重写的变量沿用浅色值。",
        "pragma Singleton",
        "import QtQuick",
        "",
        "QtObject {",
        "    readonly property bool dark: Bench.dark",
    ]
    for k, v in light.items():
        d = dark.get(k, v)
        if d == v:
            lines.append(f'    readonly property color {camel(k)}: "{v}"')
        else:
            lines.append(f'    readonly property color {camel(k)}: dark ? "{d}" : "{v}"')
    lines.append("}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    s = build()
    if "--check" in sys.argv:
        if OUT.read_bytes().decode("utf-8") != s:
            raise SystemExit("impl/qt/qml/Pal.qml 与现生成的不一致")
        print("ok")
    else:
        OUT.write_bytes(s.encode("utf-8"))
        print(f"写出 {OUT}（{s.count('readonly property color')} 个颜色）")
