"""下载与校验：所有第三方文件（字体源文件、KUI SDK 包、竞品 SDK）都经这里取，放进被忽略的 .cache/。

下载用系统自带的 curl（Windows 10 起在 C:\\Windows\\System32\\curl.exe），断点续传（-C -），下完核对 SHA-256；
网络要代理时设环境变量 BENCH_PROXY（例如 http://127.0.0.1:7897），只作用于 curl 这一条命令。
没有 curl 时退回 Python 的 urllib（不能续传）。
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
DOWNLOADS = CACHE / "downloads"
# 竞品工具链的默认安装位置；各模块的 BENCH_*_HOME 等环境变量可以把它们改到别处（例如空间大的数据盘）
TOOLS = CACHE / "tools"


def bench_tmp() -> str:
    """构建子进程用的 TEMP / TMP：环境变量 BENCH_TMP，默认 .cache/tmp（不存在就建）。"""
    tmp = Path(os.environ.get("BENCH_TMP", str(CACHE / "tmp")))
    tmp.mkdir(parents=True, exist_ok=True)
    return str(tmp)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path, sha256: str | None, retries: int = 5) -> Path:
    """把 url 下载到 dest（已存在且哈希对就直接用），返回 dest。哈希不对时删掉重下。"""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and sha256 and sha256_file(dest) == sha256:
        return dest
    part = dest.with_name(dest.name + ".part")
    curl = shutil.which("curl.exe") or shutil.which("curl")
    proxy = os.environ.get("BENCH_PROXY")
    last = None
    for _ in range(retries):
        if curl:
            cmd = [curl, "-L", "--fail", "-sS", "-C", "-", "--retry", "3", "-o", str(part), url]
            if proxy:
                cmd[1:1] = ["-x", proxy]
            r = subprocess.run(cmd)
            last = f"curl 退出码 {r.returncode}"
            if r.returncode not in (0, 33):  # 33 = 服务器不支持续传，下面整个重下
                continue
            if r.returncode == 33:
                part.unlink(missing_ok=True)
                continue
        else:
            handlers = [urllib.request.ProxyHandler({"https": proxy, "http": proxy})] if proxy else []
            with urllib.request.build_opener(*handlers).open(url, timeout=120) as resp, open(part, "wb") as f:
                shutil.copyfileobj(resp, f)
        if sha256 and sha256_file(part) != sha256:
            last = f"SHA-256 不符：{sha256_file(part)} != {sha256}"
            part.unlink(missing_ok=True)
            continue
        part.replace(dest)
        return dest
    raise SystemExit(f"下载失败：{url}（{last}）")


def copy_local(src: Path, dest: Path, sha256: str | None) -> Path:
    """从本机已有的文件（例如 KUI 仓库 dist/ 里与 GitHub 相同的包）取，核对哈希后复制进缓存。"""
    if sha256 and sha256_file(src) != sha256:
        raise SystemExit(f"{src} 的 SHA-256 与清单不符")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not (dest.is_file() and sha256 and sha256_file(dest) == sha256):
        shutil.copyfile(src, dest)
    return dest
