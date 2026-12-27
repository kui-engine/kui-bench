r"""Slint 官方预编译 CLI 工具（只用来做「能力项」实测：热重载、语法检查、无头截图、嵌入式 MCP），不进测量主构建。

来自 Slint 1.19.1 的 GitHub Release（2026-11-24），SHA-256 取自同一 Release 资产的 `digest` 字段（2026-12-23 核对）。
下载到 BENCH_SLINT_TOOLS（默认 `.cache/tools/slint`）并解压；网络要代理时设 BENCH_PROXY（与 fetch.py 相同）。二进制不进仓库。

    python harness/slint_tools.py            # 下载 + 核对 + 解压，打印两个可执行文件的路径与版本
"""
from __future__ import annotations

import os
import subprocess
import zipfile
from pathlib import Path

from fetch import TOOLS, download, sha256_file

TAG = "v1.19.1"
BASE = f"https://github.com/slint-ui/slint/releases/download/{TAG}"
PACKAGES = {
    "slint-viewer": ("slint-viewer-x86_64-pc-windows-msvc.zip", "3963bb1346c4717c5f77b2b23179691428534f281ccb0eae1446c7fdcd6f44ac"),
    "slint-lsp": ("slint-lsp-x86_64-pc-windows-msvc.zip", "7a70df2576e76b1e5335ae661763fc90af657d4e105f528f650a74ec7c1e93e0"),
}


def home() -> Path:
    return Path(os.environ.get("BENCH_SLINT_TOOLS", str(TOOLS / "slint")))


def ensure() -> dict[str, Path]:
    out = {}
    h = home()
    h.mkdir(parents=True, exist_ok=True)
    for tool, (name, sha) in PACKAGES.items():
        z = download(f"{BASE}/{name}", h / name, sha)
        d = h / tool
        exe = next(iter(d.rglob(f"{tool}.exe")), None) if d.exists() else None
        if exe is None:
            with zipfile.ZipFile(z) as zf:
                zf.extractall(d)
            exe = next(iter(d.rglob(f"{tool}.exe")))
        out[tool] = exe
    return out


if __name__ == "__main__":
    for tool, exe in ensure().items():
        r = subprocess.run([str(exe), "--version"], capture_output=True, text=True)
        print(tool, exe, (r.stdout or r.stderr).strip(), sha256_file(exe)[:16])
