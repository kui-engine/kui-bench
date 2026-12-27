using System.Collections.Generic;
using Avalonia.Media;
using CommunityToolkit.Mvvm.ComponentModel;

namespace bench.ViewModels;

public sealed record NavItem(string Text, bool Active);

public sealed partial class MainViewModel : ViewModelBase
{
    static readonly IBrush Even = new SolidColorBrush(Color.Parse("#2979FF"));
    static readonly IBrush Odd = new SolidColorBrush(Color.Parse("#FF9100"));

    public ViewModelBase Current { get; }
    public IReadOnlyList<NavItem> Nav { get; }

    /// 首帧标记：内容建好之后才显示（与顶栏同色时看不见）。
    [ObservableProperty]
    public partial bool Ready { get; set; }

    /// 更新标记：偶数次 #2979FF（含第 0 次）、奇数次 #FF9100，与「更新 1000 格」在同一批修改里切换。
    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(UpdateBrush))]
    public partial bool UpdateOdd { get; set; }

    public IBrush UpdateBrush => UpdateOdd ? Odd : Even;

    public MainViewModel()
    {
        int active = Opts.Screen == "settings" ? 1 : Opts.Screen == "log" ? 2 : 0;
        Current = active switch { 1 => new SettingsViewModel(), 2 => new LogViewModel(), _ => new DashboardViewModel() };
        string[] names = { "仪表盘", "设置", "日志", "报表", "帮助" };
        var nav = new List<NavItem>();
        for (int k = 0; k < names.Length; k++) nav.Add(new NavItem(names[k], k == active));
        Nav = nav;
    }
}
