// 数据（spec/SPEC.md §4；与 harness/benchdata.py 逐字节相同）。
import 'dart:convert';

const _syl = ['ka', 'lo', 'mi', 'nu', 'ra', 'se', 'ti', 'vo', 'ze', 'pa', 'qu', 'do', 'fe', 'gi', 'ha', 'jo'];
const _status = ['运行中', '已暂停', '异常', '已完成'];
const _region = ['cn-north-1', 'cn-east-2', 'cn-south-1', 'ap-southeast-1', 'eu-west-1', 'us-east-1'];
const _level = ['INFO', 'INFO', 'INFO', 'INFO', 'DEBUG', 'DEBUG', 'WARN', 'ERROR'];
const _src = ['gateway', 'scheduler', 'storage', 'auth', 'billing', 'worker'];
const _verb = ['接收', '完成', '重试', '转发', '丢弃', '缓存'];

class XorShift32 {
  XorShift32(this._x);
  int _x;
  int next() {
    _x ^= (_x << 13) & 0xFFFFFFFF;
    _x ^= _x >> 17;
    _x ^= (_x << 5) & 0xFFFFFFFF;
    return _x;
  }
}

String money(int c) => '${c ~/ 100}.${(c % 100).toString().padLeft(2, '0')}';
String clock(int t) => '${(t ~/ 3600).toString().padLeft(2, '0')}:${((t ~/ 60) % 60).toString().padLeft(2, '0')}:${(t % 60).toString().padLeft(2, '0')}';
int updateCents(int i, int seq) => (i * 7919 + seq * 104729) % 10000000;

/// 表格的一行（界面直接读这个对象；更新改 value，dump 也从这里读）。
class RowData {
  RowData(this.id, this.name, this.status, this.region, this.value, this.time);
  final String id, name, status, region, time;
  String value;
}

class TableData {
  TableData(int n) {
    final rng = XorShift32(0x12345678);
    rows = List<RowData>.generate(n, (i) {
      final r = List<int>.generate(7, (_) => rng.next());
      final c = r[5] % 10000000;
      cents.add(c);
      return RowData('${i + 1}', '${_syl[r[0] % 16]}${_syl[r[1] % 16]}-${100 + r[2] % 900}', _status[r[3] % 4],
          _region[r[4] % 6], money(c), clock(r[6] % 86400));
    });
    running = rows.where((r) => r.status == '运行中').length;
    failed = rows.where((r) => r.status == '异常').length;
    var total = 0, mx = 0;
    for (final c in cents) {
      total += c;
      if (c > mx) mx = c;
    }
    average = money(cents.isEmpty ? 0 : total ~/ cents.length);
    maximum = money(mx);
  }

  late final List<RowData> rows;
  final List<int> cents = [];
  late final int running, failed;
  late final String average, maximum;

  /// 第 seq 次更新（§5.3）：前 1000 行的「数值」改成新值。
  void applyUpdate(int seq) {
    final n = rows.length < 1000 ? rows.length : 1000;
    for (var i = 0; i < n; i++) {
      rows[i].value = money(updateCents(i, seq));
    }
  }

  /// 导出（§4.2）：从界面读的同一批 RowData。
  List<int> dump() {
    final sb = StringBuffer();
    for (final r in rows) {
      sb
        ..write(r.id)
        ..write('\t')
        ..write(r.name)
        ..write('\t')
        ..write(r.status)
        ..write('\t')
        ..write(r.region)
        ..write('\t')
        ..write(r.value)
        ..write('\t')
        ..write(r.time)
        ..write('\n');
    }
    return utf8.encode(sb.toString());
  }
}

class LogRow {
  const LogRow(this.time, this.level, this.message);
  final String time, level, message;
}

class LogGen {
  final _rng = XorShift32(0x9E3779B9);
  int k = 0;
  LogRow next() {
    final r0 = _rng.next(), r1 = _rng.next(), r2 = _rng.next(), r3 = _rng.next(), r4 = _rng.next();
    final ms = k * 50;
    final row = LogRow('${clock(ms ~/ 1000)}.${(ms % 1000).toString().padLeft(3, '0')}', _level[r0 % 8],
        '${_src[r1 % 6]} ${_verb[r2 % 6]} 请求 #${100000 + r3 % 900000} 用时 ${r4 % 1000} ms');
    k++;
    return row;
  }
}
