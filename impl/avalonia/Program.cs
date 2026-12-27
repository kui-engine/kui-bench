using Avalonia;
using Avalonia.Win32;
using System;

namespace bench;

sealed class Program
{
    /// main 的第一行：「进程入口最早能取到的时刻」。
    public static long StartQpc;

    // Initialization code. Don't use any Avalonia, third-party APIs or any
    // SynchronizationContext-reliant code before AppMain is called: things aren't initialized
    // yet and stuff might break.
    [STAThread]
    public static int Main(string[] args)
    {
        StartQpc = Host.Qpc();
        Opts.Parse(args);
        int code = BuildAvaloniaApp().StartWithClassicDesktopLifetime(args);
        Host.Emit("BENCH exit");
        return code;
    }

    // Avalonia configuration, don't remove; also used by visual designer.
    public static AppBuilder BuildAvaloniaApp()
    {
        var b = AppBuilder.Configure<App>()
            .UsePlatformDetect();
        // 默认不设 Win32PlatformOptions（用 Avalonia 的默认：AngleEgl + WinUIComposition → DirectComposition → RedirectionSurface）。
        // --render / --composition 只用于渲染器对照，不进主测量。
        if (Opts.Render != "" || Opts.Composition != "")
        {
            var o = new Win32PlatformOptions();
            o.RenderingMode = Opts.Render switch
            {
                "software" => new[] { Win32RenderingMode.Software },
                "wgl" => new[] { Win32RenderingMode.Wgl, Win32RenderingMode.Software },
                _ => new[] { Win32RenderingMode.AngleEgl, Win32RenderingMode.Software },
            };
            o.CompositionMode = Opts.Composition switch
            {
                "dcomp" => new[] { Win32CompositionMode.DirectComposition },
                "redirection" => new[] { Win32CompositionMode.RedirectionSurface },
                "winui" => new[] { Win32CompositionMode.WinUIComposition },
                _ => new[] { Win32CompositionMode.WinUIComposition, Win32CompositionMode.DirectComposition, Win32CompositionMode.RedirectionSurface },
            };
            b = b.With(o);
        }
#if DEBUG
        b = b.WithDeveloperTools();
#endif
        return b.LogToTrace();
    }
}
