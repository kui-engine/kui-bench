// ① 仪表盘（spec/SPEC.md §3.2）：四张统计卡 + 1 万行表格。
// 主实现：ListView.builder（官方推荐的懒构建写法，itemExtent 固定行高，只为可见行建 widget）；
// 对照：--table-mode full → SingleChildScrollView + Column，每一行都建 widget。
import 'package:material_ui/material_ui.dart';

import 'data.dart';
import 'model.dart';
import 'opts.dart';
import 'palette.dart';
import 'shell.dart';

/// 表体的滚动控制器：首帧之后读内容总高度（--probe-layout）。
final tableController = ScrollController();

class Dashboard extends StatelessWidget {
  const Dashboard({super.key, required this.model});
  final BenchModel model;

  @override
  Widget build(BuildContext context) {
    final t = model.table!;
    final cards = [
      (pal.card1, '运行中节点', '${t.running}'),
      (pal.card2, '异常节点', '${t.failed}'),
      (pal.card3, '平均数值', t.average),
      (pal.card4, '最大数值', t.maximum),
    ];
    return Column(children: [
      SizedBox(
        height: 96,
        child: Row(children: [
          for (var i = 0; i < 4; i++) ...[
            if (i > 0) const SizedBox(width: 16),
            Expanded(
              child: Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(color: cards[i].$1, borderRadius: BorderRadius.circular(12)),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  oneLine(cards[i].$2, ts(pal.cardLabel, 13, line: 20)),
                  const SizedBox(height: 8),
                  oneLine(cards[i].$3, ts(pal.cardValue, 26, line: 32, w: FontWeight.w600)),
                ]),
              ),
            ),
          ],
        ]),
      ),
      const SizedBox(height: 24),
      Expanded(
        child: ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: ColoredBox(
            color: pal.tableBg,
            child: Column(children: [
              SizedBox(
                height: 40,
                child: ColoredBox(
                  color: pal.tableHeadBg,
                  child: _cells(['#', '名称', '状态', '区域', '数值', '更新时间'], ts(pal.tableHeadFg, 13, line: 40, w: FontWeight.w600)),
                ),
              ),
              Expanded(
                child: ListenableBuilder(
                  listenable: model,
                  builder: (_, _) => Opts.fullTable ? _fullBody(t.rows) : _lazyBody(t.rows),
                ),
              ),
            ]),
          ),
        ),
      ),
    ]);
  }

  Widget _lazyBody(List<RowData> rows) => ListView.builder(
        controller: tableController,
        itemExtent: 32,
        itemCount: rows.length,
        itemBuilder: (_, i) => _row(rows[i], i == 2),
      );

  Widget _fullBody(List<RowData> rows) => SingleChildScrollView(
        controller: tableController,
        child: Column(children: [for (var i = 0; i < rows.length; i++) _row(rows[i], i == 2)]),
      );

  static Widget _row(RowData r, bool selected) => Container(
        height: 32,
        decoration: BoxDecoration(
          color: selected ? pal.rowSelected : null,
          border: Border(bottom: BorderSide(color: selected ? pal.rowSelected : pal.rowLine)),
        ),
        child: _cells([r.id, r.name, r.status, r.region, r.value, r.time], ts(pal.rowFg, 13, line: 31)),
      );

  static Widget _cells(List<String> v, TextStyle style) {
    Widget cell(String s, double? w, {bool right = false}) {
      final c = Padding(
        padding: const EdgeInsets.symmetric(horizontal: 16),
        child: Align(alignment: right ? Alignment.centerRight : Alignment.centerLeft, child: oneLine(s, style)),
      );
      return w == null ? Expanded(child: c) : SizedBox(width: w, child: c);
    }

    return Row(children: [
      cell(v[0], 80),
      cell(v[1], 220),
      cell(v[2], 120),
      cell(v[3], 160),
      cell(v[4], 160, right: true),
      cell(v[5], null),
    ]);
  }
}
