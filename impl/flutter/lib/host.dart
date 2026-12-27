// 测量契约的宿主一侧（spec/SPEC.md §5）：QPC、stdout 打点、命令分派。
//
// 主实现的更新路径（官方互操作文档的推荐：原生代码经平台通道把事件推给 Dart）：
//   runner（C++）的后台线程读 stdin → 取 recv 的 QPC → PostMessage 回窗口线程（平台线程；平台通道的消息必须在平台线程上发）
//   → MethodChannel('bench/host').InvokeMethod('update', {seq, recv}) → 这里的 setMethodCallHandler → 改 Dart 状态（ChangeNotifier）。
// 对照路径（--update-path dart，不是同一口径）：Dart 自己用 dart:io 的 stdin 读，recv = Dart 收到那一行的时刻。
import 'dart:async';
import 'dart:convert';
import 'dart:ffi';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:ffi/ffi.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import 'model.dart';
import 'opts.dart';

final _qpcFn = DynamicLibrary.open('kernel32.dll')
    .lookupFunction<Int32 Function(Pointer<Int64>), int Function(Pointer<Int64>)>('QueryPerformanceCounter');
final Pointer<Int64> _qpcBuf = calloc<Int64>();

/// Windows QueryPerformanceCounter 的原始计数（与测量脚本、runner 同一时钟）。
int qpc() {
  _qpcFn(_qpcBuf);
  return _qpcBuf.value;
}

/// stdout 一行一条（dart:io 的 stdout，写完即发）。
void emit(String line) {
  stdout.write('$line\n');
}

class Host {
  static const channel = MethodChannel('bench/host');
  static late BenchModel model;
  static final shotKey = GlobalKey();
  static int _seq = 0;

  static void init(BenchModel m) {
    model = m;
    channel.setMethodCallHandler(_onCall);
    if (Opts.updatePath == 'dart') _startStdin();
  }

  static Future<Object?> _onCall(MethodCall c) async {
    final a = (c.arguments is Map) ? c.arguments as Map : const {};
    switch (c.method) {
      case 'update':
        _update(a['seq'] as int, a['recv'] as int);
      case 'dump':
        dump(a['path'] as String);
      case 'shot':
        await _shot(a['path'] as String);
    }
    return null;
  }

  static void _update(int seq, int recv) {
    final start = qpc();
    model.applyUpdate(seq); // 改前 1000 行的数据 + 翻转更新标记 + notifyListeners()（界面在下一帧重建可见行）
    final done = qpc();
    emit('BENCH update seq=$seq recv=$recv start=$start done=$done');
  }

  static void dump(String path) {
    try {
      File(path).writeAsBytesSync(model.table!.dump());
      emit('BENCH dumped ok');
    } catch (_) {
      emit('BENCH dumped fail');
    }
  }

  /// 后备取图：根 RepaintBoundary 的 toImage()（框架自己渲染的内容，不含窗口边框），写 PNG。
  static Future<void> _shot(String path) async {
    try {
      final b = shotKey.currentContext!.findRenderObject() as RenderRepaintBoundary;
      final img = await b.toImage(pixelRatio: 1.0);
      final bd = await img.toByteData(format: ui.ImageByteFormat.png);
      File(path).writeAsBytesSync(bd!.buffer.asUint8List());
      emit('BENCH shot ok');
    } catch (e) {
      stderr.writeln('[bench] shot 失败: $e');
      emit('BENCH shot fail');
    }
  }

  static void _startStdin() {
    stdin.transform(utf8.decoder).transform(const LineSplitter()).listen((raw) {
      final recv = qpc();
      final line = raw.trim();
      final sp = line.indexOf(' ');
      final word = sp < 0 ? line : line.substring(0, sp);
      final arg = sp < 0 ? '' : line.substring(sp + 1).trim();
      switch (word) {
        case 'update':
          _update(++_seq, recv);
        case 'dump':
          dump(arg);
        case 'shot':
          _shot(arg);
        case 'quit':
          quit();
      }
    }, onDone: quit);
  }

  static void quit() => channel.invokeMethod('quit');
}
