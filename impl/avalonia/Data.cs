// 数据（spec/SPEC.md §4；与 harness/benchdata.py 逐字节相同）。
using System.Collections.Generic;
using bench.ViewModels;

namespace bench;

static class Data
{
    static readonly string[] Syl = { "ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo" };
    static readonly string[] Status = { "运行中", "已暂停", "异常", "已完成" };
    static readonly string[] Region = { "cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1" };
    static readonly string[] Level = { "INFO", "INFO", "INFO", "INFO", "DEBUG", "DEBUG", "WARN", "ERROR" };
    static readonly string[] Src = { "gateway", "scheduler", "storage", "auth", "billing", "worker" };
    static readonly string[] Verb = { "接收", "完成", "重试", "转发", "丢弃", "缓存" };

    public sealed class XorShift32
    {
        uint x;
        public XorShift32(uint seed) => x = seed;
        public uint Next()
        {
            x ^= x << 13;
            x ^= x >> 17;
            x ^= x << 5;
            return x;
        }
    }

    public static string Money(uint c) => $"{c / 100}.{c % 100:D2}";
    public static string Clock(uint t) => $"{t / 3600:D2}:{t / 60 % 60:D2}:{t % 60:D2}";
    public static uint UpdateCents(int i, uint seq) => (uint)(((ulong)i * 7919UL + (ulong)seq * 104729UL) % 10_000_000UL);

    /// 表格行（界面绑定的 ViewModel 项）与每行原始分（只用来算统计卡）。
    public static (List<RowItem> rows, uint[] cents) TableRows(int n)
    {
        var rng = new XorShift32(0x12345678);
        var rows = new List<RowItem>(n);
        var cents = new uint[n];
        var r = new uint[7];
        for (int i = 0; i < n; i++)
        {
            for (int k = 0; k < 7; k++) r[k] = rng.Next();
            uint c = r[5] % 10_000_000;
            rows.Add(new RowItem
            {
                Id = (i + 1).ToString(),
                Name = Syl[r[0] % 16] + Syl[r[1] % 16] + "-" + (100 + r[2] % 900),
                Status = Status[r[3] % 4],
                Region = Region[r[4] % 6],
                Value = Money(c),
                Time = Clock(r[6] % 86400),
                Selected = i == 2,
            });
            cents[i] = c;
        }
        return (rows, cents);
    }

    public sealed class LogGen
    {
        readonly XorShift32 rng = new(0x9E3779B9);
        public uint K;
        public LogRow Next()
        {
            uint r0 = rng.Next(), r1 = rng.Next(), r2 = rng.Next(), r3 = rng.Next(), r4 = rng.Next();
            uint ms = K * 50;
            var row = new LogRow(
                Clock(ms / 1000) + "." + (ms % 1000).ToString("D3"),
                Level[r0 % 8],
                Src[r1 % 6] + " " + Verb[r2 % 6] + " 请求 #" + (100000 + r3 % 900000) + " 用时 " + (r4 % 1000) + " ms");
            K++;
            return row;
        }
    }
}
