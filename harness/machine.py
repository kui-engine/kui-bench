"""本机信息：CPU、GPU、内存、系统、显示器（分辨率、刷新率、缩放）。每份测量结果都带一份，spec/MACHINE.md（英文）与 MACHINE.zh-CN.md（中文）照它的输出写成。

只记硬件型号与系统版本，不记机器名、用户名、IP 或序列号。
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import json
import platform
import subprocess
import sys

user32 = ctypes.windll.user32
try:
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except (AttributeError, OSError):
    pass


def _cim(cls: str, props: str) -> list[dict]:
    cmd = f"[Console]::OutputEncoding = [Text.Encoding]::UTF8; Get-CimInstance {cls} | Select-Object {props} | ConvertTo-Json -Compress"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, timeout=60)
    text = out.stdout.decode("utf-8", "replace").strip()
    if not text:
        return []
    data = json.loads(text)
    return data if isinstance(data, list) else [data]


class _DEVMODE(ctypes.Structure):
    _fields_ = [("dmDeviceName", wt.WCHAR * 32), ("dmSpecVersion", wt.WORD), ("dmDriverVersion", wt.WORD),
                ("dmSize", wt.WORD), ("dmDriverExtra", wt.WORD), ("dmFields", wt.DWORD),
                ("dmPositionX", ctypes.c_long), ("dmPositionY", ctypes.c_long), ("dmDisplayOrientation", wt.DWORD),
                ("dmDisplayFixedOutput", wt.DWORD), ("dmColor", ctypes.c_short), ("dmDuplex", ctypes.c_short),
                ("dmYResolution", ctypes.c_short), ("dmTTOption", ctypes.c_short), ("dmCollate", ctypes.c_short),
                ("dmFormName", wt.WCHAR * 32), ("dmLogPixels", wt.WORD), ("dmBitsPerPel", wt.DWORD),
                ("dmPelsWidth", wt.DWORD), ("dmPelsHeight", wt.DWORD), ("dmDisplayFlags", wt.DWORD),
                ("dmDisplayFrequency", wt.DWORD), ("_rest", wt.DWORD * 8)]


class _DD(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("DeviceName", wt.WCHAR * 32), ("DeviceString", wt.WCHAR * 128),
                ("StateFlags", wt.DWORD), ("DeviceID", wt.WCHAR * 128), ("DeviceKey", wt.WCHAR * 128)]


def displays() -> list[dict]:
    out = []
    i = 0
    while True:
        d = _DD()
        d.cb = ctypes.sizeof(d)
        if not user32.EnumDisplayDevicesW(None, i, ctypes.byref(d), 0):
            break
        i += 1
        if not d.StateFlags & 1:  # DISPLAY_DEVICE_ATTACHED_TO_DESKTOP
            continue
        dm = _DEVMODE()
        dm.dmSize = ctypes.sizeof(dm)
        user32.EnumDisplaySettingsW(d.DeviceName, -1, ctypes.byref(dm))
        out.append({"adapter": d.DeviceString, "primary": bool(d.StateFlags & 4),
                    "width": dm.dmPelsWidth, "height": dm.dmPelsHeight, "refreshHz": dm.dmDisplayFrequency,
                    "bitsPerPixel": dm.dmBitsPerPel})
    try:
        dpi = user32.GetDpiForSystem()
    except AttributeError:
        dpi = 96
    for d in out:
        d["systemDpi"] = dpi
        d["scalePercent"] = round(dpi * 100 / 96)
    return out


def info() -> dict:
    cpu = _cim("Win32_Processor", "Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed")
    gpu = _cim("Win32_VideoController", "Name,DriverVersion,AdapterRAM")
    mem = _cim("Win32_ComputerSystem", "TotalPhysicalMemory")
    os_ = _cim("Win32_OperatingSystem", "Caption,Version,BuildNumber,OSArchitecture")
    return {
        "cpu": [{"name": c.get("Name", "").strip(), "cores": c.get("NumberOfCores"),
                 "logical": c.get("NumberOfLogicalProcessors"), "maxMHz": c.get("MaxClockSpeed")} for c in cpu],
        "gpu": [{"name": g.get("Name"), "driver": g.get("DriverVersion")} for g in gpu],
        "ramGiB": round(int(mem[0]["TotalPhysicalMemory"]) / 2**30, 1) if mem else None,
        "os": {"caption": os_[0].get("Caption"), "version": os_[0].get("Version"),
               "build": os_[0].get("BuildNumber"), "arch": os_[0].get("OSArchitecture")} if os_ else None,
        "displays": displays(),
        "remoteSession": bool(user32.GetSystemMetrics(0x1000)),
        "python": platform.python_version(),
    }


if __name__ == "__main__":
    sys.stdout.buffer.write((json.dumps(info(), ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
