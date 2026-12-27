"""Sciter.JS SDK 的下载与校验（只登记下载地址与 SHA-256，SDK 的任何文件都不进本仓库）。

Sciter 官方没有单文件发行包：SDK 就是 GitLab 仓库 `sciter-engine/sciter-js-sdk` 的一个标签，二进制（sciter.dll 等）与源码在同一棵树里。
整仓库归档很大（含三个平台的全部二进制与示例，经本机代理实测约 50 KB/s），所以只取本轮要用的文件：

- `include/*`（C++ 头文件，BSD-3）、`demos/gsciter/`（官方 Win32 C++ 示例）、`build/windows/`（官方 vcxproj）、`premake5.lua`
- `bin/windows/x64/` 的 sciter.dll（引擎，走 EULA）、inspector.exe、usciter.exe（LiveReload）、scapp.exe、gsciter.exe
- `docs/md/` 全部 Markdown（读文档、核对 CSS 方言）、`samples.sciter/virtual-list/`、LICENSE、EULA、CHANGELOG

固定在标签 v6.0.5.9 的提交（见 TAG_COMMIT）；每个文件的 SHA-256 记在 `harness/sciter_sdk_manifest.json`，下载后逐个核对。
`python harness/sciter_sdk.py fetch` 取并核对（清单里只有编译、运行、许可需要的文件）；`pin` 首次取文件后写出清单（换版本时用）；
`docs` 另取文档与示例（读资料用，不进清单）。GitLab 对匿名请求限流（HTTP 429，Retry-After 3600，限流窗口被后续请求续期），
脚本发现 429 立即停止，不重试。

网络要代理时设环境变量 BENCH_PROXY（例如 http://127.0.0.1:7897）。
EULA 没写可以单独再分发 sciter.dll，所以仓库里只有本脚本与清单，没有任何二进制。
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
VERSION = "6.0.5.9"
TAG_COMMIT = "d1e8836aa612f99a5084d57507963c79e3b02f63"   # GitLab 标签 v6.0.5.9 指向的提交（2026-12-22 查得）
SDK_DIR = CACHE / "sdk" / f"sciter-js-sdk-{VERSION}"
MANIFEST = ROOT / "harness" / "sciter_sdk_manifest.json"
RAW = f"https://gitlab.com/sciter-engine/sciter-js-sdk/-/raw/{TAG_COMMIT}/"
API = "https://gitlab.com/api/v4/projects/sciter-engine%2Fsciter-js-sdk/repository/tree"

# 要取的文件：正则（匹配仓库内相对路径）
WANT = [
    r"^include/[^/]+$",
    r"^demos/gsciter/.+",
    r"^demos\.d2d/windows-directx/.+",
    r"^build/windows/(gsciter|inspector|usciter)\.vcxproj(\.filters)?$",
    r"^premake5\.lua$",
    r"^(LICENSE|SCITER-ENGINE-EULA\.md|CHANGELOG\.md|README\.md)$",
    r"^bin/windows/x64/(sciter\.dll|inspector\.exe|usciter\.exe|scapp\.exe|gsciter\.exe)$",
    r"^bin/windows/(packfolder|qjs)\.exe$",
    r"^docs/md/.+\.(md|htm)$",
    r"^samples\.sciter/virtual-list/.+\.(htm|js)$",
    r"^samples\.css/.+\.(htm|css)$",
]
PRIORITY = [r"^(LICENSE|SCITER-ENGINE-EULA\.md|CHANGELOG\.md|README\.md)$", r"^include/", r"^bin/", r"^demos/", r"^build/", r"^premake5\.lua$",
            r"^docs/md/(css|behaviors|DOM|JS)/", r"^samples\.sciter/virtual-list/"]
SKIP = re.compile(r"\.(png|jpg|jpeg|gif|ico|icns|webp|svg)$", re.I)


def _curl() -> list[str]:
    # 不用 curl 的 --retry：GitLab 限流（429）回 Retry-After: 3600，curl 会老老实实睡一小时，期间限流窗口还被续期
    cmd = [shutil.which("curl.exe") or "curl", "-L", "-sS", "-m", "900"]
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        cmd += ["-x", proxy]
    return cmd


class RateLimited(SystemExit):
    pass


def list_tree() -> list[str]:
    """标签 v6.0.5.9 的全部文件路径（GitLab API 递归列树，约 37 页较慢，结果缓存在 .cache/sdk/）。"""
    cache = CACHE / "sdk" / f"sciter-tree-{VERSION}.txt"
    if cache.is_file():
        return cache.read_text(encoding="utf-8").splitlines()
    out, page = [], 1
    while True:
        url = f"{API}?ref={VERSION}&per_page=100&recursive=true&page={page}"
        r = subprocess.run(_curl() + [url], capture_output=True, text=True, encoding="utf-8", check=True)
        d = json.loads(r.stdout)
        if not d:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text("\n".join(out), encoding="utf-8")
            return out
        out += [t["path"] for t in d if t["type"] == "blob"]
        page += 1


def core(paths: list[str]) -> list[str]:
    """编译、运行、许可核对必需的文件（进清单）；文档与示例（docs/、samples*）只是读资料用，单独由 `docs` 子命令取，不进清单。"""
    return [p for p in wanted(paths) if any(re.match(x, p) for x in PRIORITY[:6])]


def wanted(paths: list[str]) -> list[str]:
    pats = [re.compile(p) for p in WANT]
    sel = [p for p in paths if any(x.match(p) for x in pats) and not SKIP.search(p)]
    # 先取编译与许可必需的（include、许可、二进制、官方示例），文档与示例最后：限流时先拿到最要紧的
    def prio(p: str) -> tuple[int, str]:
        for i, pat in enumerate(PRIORITY):
            if re.match(pat, p):
                return i, p
        return len(PRIORITY), p
    return sorted(sel, key=prio)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


MIN_INTERVAL = 3.0   # 秒：两次请求的最小间隔（实测 1 s 间隔取到约 50～60 个文件就会被 429；出口 IP 可能与别人共用）
_last = [0.0]
_lock = threading.Lock()


def _get(rel: str, expect: str | None) -> tuple[str, str]:
    dest = SDK_DIR / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and (expect is None or sha256_file(dest) == expect):
        return rel, sha256_file(dest)
    part = dest.with_name(dest.name + ".part")
    err = None
    for _ in range(3):
        with _lock:   # 全局限速：所有线程共用一个时钟
            wait = _last[0] + MIN_INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
        r = subprocess.run(_curl() + ["-o", str(part), "-w", "%{http_code}", RAW + rel.replace(" ", "%20")],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        if code == "429":
            part.unlink(missing_ok=True)
            raise RateLimited("GitLab 限流（HTTP 429）：立即停止，不重试（重试会续期 1 小时的限流窗口）；已下载的文件保留，一小时后再运行同一命令续传")
        if r.returncode == 0 and code == "200":
            got = sha256_file(part)
            if expect is None or got == expect:
                part.replace(dest)
                return rel, got
            err = f"SHA-256 不符 {got} != {expect}"
        else:
            err = f"curl 退出码 {r.returncode} HTTP {code} {r.stderr.strip()[:200]}"
            time.sleep(5)
        part.unlink(missing_ok=True)
    raise SystemExit(f"下载失败：{rel}（{err}）")


def fetch(pin: bool = False, workers: int = 2) -> Path:
    if MANIFEST.is_file() and not pin:
        files = json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]
    else:
        files = {p: None for p in core(list_tree())}
    done = {}
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(_get, rel, files[rel] if not pin else None) for rel in files]
        for i, f in enumerate(cf.as_completed(futs), 1):
            rel, h = f.result()
            done[rel] = h
            if i % 50 == 0:
                print(f"[sciter] {i}/{len(files)}", flush=True)
    if pin:
        doc = {"version": VERSION, "tagCommit": TAG_COMMIT, "source": RAW,
               "note": "sha256 of every fetched file; fetch verifies against it", "files": dict(sorted(done.items()))}
        MANIFEST.write_bytes((json.dumps(doc, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
        print(f"[sciter] 清单写入 {MANIFEST.relative_to(ROOT)}（{len(done)} 个文件）")
    return SDK_DIR


def fetch_docs() -> None:
    """文档与示例（只读资料，不进清单、不核对哈希）：遇到限流就停，已取的保留，下次续。"""
    rest = [p for p in wanted(list_tree()) if p not in set(core(list_tree()))]
    try:
        for i, rel in enumerate(rest, 1):
            _get(rel, None)
            if i % 50 == 0:
                print(f"[sciter] docs {i}/{len(rest)}", flush=True)
    except RateLimited as e:
        print(f"[sciter] {e}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fetch"
    if cmd not in ("fetch", "pin", "docs"):
        raise SystemExit(__doc__)
    if cmd == "docs":
        fetch_docs()
    else:
        print(fetch(pin=(cmd == "pin")))
