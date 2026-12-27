// 测量契约的宿主一侧（spec/SPEC.md §5）：QPC、stdout 打点、stdin 后台线程、命令分派。
using System;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using Avalonia.Controls;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using bench.ViewModels;

namespace bench;

static class Host
{
    [DllImport("kernel32.dll")]
    static extern bool QueryPerformanceCounter(out long value);

    /// Windows QueryPerformanceCounter 的原始计数（与测量脚本同一时钟）。
    public static long Qpc()
    {
        QueryPerformanceCounter(out var v);
        return v;
    }

    static readonly Stream Out = Console.OpenStandardOutput();
    static readonly object Lock = new();

    public static void Emit(string line)
    {
        var bytes = new UTF8Encoding(false).GetBytes(line + "\n");
        lock (Lock)
        {
            Out.Write(bytes, 0, bytes.Length);
            Out.Flush();   // 立即 flush
        }
    }

    static uint seq;

    /// stdin 在后台线程读，再用官方的 Dispatcher.UIThread.Post 交回 UI 线程执行（recv = 线程里读到一行的时刻）。
    public static void StartStdin(Window window, MainViewModel vm)
    {
        var t = new Thread(() =>
        {
            using var reader = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false));
            string? line;
            while ((line = reader.ReadLine()) != null)
            {
                long recv = Qpc();
                line = line.Trim();
                int sp = line.IndexOf(' ');
                string word = sp < 0 ? line : line[..sp];
                string arg = sp < 0 ? "" : line[(sp + 1)..].Trim();
                switch (word)
                {
                    case "update":
                    {
                        uint s = Interlocked.Increment(ref seq);
                        Dispatcher.UIThread.Post(() =>
                        {
                            long start = Qpc();
                            (vm.Current as DashboardViewModel)?.ApplyUpdate(s);
                            vm.UpdateOdd = s % 2 == 1;
                            long done = Qpc();
                            Emit($"BENCH update seq={s} recv={recv} start={start} done={done}");
                        });
                        break;
                    }
                    case "dump":
                        Dispatcher.UIThread.Post(() => Emit(WriteDump(vm, arg) ? "BENCH dumped ok" : "BENCH dumped fail"));
                        break;
                    case "shot":
                        Dispatcher.UIThread.Post(() => Emit(Snapshot(window, arg) ? "BENCH shot ok" : "BENCH shot fail"));
                        break;
                    case "quit":
                        Dispatcher.UIThread.Post(Quit);
                        break;
                }
            }
            Dispatcher.UIThread.Post(Quit);   // stdin 关闭
        })
        { IsBackground = true, Name = "bench-stdin" };
        t.Start();
    }

    [DllImport("user32.dll")]
    static extern int GetSystemMetrics(int index);

    /// --bench-probe：Avalonia 12 不再公开服务定位器，改用可观察的事实判断渲染路径：窗口后端类型、进程里实际加载了哪些图形相关模块
    /// （libEGL / av_libglesv2 = ANGLE 的 GL 路径，dcomp / Windows.UI.Composition = 系统合成，opengl32 = WGL），以及会话是不是远程桌面。
    public static void EmitRenderProbe(Window window)
    {
        string impl = window.PlatformImpl?.GetType().FullName ?? "null";
        var mods = new System.Collections.Generic.List<string>();
        try
        {
            foreach (System.Diagnostics.ProcessModule m in System.Diagnostics.Process.GetCurrentProcess().Modules)
            {
                string n = m.ModuleName.ToLowerInvariant();
                foreach (var k in new[] { "libegl", "av_libglesv2", "opengl32", "dcomp", "windows.ui", "d3d11", "d3d9", "dxgi", "libskiasharp", "libharfbuzz" })
                    if (n.Contains(k)) { mods.Add(n); break; }
            }
        }
        catch (Exception) { }
        bool remote = GetSystemMetrics(0x1000) != 0;   // SM_REMOTESESSION
        Emit($"BENCH probe windowImpl={impl} remoteSession={remote} modules={string.Join(",", mods)}");
    }

    static void Quit()
    {
        if (Avalonia.Application.Current?.ApplicationLifetime is IClassicDesktopStyleApplicationLifetime d) d.Shutdown();
    }

    public static bool WriteDump(MainViewModel vm, string path)
    {
        if (vm.Current is not DashboardViewModel d) return false;
        try { File.WriteAllBytes(path, new UTF8Encoding(false).GetBytes(d.Dump())); return true; }
        catch (Exception) { return false; }
    }

    /// 后备取图：官方 RenderTargetBitmap 把窗口内容渲染成位图（不含窗口边框），写成 PNG。
    static bool Snapshot(Window window, string path)
    {
        try
        {
            var size = new Avalonia.PixelSize((int)window.Bounds.Width, (int)window.Bounds.Height);
            using var rtb = new RenderTargetBitmap(size, new Avalonia.Vector(96, 96));
            rtb.Render(window);
            #pragma warning disable CS0618   // 12.2.2 里新重载要 BitmapEncoderOptions 的具体子类，本实现只需要默认 PNG
            rtb.Save(path);
#pragma warning restore CS0618
            return true;
        }
        catch (Exception e)
        {
            Console.Error.WriteLine("[bench] shot 失败: " + e);
            return false;
        }
    }
}
