using Avalonia;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Markup.Xaml;
using Avalonia.Markup.Xaml.Styling;
using Avalonia.Styling;
using bench.ViewModels;
using bench.Views;
using System;
using System.Linq;
using Avalonia.VisualTree;

namespace bench;

public partial class App : Application
{
    public override void Initialize()
    {
        AvaloniaXamlLoader.Load(this);
        // 深浅两套：Fluent 控件与设计稿颜色（App.axaml 的主题字典）都跟随这个主题变体
        RequestedThemeVariant = Opts.Theme == "dark" ? ThemeVariant.Dark : ThemeVariant.Light;
        // 对照组：设置屏的控件按设计稿重写样式 / 模板
        if (Opts.DesignSkin)
            Styles.Add(new StyleInclude(new Uri("avares://bench/")) { Source = new Uri("avares://bench/Styles/DesignSkin.axaml") });
    }

    public override void OnFrameworkInitializationCompleted()
    {
        if (ApplicationLifetime is IClassicDesktopStyleApplicationLifetime desktop)
        {
            long tInit = Host.Qpc();                       // 运行时、平台、主题初始化完成
            var window = new MainWindow();                 // InitializeComponent：加载 XAML、创建窗口对象
            long tWindow = Host.Qpc();
            var vm = new MainViewModel();                  // 数据、ViewModel（只建当前屏要的）
            if (Opts.DumpData != "") Host.WriteDump(vm, Opts.DumpData);
            vm.Ready = true;                               // 首帧标记：与内容在同一帧里变成就绪色
            window.DataContext = vm;
            long tBuilt = Host.Qpc();
            desktop.MainWindow = window;
            window.Opened += (_, _) =>
            {
                long tReady = Host.Qpc();
                Host.Emit($"BENCH ready start={Program.StartQpc} ready={tReady} init={tInit} window={tWindow} loaded={tWindow} built={tBuilt}");
                Host.StartStdin(window, vm);
                if (Opts.Probe) Host.EmitRenderProbe(window);
                if (Opts.ProbeLayout)
                    Avalonia.Threading.Dispatcher.UIThread.Post(() =>
                    {
                        if (vm.Current is DashboardViewModel && window.GetVisualDescendants().OfType<DashboardView>().FirstOrDefault() is { } dv)
                        {
                            var (s, d, ext) = dv.ProbeLayout();
                            Host.Emit($"BENCH layout start={s} done={d} scrollHeight={(long)Math.Round(ext)} clientHeight=536");
                        }
                        else Host.Emit("BENCH layout unsupported");
                    });
            };
        }

        base.OnFrameworkInitializationCompleted();
    }
}
