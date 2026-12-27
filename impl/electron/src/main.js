// kui-bench 的 Electron 实现：主进程。契约见 spec/SPEC.md §5。
// 官方推荐写法：Electron Forge 模板（create-electron-app）+ BrowserWindow + preload（contextBridge）+ ipcMain / ipcRenderer，
// contextIsolation 开、nodeIntegration 关、sandbox 开（默认值）。页面是 impl/web 里的共用前端。
const T0 = process.hrtime.bigint(); // 主进程脚本的第一行：「进程入口最早能取到的时刻」

const { app, BrowserWindow, ipcMain, Menu } = require('electron');
const fs = require('node:fs');
const path = require('node:path');

// 与测量脚本共用的时钟：Node 的 hrtime 在 Windows 上就是 QueryPerformanceCounter 换算成纳秒，
// 这里按测量脚本经环境变量给的频率换回原始计数（默认 10 MHz）。
const QPC_FREQ = BigInt(process.env.BENCH_QPC_FREQ || '10000000');
const qpcOf = (ns) => Number((ns * QPC_FREQ) / 1000000000n);
const qpc = () => qpcOf(process.hrtime.bigint());

// Windows Squirrel 安装 / 卸载事件（Forge 模板自带）；不是安装事件时不影响启动
if (require('electron-squirrel-startup')) app.quit();

function parseArgs(argv) {
  const o = {
    screen: 'dashboard', theme: 'light', rows: 10000, logPreload: 0, logInterval: 50, logMax: 1000,
    dumpData: '', tableMode: 'full', cdp: 0,
  };
  for (let i = 0; i < argv.length - 1; i++) {
    const k = argv[i], v = argv[i + 1];
    switch (k) {
      case '--screen': o.screen = v; i++; break;
      case '--theme': o.theme = v; i++; break;
      case '--rows': o.rows = parseInt(v, 10); i++; break;
      case '--log-preload': o.logPreload = parseInt(v, 10); i++; break;
      case '--log-interval': o.logInterval = parseInt(v, 10); i++; break;
      case '--log-max': o.logMax = parseInt(v, 10); i++; break;
      case '--dump-data': o.dumpData = v; i++; break;
      case '--table-mode': o.tableMode = v; i++; break;
      case '--bench-cdp': o.cdp = parseInt(v, 10); i++; break;
      default: break;
    }
  }
  return o;
}
const opts = parseArgs(process.argv.slice(1));

// 用户数据目录（缓存、GPU 着色器缓存等）：默认在 %APPDATA%（系统盘），测评机的系统盘几乎没有空间，
// 测量脚本经 BENCH_DATA_DIR 指到数据盘上一个固定目录（跨轮保留，与已安装应用的「第二次起」状态相同）。
if (process.env.BENCH_DATA_DIR) app.setPath('userData', path.join(process.env.BENCH_DATA_DIR, 'electron'));

// 后备取图（只在桌面不在合成时用）：Chromium 自带的远程调试端口，harness 经 CDP 的 Page.captureScreenshot 取图
const CDP_PORT = 9341;
if (opts.cdp) app.commandLine.appendSwitch('remote-debugging-port', String(CDP_PORT));

const stamps = { start: qpcOf(T0) };
function emit(line) {
  fs.writeSync(1, line + '\n'); // 同步写，立即 flush
}

let win = null;
let readySent = false;
const pending = new Map(); // seq → recv 时刻
let dumpWaiters = [];

function readyLine(built) {
  const parts = ['BENCH', 'ready', `start=${stamps.start}`, `ready=${built}`,
    `init=${stamps.init}`, `window=${stamps.window}`, `loaded=${stamps.loaded}`, `built=${built}`];
  emit(parts.join(' '));
}

function requestDump(file, announce) {
  return new Promise((resolve) => {
    dumpWaiters.push((text) => {
      try {
        fs.writeFileSync(file, text, 'utf8');
        if (announce) emit('BENCH dumped ok');
      } catch (e) {
        if (announce) emit('BENCH dumped fail');
      }
      resolve();
    });
    win.webContents.send('bench:dump');
  });
}

function handleCommand(line, tRecv) {
  const recv = qpcOf(tRecv); // 后台线程读到这一行的时刻
  const parts = line.trim().split(/\s+/);
  if (parts[0] === 'update') {
    const seq = (handleCommand.seq = (handleCommand.seq || 0) + 1);
    pending.set(seq, recv);
    win.webContents.send('bench:update', seq);
  } else if (parts[0] === 'dump') {
    const file = line.trim().slice(4).trim();
    requestDump(file, true); // stdin 的 dump 命令才打 BENCH dumped；启动参数 --dump-data 不打
  } else if (parts[0] === 'quit') {
    app.quit();
  }
}

// stdin 在后台线程读（契约要求不阻塞 UI 线程）。Electron 的 GUI 主进程里 process.stdin 在管道上是个空壳 Readable，
// 立刻收到 end，所以用 worker_threads 里的阻塞 fs.readSync(0)，读到一行就带着 hrtime 交回主线程。
// 这个线程必须等窗口首次渲染完成（ready-to-show）且页面报告就绪之后才启动：实测它在线程里同步等管道时，
// Chromium 此后再起子进程（渲染 / GPU）会卡住（推断是对同一个管道句柄的同步 I/O 互相等待），应用从此不响应；
// 先起窗口、后读管道则正常。命令在管道里排队，不会丢。
const STDIN_WORKER = `
const { parentPort } = require('node:worker_threads');
const fs = require('node:fs');
const buf = Buffer.alloc(65536);
let acc = '';
for (;;) {
  let n = 0;
  try { n = fs.readSync(0, buf, 0, buf.length, null); } catch (e) { if (e.code === 'EAGAIN') continue; if (e.code === 'EOF') break; break; }
  if (n === 0) break;
  acc += buf.toString('utf8', 0, n);
  let nl;
  while ((nl = acc.indexOf('\\n')) >= 0) {
    const line = acc.slice(0, nl);
    acc = acc.slice(nl + 1);
    if (line.trim()) parentPort.postMessage({ line, t: process.hrtime.bigint() });
  }
}
parentPort.postMessage({ eof: true });
`;

let stdinStarted = false;
let readyToShow = false;
function maybeStartStdin() {
  if (stdinStarted || !readyToShow || !readySent) return;
  stdinStarted = true;
  startStdin();
}

function startStdin() {
  const { Worker } = require('node:worker_threads');
  const w = new Worker(STDIN_WORKER, { eval: true });
  w.on('message', (m) => {
    if (m.eof) { app.quit(); return; }
    handleCommand(m.line, m.t);
  });
}

function createWindow() {
  win = new BrowserWindow({
    width: 1280,
    height: 800,
    useContentSize: true, // 客户区 1280 × 800
    resizable: false,
    maximizable: false,
    fullscreenable: false,
    title: 'Bench',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      additionalArguments: [`--bench-qpc-freq=${QPC_FREQ}`],
    },
  });
  stamps.window = qpc();
  // 页面或 preload 出错时写到 stderr（测量脚本把它存进日志）
  win.webContents.on('preload-error', (_e, file, err) => process.stderr.write(`[preload-error] ${file}: ${err && err.stack}
`));
  win.webContents.on('console-message', (e) => { if (e.level === 'error' || e.level === 'warning') process.stderr.write(`[console ${e.level}] ${e.message}
`); });
  const q = new URLSearchParams({
    theme: opts.theme, rows: String(opts.rows), logPreload: String(opts.logPreload),
    logInterval: String(opts.logInterval), logMax: String(opts.logMax), table: opts.tableMode,
  });
  win.loadFile(path.join(__dirname, '..', 'web', `${opts.screen === 'log' ? 'log' : opts.screen === 'settings' ? 'settings' : 'dashboard'}.html`),
    { search: q.toString() });
  win.once('ready-to-show', () => { readyToShow = true; maybeStartStdin(); });
  win.webContents.on('did-navigate', () => { stamps.loaded = qpc(); }); // 文档提交（开始解析）；之后是解析 + 脚本建内容
  win.on('closed', () => { win = null; });
}

// 页面 → 主进程
ipcMain.on('bench:ready', (_e, t) => {
  if (readySent) return;
  readySent = true;
  readyLine(typeof t === 'number' ? t : qpc());
  if (opts.cdp) emit(`BENCH devtools port=${CDP_PORT}`);
  if (opts.dumpData) requestDump(opts.dumpData);
  maybeStartStdin();
});
ipcMain.on('bench:updated', (_e, seq, start, done) => {
  const recv = pending.get(seq);
  pending.delete(seq);
  emit(`BENCH update seq=${seq} recv=${recv} start=${start} done=${done}`);
});
ipcMain.on('bench:dump-result', (_e, text) => {
  const w = dumpWaiters.shift();
  if (w) w(text);
});
ipcMain.on('bench:hr', (e) => { e.returnValue = process.hrtime.bigint().toString(); }); // preload 校准时钟用

app.whenReady().then(() => {
  stamps.init = qpc();
  Menu.setApplicationMenu(null); // 与其他框架一样没有菜单栏
  createWindow();
});

app.on('window-all-closed', () => app.quit());
app.on('will-quit', () => emit('BENCH exit'));
