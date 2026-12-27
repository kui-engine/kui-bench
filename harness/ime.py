"""进程里输入法模块的探测（第十九轮：内存读数与会话输入法有关，见 spec/SPEC.md §6.3 / §7.10）。

只读：用 EnumProcessModulesEx（LIST_MODULES_ALL）列出进程已载入的模块，按文件名判断有没有输入法的 DLL。
不改系统与用户的输入法设置（默认输入法、键盘布局、语言栏都不动）。

判据（文件名小写，路径只用来排除不相干的）：
  搜狗：名字含 sogou / sgim / sgtool / sgpy / sgdyn（搜狗把拼音引擎、词库转换、tsf 前端都放在 SogouInput 目录里）
  微软拼音 / 其他 TSF 文本服务：msime、chsime、mspy、msctfime、tiptsf（msctf.dll / imm32.dll 是所有 GUI 进程都载入的，不算）
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt

import psutil

_psapi = ctypes.WinDLL("psapi", use_last_error=True)
_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_psapi.EnumProcessModulesEx.argtypes = [wt.HANDLE, ctypes.POINTER(wt.HMODULE), wt.DWORD, ctypes.POINTER(wt.DWORD), wt.DWORD]
_psapi.GetModuleFileNameExW.argtypes = [wt.HANDLE, wt.HMODULE, wt.LPWSTR, wt.DWORD]
_k32.OpenProcess.restype = wt.HANDLE
_k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
_k32.CloseHandle.argtypes = [wt.HANDLE]
PROCESS_QUERY_INFORMATION, PROCESS_VM_READ = 0x0400, 0x0010
LIST_MODULES_ALL = 0x03

SOGOU = ("sogou", "sgim", "sgtool", "sgpy", "sgdyn")
MS_IME = ("msime", "chsime", "mspy", "msctfime", "tiptsf")


def modules(pid: int) -> list[str]:
    """进程已载入的模块完整路径；打不开（权限 / 已退出）返回空列表。"""
    h = _k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
    if not h:
        return []
    try:
        need = wt.DWORD()
        n = 1024
        while True:
            arr = (wt.HMODULE * n)()
            if not _psapi.EnumProcessModulesEx(h, arr, ctypes.sizeof(arr), ctypes.byref(need), LIST_MODULES_ALL):
                return []
            if need.value <= ctypes.sizeof(arr):
                break
            n = need.value // ctypes.sizeof(wt.HMODULE) + 64
        out = []
        buf = ctypes.create_unicode_buffer(1024)
        for i in range(need.value // ctypes.sizeof(wt.HMODULE)):
            if _psapi.GetModuleFileNameExW(h, arr[i], buf, 1024):
                out.append(buf.value)
        return out
    finally:
        _k32.CloseHandle(h)


def _base(path: str) -> str:
    return path.replace("\\", "/").rsplit("/", 1)[-1].lower()


def mapped_files(pid: int) -> list[str]:
    """进程里内存映射的文件（含非 DLL 的词库 / 数据文件，如搜狗的 sgim_*.bin）；DLL 以外的映射 EnumProcessModules 看不到。"""
    try:
        return sorted({m.path for m in psutil.Process(pid).memory_maps(grouped=False) if m.path})
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return []


def classify(mods: list[str], maps: list[str] | None = None) -> dict:
    names = [_base(m) for m in mods]
    sg = sorted({n for n in names if any(k in n for k in SOGOU)})
    ms = sorted({n for n in names if any(k in n for k in MS_IME)})
    mapped = sorted({_base(m) for m in (maps or []) if any(k in _base(m) for k in SOGOU)})
    return {"modules": len(mods), "sogou": sg, "msIme": ms, "sogouMapped": mapped}


def tree_state(pids: set[int]) -> dict:
    """进程树各进程的输入法模块状态：搜狗 / 微软输入法模块是否在任一进程里、各进程模块数。"""
    per = []
    for pid in sorted(pids):
        try:
            name = psutil.Process(pid).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        c = classify(modules(pid), mapped_files(pid))
        per.append({"pid": pid, "name": name, "modules": c["modules"], "sogouModules": len(c["sogou"]), "sogouMappedFiles": len(c["sogouMapped"]),
                    "msImeModules": len(c["msIme"])})
    return {
        "sogouLoaded": any(p["sogouModules"] or p["sogouMappedFiles"] for p in per),
        "msImeLoaded": any(p["msImeModules"] for p in per),
        "totalModules": sum(p["modules"] for p in per),
        "processes": per,
    }
