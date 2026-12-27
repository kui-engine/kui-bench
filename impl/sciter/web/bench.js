// kui-bench 的 Sciter.JS 页面脚本（QuickJS，Sciter 自带的 JSX / Reactor 与 behavior:virtual-list；不引入任何外部库）。
//
// 分工（spec/SPEC.md §7.3）：
//   - 窗口、命令行、stdin、测量打点、日志流、整表（table-mode=full）对照组由原生 C++ 宿主做（main.cpp，直接改 DOM）；
//   - 仪表盘的虚拟列表（主实现）按官方推荐写法由脚本持有数据并渲染：class Tape extends Element + oncontentrequired，
//     原生侧收到 stdin 的 update 后调用脚本函数 benchUpdate(seq)；
//   - 设置屏的交互（邮箱校验、开关、滑块）由脚本做。
// 数据算法与 harness/benchdata.py、impl/web/bench.js 相同（xorshift32，种子见 spec/SPEC.md §4）。

var cfg = Window.this.xcall("config");   // { screen, theme, rows, tableMode }

var SYL = ["ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo"];
var STATUS = ["运行中", "已暂停", "异常", "已完成"];
var REGION = ["cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"];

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
function updateCents(i, seq) { return (i * 7919 + seq * 104729) % 10000000; }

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

// About 署名（Sciter 引擎 EULA 第 1 条）：点侧栏「帮助」切换显示
document.$("#nav-help").on("click", function () {
  var a = document.$("#about");
  if (a.hasAttribute("hidden")) a.removeAttribute("hidden"); else a.setAttribute("hidden", "");
});

// ---------------------------------------------------------------- 仪表盘：behavior:virtual-list（CSS 里 #table-body[virtual] { behavior: virtual-list; prototype: Tape; }）
var bench = { rows: [] };
var readyReported = false;


if (cfg.screen == "dashboard" && cfg.tableMode == "virtual") {
  bench.rows = tableRows(cfg.rows);
  (function () {
    var n = bench.rows.length, running = 0, failed = 0, total = 0, max = 0;
    for (var i = 0; i < n; i++) {
      var r = bench.rows[i];
      if (r.status === STATUS[0]) running++;
      if (r.status === STATUS[2]) failed++;
      total += r.cents;
      if (r.cents > max) max = r.cents;
    }
    document.$("#card-1-value").innerText = String(running);
    document.$("#card-2-value").innerText = String(failed);
    document.$("#card-3-value").innerText = money(Math.floor(total / n));
    document.$("#card-4-value").innerText = money(max);
  })();
}

class Tape extends Element {
  renderItem(index) {
    var r = bench.rows[index];
    var cells = [
      <div class="c c-id">{r.id}</div>,
      <div class="c c-name">{r.name}</div>,
      <div class="c c-status">{r.status}</div>,
      <div class="c c-region">{r.region}</div>,
      <div class="c c-value">{money(r.cents)}</div>,
      <div class="c c-time">{r.time}</div>
    ];
    return index === 2
      ? <div class="row selected" id="row-selected" key={index} data-i={index}>{cells}</div>
      : <div class="row" key={index} data-i={index}>{cells}</div>;
  }

  // 向下滚：在末尾追加
  appendElements(index, n) {
    if (index === undefined) index = 0;
    var total = bench.rows.length, elements = [];
    for (var i = 0; i < n; ++i, ++index) {
      if (index >= total) break;
      elements.push(this.renderItem(index));
    }
    this.append(elements);
    return { moreafter: total - index };
  }

  // 向上滚：在开头插入
  prependElements(index, n) {
    if (index === undefined) index = bench.rows.length - 1;
    var elements = [];
    for (var i = 0; i < n; ++i, --index) {
      if (index < 0) break;
      elements.push(this.renderItem(index));
    }
    elements.reverse();
    this.prepend(elements);
    return { morebefore: index < 0 ? 0 : index + 1 };
  }

  // 跳到某条
  replaceElements(index, n) {
    var total = bench.rows.length, start = index, elements = [];
    for (var i = 0; i < n; ++i, ++index) {
      if (index >= total) break;
      elements.push(this.renderItem(index));
    }
    this.patch(elements);
    return { morebefore: start <= 0 ? 0 : start, moreafter: total - index };
  }

  oncontentrequired(evt) {
    var d = evt.data;
    if (d.where > 0) evt.data = this.appendElements(d.start, d.length);
    else if (d.where < 0) evt.data = this.prependElements(d.start, d.length);
    else evt.data = this.replaceElements(d.start, d.length);
    if (!readyReported) {           // 第一批行建好 = 内容就绪
      readyReported = true;
      Window.this.xcall("ready", Window.this.graphicsBackend);
    }
    return true;
  }
}

// 原生侧收到 stdin 的 update 后调用：改数据（前 1000 行），再按官方示例的写法重渲染滑动窗口里的行（patch）
function benchUpdate(seq) {
  var rows = bench.rows, m = Math.min(1000, rows.length);
  for (var i = 0; i < m; i++) rows[i].cents = updateCents(i, seq);
  var list = document.$("#table-body");
  var first = list.vlist.firstBufferIndex, last = list.vlist.lastBufferIndex, items = [];
  for (var k = first; k <= last; ++k) items.push(list.renderItem(k));
  list.patch(items);
}

function benchDump() {
  var out = [], rows = bench.rows;
  for (var i = 0; i < rows.length; i++) {
    var r = rows[i];
    out.push(r.id + "\t" + r.name + "\t" + r.status + "\t" + r.region + "\t" + money(r.cents) + "\t" + r.time + "\n");
  }
  return out.join("");
}

// ---------------------------------------------------------------- 设置屏
if (cfg.screen == "settings") {
  var email = document.$("#email"), hint = document.$("#email-hint");
  var validate = function () {
    var ok = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value);
    email.classList.toggle("invalid", !ok);
    hint.classList.toggle("hidden", ok);
  };
  email.on("input", validate);
  validate();

  var sw = document.$("#auto-update");
  sw.on("click", function () {
    var on = !sw.classList.contains("on");
    sw.classList.toggle("on", on);
    sw.attributes["aria-checked"] = on ? "true" : "false";
  });

  var slider = document.$("#interval"), fill = document.$("#slider-fill"), thumb = document.$("#slider-thumb"), label = document.$("#interval-value");
  var setValue = function (v) {
    v = Math.max(0, Math.min(100, Math.round(v)));
    var px = Math.round(592 * v / 100);
    fill.style.width = px + "px";
    thumb.style.left = (px - 9) + "px";
    label.innerText = v + " 秒";
    slider.attributes["aria-valuenow"] = String(v);
  };
  var dragging = false;
  slider.on("mousedown", function (e) { dragging = true; slider.state.capture(true); setValue(e.x / 592 * 100); });
  slider.on("mousemove", function (e) { if (dragging) setValue(e.x / 592 * 100); });
  slider.on("mouseup", function () { dragging = false; slider.state.capture(false); });
}

// 后备取图（桌面不在合成、GDI 截屏不可用时）：引擎把根元素渲染到 1280 × 800 位图，返回 PNG 字节
function benchShot() {
  var img = new Graphics.Image(1280, 800, document.documentElement);
  return img.toBytes("png");
}
