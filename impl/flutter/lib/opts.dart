// 启动参数（spec/SPEC.md §5.1）。未知参数忽略。runner（C++）会在末尾追加 --bench-q-* 三个 QPC 时刻。
class Opts {
  static String screen = 'dashboard'; // dashboard | settings | log
  static String theme = 'light';
  static int rows = 10000;
  static int logPreload = 0;
  static int logInterval = 50;
  static int logMax = 1000;
  static String dumpData = '';
  static bool designSkin = false; // --skin design：设置屏的控件按设计稿改主题 / 自绘（对照组）
  static bool fullTable = false; // --table-mode full：SingleChildScrollView + Column 整表（对照组）；默认 ListView.builder
  static bool probeLayout = false; // --probe-layout 1：打首帧的 BENCH layout 行
  static String updatePath = 'channel'; // --update-path dart：Dart 自己读 stdin（对照）；默认 C++ 后台线程读、平台通道推给 Dart
  // runner 在 main() 入口、窗口创建、engine 启动前取的 QPC 原始计数
  static int qStart = 0;
  static int qInit = 0;
  static int qWindow = 0;

  static void parse(List<String> a) {
    for (var i = 0; i + 1 < a.length; i++) {
      final k = a[i], v = a[i + 1];
      var used = true;
      switch (k) {
        case '--screen':
          screen = v;
        case '--theme':
          theme = v;
        case '--rows':
          rows = int.tryParse(v) ?? 10000;
        case '--log-preload':
          logPreload = int.tryParse(v) ?? 0;
        case '--log-interval':
          logInterval = int.tryParse(v) ?? 50;
        case '--log-max':
          logMax = int.tryParse(v) ?? 1000;
        case '--dump-data':
          dumpData = v;
        case '--skin':
          designSkin = v == 'design';
        case '--table-mode':
          fullTable = v == 'full';
        case '--probe-layout':
          probeLayout = v != '0';
        case '--update-path':
          updatePath = v;
        case '--bench-q-start':
          qStart = int.tryParse(v) ?? 0;
        case '--bench-q-init':
          qInit = int.tryParse(v) ?? 0;
        case '--bench-q-window':
          qWindow = int.tryParse(v) ?? 0;
        default:
          used = false;
      }
      if (used) i++;
    }
  }
}
