r""".NET 工具链（Avalonia 等 .NET 系框架共用）：固定 SDK 版本，装到数据盘，不动全局配置，不碰 C 盘用户目录。

做法：下载官方 dotnet-install.ps1（核对 SHA-256），用 `-Version <SDK> -InstallDir <BENCH_DOTNET_HOME> -NoPath` 装 SDK（不写用户 PATH 与注册表）；
`env()` 在进程内设 DOTNET_ROOT、PATH 前置、DOTNET_CLI_HOME、NUGET_PACKAGES、NUGET_HTTP_CACHE_PATH、NUGET_PLUGINS_CACHE_PATH
（全指到数据盘）与 DOTNET_CLI_TELEMETRY_OPTOUT / DOTNET_NOLOGO 等。不改系统或用户环境变量；本机 C 盘系统装的 .NET SDK 9.0.200 不使用。
网络要代理时设 BENCH_PROXY（与 fetch.py 相同；dotnet-install.ps1 用 -ProxyAddress，dotnet / NuGet 用 HTTPS_PROXY）。
SDK 与 NuGet 缓存都不进仓库。
官方模板自带的 Avalonia 标志图标（Assets/avalonia-logo.ico，175 875 字节）也不进仓库（仓库规则：除 png / ttf 外不收二进制），
构建时从 NuGet 的 Avalonia.Templates 12.2.2 包取同一份（`template_icon()`，包与图标都核 SHA-256）。
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import zipfile
from pathlib import Path

from fetch import CACHE, TOOLS, bench_tmp, download, sha256_file

SDK_VERSION = "10.0.405"      # 2026-12-23 查到的 .NET 10 最新 SDK（releases.json，运行时 10.0.16，发布日期 2026-12-08）
INSTALL_SCRIPT_URL = "https://dot.net/v1/dotnet-install.ps1"
INSTALL_SCRIPT_SHA256 = "e8b873e18a81e5c4cd8ab69d84dac8fead291d50b3c44633cd7fddad709a13d6"   # 2026-12-23 下载并记录（官方脚本无独立校验文件）


TEMPLATES_URL = "https://api.nuget.org/v3-flatcontainer/avalonia.templates/12.2.2/avalonia.templates.12.2.2.nupkg"
TEMPLATES_SHA256 = "acd9879316dc990eb06c1276295937c766bfd9b38bc1d20380652ad72f454eb4"   # 2026-12-23 下载并记录（nupkg 581 734 字节）
TEMPLATES_ICON_MEMBER = "content/templates/csharp/app-mvvm/Assets/avalonia-logo.ico"    # 官方 avalonia.mvvm 模板里的图标
ICON_SHA256 = "63bd34c6b0215a4d7507538f619308dfe20130f6bb0018ee075eb7d3891ba203"        # 2026-12-23 测量时用的那份（175 875 字节），取出来必须逐字节相同


def template_icon(dest: Path) -> Path:
    """把官方模板包里的 avalonia-logo.ico 取到 dest（构建目录的 impl/avalonia/Assets/ 下）；包与图标的 SHA-256 都核对，不符就停。"""
    nupkg = download(TEMPLATES_URL, CACHE / "downloads" / "avalonia.templates.12.2.2.nupkg", TEMPLATES_SHA256)
    if sha256_file(nupkg) != TEMPLATES_SHA256:
        raise SystemExit("avalonia.templates.12.2.2.nupkg 的 SHA-256 不符")
    with zipfile.ZipFile(nupkg) as z:
        data = z.read(TEMPLATES_ICON_MEMBER)
    if hashlib.sha256(data).hexdigest() != ICON_SHA256:
        raise SystemExit("模板包里的 avalonia-logo.ico 与测量时用的那份不是同一份（SHA-256 不符）")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest


def home() -> Path:
    return Path(os.environ.get("BENCH_DOTNET_HOME", str(TOOLS / "avalonia")))


def dotnet_root() -> Path:
    return home() / "dotnet10"


def env() -> dict:
    h = home()
    e = dict(os.environ)
    e["DOTNET_ROOT"] = str(dotnet_root())
    e["DOTNET_ROOT(x86)"] = ""
    e["PATH"] = str(dotnet_root()) + os.pathsep + e.get("PATH", "")
    # NativeAOT 的链接步骤（ILCompiler 的 targets）靠 PATH 上的 vswhere.exe 找 MSVC；Visual Studio 安装器自带，只在进程内加进 PATH
    vsw = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft Visual Studio" / "Installer"
    if (vsw / "vswhere.exe").is_file():
        e["PATH"] = str(vsw) + os.pathsep + e["PATH"]
    e["DOTNET_CLI_HOME"] = str(h / "cli-home")
    e["NUGET_PACKAGES"] = str(h / "nuget" / "packages")
    e["NUGET_HTTP_CACHE_PATH"] = str(h / "nuget" / "http-cache")
    e["NUGET_PLUGINS_CACHE_PATH"] = str(h / "nuget" / "plugins-cache")
    e["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    e["DOTNET_NOLOGO"] = "1"
    e["DOTNET_SKIP_FIRST_TIME_EXPERIENCE"] = "1"
    e["DOTNET_GENERATE_ASPNET_CERTIFICATE"] = "false"
    e["MSBUILDDISABLENODEREUSE"] = "1"
    e["DOTNET_MULTILEVEL_LOOKUP"] = "0"        # 不去 C 盘 Program Files\dotnet 里找别的运行时 / SDK
    tmp = bench_tmp()
    e["TEMP"] = e["TMP"] = tmp
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        e.setdefault("HTTPS_PROXY", proxy)
        e.setdefault("HTTP_PROXY", proxy)
    return e


def dotnet_exe() -> Path:
    return dotnet_root() / "dotnet.exe"


def ensure() -> Path:
    """返回 dotnet.exe；没有（或版本不对）就装。"""
    exe = dotnet_exe()
    if exe.is_file():
        r = subprocess.run([str(exe), "--version"], capture_output=True, text=True, env=env())
        if r.stdout.strip() == SDK_VERSION:
            return exe
    script = download(INSTALL_SCRIPT_URL, CACHE / "downloads" / "dotnet-install.ps1", INSTALL_SCRIPT_SHA256)
    if sha256_file(script) != INSTALL_SCRIPT_SHA256:
        raise SystemExit("dotnet-install.ps1 的 SHA-256 不符")
    home().mkdir(parents=True, exist_ok=True)
    cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
           "-Version", SDK_VERSION, "-InstallDir", str(dotnet_root()), "-Architecture", "x64", "-NoPath"]
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        cmd += ["-ProxyAddress", proxy]
    subprocess.run(cmd, check=True, env=env())
    r = subprocess.run([str(exe), "--version"], capture_output=True, text=True, env=env())
    if r.stdout.strip() != SDK_VERSION:
        raise SystemExit(f"安装后 dotnet --version = {r.stdout.strip()!r}，不是 {SDK_VERSION}")
    return exe


def run(args: list[str], cwd: Path | None = None, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([str(ensure()), *args], cwd=cwd, env=env(), **kw)


if __name__ == "__main__":
    print(ensure())
    print(run(["--info"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout)
