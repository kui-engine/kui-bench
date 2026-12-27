// ③ 日志流（spec/SPEC.md §3.4）：每 --log-interval ms 追加一行，自动滚到底，超过 --log-max 删最早一行。
import 'package:flutter/scheduler.dart';
import 'package:material_ui/material_ui.dart';

import 'data.dart';
import 'model.dart';
import 'palette.dart';
import 'shell.dart';

class LogScreen extends StatefulWidget {
  const LogScreen({super.key, required this.model});
  final BenchModel model;

  @override
  State<LogScreen> createState() => _LogScreenState();
}

class _LogScreenState extends State<LogScreen> {
  final _ctl = ScrollController();

  @override
  void initState() {
    super.initState();
    // 官方的定时器（Timer.periodic）；每追加一行通知界面，帧结束后滚到底
    widget.model.startLog(_scrollToEnd);
    // 预载的行在第一帧之后滚一次到底
    SchedulerBinding.instance.addPostFrameCallback((_) => _scrollToEnd());
  }

  void _scrollToEnd() {
    SchedulerBinding.instance.addPostFrameCallback((_) {
      if (_ctl.hasClients) _ctl.jumpTo(_ctl.position.maxScrollExtent);
    });
  }

  @override
  void dispose() {
    _ctl.dispose();
    super.dispose();
  }

  Color _levelColor(String l) => switch (l) {
        'INFO' => pal.lvInfo,
        'DEBUG' => pal.lvDebug,
        'WARN' => pal.lvWarn,
        _ => pal.lvError,
      };

  @override
  Widget build(BuildContext context) {
    final m = widget.model;
    return ClipRRect(
      borderRadius: BorderRadius.circular(8),
      child: ColoredBox(
        color: pal.logBg,
        child: ListenableBuilder(
          listenable: m,
          builder: (_, _) => Column(children: [
            SizedBox(
              height: 36,
              child: ColoredBox(
                color: pal.logHeadBg,
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                    oneLine('实时日志', ts(pal.logHeadFg, 13, line: 36, w: FontWeight.w600)),
                    oneLine('${m.gen.k} 行', ts(pal.logCountFg, 13, line: 36)),
                  ]),
                ),
              ),
            ),
            Expanded(
              child: ListView.builder(
                controller: _ctl,
                padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 12),
                itemExtent: 20,
                itemCount: m.log.length,
                itemBuilder: (_, i) => _line(m.log[i]),
              ),
            ),
          ]),
        ),
      ),
    );
  }

  Widget _line(LogRow r) => Row(children: [
        SizedBox(width: 104, child: oneLine(r.time, ts(pal.logTime, 13, line: 20))),
        SizedBox(width: 56, child: oneLine(r.level, ts(_levelColor(r.level), 13, line: 20, w: FontWeight.w600))),
        Expanded(child: oneLine(r.message, ts(pal.logMsg, 13, line: 20))),
      ]);
}
