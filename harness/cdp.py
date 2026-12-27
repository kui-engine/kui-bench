"""KUI 专用：经它自带的 DevTools（CDP 风格）取渲染结果截图。

只在桌面画面不可用（远程桌面客户端最小化、锁屏）时作为 KUI 保真度的后备取图法：它读的是 KUI 自己渲染出的帧，
不经过系统合成，所以和「屏幕上看到的」可能不同；跨框架对比以屏幕截图为准，用了这条路的结果会标 capture=devtools。
DevTools 的地址里带访问令牌，这里只在内存里用，不写进任何日志或结果文件。
"""
from __future__ import annotations

import json
import urllib.request

import websocket  # websocket-client

_NOPROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _ws_url(port: int) -> str:
    with _NOPROXY.open(f"http://127.0.0.1:{port}/json", timeout=5) as r:
        targets = json.loads(r.read().decode("utf-8"))
    # /json 会把本机所有 KUI 程序都列出来；只要端口相同的那一个
    for t in targets:
        ws = t.get("webSocketDebuggerUrl", "")
        if f":{port}/" in ws:
            return ws.replace("localhost", "127.0.0.1")
    raise RuntimeError(f"端口 {port} 上没有 KUI DevTools 目标")


def call(port: int, method: str, params: dict | None = None, timeout: float = 15.0) -> dict:
    ws = websocket.create_connection(_ws_url(port), timeout=timeout, http_proxy_host=None,
                                     suppress_origin=True)
    try:
        ws.send(json.dumps({"id": 1, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == 1:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})
    finally:
        ws.close()


def screenshot(port: int) -> str:
    """返回 PNG 的 base64。"""
    return call(port, "Page.captureScreenshot")["data"]
