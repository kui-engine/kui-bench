"""Windows 侧的小工具：高精度计时、按进程树找窗口、客户区坐标、截屏、后台状态。只用 ctypes / psutil / mss。"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import time

import mss
import numpy as np
import psutil

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
try:  # 让坐标都是物理像素（系统缩放不是 100% 时也不被虚拟化）
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except (AttributeError, OSError):
    pass

_freq = wt.LARGE_INTEGER()
kernel32.QueryPerformanceFrequency(ctypes.byref(_freq))
QPC_FREQ = _freq.value


def qpc() -> int:
    v = wt.LARGE_INTEGER()
    kernel32.QueryPerformanceCounter(ctypes.byref(v))
    return v.value


def qpc_ms(delta_ticks: int) -> float:
    return delta_ticks * 1000.0 / QPC_FREQ


def tree_pids(root: int) -> set[int]:
    try:
        p = psutil.Process(root)
        return {root, *(c.pid for c in p.children(recursive=True))}
    except psutil.NoSuchProcess:
        return set()


EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def windows_of(pids: set[int], title: str | None = "Bench") -> list[int]:
    found = []

    def cb(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value in pids:
            if title is None or window_title(hwnd) == title:
                found.append(hwnd)
        return True

    user32.EnumWindows(EnumWindowsProc(cb), 0)
    return found


def window_title(hwnd: int) -> str:
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value


def client_rect(hwnd: int) -> tuple[int, int, int, int]:
    """客户区在屏幕上的 (left, top, width, height)，物理像素。"""
    r = wt.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    pt = wt.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    return pt.x, pt.y, r.right - r.left, r.bottom - r.top


HWND_TOPMOST, HWND_NOTOPMOST = -1, -2
SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE, SWP_SHOWWINDOW = 0x1, 0x2, 0x10, 0x40


def set_topmost(hwnd: int, on: bool) -> None:
    # 句柄必须按指针宽度传：不声明类型时 Python 整数按 32 位 int 传，-1（HWND_TOPMOST）变成 0x00000000FFFFFFFF 而不是 (HWND)-1，
    # SetWindowPos 静默失败，窗口并没有置顶（第十一轮量 Qt 时发现：别的窗口盖在上面，屏幕截图口径取到了盖住的内容）。
    user32.SetWindowPos(wt.HWND(hwnd), wt.HWND(HWND_TOPMOST if on else HWND_NOTOPMOST), 0, 0, 0, 0,
                        SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE)


def activate(hwnd: int) -> bool:
    """把被测窗口设成前台窗口（取得键盘焦点；输入法的文本服务在窗口第一次取得焦点时载入进程，见 SPEC §6.3）。
    用户在用机器时系统会拒绝抢前台，返回 False；调用方要核对 foreground()["isBench"]。"""
    user32.SetForegroundWindow.argtypes = [wt.HWND]
    return bool(user32.SetForegroundWindow(wt.HWND(hwnd)))


def move_window(hwnd: int, x: int, y: int) -> None:
    user32.SetWindowPos(hwnd, 0, x, y, 0, 0, SWP_NOSIZE | SWP_NOACTIVATE | 0x4)  # SWP_NOZORDER


WM_MOUSEWHEEL = 0x020A


def post_wheel(hwnd: int, screen_x: int, screen_y: int, delta: int) -> None:
    wparam = (delta & 0xFFFF) << 16
    lparam = ((screen_y & 0xFFFF) << 16) | (screen_x & 0xFFFF)
    user32.PostMessageW(hwnd, WM_MOUSEWHEEL, wparam, lparam)


def child_at(hwnd: int, client_x: int, client_y: int) -> int:
    """客户区某点下最深的子窗口（WebView2 / Chromium 的输入窗口在子窗口里），没有子窗口就是 hwnd 自己。"""
    CWP_SKIPINVISIBLE = 0x1
    cur = hwnd
    pt = wt.POINT(client_x, client_y)
    while True:
        child = user32.ChildWindowFromPointEx(cur, pt, CWP_SKIPINVISIBLE)
        if not child or child == cur:
            return cur
        # 换算到子窗口坐标
        user32.MapWindowPoints(cur, child, ctypes.byref(pt), 1)
        cur = child


class Grabber:
    """GDI 截屏（mss，桌面合成后的画面）。grab() 返回 HxWx3 的 RGB uint8。"""

    def __init__(self):
        self.sct = mss.mss()

    def grab(self, left: int, top: int, width: int, height: int) -> np.ndarray:
        shot = self.sct.grab({"left": left, "top": top, "width": width, "height": height})
        arr = np.frombuffer(shot.raw, dtype=np.uint8).reshape(shot.height, shot.width, 4)
        return arr[:, :, 2::-1]

    def close(self):
        self.sct.close()


class FocusHolder:
    """对照用：harness 自己开一个 8 × 8 像素的小窗口放在屏幕右下角并取得前台，再 LockSetForegroundWindow 锁住前台，
    之后起的被测窗口抢不到前台与键盘焦点（文本服务不会因获得焦点而载入）。只在 harness 进程内，不动系统与用户的输入法 / 键盘设置。"""

    def __init__(self):
        import threading
        self.hwnd = 0
        self._ready = threading.Event()
        self._stop = threading.Event()
        self._th = threading.Thread(target=self._run, daemon=True)
        self._th.start()
        self._ready.wait(10)

    def _run(self):
        LRESULT = ctypes.c_ssize_t
        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
        user32.DefWindowProcW.restype = LRESULT
        user32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]

        class WNDCLASS(ctypes.Structure):
            _fields_ = [("style", wt.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int),
                        ("hInstance", wt.HINSTANCE), ("hIcon", wt.HANDLE), ("hCursor", wt.HANDLE), ("hbrBackground", wt.HANDLE),
                        ("lpszMenuName", wt.LPCWSTR), ("lpszClassName", wt.LPCWSTR)]
        self._proc = WNDPROC(lambda h, m, w, l: user32.DefWindowProcW(h, m, w, l))
        kernel32.GetModuleHandleW.restype = wt.HMODULE
        user32.CreateWindowExW.restype = wt.HWND
        user32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                           wt.HWND, wt.HANDLE, wt.HINSTANCE, wt.LPVOID]
        user32.SetForegroundWindow.argtypes = [wt.HWND]
        wc = WNDCLASS()
        wc.lpfnWndProc = self._proc
        wc.hInstance = kernel32.GetModuleHandleW(None)
        wc.lpszClassName = "BenchFocusHolder"
        user32.RegisterClassW(ctypes.byref(wc))
        w, h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
        self.hwnd = user32.CreateWindowExW(0x80, "BenchFocusHolder", "BenchHolder", 0x10000000, w - 8, h - 8, 8, 8, None, None, wc.hInstance, None) or 0  # WS_EX_TOOLWINDOW | WS_VISIBLE
        self.activated = bool(self.hwnd) and bool(user32.SetForegroundWindow(self.hwnd))
        self.locked = bool(user32.LockSetForegroundWindow(1)) if self.activated else False
        self._ready.set()
        msg = wt.MSG()
        while not self._stop.is_set():
            if user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
            else:
                time.sleep(0.02)
        if self.locked:
            user32.LockSetForegroundWindow(2)
        if self.hwnd:
            user32.DestroyWindow(self.hwnd)

    def close(self):
        self._stop.set()
        self._th.join(5)


def foreground() -> dict:
    hwnd = user32.GetForegroundWindow()
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    try:
        name = psutil.Process(pid.value).name()
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        name = None
    # 只记进程名与是否是被测窗口，不记标题：别的程序的窗口标题可能带用户的私人内容，原始 JSON 会进仓库
    return {"process": name, "isBench": bool(hwnd) and window_title(hwnd) == "Bench"}


def cursor() -> list[int]:
    pt = wt.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return [pt.x, pt.y]


def desktop_displayed() -> bool:
    """桌面画面是否在合成：远程桌面客户端最小化或锁屏时屏幕 DC 读不出像素（GetPixel 返回 CLR_INVALID）。"""
    hdc = user32.GetDC(0)
    try:
        return (ctypes.windll.gdi32.GetPixel(hdc, 0, 0) & 0xFFFFFFFF) != 0xFFFFFFFF
    finally:
        user32.ReleaseDC(0, hdc)


def environment(sample_s: float = 1.0) -> dict:
    """测量前的后台状态：VirtualBox 是否在跑、前台窗口、系统 CPU、可用内存、远程会话、桌面是否在合成、光标。"""
    vprocs = [p for p in psutil.process_iter(["name"])
              if p.info["name"] and p.info["name"].lower().startswith(("virtualboxvm", "vboxheadless", "vboxsvc"))]
    vbox = sorted({p.info["name"] for p in vprocs})
    for p in vprocs:   # 第 19 轮起：虚拟机进程在采样间隔里实际占了多少 CPU（% of 一个逻辑核）
        try:
            p.cpu_percent(None)
        except psutil.Error:
            pass
    vm = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=sample_s)
    vbox_cpu = 0.0
    for p in vprocs:
        try:
            vbox_cpu += p.cpu_percent(None)
        except psutil.Error:
            pass
    return {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "cpuPercent": cpu,
        "virtualBoxCpuPercentOfOneCore": round(vbox_cpu, 1),
        "availableMemoryMiB": round(vm.available / 2**20),
        "virtualBox": vbox,
        "foreground": foreground(),
        "remoteSession": bool(user32.GetSystemMetrics(0x1000)),
        "desktopDisplayed": desktop_displayed(),
        "cursor": cursor(),
    }
