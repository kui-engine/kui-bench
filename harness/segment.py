"""截图色块分割：在搜索区域里找某个纯色的像素，取它们的外接矩形。

每个关键元素的底色在 spec/design.json 里登记，且在它附近互不相同；所以「这个颜色的像素的外接矩形」
就是这个元素露出来的色块。附近文字的抗锯齿边缘会碰巧出现同色像素（例如深色字压在白底上，边缘的过渡色里
有一档正好是浅灰蓝），它们都是 1～2 px 粗的细线：先用 3×3 开运算去掉粗不到 3 px 的结构，再取面积至少
MIN_AREA 的连通块的并集外接矩形。圆角与圆形的最外一圈是抗锯齿过渡色，不算进色块（同一方法量 Chrome 与
被测框架，这一偏差两边相同）。
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

MIN_AREA = 16
OPEN = 2


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.int16)


def hex_rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def search_region(block: list[float], margin: int, width: int, height: int) -> tuple[int, int, int, int]:
    x, y, w, h = block
    return (max(0, int(x) - margin), max(0, int(y) - margin),
            min(width, int(x + w) + margin), min(height, int(y + h) + margin))


def edges(rect: list[float]) -> list[float]:
    x, y, w, h = rect
    return [x, y, x + w, y + h]


def edge_error(a: list[float], b: list[float]) -> float:
    """两个矩形四条边的最大偏差（px）。"""
    return max(abs(p - q) for p, q in zip(edges(a), edges(b)))


def segment(img: np.ndarray, color: str | list[str], region: tuple[int, int, int, int], tol: int) -> dict | None:
    """返回 {"rect": [x, y, w, h], "pixels": n}；找不到返回 None。color 可以是几个颜色（取并集，例如开关的轨道 + 圆钮）。"""
    x0, y0, x1, y1 = region
    sub = img[y0:y1, x0:x1]
    mask = np.zeros(sub.shape[:2], dtype=bool)
    for c in ([color] if isinstance(color, str) else color):
        target = np.array(hex_rgb(c), dtype=np.int16)
        mask |= np.all(np.abs(sub - target) <= tol, axis=2)
    if not mask.any():
        return None
    opened = ndimage.binary_opening(mask, structure=np.ones((OPEN, OPEN), dtype=bool))
    labels, count = ndimage.label(opened)
    if count == 0:
        return None
    sizes = ndimage.sum(opened, labels, index=np.arange(1, count + 1))
    keep = np.isin(labels, np.arange(1, count + 1)[sizes >= MIN_AREA])
    if not keep.any():
        return None
    rows = np.where(keep.any(axis=1))[0]
    cols = np.where(keep.any(axis=0))[0]
    return {"rect": [int(x0 + cols[0]), int(y0 + rows[0]), int(cols[-1] - cols[0] + 1), int(rows[-1] - rows[0] + 1)],
            "pixels": int(keep.sum())}


def pixel(img: np.ndarray, x: int, y: int) -> str:
    r, g, b = (int(v) for v in img[y, x])
    return f"#{r:02X}{g:02X}{b:02X}"


def color_close(a: str, b: str, tol: int) -> bool:
    return all(abs(p - q) <= tol for p, q in zip(hex_rgb(a), hex_rgb(b)))
