// 壳（Electron / Tauri / Wails）与页面之间的适配层：与框架无关，只依赖壳提供的 window.benchHost。
// 壳不提供 window.benchHost 时（直接在浏览器里打开）什么都不做，页面行为与参考实现一致。
//
// window.benchHost 的约定（由各壳的桥接代码实现，Electron 见 impl/electron/src/preload.js）：
//   now()                    → 当前时刻，Windows QueryPerformanceCounter 的原始计数（number）
//   ready(t)                 → 内容已建好（t = now()）
//   onUpdate(fn)             → 注册「原生侧发来 update 命令」的回调 fn(seq)
//   updated(seq, start, done)→ 回报这次更新：页面开始处理 / 改完 DOM 的 now() 值
//   onDump(fn)               → 注册「dump」回调 fn() → 返回表格文本（§4.2 格式）
(function () {
  "use strict";
  var h = window.benchHost;
  if (!h || !window.bench) return;
  if (h.onUpdate) {
    h.onUpdate(function (seq) {
      var start = h.now();
      if (window.bench.update) window.bench.update(seq);
      var done = h.now();
      h.updated(seq, start, done);
    });
  }
  if (h.onDump) h.onDump(function () { return window.bench.dump ? window.bench.dump() : ""; });
  h.ready(h.now());
})();
