r"""Go 与 Wails CLI 工具链：固定版本，装到 BENCH_GO_HOME（默认 `.cache/tools/wails`，可改到数据盘），不动全局配置，不碰 C 盘用户目录。

做法：
- Go：官方 zip（go.dev/dl 登记的 SHA-256），解压到 `<home>\go`；不用 msi（msi 会写注册表与 Program Files）。
- Wails CLI：`go install github.com/wailsapp/wails/v3/cmd/wails3@<固定版本>`，装进 `GOBIN`。
- `env()` 只在进程内设环境变量：GOROOT、GOPATH、GOMODCACHE、GOCACHE、GOTMPDIR、GOBIN 都在数据盘；GOENV 指到数据盘的一个文件；
  GOTOOLCHAIN=local（不让 Go 自己去下别的版本）；GOTELEMETRY=off（Go 的遥测配置默认写 %APPDATA%\go\telemetry）；
  APPDATA、LOCALAPPDATA、USERPROFILE / HOME 全指到数据盘（Go、Wails CLI、Taskfile、npm 默认往用户目录写东西）。
  不改系统或用户环境变量，不执行 `go env -w`（它写 GOENV 指向的文件，即数据盘上的那个）。
- 网络要代理时设 BENCH_PROXY（与 fetch.py 相同），这里同时给 curl 与 go / npm 子进程设 HTTPS_PROXY；GOPROXY 用默认值。
Go、模块缓存、构建缓存都不进仓库。Wails 在 Windows 上不需要 cgo（WebView2 经纯 Go 的 COM 调用），所以不会起 cl.exe。
"""
from __future__ import annotations

import os
import subprocess
import zipfile
from pathlib import Path

from fetch import TOOLS, bench_tmp, download, sha256_file

GO_VERSION = "1.26.12"
# 2026-12-23 查 go.dev/dl/?mode=json（1.26 系最新补丁版；官方 Wails 文档写「Install a current Go 1.26 patch release」，
# v3.1.0 的 go.mod 是 `go 1.26.0` / `toolchain go1.26.10`；1.27.5 也已发布，但没有用）
GO_ZIP_NAME = "go1.26.12.windows-amd64.zip"
GO_ZIP_URL = "https://go.dev/dl/" + GO_ZIP_NAME
GO_ZIP_SHA256 = "9c7ccefaccc9865cc5493fb02f6eddc053d45acbc6e86f30ab6c400613d7fcf4"

# 官方安装包（`wails3 package`）用 NSIS：官方文档要求本机有 makensis。NSIS 3.11 官方 zip（SourceForge 发布页），
# 解压到数据盘、只在进程内加进 PATH；SHA-256 是 2026-12-23 下载后自己算的（该页面没有给出官方哈希，记在这里以便复现时核对）
NSIS_VERSION = "3.11"
NSIS_ZIP_NAME = "nsis-3.11.zip"
NSIS_ZIP_URL = "https://downloads.sourceforge.net/project/nsis/NSIS%203/3.11/nsis-3.11.zip"
NSIS_ZIP_SHA256 = "c7d27f780ddb6cffb4730138cd1591e841f4b7edb155856901cdf5f214394fa1"

WAILS_VERSION = "v3.1.0"
WAILS_MODULE = "github.com/wailsapp/wails/v3/cmd/wails3"


def home() -> Path:
    return Path(os.environ.get("BENCH_GO_HOME", str(TOOLS / "wails")))


def goroot() -> Path:
    return home() / "go"


def go_exe() -> Path:
    return goroot() / "bin" / "go.exe"


def wails_exe() -> Path:
    return home() / "gobin" / "wails3.exe"


def nsis_dir() -> Path:
    return home() / "nsis" / f"nsis-{NSIS_VERSION}"


def env() -> dict:
    h = home()
    e = dict(os.environ)
    for sub in ("gopath", "gomodcache", "gocache", "gotmp", "gobin", "appdata/Roaming", "appdata/Local", "userprofile", "config"):
        (h / sub).mkdir(parents=True, exist_ok=True)
    e["GOROOT"] = str(goroot())
    e["GOPATH"] = str(h / "gopath")
    e["GOMODCACHE"] = str(h / "gomodcache")
    e["GOCACHE"] = str(h / "gocache")
    e["GOTMPDIR"] = str(h / "gotmp")
    e["GOBIN"] = str(h / "gobin")
    e["GOENV"] = str(h / "config" / "go.env")
    e["GOTOOLCHAIN"] = "local"
    e["GOTELEMETRY"] = "off"
    e["APPDATA"] = str(h / "appdata" / "Roaming")
    e["LOCALAPPDATA"] = str(h / "appdata" / "Local")
    e["USERPROFILE"] = str(h / "userprofile")
    e["HOME"] = str(h / "userprofile")
    paths = [str(goroot() / "bin"), str(h / "gobin")]
    if nsis_dir().is_dir():
        paths.append(str(nsis_dir()))
    e["PATH"] = os.pathsep.join([*paths, e.get("PATH", "")])
    e["MSBUILDDISABLENODEREUSE"] = "1"
    e["KUI_MSVC_MAX_CL_PROCESSES"] = "4"
    tmp = bench_tmp()
    e["TEMP"] = e["TMP"] = tmp
    proxy = os.environ.get("BENCH_PROXY")
    if proxy:
        e["HTTPS_PROXY"] = proxy        # 显式指定的代理优先于继承来的
        e["HTTP_PROXY"] = proxy
    return e


def _go_version() -> str:
    exe = go_exe()
    if not exe.is_file():
        return ""
    r = subprocess.run([str(exe), "version"], capture_output=True, text=True, env=env())
    return r.stdout.strip()


def ensure_go() -> Path:
    """返回 go.exe；没有（或版本不对）就下载、核对、解压。"""
    if go_exe().is_file() and f"go{GO_VERSION} " in _go_version() + " ":
        return go_exe()
    z = download(GO_ZIP_URL, home() / "downloads" / GO_ZIP_NAME, GO_ZIP_SHA256)
    if sha256_file(z) != GO_ZIP_SHA256:
        raise SystemExit(f"{GO_ZIP_NAME} 的 SHA-256 不符")
    if goroot().exists():
        raise SystemExit(f"{goroot()} 已存在但版本不是 go{GO_VERSION}；请手工确认后删除")
    home().mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z) as zf:
        zf.extractall(home())          # 压缩包顶层目录就是 go/
    return go_exe()


def ensure() -> Path:
    """Go + Wails CLI（固定版本）都就绪后返回 wails3.exe。"""
    go = ensure_go()
    w = wails_exe()
    if w.is_file():
        r = subprocess.run([str(w), "version"], capture_output=True, text=True, env=env())
        if WAILS_VERSION in (r.stdout + r.stderr):
            return w
    subprocess.run([str(go), "install", f"{WAILS_MODULE}@{WAILS_VERSION}"], check=True, env=env())
    if not w.is_file():
        raise SystemExit(f"go install 之后没有 {w}")
    return w


def ensure_nsis() -> Path:
    """返回 makensis.exe；没有就下载、核对、解压到数据盘（只给 `wails3 package` 用，不装进系统）。"""
    exe = nsis_dir() / "makensis.exe"
    if exe.is_file():
        return exe
    z = download(NSIS_ZIP_URL, home() / "downloads" / NSIS_ZIP_NAME, NSIS_ZIP_SHA256)
    if sha256_file(z) != NSIS_ZIP_SHA256:
        raise SystemExit(f"{NSIS_ZIP_NAME} 的 SHA-256 不符")
    (home() / "nsis").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z) as zf:
        zf.extractall(home() / "nsis")
    if not exe.is_file():
        raise SystemExit(f"解压后没有 {exe}")
    return exe


def run(args: list[str], cwd: Path | None = None, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([str(ensure()), *args], cwd=cwd, env=env(), **kw)


if __name__ == "__main__":
    print(ensure())
    print(subprocess.run([str(go_exe()), "version"], capture_output=True, text=True, env=env()).stdout)
    print(subprocess.run([str(wails_exe()), "version"], capture_output=True, text=True, env=env()))
