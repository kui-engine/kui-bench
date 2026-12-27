r"""Ultralight SDK 的下载、校验与解压（只登记来源与 SHA-256，SDK 的任何文件都不进本仓库）。

- 版本：2.0.0-beta.3（公测版，Free 档）。2026-12-23 查官方 `https://ultralig.ht/api/v1/sdk/releases`：Windows x64 Free 包
  `ul-sdk-2.0.0-beta.3-win-x64-free.7z`，官方给出的 SHA-256 与下面的常量一致（下载后再核对一次）。
- 下载**不需要注册或登录**：官方下载页写明可以用命令行取，
  `GET https://ultralig.ht/api/v1/sdk/download?platform=windows-x64&version=2.0.0-beta.3&format=json` 返回一个 5 分钟有效的签名地址，
  再用 curl 下载。本脚本照这个流程取，不带任何账号信息。
- 解压：包是 7z。本机没有 7z，用官方 7-Zip 的独立控制台程序 `7zr.exe`（https://www.7-zip.org/a/7zr.exe，7-Zip 26.04，公有领域，
  官方没有给哈希，SHA-256 是 2026-12-23 下载后自己算的，写在下面 `SEVENZR_SHA256`），放到数据盘，不装、不写注册表。
- 位置：`.cache/tools/ultralight/`（环境变量 BENCH_UL_HOME 可改）：`downloads/`（7z 与 7zr.exe）、`sdk/`（解压后的 SDK）。
  构建产物不在这里，在 `.cache/build/ultralight*`。
- 许可：Ultralight 是专有软件，SDK 内 `license/LICENSE.txt` 是 Free License Agreement V2，网站 Terms 是 SDK License Agreement 2026-08；
  禁止再分发库、头文件、工具（Terms 4.7），所以仓库里只有本脚本，没有任何 SDK 文件、二进制或 SDK 里的示例页面；
  详见 spec/SPEC.md §7.9 第 1 条。
- 只在进程内设环境变量，不动全局配置；网络要代理时设 BENCH_PROXY（与 fetch.py 相同）。

用法：`python harness/ultralight_sdk.py fetch`（下载、校验、解压，打印 SDK 根目录）。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import TOOLS, download, sha256_file  # noqa: E402

VERSION = "2.0.0-beta.3"
PLATFORM = "windows-x64"
SDK_NAME = "ul-sdk-2.0.0-beta.3-win-x64-free.7z"
SDK_SHA256 = "2f35c93cfe898c960225eea9e8135594e7aca1617c4efdb94e9de1319b881994"   # 官方 releases 接口给出的 sha256（2026-12-23）
API_RELEASES = "https://ultralig.ht/api/v1/sdk/releases"
API_DOWNLOAD = f"https://ultralig.ht/api/v1/sdk/download?platform={PLATFORM}&version={VERSION}&format=json"
SEVENZR_URL = "https://www.7-zip.org/a/7zr.exe"
SEVENZR_SHA256 = "256feca8e274e5da655e2a284fabafd9f554365eb164862089dacd4e8276d282"   # 官方没给哈希，2026-12-23 下载后自己算的（7-Zip 26.04）


def home() -> Path:
    return Path(os.environ.get("BENCH_UL_HOME", str(TOOLS / "ultralight")))


def sdk_dir() -> Path:
    return home() / "sdk"


def _curl_json(url: str) -> dict:
    import shutil
    curl = shutil.which("curl.exe") or shutil.which("curl")
    cmd = [curl, "-sS", "-L", "-m", "60", url]
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        cmd[1:1] = ["-x", proxy]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True).stdout)


def check_official_hash() -> None:
    """向官方 releases 接口核对常量里的哈希没有过期（有网时才查）。"""
    d = _curl_json(API_RELEASES)["data"]
    for e in d:
        if e["filename"] == SDK_NAME:
            if e["sha256"] != SDK_SHA256:
                raise SystemExit(f"官方给出的 SHA-256 变了：{e['sha256']} != {SDK_SHA256}")
            return
    raise SystemExit(f"官方 releases 里没有 {SDK_NAME}")


def ensure() -> Path:
    h = home()
    dl = h / "downloads"
    tools = h / "tools"
    sdk = sdk_dir()
    stamp = sdk / ".unpacked"
    if stamp.is_file() and stamp.read_text(encoding="utf-8").strip() == SDK_SHA256 and (sdk / "bin" / "AppCore.dll").is_file():
        return sdk
    z = dl / SDK_NAME
    if not (z.is_file() and sha256_file(z) == SDK_SHA256):
        info = _curl_json(API_DOWNLOAD)
        if info.get("sha256") != SDK_SHA256 or info.get("version") != VERSION:
            raise SystemExit(f"官方下载接口返回的版本或哈希与登记不符：{info.get('version')} {info.get('sha256')}")
        download(info["url"], z, SDK_SHA256)
    sevenzr = tools / "7zr.exe"
    if not (sevenzr.is_file() and sha256_file(sevenzr) == SEVENZR_SHA256):
        download(SEVENZR_URL, sevenzr, SEVENZR_SHA256)
    if sdk.exists():
        import shutil
        shutil.rmtree(sdk)
    sdk.mkdir(parents=True)
    subprocess.run([str(sevenzr), "x", "-y", f"-o{sdk}", str(z)], check=True, stdout=subprocess.DEVNULL)
    if not (sdk / "bin" / "AppCore.dll").is_file():
        raise SystemExit("解压后没有 bin/AppCore.dll")
    stamp.write_text(SDK_SHA256, encoding="utf-8")
    return sdk


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check-hash":
        check_official_hash()
        print("官方哈希一致")
    else:
        print(ensure())
