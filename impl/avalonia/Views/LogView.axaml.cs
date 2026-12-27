using Avalonia.Controls;
using Avalonia.Threading;
using bench.ViewModels;

namespace bench.Views;

public partial class LogView : UserControl
{
    public LogView()
    {
        InitializeComponent();
        DataContextChanged += (_, _) =>
        {
            if (DataContext is LogViewModel vm)
            {
                vm.Appended += ScrollToEnd;
                // 预载的行：布局之后滚一次到底
                Dispatcher.UIThread.Post(ScrollToEnd, DispatcherPriority.Loaded);
            }
        };
    }

    /// 自动滚到底：官方的 ListBox.ScrollIntoView。
    void ScrollToEnd()
    {
        if (DataContext is LogViewModel vm && vm.Rows.Count > 0)
            LogList.ScrollIntoView(vm.Rows.Count - 1);
    }
}
