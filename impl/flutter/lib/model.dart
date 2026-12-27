// 界面读的状态：ChangeNotifier（官方推荐的最小状态方案），改完 notifyListeners() 让监听它的 widget 重建。
import 'dart:async';

import 'package:material_ui/material_ui.dart';

import 'data.dart';
import 'opts.dart';

class BenchModel extends ChangeNotifier {
  BenchModel() {
    if (Opts.screen == 'dashboard') table = TableData(Opts.rows);
    if (Opts.screen == 'log') {
      for (var i = 0; i < Opts.logPreload; i++) {
        _addRow();
      }
    }
  }

  TableData? table;
  bool updateOdd = false;

  // 日志
  final gen = LogGen();
  final List<LogRow> log = [];
  Timer? _timer;

  void applyUpdate(int seq) {
    table?.applyUpdate(seq);
    updateOdd = seq % 2 == 1;
    notifyListeners();
  }

  void _addRow() {
    log.add(gen.next());
    if (log.length > Opts.logMax) log.removeAt(0);
  }

  void startLog(void Function() afterAppend) {
    if (Opts.logInterval <= 0 || _timer != null) return;
    _timer = Timer.periodic(Duration(milliseconds: Opts.logInterval), (_) {
      _addRow();
      notifyListeners();
      afterAppend();
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }
}
