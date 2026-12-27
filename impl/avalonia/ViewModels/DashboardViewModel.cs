using System.Collections.Generic;
using System.Linq;
using System.Text;

namespace bench.ViewModels;

public sealed class DashboardViewModel : ViewModelBase
{
    public List<RowItem> Rows { get; }
    public bool FullTable { get; } = Opts.FullTable;
    public bool Virtualized => !FullTable;
    public string Running { get; }
    public string Failed { get; }
    public string Average { get; }
    public string Maximum { get; }

    public DashboardViewModel()
    {
        var (rows, cents) = Data.TableRows(Opts.Rows);
        Rows = rows;
        Running = rows.Count(r => r.Status == "运行中").ToString();
        Failed = rows.Count(r => r.Status == "异常").ToString();
        ulong total = 0;
        uint max = 0;
        foreach (var c in cents) { total += c; if (c > max) max = c; }
        Average = Data.Money((uint)(total / (ulong)System.Math.Max(cents.Length, 1)));
        Maximum = Data.Money(max);
    }

    /// 第 seq 次更新（§5.3）：前 1000 行的「数值」改成新值；改的是界面绑定的同一批 RowItem。
    public void ApplyUpdate(uint seq)
    {
        int n = System.Math.Min(Rows.Count, 1000);
        for (int i = 0; i < n; i++)
            Rows[i].Value = Data.Money(Data.UpdateCents(i, seq));
    }

    /// 导出（§4.2）：从界面绑定的 RowItem 读，不是另存的一份。
    public string Dump()
    {
        var sb = new StringBuilder(Rows.Count * 48);
        foreach (var r in Rows)
            sb.Append(r.Id).Append('\t').Append(r.Name).Append('\t').Append(r.Status).Append('\t')
              .Append(r.Region).Append('\t').Append(r.Value).Append('\t').Append(r.Time).Append('\n');
        return sb.ToString();
    }
}
