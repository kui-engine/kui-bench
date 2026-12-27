// 启动参数（spec/SPEC.md §5.1）。未知参数忽略。
namespace bench;

static class Opts
{
    public static string Screen = "dashboard";      // dashboard | settings | log
    public static string Theme = "light";
    public static int Rows = 10000;
    public static int LogPreload = 0;
    public static int LogInterval = 50;
    public static int LogMax = 1000;
    public static string DumpData = "";
    public static bool DesignSkin;                   // --skin design：设置屏的控件按设计稿重写样式 / 模板（对照组）
    public static bool FullTable;                    // --table-mode full：ItemsControl + 普通 StackPanel 整表（对照组）；默认 ListBox + VirtualizingStackPanel
    public static bool ProbeLayout;                  // --probe-layout 1：打首次整页布局的 BENCH layout 行
    public static string Render = "";                // --render software|wgl|angle：只用于渲染器对照（默认不设 = Avalonia 的默认配置）
    public static string Composition = "";           // --composition winui|dcomp|redirection：同上
    public static bool Probe;                        // --bench-probe 1：打印实际渲染 / 合成模式的线索

    public static void Parse(string[] a)
    {
        for (int i = 0; i < a.Length; i++)
        {
            if (i + 1 >= a.Length) break;
            string k = a[i], v = a[i + 1];
            bool used = true;
            switch (k)
            {
                case "--screen": Screen = v; break;
                case "--theme": Theme = v; break;
                case "--rows": Rows = int.TryParse(v, out var r) ? r : 10000; break;
                case "--log-preload": LogPreload = int.TryParse(v, out var p) ? p : 0; break;
                case "--log-interval": LogInterval = int.TryParse(v, out var li) ? li : 50; break;
                case "--log-max": LogMax = int.TryParse(v, out var lm) ? lm : 1000; break;
                case "--dump-data": DumpData = v; break;
                case "--skin": DesignSkin = v == "design"; break;
                case "--table-mode": FullTable = v == "full"; break;
                case "--probe-layout": ProbeLayout = v != "0"; break;
                case "--render": Render = v; break;
                case "--composition": Composition = v; break;
                case "--bench-probe": Probe = v != "0"; break;
                default: used = false; break;
            }
            if (used) i++;
        }
    }
}
