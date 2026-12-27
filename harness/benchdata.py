"""基准应用的确定性数据：表格 1 万行、1000 单元格更新、日志行。

算法写在 spec/SPEC.md §4，这里是 Python 参考实现；各框架的实现必须逐字节产出相同的文本
（用 `--dump-data` / stdin `dump` 写出的 TSV 与本文件算出的 SHA-256 对照，见 harness/measure.py 的 check_data）。

    python harness/benchdata.py                 # 打印黄金摘要
    python harness/benchdata.py --write-golden  # 同时重写 spec/golden.json
    python harness/benchdata.py --tsv out  # 写出初始表格与第 1 次更新后的 TSV
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

MASK = 0xFFFFFFFF
TABLE_SEED = 0x12345678
LOG_SEED = 0x9E3779B9
ROWS = 10000
UPDATE_ROWS = 1000

SYLLABLES = ["ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo"]
STATUSES = ["运行中", "已暂停", "异常", "已完成"]
REGIONS = ["cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"]
LEVELS = ["INFO", "INFO", "INFO", "INFO", "DEBUG", "DEBUG", "WARN", "ERROR"]
SOURCES = ["gateway", "scheduler", "storage", "auth", "billing", "worker"]
VERBS = ["接收", "完成", "重试", "转发", "丢弃", "缓存"]


class XorShift32:
    """x ^= x << 13; x ^= x >> 17; x ^= x << 5（全部按 32 位无符号截断），返回新的 x。"""

    def __init__(self, seed: int):
        self.state = seed & MASK

    def next(self) -> int:
        x = self.state
        x ^= (x << 13) & MASK
        x ^= x >> 17
        x ^= (x << 5) & MASK
        self.state = x & MASK
        return self.state


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def clock(seconds: int) -> str:
    return f"{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d}"


def table_rows(n: int = ROWS) -> list[dict]:
    rng = XorShift32(TABLE_SEED)
    rows = []
    for i in range(n):
        r = [rng.next() for _ in range(7)]
        rows.append({
            "id": str(i + 1),
            "name": f"{SYLLABLES[r[0] % 16]}{SYLLABLES[r[1] % 16]}-{100 + r[2] % 900}",
            "status": STATUSES[r[3] % 4],
            "region": REGIONS[r[4] % 6],
            "cents": r[5] % 10_000_000,
            "time": clock(r[6] % 86400),
        })
    return rows


def update_cents(i: int, seq: int) -> int:
    """第 seq 次更新（从 1 起）后第 i 行（从 0 起，i < 1000）的数值，单位是分。"""
    return (i * 7919 + seq * 104729) % 10_000_000


def apply_update(rows: list[dict], seq: int) -> None:
    for i in range(min(UPDATE_ROWS, len(rows))):
        rows[i]["cents"] = update_cents(i, seq)


def cards(rows: list[dict]) -> list[str]:
    """四张统计卡的数值文本（按初始数据算，更新后不重算）。"""
    running = sum(1 for r in rows if r["status"] == STATUSES[0])
    failed = sum(1 for r in rows if r["status"] == STATUSES[2])
    total = sum(r["cents"] for r in rows)
    return [str(running), str(failed), money(total // len(rows)), money(max(r["cents"] for r in rows))]


def tsv(rows: list[dict]) -> bytes:
    lines = [f'{r["id"]}\t{r["name"]}\t{r["status"]}\t{r["region"]}\t{money(r["cents"])}\t{r["time"]}\n' for r in rows]
    return "".join(lines).encode("utf-8")


def log_lines(n: int) -> list[tuple[str, str, str]]:
    """前 n 行日志：(时间, 级别, 消息)。第 k 行的时间是 k × 50 ms。"""
    rng = XorShift32(LOG_SEED)
    out = []
    for k in range(n):
        r = [rng.next() for _ in range(5)]
        ms = k * 50
        t = f"{clock(ms // 1000)}.{ms % 1000:03d}"
        msg = f"{SOURCES[r[1] % 6]} {VERBS[r[2] % 6]} 请求 #{100000 + r[3] % 900000} 用时 {r[4] % 1000} ms"
        out.append((t, LEVELS[r[0] % 8], msg))
    return out


def log_tsv(lines) -> bytes:
    return "".join(f"{t}\t{lv}\t{m}\n" for t, lv, m in lines).encode("utf-8")


def golden() -> dict:
    rows = table_rows()
    initial = tsv(rows)
    first_cards = cards(rows)
    apply_update(rows, 1)
    after1 = tsv(rows)
    apply_update(rows, 2)
    after2 = tsv(rows)
    logs = log_lines(1000)
    return {
        "rows": ROWS,
        "table_initial_sha256": hashlib.sha256(initial).hexdigest(),
        "table_after_update_1_sha256": hashlib.sha256(after1).hexdigest(),
        "table_after_update_2_sha256": hashlib.sha256(after2).hexdigest(),
        "cards": first_cards,
        "first_rows": initial.decode("utf-8").splitlines()[:3],
        "log_first_1000_sha256": hashlib.sha256(log_tsv(logs)).hexdigest(),
        "log_first_lines": ["\t".join(x) for x in logs[:3]],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tsv", type=Path, help="把初始表格、第 1 次更新后的表格与前 1000 行日志写进这个目录")
    ap.add_argument("--write-golden", action="store_true", help="重写 spec/golden.json（UTF-8、LF）")
    a = ap.parse_args()
    if a.tsv:
        a.tsv.mkdir(parents=True, exist_ok=True)
        rows = table_rows()
        (a.tsv / "table_initial.tsv").write_bytes(tsv(rows))
        apply_update(rows, 1)
        (a.tsv / "table_after_update_1.tsv").write_bytes(tsv(rows))
        (a.tsv / "log_first_1000.tsv").write_bytes(log_tsv(log_lines(1000)))
    text = json.dumps(golden(), ensure_ascii=False, indent=2) + "\n"
    if a.write_golden:
        (Path(__file__).resolve().parent.parent / "spec" / "golden.json").write_bytes(text.encode("utf-8"))
    sys.stdout.buffer.write(text.encode("utf-8"))


if __name__ == "__main__":
    main()
