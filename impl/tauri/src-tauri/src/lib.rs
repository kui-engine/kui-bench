// kui-bench 的 Tauri 实现：契约见 spec/SPEC.md §5。
// 官方推荐写法：create-tauri-app 的 vanilla 模板 + WebviewWindowBuilder + 命令（invoke）+ Channel；
// 页面是 impl/web 里的共用前端，经 initialization_script 注入的 window.benchHost 与壳通信（host_init.js）。
use std::collections::{HashMap, VecDeque};
use std::io::{BufRead, Write};
use std::sync::atomic::{AtomicBool, AtomicI64, AtomicU32, Ordering};
use std::sync::{Mutex, OnceLock};

use tauri::ipc::Channel;
use tauri::{AppHandle, Manager, RunEvent, WebviewUrl, WebviewWindowBuilder};

// ---------------------------------------------------------------- QPC（与测量脚本同一时钟）
#[cfg(windows)]
#[link(name = "kernel32")]
unsafe extern "system" {
    fn QueryPerformanceCounter(count: *mut i64) -> i32;
    fn QueryPerformanceFrequency(freq: *mut i64) -> i32;
}

fn qpc() -> i64 {
    let mut v = 0i64;
    #[cfg(windows)]
    unsafe {
        QueryPerformanceCounter(&mut v);
    }
    v
}

fn qpc_freq() -> i64 {
    let mut v = 10_000_000i64;
    #[cfg(windows)]
    unsafe {
        QueryPerformanceFrequency(&mut v);
    }
    v
}

fn emit(line: &str) {
    let out = std::io::stdout();
    let mut o = out.lock();
    let _ = writeln!(o, "{line}");
    let _ = o.flush(); // 立即 flush
}

// ---------------------------------------------------------------- 启动参数
struct Opts {
    screen: String,
    theme: String,
    rows: u32,
    log_preload: u32,
    log_interval: u32,
    log_max: u32,
    dump_data: String,
    table_mode: String,
    cdp: bool,
    eval_path: bool, // --update-path eval：对照组，Rust 用 webview.eval 把 seq 推给页面（默认是 Channel）
}

fn parse_args() -> Opts {
    let mut o = Opts {
        screen: "dashboard".into(),
        theme: "light".into(),
        rows: 10000,
        log_preload: 0,
        log_interval: 50,
        log_max: 1000,
        dump_data: String::new(),
        table_mode: "full".into(),
        cdp: false,
        eval_path: false,
    };
    let a: Vec<String> = std::env::args().skip(1).collect();
    let mut i = 0;
    while i + 1 < a.len() {
        let (k, v) = (a[i].as_str(), a[i + 1].clone());
        match k {
            "--screen" => o.screen = v,
            "--theme" => o.theme = v,
            "--rows" => o.rows = v.parse().unwrap_or(10000),
            "--log-preload" => o.log_preload = v.parse().unwrap_or(0),
            "--log-interval" => o.log_interval = v.parse().unwrap_or(50),
            "--log-max" => o.log_max = v.parse().unwrap_or(1000),
            "--dump-data" => o.dump_data = v,
            "--table-mode" => o.table_mode = v,
            "--bench-cdp" => o.cdp = v != "0",
            "--update-path" => o.eval_path = v == "eval",
            _ => {
                i += 1;
                continue;
            }
        }
        i += 2;
    }
    o
}

// ---------------------------------------------------------------- 共享状态
#[derive(Default)]
struct Shared {
    start: AtomicI64,
    init: AtomicI64,
    window: AtomicI64,
    loaded: AtomicI64,
    ready_sent: AtomicBool,
    seq: AtomicU32,
    update_ch: Mutex<Option<Channel<u32>>>,
    dump_ch: Mutex<Option<Channel<u32>>>,
    queued_updates: Mutex<Vec<u32>>,
    pending: Mutex<HashMap<u32, i64>>,             // seq → recv 时刻
    dump_waiters: Mutex<VecDeque<(String, bool)>>, // (路径, 是否打 BENCH dumped)
    opts: OnceLock<Opts>,
    app: OnceLock<AppHandle>,
}

static SHARED: OnceLock<Shared> = OnceLock::new();
fn sh() -> &'static Shared {
    SHARED.get().expect("shared")
}

fn request_dump(path: String, announce: bool) {
    sh().dump_waiters.lock().unwrap().push_back((path, announce));
    if let Some(ch) = sh().dump_ch.lock().unwrap().as_ref() {
        let _ = ch.send(0);
    }
}

fn handle_command(line: &str, recv: i64) {
    let line = line.trim();
    let word = line.split_whitespace().next().unwrap_or("");
    match word {
        "update" => {
            let seq = sh().seq.fetch_add(1, Ordering::SeqCst) + 1;
            sh().pending.lock().unwrap().insert(seq, recv);
            if sh().opts.get().unwrap().eval_path {
                // 对照组：webview.eval（与 Channel 不是同一口径，见 spec/SPEC.md §7.4 第 3 条）
                if let Some(w) = sh().app.get().and_then(|a| a.get_webview_window("main")) {
                    let _ = w.eval(format!("window.__benchEval&&window.__benchEval({seq})"));
                }
                return;
            }
            match sh().update_ch.lock().unwrap().as_ref() {
                Some(ch) => {
                    let _ = ch.send(seq);
                }
                None => sh().queued_updates.lock().unwrap().push(seq),
            }
        }
        "dump" => {
            let path = line[4..].trim().to_string();
            request_dump(path, true); // stdin 的 dump 命令才打 BENCH dumped；启动参数 --dump-data 不打
        }
        "quit" => {
            if let Some(app) = sh().app.get() {
                app.exit(0);
            }
        }
        _ => {}
    }
}

// stdin 在后台线程读（契约要求不阻塞 UI 线程）；读到一行立刻取 QPC，再经 Channel 推给页面。
fn start_stdin() {
    std::thread::spawn(|| {
        let stdin = std::io::stdin();
        let mut buf = String::new();
        loop {
            buf.clear();
            match stdin.lock().read_line(&mut buf) {
                Ok(0) | Err(_) => {
                    if let Some(app) = sh().app.get() {
                        app.exit(0);
                    }
                    return;
                }
                Ok(_) => {
                    let recv = qpc();
                    if !buf.trim().is_empty() {
                        handle_command(&buf, recv);
                    }
                }
            }
        }
    });
}

// ---------------------------------------------------------------- 命令（页面 → Rust）
#[tauri::command]
fn bench_ready(t: i64, rtt_ms: f64) {
    let rust_recv = qpc(); // Rust 侧收到页面「内容已建好」的时刻；与 t 的差 = invoke 的投递延迟
    if sh().ready_sent.swap(true, Ordering::SeqCst) {
        return;
    }
    let s = sh();
    emit(&format!(
        "BENCH ready start={} ready={t} init={} window={} loaded={} built={t} rustrecv={rust_recv}",
        s.start.load(Ordering::SeqCst),
        s.init.load(Ordering::SeqCst),
        s.window.load(Ordering::SeqCst),
        s.loaded.load(Ordering::SeqCst),
    ));
    emit(&format!("BENCH clock rtt_us={}", (rtt_ms * 1000.0).round() as i64));
    let o = s.opts.get().unwrap();
    if o.cdp {
        emit(&format!("BENCH devtools port={CDP_PORT}"));
    }
    if !o.dump_data.is_empty() {
        request_dump(o.dump_data.clone(), false);
    }
    start_stdin();
}

#[tauri::command]
fn bench_subscribe_update(on_update: Channel<u32>) {
    // 订阅之前到的命令（理论上没有：stdin 线程在 ready 之后才启动）补发
    let queued: Vec<u32> = std::mem::take(&mut *sh().queued_updates.lock().unwrap());
    for seq in queued {
        let _ = on_update.send(seq);
    }
    *sh().update_ch.lock().unwrap() = Some(on_update);
}

#[tauri::command]
fn bench_subscribe_dump(on_dump: Channel<u32>) {
    *sh().dump_ch.lock().unwrap() = Some(on_dump);
}

#[tauri::command]
fn bench_updated(seq: u32, start: i64, done: i64) {
    let recv = sh().pending.lock().unwrap().remove(&seq).unwrap_or(0);
    emit(&format!("BENCH update seq={seq} recv={recv} start={start} done={done}"));
}

#[tauri::command]
fn bench_dump_result(text: String) {
    let w = sh().dump_waiters.lock().unwrap().pop_front();
    if let Some((path, announce)) = w {
        let ok = std::fs::write(&path, text.as_bytes()).is_ok();
        if announce {
            emit(if ok { "BENCH dumped ok" } else { "BENCH dumped fail" });
        }
    }
}

// ---------------------------------------------------------------- 应用
const CDP_PORT: u16 = 9342;
const HOST_INIT_JS: &str = include_str!("host_init.js");

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let start = qpc(); // run() 的第一行：「进程入口最早能取到的时刻」
    let opts = parse_args();
    let shared = Shared::default();
    shared.start.store(start, Ordering::SeqCst);
    let _ = shared.opts.set(opts);
    let _ = SHARED.set(shared);
    let o = sh().opts.get().unwrap();

    // 后备取图（只在桌面不在合成时用）：WebView2 的远程调试端口（Chromium 的 CDP），经官方的环境变量传入
    if o.cdp {
        unsafe {
            std::env::set_var("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", format!("--remote-debugging-port={CDP_PORT}"))
        };
    }

    let app = tauri::Builder::default()
        // 时钟标定用的自定义协议：同步 XHR 取 QPC（见 host_init.js）
        .register_uri_scheme_protocol("bench", |_ctx, _req| {
            tauri::http::Response::builder()
                .header("Access-Control-Allow-Origin", "*")
                .header("Content-Type", "text/plain")
                .body(format!("{} {}", qpc(), qpc_freq()).into_bytes())
                .unwrap()
        })
        .invoke_handler(tauri::generate_handler![
            bench_ready,
            bench_subscribe_update,
            bench_subscribe_dump,
            bench_updated,
            bench_dump_result
        ])
        .setup(|app| {
            sh().init.store(qpc(), Ordering::SeqCst);
            let _ = sh().app.set(app.handle().clone());
            let o = sh().opts.get().unwrap();
            let page = match o.screen.as_str() {
                "log" => "log",
                "settings" => "settings",
                _ => "dashboard",
            };
            let url = format!(
                "web/{page}.html?theme={}&rows={}&logPreload={}&logInterval={}&logMax={}&table={}",
                o.theme, o.rows, o.log_preload, o.log_interval, o.log_max, o.table_mode
            );
            let mut b = WebviewWindowBuilder::new(app, "main", WebviewUrl::App(url.into()))
                .title("Bench")
                .inner_size(1280.0, 800.0)
                .resizable(false)
                .maximizable(false)
                .initialization_script(HOST_INIT_JS)
                .on_page_load(|_w, payload| {
                    if matches!(payload.event(), tauri::webview::PageLoadEvent::Started) {
                        sh().loaded.store(qpc(), Ordering::SeqCst);
                    }
                });
            // 用户数据目录（WebView2 的缓存等）：默认在 %LOCALAPPDATA%（系统盘），测评机系统盘几乎没有空间，
            // 测量脚本经 BENCH_DATA_DIR 指到数据盘上一个固定目录（跨轮保留）
            if let Ok(d) = std::env::var("BENCH_DATA_DIR") {
                b = b.data_directory(std::path::Path::new(&d).join("tauri"));
            }
            let _w = b.build()?;
            sh().window.store(qpc(), Ordering::SeqCst);
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building tauri application");

    app.run(|_h, event| {
        if let RunEvent::Exit = event {
            emit("BENCH exit");
        }
    });
}
