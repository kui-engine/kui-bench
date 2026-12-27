using Avalonia.Media;

namespace bench.ViewModels;

public sealed class LogRow(string time, string level, string message)
{
    static readonly IBrush Info = new SolidColorBrush(Color.Parse("#38BDF8"));
    static readonly IBrush Debug = new SolidColorBrush(Color.Parse("#94A3B8"));
    static readonly IBrush Warn = new SolidColorBrush(Color.Parse("#FBBF24"));
    static readonly IBrush Error = new SolidColorBrush(Color.Parse("#F87171"));

    public string Time { get; } = time;
    public string Level { get; } = level;
    public string Message { get; } = message;
    public IBrush LevelBrush { get; } = level switch { "INFO" => Info, "DEBUG" => Debug, "WARN" => Warn, _ => Error };
}
