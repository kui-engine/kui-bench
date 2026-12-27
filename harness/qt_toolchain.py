r"""Qt 工具链：用户用官方在线安装器装好的 Qt（Qt 6.12.1 的 mingw_64 套件 + Tools 里的 MinGW、CMake、Ninja、Qt Creator），本模块只读使用，不改。

- Qt 根目录：环境变量 `BENCH_QT_ROOT`，默认 `C:\Qt`（官方在线安装器的默认位置）。
- 只在**进程内**把 MinGW、CMake、Ninja、Qt 的 `bin` 放进 `PATH`，不改系统或用户环境变量；
  不运行 `MaintenanceTool.exe`，不往 Qt 目录里写任何东西（构建产物、缓存、配置都在 `.cache/` 或数据盘），不读 `%APPDATA%\Qt\qtaccount.ini`。
- 构建并发：Ninja `-j4`，同时最多 4 个 `cc1plus.exe`（等同「最多 4 个 cl.exe」的仓库规则）；`CMAKE_BUILD_PARALLEL_LEVEL=4`。
- 被测程序运行时的缓存与配置（Qt Quick 的着色器 / 管线缓存、QStandardPaths 的目录）：`app_env()` 把 `LOCALAPPDATA`、`APPDATA`、`USERPROFILE`
  指到 `<BENCH_DATA_DIR>/qt`，C 盘不新增东西（C 盘只剩约 1 GB）。
- 编译器是 MinGW（GCC 15.1），不是 MSVC：Qt 官方安装器的默认套件；其余框架里的 C++ 部分是 MSVC，SPEC §7.10 里写明。
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from fetch import CACHE, bench_tmp

QT_VERSION = "6.12.1"
GCC_VERSION = "15.1.0"
CMAKE_VERSION = "3.30.5"
NINJA_VERSION = "1.12.1"
KIT = "mingw_64"


def root() -> Path:
    return Path(os.environ.get("BENCH_QT_ROOT", r"C:\Qt"))


def qt_prefix() -> Path:
    return root() / QT_VERSION / KIT


def bin_dirs() -> list[Path]:
    r = root()
    return [qt_prefix() / "bin", r / "Tools" / "mingw1510_64" / "bin", r / "Tools" / "CMake_64" / "bin", r / "Tools" / "Ninja"]


def data_dir() -> Path:
    """被测程序与构建的工作目录（数据盘；不在 C 盘）。"""
    return Path(os.environ.get("BENCH_DATA_DIR", str(CACHE / "appdata"))) / "qt"


def env() -> dict:
    """构建用环境：PATH 前置 Qt / MinGW / CMake / Ninja；TEMP 指到 BENCH_TMP（默认 .cache/tmp）；不改全局。"""
    e = dict(os.environ)
    e["PATH"] = os.pathsep.join([*map(str, bin_dirs()), e.get("PATH", "")])
    e["CMAKE_BUILD_PARALLEL_LEVEL"] = "4"
    tmp = bench_tmp()
    e["TEMP"] = e["TMP"] = tmp
    # 工具若要写用户配置 / 缓存，写到数据盘
    h = data_dir()
    for sub in ("Roaming", "Local", "userprofile"):
        (h / sub).mkdir(parents=True, exist_ok=True)
    e["APPDATA"] = str(h / "Roaming")
    e["LOCALAPPDATA"] = str(h / "Local")
    e["USERPROFILE"] = str(h / "userprofile")
    e["HOME"] = str(h / "userprofile")
    return e


def app_env(extra: dict | None = None) -> dict:
    """运行被测程序 / windeployqt / qmlpreview 的环境：同 env()（用户目录指到数据盘），另带 Qt 的 bin（开发期运行未部署的程序时要）。"""
    e = env()
    if extra:
        e.update(extra)
    return e


def exe(name: str) -> str:
    """在 Qt / MinGW / CMake / Ninja 的 bin 里找可执行文件的完整路径（CreateProcess 按父进程的 PATH 找 exe，不看传给子进程的 env）。"""
    found = shutil.which(name, path=os.pathsep.join(map(str, bin_dirs())))
    if not found:
        raise SystemExit(f"{name} 不在 {bin_dirs()} 里")
    return found


def _run(args: list[str]) -> str:
    args = [exe(args[0]), *args[1:]]
    r = subprocess.run(args, env=env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout + r.stderr).strip()


def versions() -> dict:
    """实测版本（qtpaths / gcc / cmake / ninja 各自的 --version）。"""
    return {
        "qt": _run(["qtpaths", "--qt-version"]),
        "gcc": _run(["gcc", "--version"]).splitlines()[0],
        "cmake": _run(["cmake", "--version"]).splitlines()[0],
        "ninja": _run(["ninja", "--version"]),
    }


def ensure() -> Path:
    """核对用户装好的版本与登记的一致，返回 Qt 前缀目录（CMAKE_PREFIX_PATH）。没有就停，不去装（只读不改这份安装）。"""
    if not (qt_prefix() / "bin" / "qtpaths.exe").is_file():
        raise SystemExit(f"{qt_prefix()} 里没有 Qt {QT_VERSION}（{KIT}）：Qt 要先用官方在线安装器装好，不由脚本安装；"
                         "换位置请设 BENCH_QT_ROOT")
    v = versions()
    if v["qt"] != QT_VERSION or GCC_VERSION not in v["gcc"] or CMAKE_VERSION not in v["cmake"] or v["ninja"] != NINJA_VERSION:
        raise SystemExit(f"工具链版本与登记值不符：{v}；登记 Qt {QT_VERSION} / gcc {GCC_VERSION} / cmake {CMAKE_VERSION} / ninja {NINJA_VERSION}")
    return qt_prefix()


if __name__ == "__main__":
    print(ensure())
    print(versions())
