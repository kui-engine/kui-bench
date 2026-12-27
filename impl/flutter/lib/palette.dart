// 设计稿调色板（reference/bench.css 的 :root 与 :root[data-theme="dark"]，spec/SPEC.md §3.5）；字段名 = 变量名的小驼峰。
import 'package:material_ui/material_ui.dart';

class Palette {
  const Palette({
    required this.mainBg,
    required this.topbarBg,
    required this.topbarFg,
    required this.sidebarBg,
    required this.navFg,
    required this.navActiveBg,
    required this.navActiveFg,
    required this.card1,
    required this.card2,
    required this.card3,
    required this.card4,
    required this.cardLabel,
    required this.cardValue,
    required this.tableBg,
    required this.tableHeadBg,
    required this.tableHeadFg,
    required this.rowFg,
    required this.rowLine,
    required this.rowSelected,
    required this.panelBg,
    required this.titleFg,
    required this.labelFg,
    required this.inputBg,
    required this.inputBorder,
    required this.inputFg,
    required this.invalidBg,
    required this.invalidBorder,
    required this.hintBg,
    required this.hintFg,
    required this.selectBg,
    required this.selectBorder,
    required this.selectFg,
    required this.switchOn,
    required this.switchOff,
    required this.knob,
    required this.sliderTrack,
    required this.sliderFill,
    required this.sliderThumb,
    required this.mutedFg,
    required this.primaryBg,
    required this.primaryFg,
    required this.secondaryBg,
    required this.secondaryFg,
    required this.logBg,
    required this.logHeadBg,
    required this.logHeadFg,
    required this.logCountFg,
    required this.logTime,
    required this.logMsg,
    required this.lvInfo,
    required this.lvDebug,
    required this.lvWarn,
    required this.lvError,
    required this.markerReady,
    required this.markerEven,
    required this.markerOdd,
  });
  final Color mainBg;
  final Color topbarBg;
  final Color topbarFg;
  final Color sidebarBg;
  final Color navFg;
  final Color navActiveBg;
  final Color navActiveFg;
  final Color card1;
  final Color card2;
  final Color card3;
  final Color card4;
  final Color cardLabel;
  final Color cardValue;
  final Color tableBg;
  final Color tableHeadBg;
  final Color tableHeadFg;
  final Color rowFg;
  final Color rowLine;
  final Color rowSelected;
  final Color panelBg;
  final Color titleFg;
  final Color labelFg;
  final Color inputBg;
  final Color inputBorder;
  final Color inputFg;
  final Color invalidBg;
  final Color invalidBorder;
  final Color hintBg;
  final Color hintFg;
  final Color selectBg;
  final Color selectBorder;
  final Color selectFg;
  final Color switchOn;
  final Color switchOff;
  final Color knob;
  final Color sliderTrack;
  final Color sliderFill;
  final Color sliderThumb;
  final Color mutedFg;
  final Color primaryBg;
  final Color primaryFg;
  final Color secondaryBg;
  final Color secondaryFg;
  final Color logBg;
  final Color logHeadBg;
  final Color logHeadFg;
  final Color logCountFg;
  final Color logTime;
  final Color logMsg;
  final Color lvInfo;
  final Color lvDebug;
  final Color lvWarn;
  final Color lvError;
  final Color markerReady;
  final Color markerEven;
  final Color markerOdd;
  static const Palette light = Palette(
    mainBg: Color(0xFFF5F7FA),
    topbarBg: Color(0xFF1E293B),
    topbarFg: Color(0xFFF8FAFC),
    sidebarBg: Color(0xFFE9EDF3),
    navFg: Color(0xFF334155),
    navActiveBg: Color(0xFFC7D7FE),
    navActiveFg: Color(0xFF1E3A8A),
    card1: Color(0xFFDBEAFE),
    card2: Color(0xFFDCFCE7),
    card3: Color(0xFFFEF3C7),
    card4: Color(0xFFFCE7F3),
    cardLabel: Color(0xFF475569),
    cardValue: Color(0xFF0F172A),
    tableBg: Color(0xFFFFFFFF),
    tableHeadBg: Color(0xFFDDE3EC),
    tableHeadFg: Color(0xFF334155),
    rowFg: Color(0xFF1E293B),
    rowLine: Color(0xFFEEF1F5),
    rowSelected: Color(0xFFFDE68A),
    panelBg: Color(0xFFFFFFFF),
    titleFg: Color(0xFF0F172A),
    labelFg: Color(0xFF334155),
    inputBg: Color(0xFFF1F5F9),
    inputBorder: Color(0xFFCBD5E1),
    inputFg: Color(0xFF0F172A),
    invalidBg: Color(0xFFFEF2F2),
    invalidBorder: Color(0xFFDC2626),
    hintBg: Color(0xFFFEE2E2),
    hintFg: Color(0xFFB91C1C),
    selectBg: Color(0xFFEEF2FF),
    selectBorder: Color(0xFFC7D2FE),
    selectFg: Color(0xFF1E1B4B),
    switchOn: Color(0xFF16A34A),
    switchOff: Color(0xFF94A3B8),
    knob: Color(0xFFFAFAF9),
    sliderTrack: Color(0xFFE2E8F0),
    sliderFill: Color(0xFF7C3AED),
    sliderThumb: Color(0xFF5B21B6),
    mutedFg: Color(0xFF475569),
    primaryBg: Color(0xFF2563EB),
    primaryFg: Color(0xFFFFFFFF),
    secondaryBg: Color(0xFFE5E7EB),
    secondaryFg: Color(0xFF1F2937),
    logBg: Color(0xFF0F172A),
    logHeadBg: Color(0xFF172033),
    logHeadFg: Color(0xFFE2E8F0),
    logCountFg: Color(0xFF94A3B8),
    logTime: Color(0xFF64748B),
    logMsg: Color(0xFFCBD5E1),
    lvInfo: Color(0xFF38BDF8),
    lvDebug: Color(0xFF94A3B8),
    lvWarn: Color(0xFFFBBF24),
    lvError: Color(0xFFF87171),
    markerReady: Color(0xFF00E676),
    markerEven: Color(0xFF2979FF),
    markerOdd: Color(0xFFFF9100),
  );
  static const Palette dark = Palette(
    mainBg: Color(0xFF0B1220),
    topbarBg: Color(0xFF020617),
    topbarFg: Color(0xFFE2E8F0),
    sidebarBg: Color(0xFF111827),
    navFg: Color(0xFFCBD5E1),
    navActiveBg: Color(0xFF1E3A8A),
    navActiveFg: Color(0xFFDBEAFE),
    card1: Color(0xFFDBEAFE),
    card2: Color(0xFFDCFCE7),
    card3: Color(0xFFFEF3C7),
    card4: Color(0xFFFCE7F3),
    cardLabel: Color(0xFF475569),
    cardValue: Color(0xFF0F172A),
    tableBg: Color(0xFFFFFFFF),
    tableHeadBg: Color(0xFFDDE3EC),
    tableHeadFg: Color(0xFF334155),
    rowFg: Color(0xFF1E293B),
    rowLine: Color(0xFFEEF1F5),
    rowSelected: Color(0xFFFDE68A),
    panelBg: Color(0xFF1E293B),
    titleFg: Color(0xFFF1F5F9),
    labelFg: Color(0xFFCBD5E1),
    inputBg: Color(0xFF0F172A),
    inputBorder: Color(0xFF334155),
    inputFg: Color(0xFFE2E8F0),
    invalidBg: Color(0xFF2A1215),
    invalidBorder: Color(0xFFF87171),
    hintBg: Color(0xFF450A0A),
    hintFg: Color(0xFFFCA5A5),
    selectBg: Color(0xFF1E1B4B),
    selectBorder: Color(0xFF3730A3),
    selectFg: Color(0xFFE0E7FF),
    switchOn: Color(0xFF22C55E),
    switchOff: Color(0xFF475569),
    knob: Color(0xFFF8FAFC),
    sliderTrack: Color(0xFF334155),
    sliderFill: Color(0xFFA78BFA),
    sliderThumb: Color(0xFF8B5CF6),
    mutedFg: Color(0xFF94A3B8),
    primaryBg: Color(0xFF3B82F6),
    primaryFg: Color(0xFFFFFFFF),
    secondaryBg: Color(0xFF374151),
    secondaryFg: Color(0xFFF3F4F6),
    logBg: Color(0xFF0F172A),
    logHeadBg: Color(0xFF172033),
    logHeadFg: Color(0xFFE2E8F0),
    logCountFg: Color(0xFF94A3B8),
    logTime: Color(0xFF64748B),
    logMsg: Color(0xFFCBD5E1),
    lvInfo: Color(0xFF38BDF8),
    lvDebug: Color(0xFF94A3B8),
    lvWarn: Color(0xFFFBBF24),
    lvError: Color(0xFFF87171),
    markerReady: Color(0xFF00E676),
    markerEven: Color(0xFF2979FF),
    markerOdd: Color(0xFFFF9100),
  );
}

/// 当前运行的调色板（启动时按 --theme 选定，运行期间不变）。
Palette pal = Palette.light;
