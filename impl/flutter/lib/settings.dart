// ② 设置表单（spec/SPEC.md §3.3）。
// 主实现：官方 Material 3 控件（TextField、DropdownMenu、Switch、Slider、FilledButton），位置与宽度按设计稿给，外观是 M3 默认（种子色主题）。
// 对照（--skin design）：同样的五个控件，用 ThemeData 的组件主题（InputDecorationTheme / SwitchThemeData / SliderThemeData /
// FilledButtonThemeData / DropdownMenuThemeData）改成设计稿外观；主题改不到的部分（见 DesignSwitch）才自己画。
import 'package:material_ui/material_ui.dart';

import 'opts.dart';
import 'palette.dart';
import 'shell.dart';

final _emailRe = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});
  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  final _name = TextEditingController(text: 'Ada Lovelace');
  final _email = TextEditingController(text: 'ada@example');
  String _lang = 'zh';
  bool _auto = true;
  double _interval = 50;

  bool get _valid => _emailRe.hasMatch(_email.text);

  @override
  void dispose() {
    _name.dispose();
    _email.dispose();
    super.dispose();
  }

  Widget _label(String s) => oneLine(s, ts(pal.labelFg, 13, line: 20, w: FontWeight.w600));

  @override
  Widget build(BuildContext context) {
    final skin = Opts.designSkin;
    return Align(
      alignment: Alignment.topLeft,
      child: Container(
        width: 640,
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(color: pal.panelBg, borderRadius: BorderRadius.circular(12)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
          oneLine('偏好设置', ts(pal.titleFg, 20, line: 28, w: FontWeight.w600)),
          const SizedBox(height: 20),
          _label('显示名称'),
          const SizedBox(height: 6),
          SizedBox(height: 36, child: _field(_name, invalid: false, skin: skin)),
          const SizedBox(height: 20),
          _label('邮箱'),
          const SizedBox(height: 6),
          SizedBox(
            height: 36,
            child: _field(_email, invalid: !_valid, skin: skin, onChanged: (_) => setState(() {})),
          ),
          if (!_valid) ...[
            const SizedBox(height: 6),
            Container(
              height: 28,
              padding: const EdgeInsets.symmetric(horizontal: 10),
              alignment: Alignment.centerLeft,
              decoration: BoxDecoration(color: pal.hintBg, borderRadius: BorderRadius.circular(6)),
              child: oneLine('请输入有效的邮箱地址', ts(pal.hintFg, 12, line: 28)),
            ),
          ],
          const SizedBox(height: 20),
          _label('界面语言'),
          const SizedBox(height: 6),
          SizedBox(width: 280, height: 36, child: _dropdown(skin)),
          const SizedBox(height: 20),
          SizedBox(
            height: 24,
            child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
              oneLine('自动更新', ts(pal.titleFg, 14, line: 24)),
              SizedBox(width: 44, height: 24, child: _switch(skin)),
            ]),
          ),
          const SizedBox(height: 20),
          Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            _label('刷新间隔'),
            oneLine('${_interval.round()} 秒', ts(pal.mutedFg, 13, line: 20)),
          ]),
          const SizedBox(height: 12),
          SizedBox(width: 592, height: 18, child: _slider(skin)),
          const SizedBox(height: 20),
          Row(children: [
            _button('保存', primary: true, skin: skin),
            const SizedBox(width: 12),
            _button('取消', primary: false, skin: skin),
          ]),
        ]),
      ),
    );
  }

  Widget _field(TextEditingController c, {required bool invalid, required bool skin, ValueChanged<String>? onChanged}) {
    // 输入框的高度：InputDecoration.constraints 与 contentPadding 都压不出 36（边框只包住内容区，实测约 26），
    // 用 TextField(expands: true) 让它填满外层 SizedBox(height: 36)
    final style = ts(pal.inputFg, 14, line: 20);
    if (!skin) {
      // 官方 TextField：isDense + 左右内边距 12 把高度压到 36，其余用主题默认
      return TextField(
        controller: c,
        style: style,
        onChanged: onChanged,
        expands: true,
        maxLines: null,
        textAlignVertical: TextAlignVertical.center,
        decoration: const InputDecoration(
            isDense: true, contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 7), border: OutlineInputBorder()),
      );
    }
    // 对照：输入框的外观全由 InputDecorationTheme 给（见 benchTheme）；无效态用 errorText 触发 errorBorder，文字高度压成 0
    return TextField(
      controller: c,
      style: style,
      onChanged: onChanged,
      expands: true,
      maxLines: null,
      textAlignVertical: TextAlignVertical.center,
      decoration: InputDecoration(errorText: invalid ? '' : null),
    );
  }

  Widget _dropdown(bool skin) {
    final entries = const [DropdownMenuEntry(value: 'zh', label: '简体中文'), DropdownMenuEntry(value: 'en', label: 'English')];
    return DropdownMenu<String>(
      initialSelection: _lang,
      dropdownMenuEntries: entries,
      width: 280,
      requestFocusOnTap: false,
      // 官方 DropdownMenu 的输入框最小 48 高；用 InputDecorationTheme.constraints 压到设计稿的 36（skin 时由 ThemeData 给）
      inputDecorationTheme: skin
          ? null
          : const InputDecorationTheme(
              isDense: true,
              constraints: BoxConstraints.tightFor(height: 36),
              contentPadding: EdgeInsets.symmetric(horizontal: 12),
              border: OutlineInputBorder()),
      textStyle: ts(skin ? pal.selectFg : pal.inputFg, 14),
      trailingIcon: skin ? Text('▼', style: ts(pal.selectFg, 12, line: 36)) : null,
      selectedTrailingIcon: skin ? Text('▼', style: ts(pal.selectFg, 12, line: 36)) : null,
      onSelected: (v) => setState(() => _lang = v ?? _lang),
    );
  }

  Widget _switch(bool skin) {
    if (skin) return DesignSwitch(value: _auto, onChanged: (v) => setState(() => _auto = v));
    // 官方 Switch 是 52 × 32（不可经主题改尺寸），放进 44 × 24 的格子只能等比缩小
    return FittedBox(alignment: Alignment.centerRight, child: Switch(value: _auto, onChanged: (v) => setState(() => _auto = v)));
  }

  Widget _slider(bool skin) => Slider(value: _interval, min: 0, max: 100, onChanged: (v) => setState(() => _interval = v));

  Widget _button(String text, {required bool primary, required bool skin}) {
    final label = oneLine(text, ts(skin ? (primary ? pal.primaryFg : pal.secondaryFg) : (primary ? Colors.white : pal.titleFg), 14, line: 36, w: FontWeight.w600));
    // 主题（filledButtonTheme）对 FilledButton 与 FilledButton.tonal 两个变体同时生效，设计稿里主次按钮底色不同，所以颜色在这里按按钮给
    final style = FilledButton.styleFrom(
      fixedSize: const Size(96, 36),
      padding: EdgeInsets.zero,
      minimumSize: const Size(96, 36),
      backgroundColor: skin ? (primary ? pal.primaryBg : pal.secondaryBg) : null,
    );
    if (primary) return FilledButton(onPressed: () {}, style: style, child: label);
    return FilledButton.tonal(onPressed: () {}, style: style, child: label);
  }
}

/// 对照组里自画的开关：Material 的 Switch 固定 52 × 32，没有主题项能改成设计稿的 44 × 24。
class DesignSwitch extends StatelessWidget {
  const DesignSwitch({super.key, required this.value, required this.onChanged});
  final bool value;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: () => onChanged(!value),
      child: Container(
        width: 44,
        height: 24,
        decoration: BoxDecoration(color: value ? pal.switchOn : pal.switchOff, borderRadius: BorderRadius.circular(12)),
        child: Stack(children: [
          Positioned(
            left: value ? 24 : 4,
            top: 4,
            child: Container(width: 16, height: 16, decoration: BoxDecoration(color: pal.knob, borderRadius: BorderRadius.circular(8))),
          ),
        ]),
      ),
    );
  }
}
