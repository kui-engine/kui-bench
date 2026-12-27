r"""Flutter 工具链：固定 stable 版本，装到 BENCH_FLUTTER_HOME（默认 `.cache/tools/flutter`，SDK 约 1.9 GB，可改到数据盘），不动全局配置，不碰 C 盘用户目录。

做法：从官方 releases_windows.json 登记的地址下载 Flutter SDK zip（核对 SHA-256），解压到 `<home>\sdk\flutter`；
`env()` 在进程内设 PUB_CACHE、APPDATA、LOCALAPPDATA、USERPROFILE / HOME（Flutter 的 `.flutter`、`.flutter_tool_state` 与 Dart 的
`.dart`、`.dartServer`、`dart\dartdev.json` 默认写在用户目录与 AppData 下）全指到数据盘，另设 FLUTTER_SUPPRESS_ANALYTICS 与 DART_SUPPRESS_ANALYTICS
并把 PATH 前置 `flutter\bin`、`flutter\bin\cache\dart-sdk\bin`。不改系统或用户环境变量，不用 `flutter config --enable-xxx` 写全局配置之外的东西
（`flutter --disable-analytics` / `dart --disable-analytics` 写到 `env()` 里的 APPDATA，即数据盘）。
网络要代理时设 BENCH_PROXY（与 fetch.py 相同，这里同时给 curl 与 flutter / dart 子进程设 HTTPS_PROXY）。
SDK、pub 缓存、构建产物都不进仓库。

构建并发（SPEC §6 / 仓库规则：同时最多 4 个 cl.exe）：`flutter build windows` 内部走 CMake + MSBuild；`env()` 设 CMAKE_BUILD_PARALLEL_LEVEL=4
与 KUI_MSVC_MAX_CL_PROCESSES=4，工程自己的 CMakeLists 另有 `/MP1`（见 impl/flutter/windows/CMakeLists.txt 的说明）。

官方模板自带的 `windows/runner/resources/app_icon.ico` 是二进制，仓库不收：构建时 `template_icon()` 从同一版本 SDK 的
`packages/flutter_tools/templates/app/windows.tmpl/runner/resources/app_icon.ico` 取同一份放进构建目录（SHA-256 核对）。
"""
from __future__ import annotations

import os
import subprocess
import zipfile
from pathlib import Path

from fetch import CACHE, TOOLS, bench_tmp, download, sha256_file

FLUTTER_VERSION = "3.50.4"
DART_VERSION = "3.14.4"
# 2026-12-23 查官方 releases_windows.json（stable 通道最新一条，发布日期 2026-12-21，引擎提交见 sdk/flutter/bin/internal/engine.version）
ZIP_URL = "https://storage.googleapis.com/flutter_infra_release/releases/stable/windows/flutter_windows_3.50.4-stable.zip"
ZIP_SHA256 = "e0a7cffff696d6ecb906d4d67b1366a2b35889927f833c47aa994266693bece2"
ZIP_NAME = "flutter_windows_3.50.4-stable.zip"

# 官方模板图标：`flutter create` 的 windows 模板里 app_icon.ico 是 0 字节占位（.img.tmpl），真正的图标来自 pub 包 flutter_template_images 5.0.0；
# 这里按包 SHA-256 取同一个包，取出图标再核对图标本身的 SHA-256
TEMPLATE_IMAGES_URL = "https://pub.dev/api/archives/flutter_template_images-5.0.0.tar.gz"
TEMPLATE_IMAGES_SHA256 = "0120589a786dbae4e86af1f61748baccd8530abd56a60e7a13479647a75222fe"   # 2026-12-23 取自 pub.dev API 的 archive_sha256
TEMPLATE_ICON_MEMBER = "templates/app/windows.tmpl/runner/resources/app_icon.ico"
ICON_SHA256 = "c098d3fc85cacff98b8e69811b48e9f0d852fcee278132d794411d978869cbf8"   # 33 772 字节，测量用的就是这一份


def home() -> Path:
    return Path(os.environ.get("BENCH_FLUTTER_HOME", str(TOOLS / "flutter")))


def sdk_root() -> Path:
    return home() / "sdk" / "flutter"


def flutter_bat() -> Path:
    return sdk_root() / "bin" / "flutter.bat"


def dart_exe() -> Path:
    return sdk_root() / "bin" / "cache" / "dart-sdk" / "bin" / "dart.exe"


def env() -> dict:
    h = home()
    e = dict(os.environ)
    for sub in ("appdata/Roaming", "appdata/Local", "userprofile", "pub-cache", "tmp"):
        (h / sub).mkdir(parents=True, exist_ok=True)
    e["PUB_CACHE"] = str(h / "pub-cache")
    e["APPDATA"] = str(h / "appdata" / "Roaming")
    e["LOCALAPPDATA"] = str(h / "appdata" / "Local")
    e["USERPROFILE"] = str(h / "userprofile")
    e["HOME"] = str(h / "userprofile")
    e["FLUTTER_SUPPRESS_ANALYTICS"] = "true"
    e["DART_SUPPRESS_ANALYTICS"] = "true"
    e["BOT"] = "true"                     # 官方的「持续集成」开关之一：不弹分析提示、不做版本检查等交互
    e["FLUTTER_ALREADY_LOCKED"] = ""      # 不继承别处的锁标记
    e["PATH"] = os.pathsep.join([str(sdk_root() / "bin"), str(sdk_root() / "bin" / "cache" / "dart-sdk" / "bin"), e.get("PATH", "")])
    e["CMAKE_BUILD_PARALLEL_LEVEL"] = "4"
    e["MSBUILDDISABLENODEREUSE"] = "1"      # 构建结束后不留 MSBuild 节点进程
    e["KUI_MSVC_MAX_CL_PROCESSES"] = "4"
    tmp = bench_tmp()
    e["TEMP"] = e["TMP"] = tmp
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        e["HTTPS_PROXY"] = proxy        # 显式指定的代理优先于继承来的
        e["HTTP_PROXY"] = proxy
    return e


def _version() -> str:
    vf = sdk_root() / "bin" / "cache" / "flutter.version.json"
    if vf.is_file():
        import json
        try:
            return json.loads(vf.read_text(encoding="utf-8")).get("frameworkVersion", "")
        except Exception:
            return ""
    return ""


def ensure() -> Path:
    """返回 flutter.bat；没有（或版本不对）就下载、核对、解压。第一次运行 flutter 时它自己会下载引擎 / Dart SDK 到 sdk/flutter/bin/cache。"""
    bat = flutter_bat()
    if bat.is_file() and _version() == FLUTTER_VERSION:
        return bat
    z = download(ZIP_URL, home() / "downloads" / ZIP_NAME, ZIP_SHA256)
    if sha256_file(z) != ZIP_SHA256:
        raise SystemExit(f"{ZIP_NAME} 的 SHA-256 不符")
    target = home() / "sdk"
    if (target / "flutter").exists():
        raise SystemExit(f"{target / 'flutter'} 已存在但版本不是 {FLUTTER_VERSION}；请手工确认后删除")
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z) as zf:
        zf.extractall(target)
    return flutter_bat()


def run(args: list[str], cwd: Path | None = None, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([str(ensure()), *args], cwd=cwd, env=env(), **kw)


def template_icon(dest: Path) -> Path:
    """官方模板图标（pub 包 flutter_template_images 里的 app_icon.ico，不入库）取到 dest；包与图标的 SHA-256 都核对，不符就停。"""
    import hashlib
    import tarfile
    pkg = download(TEMPLATE_IMAGES_URL, CACHE / "downloads" / "flutter_template_images-5.0.0.tar.gz", TEMPLATE_IMAGES_SHA256)
    if sha256_file(pkg) != TEMPLATE_IMAGES_SHA256:
        raise SystemExit("flutter_template_images-5.0.0.tar.gz 的 SHA-256 不符")
    with tarfile.open(pkg, "r:gz") as t:
        f = t.extractfile(TEMPLATE_ICON_MEMBER)
        data = f.read()
    if hashlib.sha256(data).hexdigest() != ICON_SHA256:
        raise SystemExit("模板包里的 app_icon.ico 与测量时用的那份不是同一份（SHA-256 不符）")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest


if __name__ == "__main__":
    print(ensure())
    r = run(["--version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout, r.stderr)
