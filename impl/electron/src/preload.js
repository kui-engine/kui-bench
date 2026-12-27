// 预加载脚本：官方推荐的 contextBridge + ipcRenderer，把 window.benchHost 交给页面（约定见 impl/web/host.js）。
const { contextBridge, ipcRenderer } = require('electron');

// now()：QueryPerformanceCounter 的原始计数。沙箱里的 preload 没有 Node 的 hrtime，
// 用 performance.now()（单调、微秒级）加一个与主进程 hrtime 的偏移：加载时向主进程校准一次（同步 IPC，往返约 0.1 ms，
// 误差计入「页面时刻」的测量，写进 spec/SPEC.md §7.2）。
const arg = process.argv.find((a) => a.startsWith('--bench-qpc-freq='));
const QPC_FREQ = arg ? parseInt(arg.split('=')[1], 10) : 10000000; // 主进程经 additionalArguments 传来（来自测量脚本的环境变量）
const t0 = performance.now();
const hr0 = BigInt(ipcRenderer.sendSync('bench:hr'));
const t1 = performance.now();
const offsetNs = hr0 - BigInt(Math.round(((t0 + t1) / 2) * 1e6)); // 主进程 hrtime(ns) = performance.now()(ns) + offsetNs
const now = () => Number(((BigInt(Math.round(performance.now() * 1e6)) + offsetNs) * BigInt(QPC_FREQ)) / 1000000000n);

contextBridge.exposeInMainWorld('benchHost', {
  now,
  ready: (t) => ipcRenderer.send('bench:ready', t),
  onUpdate: (fn) => ipcRenderer.on('bench:update', (_e, seq) => fn(seq)),
  updated: (seq, start, done) => ipcRenderer.send('bench:updated', seq, start, done),
  onDump: (fn) => ipcRenderer.on('bench:dump', () => ipcRenderer.send('bench:dump-result', fn())),
});
