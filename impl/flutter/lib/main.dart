// kui-bench 的 Flutter 实现（spec/SPEC.md §5 测量契约；改动记账见 SPEC §7.7）。
import 'package:flutter/scheduler.dart';
import 'package:material_ui/material_ui.dart';

import 'dashboard.dart';
import 'host.dart';
import 'log.dart';
import 'model.dart';
import 'opts.dart';
import 'palette.dart';
import 'settings.dart';
import 'shell.dart';

/// 主实现：官方 Material 3 主题（种子色）；--skin design：按设计稿给组件主题。
ThemeData benchTheme() {
  final dark = Opts.theme == 'dark';
  final brightness = dark ? Brightness.dark : Brightness.light;
  if (!Opts.designSkin) {
    return ThemeData(
      useMaterial3: true,
      fontFamily: 'Bench Sans',
      colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF2563EB), brightness: brightness),
    );
  }
  // ---- DESIGN SKIN：只用组件主题改外观 ----
  OutlineInputBorder border(Color c) =>
      OutlineInputBorder(borderRadius: BorderRadius.circular(8), borderSide: BorderSide(color: c, width: 1));
  final fieldBorder = border(pal.inputBorder);
  return ThemeData(
    useMaterial3: true,
    fontFamily: 'Bench Sans',
    colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF2563EB), brightness: brightness),
    inputDecorationTheme: InputDecorationTheme(
      isDense: true,
      filled: true,
      // 无效态的底色也能由主题给：fillColor 是 WidgetStateColor，error 状态单独取色
      fillColor: WidgetStateColor.resolveWith((st) => st.contains(WidgetState.error) ? pal.invalidBg : pal.inputBg),
      contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
      border: fieldBorder,
      enabledBorder: fieldBorder,
      focusedBorder: fieldBorder,
      errorBorder: border(pal.invalidBorder),
      focusedErrorBorder: border(pal.invalidBorder),
      errorStyle: const TextStyle(fontSize: 0, height: 0),
      errorMaxLines: 1,
    ),
    sliderTheme: SliderThemeData(
      trackHeight: 6,
      activeTrackColor: pal.sliderFill,
      inactiveTrackColor: pal.sliderTrack,
      thumbColor: pal.sliderThumb,
      overlayShape: SliderComponentShape.noOverlay,
      thumbShape: const RoundSliderThumbShape(enabledThumbRadius: 9, elevation: 0, pressedElevation: 0),
      trackShape: const RoundedRectSliderTrackShape(),
      tickMarkShape: SliderTickMarkShape.noTickMark,
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
        elevation: 0,
      ),
    ),
    dropdownMenuTheme: DropdownMenuThemeData(
      inputDecorationTheme: InputDecorationTheme(
        isDense: true,
        filled: true,
        fillColor: pal.selectBg,
        constraints: const BoxConstraints.tightFor(height: 36),
        contentPadding: const EdgeInsets.only(left: 12, right: 12),
        border: border(pal.selectBorder),
        enabledBorder: border(pal.selectBorder),
        focusedBorder: border(pal.selectBorder),
      ),
      menuStyle: MenuStyle(backgroundColor: WidgetStatePropertyAll(pal.selectBg)),
    ),
  );
}

void main(List<String> args) {
  final tMain = qpc(); // Dart main() 入口（engine 与 AOT 代码已就绪）
  Opts.parse(args);
  pal = Opts.theme == 'dark' ? Palette.dark : Palette.light;
  WidgetsFlutterBinding.ensureInitialized();
  final model = BenchModel();
  Host.init(model);

  // 首帧计时：transient 回调在 handleBeginFrame（帧开始）、persistent 回调在 drawFrame（build + layout + paint 合成完）之后
  // —— 这一帧里包含全部 widget 的 build / layout / paint，不含光栅与上屏；FrameTiming 的 buildDuration 是同一段的官方口径。
  var t0 = 0, t1 = 0;
  var firstFrame = true;
  SchedulerBinding.instance.scheduleFrameCallback((_) {
    if (firstFrame && t0 == 0) t0 = qpc();
  });
  SchedulerBinding.instance.addPersistentFrameCallback((_) {
    if (firstFrame && t1 == 0) t1 = qpc();
  });
  SchedulerBinding.instance.addPostFrameCallback((_) {
    if (!firstFrame) return;
    firstFrame = false;
    final tReady = qpc();
    emit('BENCH ready start=${Opts.qStart} ready=$tReady init=${Opts.qInit} window=${Opts.qWindow} loaded=$tMain built=$t1');
    if (Opts.dumpData.isNotEmpty && model.table != null) Host.dump(Opts.dumpData);
    if (Opts.probeLayout && Opts.screen == 'dashboard' && tableController.hasClients) {
      final p = tableController.position;
      emit('BENCH layout start=$t0 done=$t1 scrollHeight=${(p.maxScrollExtent + p.viewportDimension).round()} clientHeight=${p.viewportDimension.round()}');
    }
  });

  runApp(BenchApp(model: model));
}

class BenchApp extends StatelessWidget {
  const BenchApp({super.key, required this.model});
  final BenchModel model;

  @override
  Widget build(BuildContext context) {
    final Widget body = switch (Opts.screen) {
      'settings' => const SettingsScreen(),
      'log' => LogScreen(model: model),
      _ => Dashboard(model: model),
    };
    final active = switch (Opts.screen) {
      'settings' => 1,
      'log' => 2,
      _ => 0,
    };
    return MaterialApp(
      title: 'Bench',
      debugShowCheckedModeBanner: false,
      theme: benchTheme(),
      home: Scaffold(
        backgroundColor: pal.mainBg,
        body: Shell(active: active, child: body),
      ),
    );
  }
}
