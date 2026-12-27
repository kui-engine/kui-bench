// kui-bench 参考实现的脚本（纯 JS，不依赖框架）。数据算法与 harness/benchdata.py、spec/SPEC.md §4 相同。
// 地址参数：?theme=light|dark  &rows=10000  &table=full|virtual  &logPreload=0  &logInterval=50  &logMax=1000
// 供 Electron / Tauri / Wails 复用的入口：window.bench.update(seq)、window.bench.dump()、window.bench.appendLog()。
//
// 与 reference/bench.js 的差别（impl/web/README.md 与 spec/SPEC.md §7.2 逐条记账）：
//   新增 table=virtual：表体只保留视口内的一组行（手写的窗口化，对照组）；默认 table=full，与参考实现相同（1 万个真实 div.row）。
(function () {
  "use strict";
  var q = new URLSearchParams(location.search);
  var theme = q.get("theme") === "dark" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", theme);

  var SYL = ["ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo"];
  var STATUS = ["运行中", "已暂停", "异常", "已完成"];
  var REGION = ["cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"];
  var LEVEL = ["INFO", "INFO", "INFO", "INFO", "DEBUG", "DEBUG", "WARN", "ERROR"];
  var SRC = ["gateway", "scheduler", "storage", "auth", "billing", "worker"];
  var VERB = ["接收", "完成", "重试", "转发", "丢弃", "缓存"];

  function rng(seed) {
    var s = seed >>> 0;
    return function () {
      var x = s;
      x = (x ^ (x << 13)) >>> 0;
      x = (x ^ (x >>> 17)) >>> 0;
      x = (x ^ (x << 5)) >>> 0;
      s = x;
      return x;
    };
  }
  function pad(n, w) { var s = String(n); while (s.length < w) s = "0" + s; return s; }
  function money(c) { return Math.floor(c / 100) + "." + pad(c % 100, 2); }
  function clock(t) { return pad(Math.floor(t / 3600), 2) + ":" + pad(Math.floor(t / 60) % 60, 2) + ":" + pad(t % 60, 2); }
  function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }

  function tableRows(n) {
    var next = rng(0x12345678), rows = new Array(n);
    for (var i = 0; i < n; i++) {
      var r = [next(), next(), next(), next(), next(), next(), next()];
      rows[i] = {
        id: String(i + 1),
        name: SYL[r[0] % 16] + SYL[r[1] % 16] + "-" + (100 + r[2] % 900),
        status: STATUS[r[3] % 4],
        region: REGION[r[4] % 6],
        cents: r[5] % 10000000,
        time: clock(r[6] % 86400)
      };
    }
    return rows;
  }
  function updateCents(i, seq) { return (i * 7919 + seq * 104729) % 10000000; }

  var api = {};
  window.bench = api;
  var body = document.body;

  if (body.classList.contains("screen-dashboard")) {
    var n = parseInt(q.get("rows") || "10000", 10);
    var rows = tableRows(n);
    var running = 0, failed = 0, total = 0, max = 0;
    for (var i = 0; i < n; i++) {
      var r = rows[i];
      if (r.status === STATUS[0]) running++;
      if (r.status === STATUS[2]) failed++;
      total += r.cents;
      if (r.cents > max) max = r.cents;
    }
    document.getElementById("card-1-value").textContent = String(running);
    document.getElementById("card-2-value").textContent = String(failed);
    document.getElementById("card-3-value").textContent = money(Math.floor(total / n));
    document.getElementById("card-4-value").textContent = money(max);

    var tbody = document.getElementById("table-body");
    var cellsHtml = function (k) {
      var row = rows[k];
      return '<div class="c c-id">' + row.id + '</div><div class="c c-name">' + esc(row.name) +
        '</div><div class="c c-status">' + row.status + '</div><div class="c c-region">' + row.region +
        '</div><div class="c c-value">' + money(row.cents) + '</div><div class="c c-time">' + row.time + "</div>";
    };
    var refresh = null;  // table=virtual 时：把当前滚动位置对应的那组行重新写一遍
    var valueCells = null;
    if (q.get("table") === "virtual") {
      // 窗口化：撑高的占位块 + 一小组绝对定位的行，随滚动复用（上下各多放 6 行）
      var ROW_H = 32, BUF = 6;
      var spacer = document.createElement("div");
      spacer.style.cssText = "position:relative;height:" + (n * ROW_H) + "px";
      tbody.appendChild(spacer);
      var pool = [], first = -1;
      var viewRows = Math.ceil(536 / ROW_H) + 2 * BUF;
      for (var pi = 0; pi < viewRows && pi < n; pi++) {
        var el = document.createElement("div");
        el.style.cssText = "position:absolute;left:0;right:0;top:0";
        spacer.appendChild(el);
        pool.push(el);
      }
      var fill = function (force) {
        var f = Math.max(0, Math.min(n - pool.length, Math.floor(tbody.scrollTop / ROW_H) - BUF));
        if (f === first && !force) return;
        first = f;
        for (var j = 0; j < pool.length; j++) {
          var k = f + j, e = pool[j];
          e.className = "row" + (k === 2 ? " selected" : "");
          e.style.top = (k * ROW_H) + "px";
          e.innerHTML = cellsHtml(k);
        }
      };
      var pending = false;
      tbody.addEventListener("scroll", function () {
        if (pending) return;
        pending = true;
        requestAnimationFrame(function () { pending = false; fill(false); });
      }, { passive: true });
      refresh = function () { fill(true); };
      fill(true);
    } else {
      var html = [];
      for (var k = 0; k < n; k++) {
        html.push('<div class="row' + (k === 2 ? ' selected" id="row-selected' : '') + '">' + cellsHtml(k) + "</div>");
      }
      tbody.innerHTML = html.join("");
      valueCells = tbody.querySelectorAll(".c-value");
    }

    api.seq = 0;
    api.update = function (seq) {
      var m = Math.min(1000, n);
      for (var i = 0; i < m; i++) {
        rows[i].cents = updateCents(i, seq);
        if (valueCells) valueCells[i].textContent = money(rows[i].cents);
      }
      if (refresh) refresh();
      api.seq = seq;
      body.classList.toggle("upd-odd", seq % 2 === 1);
    };
    api.dump = function () {
      var out = [];
      for (var i = 0; i < n; i++) {
        var r = rows[i];
        out.push(r.id + "\t" + r.name + "\t" + r.status + "\t" + r.region + "\t" + money(r.cents) + "\t" + r.time + "\n");
      }
      return out.join("");
    };
  }

  if (body.classList.contains("screen-settings")) {
    var email = document.getElementById("email");
    var hint = document.getElementById("email-hint");
    var validate = function () {
      var ok = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value);
      email.classList.toggle("invalid", !ok);
      hint.classList.toggle("hidden", ok);
    };
    email.addEventListener("input", validate);
    validate();
    var sw = document.getElementById("auto-update");
    sw.addEventListener("click", function () {
      var on = !sw.classList.contains("on");
      sw.classList.toggle("on", on);
      sw.setAttribute("aria-checked", on ? "true" : "false");
    });
    var slider = document.getElementById("interval");
    var fill = document.getElementById("slider-fill");
    var thumb = document.getElementById("slider-thumb");
    var label = document.getElementById("interval-value");
    var setValue = function (v) {
      v = Math.max(0, Math.min(100, Math.round(v)));
      var px = Math.round(592 * v / 100);
      fill.style.width = px + "px";
      thumb.style.left = (px - 9) + "px";
      label.textContent = v + " 秒";
      slider.setAttribute("aria-valuenow", String(v));
    };
    var drag = function (e) { setValue((e.clientX - slider.getBoundingClientRect().left) / 592 * 100); };
    slider.addEventListener("pointerdown", function (e) { slider.setPointerCapture(e.pointerId); drag(e); });
    slider.addEventListener("pointermove", function (e) { if (slider.hasPointerCapture(e.pointerId)) drag(e); });
  }

  if (body.classList.contains("screen-log")) {
    var preload = parseInt(q.get("logPreload") || "0", 10);
    var interval = parseInt(q.get("logInterval") || "50", 10);
    var maxLines = parseInt(q.get("logMax") || "1000", 10);
    var lb = document.getElementById("log-body");
    var count = document.getElementById("log-count");
    var nextLog = rng(0x9E3779B9), k2 = 0, shown = 0;
    api.appendLog = function () {
      var r = [nextLog(), nextLog(), nextLog(), nextLog(), nextLog()];
      var ms = k2 * 50;
      var t = clock(Math.floor(ms / 1000)) + "." + pad(ms % 1000, 3);
      var lv = LEVEL[r[0] % 8];
      var msg = SRC[r[1] % 6] + " " + VERB[r[2] % 6] + " 请求 #" + (100000 + r[3] % 900000) + " 用时 " + (r[4] % 1000) + " ms";
      var line = document.createElement("div");
      line.className = "ll";
      line.innerHTML = '<span class="lt">' + t + '</span><span class="lv lv-' + lv + '">' + lv + '</span><span class="lm">' + msg + "</span>";
      lb.appendChild(line);
      k2++;
      shown++;
      if (shown > maxLines) { lb.removeChild(lb.firstChild); shown--; }
      count.textContent = k2 + " 行";
      lb.scrollTop = lb.scrollHeight;
    };
    for (var p = 0; p < preload; p++) api.appendLog();
    if (interval > 0) setInterval(api.appendLog, interval);
  }

  body.classList.add("ready");
})();
