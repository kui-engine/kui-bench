// 页面载入前由资源服务器中间件注入（<head> 里第一个脚本）：提供 window.benchHost，约定见 impl/web/host.js。
// 与 Electron 的 preload.js、Tauri 的 host_init.js 同位。IPC 走官方的运行时模块 /wails/runtime.js：
// Go → 页面 = 事件系统（Events.On），页面 → Go = 绑定的服务方法（Call.ByName）。
(function () {
  "use strict";
  if (window.benchHost) return;

  // 时钟：契约要求 now() 是 Windows QueryPerformanceCounter 的原始计数，页面里只有 performance.now()。
  // 与 Tauri 相同：同步 XMLHttpRequest 打到 Go 在资源服务器中间件里实现的 /bench/clock（取 QPC 与频率），
  // 按往返最短的一次估计 offset = qpc − 往返中点的 performance.now()。误差 ≈ 最短往返的一半（回报在 BENCH clock 行里）。
  var freq = 10000000, offset = 0, bestRtt = Infinity, ok = false;
  for (var i = 0; i < 8; i++) {
    var x = new XMLHttpRequest();
    var t0 = performance.now();
    try { x.open("GET", "/bench/clock?" + i, false); x.send(); } catch (e) { break; }
    var t1 = performance.now();
    if (x.status !== 200) break;
    var parts = x.responseText.split(" ");
    var rtt = t1 - t0;
    if (rtt < bestRtt) { bestRtt = rtt; freq = Number(parts[1]); offset = Number(parts[0]) - ((t0 + t1) / 2) * freq / 1000; ok = true; }
  }
  var now = function () { return Math.round(offset + performance.now() * freq / 1000); };

  // 运行时模块（/wails/runtime.js，页面由中间件注入了 <script type="module">；这里 import() 的是同一个模块实例）
  var rt = null, queue = [];
  import("/wails/runtime.js").then(function (m) {
    rt = m;
    var q = queue; queue = [];
    q.forEach(function (f) { f(m); });
  });
  var whenRt = function (f) { if (rt) f(rt); else queue.push(f); };
  var call = function (method, args) { whenRt(function (m) { m.Call.ByName("main.BenchService." + method, ...args); }); };

  window.benchHost = {
    now: now,
    ready: function (t) { call("Ready", [t, ok ? bestRtt : -1]); },
    onUpdate: function (fn) {
      window.__benchEval = fn; // 对照组 --update-path eval：Go 用 window.ExecJS 直接调它
      whenRt(function (m) { m.Events.On("bench:update", function (e) { fn(e.data); }); });
    },
    updated: function (seq, start, done) { call("Updated", [seq, start, done]); },
    onDump: function (fn) {
      whenRt(function (m) { m.Events.On("bench:dump", function () { call("DumpResult", [fn()]); }); });
    }
  };
})();
