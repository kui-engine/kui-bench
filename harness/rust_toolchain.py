r"""Rust 工具链（Tauri、Slint 等 Rust 系框架共用）：固定版本，装到数据盘，不动全局配置。

做法：下载官方 rustup-init.exe（核对 SHA-256），在进程内设 RUSTUP_HOME / CARGO_HOME 指到 BENCH_RUST_HOME（默认
`.cache/tools/tauri`），以 `--no-modify-path --profile minimal --default-toolchain <版本>` 安装；不碰用户级 PATH、
注册表与 %USERPROFILE%/.cargo。MSVC 链接器用本机已装的 Visual Studio 生成工具（rustc 自己经 vswhere 找）。
网络要代理时设 BENCH_PROXY（与 fetch.py 相同）。工具链本身不进仓库。
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

from fetch import CACHE, TOOLS, download, sha256_file

VERSION = "1.100.1"                      # 2026-12-22 查到的最新稳定版（static.rust-lang.org channel-rust-stable.toml，日期 2026-11-27）
TOOLCHAIN = f"{VERSION}-x86_64-pc-windows-msvc"
RUSTUP_INIT_URL = "https://static.rust-lang.org/rustup/dist/x86_64-pc-windows-msvc/rustup-init.exe"
RUSTUP_INIT_SHA256 = "0dc87b5146cae6cc2f7dd73ba0c44d5937cdbb50b3937d6a5bb3b9a8f303876b"   # 取自同目录的 rustup-init.exe.sha256


def home() -> Path:
    return Path(os.environ.get("BENCH_RUST_HOME", str(TOOLS / "tauri")))


def env() -> dict:
    h = home()
    e = dict(os.environ)
    e["RUSTUP_HOME"] = str(h / "rustup")
    e["CARGO_HOME"] = str(h / "cargo")
    e["PATH"] = str(h / "cargo" / "bin") + os.pathsep + e.get("PATH", "")
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        e.setdefault("HTTPS_PROXY", proxy)
        e.setdefault("HTTP_PROXY", proxy)
    return e


def ensure() -> Path:
    """返回 cargo.exe；没有就装。"""
    h = home()
    cargo = h / "cargo" / "bin" / "cargo.exe"
    rustc = h / "rustup" / "toolchains" / TOOLCHAIN / "bin" / "rustc.exe"
    if cargo.is_file() and rustc.is_file():
        return cargo
    init = download(RUSTUP_INIT_URL, CACHE / "downloads" / "rustup-init.exe", RUSTUP_INIT_SHA256)
    (h / "rustup").mkdir(parents=True, exist_ok=True)
    (h / "cargo").mkdir(parents=True, exist_ok=True)
    subprocess.run([str(init), "-y", "--no-modify-path", "--profile", "minimal", "--default-toolchain", TOOLCHAIN],
                   check=True, env=env())
    if not cargo.is_file():
        raise SystemExit(f"rustup 安装后没有 {cargo}")
    return cargo


if __name__ == "__main__":
    print(ensure())
    print(subprocess.run([str(home() / "cargo" / "bin" / "rustc.exe"), "-vV"], capture_output=True, text=True, env=env()).stdout)
