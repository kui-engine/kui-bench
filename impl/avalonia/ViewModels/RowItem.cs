using CommunityToolkit.Mvvm.ComponentModel;

namespace bench.ViewModels;

/// 表格的一行。「数值」可变（更新 1000 格时改它，INotifyPropertyChanged 通知界面），其余只读。
public sealed partial class RowItem : ObservableObject
{
    public string Id { get; init; } = "";
    public string Name { get; init; } = "";
    public string Status { get; init; } = "";
    public string Region { get; init; } = "";
    public string Time { get; init; } = "";
    public bool Selected { get; init; }

    [ObservableProperty]
    public partial string Value { get; set; } = "";
}
