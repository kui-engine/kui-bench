using System;
using System.Text.RegularExpressions;
using CommunityToolkit.Mvvm.ComponentModel;

namespace bench.ViewModels;

public sealed partial class SettingsViewModel : ViewModelBase
{
    // ^[^@\s]+@[^@\s]+\.[^@\s]+$ （设置屏的实时校验）
    [GeneratedRegex(@"^[^@\s]+@[^@\s]+\.[^@\s]+$")]
    private static partial Regex EmailRegex();

    [ObservableProperty]
    public partial string Name { get; set; } = "Ada Lovelace";

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(EmailInvalid))]
    public partial string Email { get; set; } = "ada@example";

    public bool EmailValid => EmailRegex().IsMatch(Email ?? "");
    public bool EmailInvalid => !EmailValid;

    [ObservableProperty]
    public partial int LangIndex { get; set; }

    [ObservableProperty]
    public partial bool AutoUpdate { get; set; } = true;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IntervalText))]
    public partial double Interval { get; set; } = 50;

    public string IntervalText => $"{(int)Math.Round(Interval)} 秒";
}
