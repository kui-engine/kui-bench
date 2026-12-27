// kui-bench 的 Slint 实现：契约见 spec/SPEC.md §5。
// 官方推荐写法：slint-rust-template 的结构（build.rs + slint::include_modules!）+ VecModel + invoke_from_event_loop + Timer。
// UI 在 ui/*.slint；这里只有命令行、数据、stdin 后台线程、BENCH 打点与模型更新。
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::cell::RefCell;
use std::error::Error;
use std::io::{BufRead, Write};
use std::rc::Rc;
use std::sync::atomic::{AtomicU32, Ordering};
use std::time::Duration;

use slint::{ComponentHandle, Model, ModelRc, SharedString, Timer, TimerMode, VecModel};

slint::include_modules!();

// ---------------------------------------------------------------- QPC（与测量脚本同一时钟）
#[cfg(windows)]
#[link(name = "kernel32")]
unsafe extern "system" {
    fn QueryPerformanceCounter(count: *mut i64) -> i32;
}

fn qpc() -> i64 {
    let mut v = 0i64;
    #[cfg(windows)]
    unsafe {
        QueryPerformanceCounter(&mut v);
    }
    v
}

fn emit(line: &str) {
    let out = std::io::stdout();
    let mut o = out.lock();
    let _ = writeln!(o, "{line}");
    let _ = o.flush(); // 立即 flush
}

// ---------------------------------------------------------------- 数据（spec/SPEC.md §4；与 harness/benchdata.py 逐字节相同）
const SYL: [&str; 16] = ["ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo"];
const STATUS: [&str; 4] = ["运行中", "已暂停", "异常", "已完成"];
const REGION: [&str; 6] = ["cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"];
const LEVEL: [&str; 8] = ["INFO", "INFO", "INFO", "INFO", "DEBUG", "DEBUG", "WARN", "ERROR"];
const SRC: [&str; 6] = ["gateway", "scheduler", "storage", "auth", "billing", "worker"];
const VERB: [&str; 6] = ["接收", "完成", "重试", "转发", "丢弃", "缓存"];

struct XorShift32(u32);
impl XorShift32 {
    fn next(&mut self) -> u32 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        self.0 = x;
        x
    }
}

fn money(c: u32) -> String {
    format!("{}.{:02}", c / 100, c % 100)
}

fn clock(t: u32) -> String {
    format!("{:02}:{:02}:{:02}", t / 3600, t / 60 % 60, t % 60)
}

fn update_cents(i: u32, seq: u32) -> u32 {
    ((i as u64 * 7919 + seq as u64 * 104729) % 10_000_000) as u32
}

/// 表格行（RowData，界面模型里的显示文本）与每行的原始分（只用来算统计卡）。
fn table_rows(n: usize) -> (Vec<RowData>, Vec<u32>) {
    let mut rng = XorShift32(0x1234_5678);
    let mut rows = Vec::with_capacity(n);
    let mut cents = Vec::with_capacity(n);
    for i in 0..n {
        let r: [u32; 7] = std::array::from_fn(|_| rng.next());
        let c = r[5] % 10_000_000;
        rows.push(RowData {
            id: (i + 1).to_string().into(),
            name: format!("{}{}-{}", SYL[(r[0] % 16) as usize], SYL[(r[1] % 16) as usize], 100 + r[2] % 900).into(),
            status: STATUS[(r[3] % 4) as usize].into(),
            region: REGION[(r[4] % 6) as usize].into(),
            value: money(c).into(),
            time: clock(r[6] % 86400).into(),
        });
        cents.push(c);
    }
    (rows, cents)
}

fn cards(rows: &[RowData], cents: &[u32]) -> Vec<SharedString> {
    let running = rows.iter().filter(|r| r.status == STATUS[0]).count();
    let failed = rows.iter().filter(|r| r.status == STATUS[2]).count();
    let total: u64 = cents.iter().map(|&c| c as u64).sum();
    let max = cents.iter().copied().max().unwrap_or(0);
    vec![
        running.to_string().into(),
        failed.to_string().into(),
        money((total / cents.len().max(1) as u64) as u32).into(),
        money(max).into(),
    ]
}

struct LogGen {
    rng: XorShift32,
    k: u32,
}
impl LogGen {
    fn next_row(&mut self) -> LogRow {
        let r: [u32; 5] = std::array::from_fn(|_| self.rng.next());
        let ms = self.k * 50;
        let row = LogRow {
            time: format!("{}.{:03}", clock(ms / 1000), ms % 1000).into(),
            level: LEVEL[(r[0] % 8) as usize].into(),
            message: format!(
                "{} {} 请求 #{} 用时 {} ms",
                SRC[(r[1] % 6) as usize],
                VERB[(r[2] % 6) as usize],
                100000 + r[3] % 900000,
                r[4] % 1000
            )
            .into(),
        };
        self.k += 1;
        row
    }
}

/// ^[^@\s]+@[^@\s]+\.[^@\s]+$ （设置屏的实时校验；没有用正则库）
fn email_ok(s: &str) -> bool {
    if s.chars().any(|c| c.is_whitespace()) || s.matches('@').count() != 1 {
        return false;
    }
    let (local, domain) = s.split_once('@').unwrap();
    if local.is_empty() {
        return false;
    }
    let b = domain.as_bytes();
    (1..b.len().saturating_sub(1)).any(|i| b[i] == b'.')
}

// ---------------------------------------------------------------- 启动参数
struct Opts {
    screen: String,
    theme: String,
    rows: usize,
    log_preload: u32,
    log_interval: u64,
    log_max: usize,
    dump_data: String,
    design_skin: bool, // --skin design：设置屏用基本元素按设计稿画控件（对照组）；默认用官方 std-widgets
    full_table: bool,  // --table-mode full：整表对照组（ScrollView + for，全部行都实例化）；默认 ListView
    probe_layout: bool, // --probe-layout 1：ready 之后强制渲染一次并打 BENCH layout（SPEC §6.10）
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
        design_skin: false,
        full_table: false,
        probe_layout: false,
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
            "--skin" => o.design_skin = v == "design",
            "--table-mode" => o.full_table = v == "full",
            "--probe-layout" => o.probe_layout = v != "0",
            _ => {
                i += 1;
                continue;
            }
        }
        i += 2;
    }
    o
}

// ---------------------------------------------------------------- UI 线程上的状态
thread_local! {
    static ROWS: RefCell<Option<Rc<VecModel<RowData>>>> = const { RefCell::new(None) };
}

fn dump_table() -> String {
    ROWS.with(|r| {
        let r = r.borrow();
        let Some(m) = r.as_ref() else { return String::new() };
        let mut out = String::with_capacity(m.row_count() * 48);
        for i in 0..m.row_count() {
            let d = m.row_data(i).unwrap();
            out.push_str(&format!("{}\t{}\t{}\t{}\t{}\t{}\n", d.id, d.name, d.status, d.region, d.value, d.time));
        }
        out
    })
}

fn write_dump(path: &str) -> bool {
    std::fs::write(path, dump_table().as_bytes()).is_ok()
}

/// 第 seq 次更新（§5.3）：前 1000 行的「数值」经模型改（VecModel::set_row_data），同时切换更新标记的颜色。
fn apply_update(ui: &AppWindow, seq: u32) {
    ROWS.with(|r| {
        let r = r.borrow();
        let Some(m) = r.as_ref() else { return };
        for i in 0..m.row_count().min(1000) {
            let mut row = m.row_data(i).unwrap();
            row.value = money(update_cents(i as u32, seq)).into();
            m.set_row_data(i, row);
        }
    });
    ui.set_update_odd(seq % 2 == 1);
}

// ---------------------------------------------------------------- 后备取图（stdin `shot PATH`）：Window::take_snapshot → PNG（无压缩的 zlib 存储块，不引入依赖）
fn crc32(data: &[u8]) -> u32 {
    let mut c = 0xFFFF_FFFFu32;
    for &b in data {
        c ^= b as u32;
        for _ in 0..8 {
            c = if c & 1 != 0 { 0xEDB8_8320 ^ (c >> 1) } else { c >> 1 };
        }
    }
    !c
}

fn png_chunk(out: &mut Vec<u8>, kind: &[u8; 4], data: &[u8]) {
    out.extend_from_slice(&(data.len() as u32).to_be_bytes());
    let mut body = kind.to_vec();
    body.extend_from_slice(data);
    out.extend_from_slice(&body);
    out.extend_from_slice(&crc32(&body).to_be_bytes());
}

fn encode_png(w: u32, h: u32, rgba: &[u8]) -> Vec<u8> {
    let mut raw = Vec::with_capacity((w as usize * 4 + 1) * h as usize);
    for y in 0..h as usize {
        raw.push(0);
        raw.extend_from_slice(&rgba[y * w as usize * 4..(y + 1) * w as usize * 4]);
    }
    let mut z = vec![0x78, 0x01];
    let mut chunks = raw.chunks(65535).peekable();
    while let Some(c) = chunks.next() {
        z.push(if chunks.peek().is_none() { 1 } else { 0 });
        z.extend_from_slice(&(c.len() as u16).to_le_bytes());
        z.extend_from_slice(&(!(c.len() as u16)).to_le_bytes());
        z.extend_from_slice(c);
    }
    let (mut a, mut b) = (1u32, 0u32);
    for &x in &raw {
        a = (a + x as u32) % 65521;
        b = (b + a) % 65521;
    }
    z.extend_from_slice(&((b << 16) | a).to_be_bytes());
    let mut out = vec![0x89, b'P', b'N', b'G', 0x0D, 0x0A, 0x1A, 0x0A];
    let mut ihdr = Vec::new();
    ihdr.extend_from_slice(&w.to_be_bytes());
    ihdr.extend_from_slice(&h.to_be_bytes());
    ihdr.extend_from_slice(&[8, 6, 0, 0, 0]);
    png_chunk(&mut out, b"IHDR", &ihdr);
    png_chunk(&mut out, b"IDAT", &z);
    png_chunk(&mut out, b"IEND", &[]);
    out
}

fn snapshot(ui: &AppWindow, path: &str) -> bool {
    match ui.window().take_snapshot() {
        Ok(buf) => std::fs::write(path, encode_png(buf.width(), buf.height(), buf.as_bytes())).is_ok(),
        Err(e) => {
            eprintln!("[bench] take_snapshot 失败: {e}");
            false
        }
    }
}

// ---------------------------------------------------------------- stdin（后台线程读，交回 UI 线程）
static SEQ: AtomicU32 = AtomicU32::new(0);

fn start_stdin(ui: slint::Weak<AppWindow>) {
    std::thread::spawn(move || {
        let stdin = std::io::stdin();
        let mut buf = String::new();
        loop {
            buf.clear();
            match stdin.lock().read_line(&mut buf) {
                Ok(0) | Err(_) => {
                    let _ = slint::invoke_from_event_loop(|| {
                        let _ = slint::quit_event_loop();
                    });
                    return;
                }
                Ok(_) => {}
            }
            let recv = qpc();
            let line = buf.trim();
            let word = line.split_whitespace().next().unwrap_or("");
            match word {
                "update" => {
                    let seq = SEQ.fetch_add(1, Ordering::SeqCst) + 1;
                    // 官方做法：invoke_from_event_loop 把闭包交回 UI 线程（Weak 可以跨线程带着走）
                    let ui = ui.clone();
                    let _ = slint::invoke_from_event_loop(move || {
                        let start = qpc();
                        if let Some(ui) = ui.upgrade() {
                            apply_update(&ui, seq);
                        }
                        let done = qpc();
                        emit(&format!("BENCH update seq={seq} recv={recv} start={start} done={done}"));
                    });
                }
                "dump" => {
                    let path = line[4..].trim().to_string();
                    let _ = slint::invoke_from_event_loop(move || {
                        emit(if write_dump(&path) { "BENCH dumped ok" } else { "BENCH dumped fail" });
                    });
                }
                "shot" => {
                    let path = line[4..].trim().to_string();
                    let ui = ui.clone();
                    let _ = slint::invoke_from_event_loop(move || {
                        let ok = ui.upgrade().map(|u| snapshot(&u, &path)).unwrap_or(false);
                        emit(if ok { "BENCH shot ok" } else { "BENCH shot fail" });
                    });
                }
                "quit" => {
                    let _ = slint::invoke_from_event_loop(|| {
                        let _ = slint::quit_event_loop();
                    });
                }
                _ => {}
            }
        }
    });
}

fn main() -> Result<(), Box<dyn Error>> {
    let t_start = qpc(); // main 的第一行：「进程入口最早能取到的时刻」
    let o = parse_args();

    let ui = AppWindow::new()?; // 选后端与渲染器、创建窗口适配器、实例化组件
    let t_init = qpc();

    ui.set_screen(o.screen.clone().into());
    ui.set_design_skin(o.design_skin);
    ui.global::<Theme>().set_dark(o.theme == "dark");
    ui.invoke_apply_theme();
    ui.on_validate_email(|t| email_ok(t.as_str()));
    ui.on_save(|| {});
    ui.on_cancel(|| {});

    ui.show()?; // 创建原生窗口
    let t_window = qpc();

    // 数据：只建当前屏要的
    let mut _log_timer: Option<Timer> = None;
    match o.screen.as_str() {
        "log" => {
            let model: Rc<VecModel<LogRow>> = Rc::new(VecModel::default());
            let gen_ = Rc::new(RefCell::new(LogGen { rng: XorShift32(0x9E37_79B9), k: 0 }));
            let max = o.log_max;
            let push = {
                let ui = ui.as_weak();
                let model = model.clone();
                let gen_ = gen_.clone();
                move || {
                    let row = gen_.borrow_mut().next_row();
                    model.push(row);
                    if model.row_count() > max {
                        model.remove(0);
                    }
                    if let Some(ui) = ui.upgrade() {
                        ui.set_log_count_text(format!("{} 行", gen_.borrow().k).into());
                        ui.invoke_scroll_log_to_end();
                    }
                }
            };
            // 预载：一次放进模型、最后滚一次到底（与 SPEC §7.1 第 6 条同口径）
            for _ in 0..o.log_preload {
                let row = gen_.borrow_mut().next_row();
                model.push(row);
                if model.row_count() > max {
                    model.remove(0);
                }
            }
            ui.set_log_rows(ModelRc::from(model.clone()));
            ui.set_log_count_text(format!("{} 行", gen_.borrow().k).into());
            ui.invoke_scroll_log_to_end();
            if o.log_interval > 0 {
                let timer = Timer::default();
                timer.start(TimerMode::Repeated, Duration::from_millis(o.log_interval), push);
                _log_timer = Some(timer);
            }
        }
        "settings" => {}
        _ => {
            let (rows, cents) = table_rows(o.rows);
            ui.set_cards(ModelRc::from(Rc::new(VecModel::from(cards(&rows, &cents)))));
            let model = Rc::new(VecModel::from(rows));
            ROWS.with(|r| *r.borrow_mut() = Some(model.clone()));
            if o.full_table {
                ui.set_full_rows(ModelRc::from(model));
            } else {
                ui.set_rows(ModelRc::from(model));
            }
        }
    }
    if !o.dump_data.is_empty() {
        write_dump(&o.dump_data);
    }
    ui.set_ready(true); // 首帧标记：与内容在同一帧里变成就绪色
    let t_built = qpc();
    emit(&format!(
        "BENCH ready start={t_start} ready={t_built} init={t_init} window={t_window} loaded={t_window} built={t_built}"
    ));

    start_stdin(ui.as_weak());
    if o.probe_layout {
        // 首次整页渲染：Slint 没有「只排版、不绘制」的公开入口，所以用官方的 Window::set_rendering_notifier 记第一帧
        // BeforeRendering → AfterRendering 的 QPC（帧里才实例化行、排版、发绘制命令；不含呈现到屏幕）
        let first = std::rc::Rc::new(std::cell::Cell::new(0i64));
        let uiw = ui.as_weak();
        let r = ui.window().set_rendering_notifier(move |state, _api| match state {
            slint::RenderingState::BeforeRendering => {
                if first.get() == 0 {
                    first.set(qpc());
                }
            }
            slint::RenderingState::AfterRendering => {
                if first.get() > 0 {
                    let (s, d) = (first.get(), qpc());
                    first.set(-1);
                    let uiw = uiw.clone();
                    let _ = slint::invoke_from_event_loop(move || {
                        let sh = uiw.upgrade().map(|u| u.invoke_body_content_height()).unwrap_or(0.0);
                        emit(&format!("BENCH layout start={s} done={d} scrollHeight={} clientHeight=536", sh.round() as i64));
                    });
                }
            }
            _ => {}
        });
        if r.is_err() {
            emit("BENCH layout unsupported");
        }
    }
    slint::run_event_loop()?;
    ui.hide()?;
    emit("BENCH exit");
    Ok(())
}
