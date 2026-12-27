"""提交前自检：仓库里不收二进制、不含 KUI 引擎源码、不含 IP / 令牌 / 邮箱。

    python tools/check_leaks.py [--kui-root <KUI 源码仓库>] [--history]

检查对象是 `git ls-files` 列出的已跟踪文件（工作区内容）；`--history` 另把全部提交里出现过的路径也查一遍后缀。
规则（任一命中即退出码 1）：
1. 二进制：`.dll` `.exe` `.lib` `.pdb` 等后缀一律不收；除 `.png` / `.ttf` 外，含 NUL 字节的文件也算二进制。
2. KUI 引擎源码：KUI 的引擎实现不公开，这里不得出现它的源码路径（`src/<模块>/…`、平台实现文件名）；
   给了 `--kui-root` 时再做内容比对——已跟踪文本文件里「与 KUI 根 `src/` 相同的有效行」占一半以上（且至少 10 行），
   或与其中某个文件逐字节相同，都算拷贝。比对只在本机读 KUI 仓库，不往本仓库写任何东西。
3. 网络与凭据：除回环 `127.0.0.1` / `0.0.0.0` 与紧跟在 version / driver / tags/ 之后的版本号、包管理器锁文件里「整个带引号的值」是四段数字的版本号外的 IPv4 地址；GitHub / AWS 令牌、私钥块、地址里的 `token=`；电子邮件地址。
本机路径（盘符路径、用户目录）只报告不拦：原始测量 JSON 不记路径，文档里出现的是仓库内相对路径。
本脚本自身不参与内容扫描（它要写出这些模式）。
"""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve().relative_to(ROOT).as_posix()

BINARY_SUFFIXES = (".dll", ".exe", ".lib", ".pdb", ".obj", ".o", ".a", ".so", ".dylib", ".exp", ".ilk",
                   ".zip", ".7z", ".rar", ".gz", ".xz", ".tar", ".msi", ".msix", ".nupkg", ".whl", ".jar", ".node", ".wasm")
ALLOWED_BINARY = (".png", ".ttf")

# KUI 引擎实现的目录与平台文件名（只认引擎自己的模块名，不认通用的 src/）
CORE_MODULES = "dom|css|layout|paint|render|platform|event|animation|script|devtools|engine|media|extension|core|text|font|style"
CORE_PATH = re.compile(r"(?<![\w.-])(?:kui[\\/]+)?src[\\/]+(?:" + CORE_MODULES + r")[\\/]")
CORE_FILES = re.compile(r"\b(?:window|platform)_(?:win32|linux|macos)\.(?:cpp|mm|h)\b|\bskia_backend\w*\.cpp\b|\blayout_engine\.cpp\b|\bstyle_resolver\.cpp\b")

IPV4 = re.compile(r"(?<![\d.])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?![\d.])")
IP_ALLOWED = {"127.0.0.1", "0.0.0.0"}
# 包管理器生成的锁文件里有四段数字的版本号（HarfBuzzSharp 的 "8.3.1.3"，写在 "resolved" 与依赖表的值里）：只放行「整个带引号的值」这一种写法；
# 其他文件里的 "host": "10.0.0.5"、锁文件里 URL 中的 IP（前面是 / 或 @，不是引号）仍然报
LOCKFILES = ("packages.lock.json", "package-lock.json", "Cargo.lock")
# 版本号长得像 IPv4（驱动 2.0.0.1、Sciter 6.0.5.9）：前面紧挨着 version / driver / tags/ / [ / v / 版本 的不算
VERSION_CONTEXT = re.compile(r"(?i)(?:version|driver|tags/|\[|\bv|版本)\W{0,4}$")
SECRETS = (
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{16,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{16,}"),
    re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"[?&](?:token|access_token|auth)=[A-Za-z0-9_\-]{8,}"),
    re.compile(r"""(?i)\b(?:token|secret|password|api[_-]?key)\s*[:=]\s*["']?[A-Za-z0-9_\-]{16,}"""),
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
LOCAL_PATH = re.compile(r"(?<![A-Za-z0-9%])[A-Za-z]:[\\/]+[A-Za-z0-9_]|/Users/[\w.-]+/|/home/[\w.-]+/")

LINE_MIN = 24
_WS = re.compile(r"\s+")


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def effective_lines(text: str) -> set[bytes]:
    out = set()
    for line in text.splitlines():
        s = _WS.sub(" ", line.strip())
        if len(s) >= LINE_MIN:
            out.add(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest())
    return out


def kui_src_index(kui_root: Path) -> tuple[set[bytes], set[str]]:
    lines, digests = set(), set()
    src = kui_root / "src"
    if not src.is_dir():
        raise SystemExit(f"--kui-root 下没有 src/：{kui_root}")
    for f in src.rglob("*"):
        if not f.is_file():
            continue
        data = f.read_bytes()
        digests.add(hashlib.sha256(data).hexdigest())
        if b"\0" not in data[:4096]:
            lines |= effective_lines(data.decode("utf-8", errors="replace"))
    return lines, digests


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kui-root", type=Path, help="本机 KUI 源码仓库（只读），给了才做内容比对")
    ap.add_argument("--history", action="store_true", help="另查全部提交里出现过的路径后缀")
    a = ap.parse_args()

    files = [p for p in git("ls-files", "-z").split("\0") if p]
    problems: list[str] = []
    local_paths = 0

    paths = set(files)
    if a.history:
        for line in git("rev-list", "--objects", "--all").splitlines():
            parts = line.split(" ", 1)
            if len(parts) == 2:
                paths.add(parts[1])
    for p in sorted(paths):
        if p.lower().endswith(BINARY_SUFFIXES):
            problems.append(f"二进制后缀：{p}")

    index = kui_src_index(a.kui_root) if a.kui_root else None
    for p in files:
        data = (ROOT / p).read_bytes()
        low = p.lower()
        if b"\0" in data:
            if not low.endswith(ALLOWED_BINARY):
                problems.append(f"二进制内容：{p}")
            continue
        if index:
            if hashlib.sha256(data).hexdigest() in index[1]:
                problems.append(f"与 KUI src/ 某文件逐字节相同：{p}")
        if p == SELF:
            continue
        text = data.decode("utf-8", errors="replace")
        for m in CORE_PATH.finditer(text):
            problems.append(f"KUI 引擎源码路径：{p}：{m.group(0)}")
        for m in CORE_FILES.finditer(text):
            problems.append(f"KUI 引擎源码文件名：{p}：{m.group(0)}")
        for m in IPV4.finditer(text):
            before = text[max(0, m.start() - 24):m.start()]
            if p.rsplit("/", 1)[-1] in LOCKFILES and text[m.start() - 1:m.start()] == '"' and text[m.end():m.end() + 1] == '"':
                continue
            if all(int(g) <= 255 for g in m.groups()) and m.group(0) not in IP_ALLOWED and not VERSION_CONTEXT.search(before):
                problems.append(f"IP 地址：{p}：{m.group(0)}")
        for pat in SECRETS:
            for m in pat.finditer(text):
                problems.append(f"疑似凭据：{p}：{m.group(0)[:12]}…")
        for m in EMAIL.finditer(text):
            problems.append(f"邮箱地址：{p}：{m.group(0)}")
        local_paths += len(LOCAL_PATH.findall(text))
        if index:
            mine = effective_lines(text)
            if len(mine) >= 10:
                shared = len(mine & index[0])
                if shared / len(mine) >= 0.5:
                    problems.append(f"与 KUI src/ 共有 {shared}/{len(mine)} 有效行：{p}")

    print(f"已跟踪文件 {len(files)} 个；查过后缀的路径 {len(paths)} 个；"
          f"KUI src/ 内容比对：{'做了' if index else '没做（未给 --kui-root）'}；本机路径出现 {local_paths} 处（只报告）")
    for line in problems:
        print("FAIL", line)
    print("通过" if not problems else f"不通过：{len(problems)} 项")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
