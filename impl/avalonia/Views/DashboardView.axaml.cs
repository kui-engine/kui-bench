using Avalonia.Controls;
using Avalonia.VisualTree;
using System.Linq;

namespace bench.Views;

public partial class DashboardView : UserControl
{
    public DashboardView()
    {
        InitializeComponent();
    }

    /// 表体内容的总高度（--probe-layout 用）：ListBox 取它内部 ScrollViewer 的 Extent，整表取外层 ScrollViewer 的 Extent。
    public double BodyExtentHeight()
    {
        foreach (var v in this.GetVisualDescendants())
            if (v is ScrollViewer s && s.IsVisible && s.Extent.Height > 0)
                return s.Extent.Height;
        return 0;
    }

    /// --probe-layout：把表体的 ItemsSource 摘掉再绑回去，然后同步 UpdateLayout（Avalonia 没有「只排版」的公开入口，
    /// 这是能在 UI 线程里强制整表重新实例化行并排版的官方做法）；返回表体内容总高度。start / done 是 QPC 计数。
    public (long start, long done, double extent) ProbeLayout()
    {
        var ic = this.GetVisualDescendants().OfType<ItemsControl>().FirstOrDefault(c => c.IsVisible && c.ItemsSource != null);
        long start = Host.Qpc();
        if (ic != null)
        {
            var src = ic.ItemsSource;
            ic.ItemsSource = null;
            ic.ItemsSource = src;
        }
        this.UpdateLayout();
        long done = Host.Qpc();
        return (start, done, BodyExtentHeight());
    }
}
