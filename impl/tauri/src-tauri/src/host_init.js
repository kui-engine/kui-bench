// 页面载入前由壳注入（Tauri 的 initialization_script）：提供 window.benchHost，约定见 impl/web/host.js。
// 与 Electron 的 preload.js 同位。IPC 走官方的 invoke（页面 → Rust）与 Channel（Rust → 页面）。
(function () {
  "use strict";
  if (window.benchHost) return;
  var inv = function (cmd, args) { return window.__TAURI_INTERNALS__.invoke(cmd, args); };

  // 时钟：契约要求 now() 是 Windows QueryPerformanceCounter 的原始计数，页面里只有 performance.now()。
  // JS 调 Rust 是异步的（invoke 返回 Promise），而页面脚本一口气同步跑完，所以标定用同步 XMLHttpRequest 打到 Rust 注册的
  // 自定义协议 bench://（Windows 上是 http://bench.localhost/）：取 QPC 与频率，按往返最短的一次估计
  // offset = qpc − 往返中点的 performance.now()。误差 ≈ 最短往返的一半（回报在 BENCH clock 行里）。
  var freq = 10000000, offset = 0, bestRtt = Infinity, ok = false;
  for (var i = 0; i < 8; i++) {
    var x = new XMLHttpRequest();
    var t0 = performance.now();
    try { x.open("GET", "http://bench.localhost/clock?" + i, false); x.send(); } catch (e) { break; }
    var t1 = performance.now();
    if (x.status !== 200) break;
    var parts = x.responseText.split(" ");
    var rtt = t1 - t0;
    if (rtt < bestRtt) { bestRtt = rtt; freq = Number(parts[1]); offset = Number(parts[0]) - ((t0 + t1) / 2) * freq / 1000; ok = true; }
  }
  var now = function () { return Math.round(offset + performance.now() * freq / 1000); };

  var Channel = function () { return window.__TAURI__.core.Channel; };
  window.benchHost = {
    now: now,
    ready: function (t) { inv("bench_ready", { t: t, rttMs: ok ? bestRtt : -1 }); },
    onUpdate: function (fn) {
      var ch = new (Channel())();
      ch.onmessage = function (seq) { fn(seq); };
      window.__benchEval = fn; // 对照组 --update-path eval：Rust 用 webview.eval 直接调它
      inv("bench_subscribe_update", { onUpdate: ch });
    },
    updated: function (seq, start, done) { inv("bench_updated", { seq: seq, start: start, done: done }); },
    onDump: function (fn) {
      var ch = new (Channel())();
      ch.onmessage = function () { inv("bench_dump_result", { text: fn() }); };
      inv("bench_subscribe_dump", { onDump: ch });
    }
  };
})();
