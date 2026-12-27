using System;
using System.Collections.ObjectModel;
using Avalonia.Threading;
using CommunityToolkit.Mvvm.ComponentModel;

namespace bench.ViewModels;

public sealed partial class LogViewModel : ViewModelBase
{
    readonly Data.LogGen gen = new();
    readonly DispatcherTimer? timer;

    public ObservableCollection<LogRow> Rows { get; } = new();

    [ObservableProperty]
    public partial string CountText { get; set; } = "0 行";

    /// 追加了一行（视图据此滚到底）。
    public event Action? Appended;

    public LogViewModel()
    {
        // 预载：一次放进集合（视图绑定之前），最后由视图滚一次到底（与 SPEC §7.1 第 6 条同口径）
        for (int i = 0; i < Opts.LogPreload; i++)
            AddRow();
        CountText = $"{gen.K} 行";
        if (Opts.LogInterval > 0)
        {
            // 官方的 UI 线程定时器
            timer = new DispatcherTimer(TimeSpan.FromMilliseconds(Opts.LogInterval), DispatcherPriority.Normal, (_, _) =>
            {
                AddRow();
                CountText = $"{gen.K} 行";
                Appended?.Invoke();
            });
            timer.Start();
        }
    }

    void AddRow()
    {
        Rows.Add(gen.Next());
        if (Rows.Count > Opts.LogMax) Rows.RemoveAt(0);
    }
}
