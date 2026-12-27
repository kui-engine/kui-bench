// 三个屏共用的框架：顶栏（含两个测量标记）、侧栏、主区（内边距 24）。尺寸全按设计稿写死（spec/SPEC.md §3.1）。
import 'package:material_ui/material_ui.dart';

import 'host.dart';
import 'palette.dart';

/// 设计稿的文字：固定字号 / 行高 / 字重；行高经 TextStyle.height 乘字号给出，半行距上下均分（与 CSS 一致）。
TextStyle ts(Color c, double size, {double? line, FontWeight w = FontWeight.w400}) => TextStyle(
      fontFamily: 'Bench Sans',
      color: c,
      fontSize: size,
      fontWeight: w,
      height: line == null ? null : line / size,
      leadingDistribution: TextLeadingDistribution.even,
      decoration: TextDecoration.none,
    );

/// 单行文字：不换行、溢出裁切。
Widget oneLine(String s, TextStyle style, {TextAlign align = TextAlign.left}) =>
    Text(s, style: style, maxLines: 1, softWrap: false, overflow: TextOverflow.clip, textAlign: align);

const _nav = ['仪表盘', '设置', '日志', '报表', '帮助'];

class Shell extends StatelessWidget {
  const Shell({super.key, required this.active, required this.child});
  final int active;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return RepaintBoundary(
      key: Host.shotKey,
      child: ColoredBox(
        color: pal.mainBg,
        child: Column(children: [
          SizedBox(
            height: 56,
            child: ColoredBox(
              color: pal.topbarBg,
              child: Stack(children: [
                Positioned(left: 20, top: 16, child: oneLine('Bench 控制台', ts(pal.topbarFg, 18, line: 24, w: FontWeight.w600))),
                // 更新标记：就绪后偶数次 #2979FF、奇数次 #FF9100（与「更新 1000 格」在同一批修改里换色）
                Positioned(
                  right: 44,
                  top: 20,
                  child: ListenableBuilder(
                    listenable: Host.model,
                    builder: (_, _) => SizedBox(
                        width: 16, height: 16, child: ColoredBox(color: Host.model.updateOdd ? pal.markerOdd : pal.markerEven)),
                  ),
                ),
                // 首帧标记：内容与这个 widget 在同一帧里出现，所以第一帧起就是就绪色
                Positioned(right: 20, top: 20, child: SizedBox(width: 16, height: 16, child: ColoredBox(color: pal.markerReady))),
              ]),
            ),
          ),
          Expanded(
            child: Row(children: [
              SizedBox(
                width: 220,
                child: ColoredBox(
                  color: pal.sidebarBg,
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(12, 16, 12, 0),
                    child: Column(children: [
                      for (var i = 0; i < _nav.length; i++)
                        Container(
                          height: 40,
                          margin: const EdgeInsets.only(bottom: 4),
                          padding: const EdgeInsets.only(left: 16),
                          alignment: Alignment.centerLeft,
                          decoration: BoxDecoration(
                              color: i == active ? pal.navActiveBg : null, borderRadius: BorderRadius.circular(8)),
                          child: oneLine(_nav[i],
                              ts(i == active ? pal.navActiveFg : pal.navFg, 14, line: 20, w: i == active ? FontWeight.w600 : FontWeight.w400)),
                        ),
                    ]),
                  ),
                ),
              ),
              Expanded(child: Padding(padding: const EdgeInsets.all(24), child: child)),
            ]),
          ),
        ]),
      ),
    );
  }
}
