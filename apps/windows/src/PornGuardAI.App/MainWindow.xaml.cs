using Microsoft.UI.Windowing;
using Microsoft.UI.Xaml;
using Microsoft.UI.Xaml.Controls;
using PornGuardAI.App.Pages;
using PornGuardAI.App.State;

namespace PornGuardAI.App;

public sealed partial class MainWindow : Window
{
    public MainWindow()
    {
        InitializeComponent();
        ExtendsContentIntoTitleBar = true;
        SetTitleBar(AppTitleBar);
        AppWindow.TitleBar.PreferredHeightOption = TitleBarHeightOption.Tall;
        ApplyTheme(AppState.Current.Preferences.Theme);
        NavigateTo(typeof(DashboardPage));
    }

    public void ApplyTheme(string? theme)
    {
        NavView.RequestedTheme = theme?.ToLowerInvariant() switch
        {
            "light" => ElementTheme.Light,
            "dark" => ElementTheme.Dark,
            _ => ElementTheme.Default
        };
    }

    public void NavigateTo(Type pageType) => NavFrame.Navigate(pageType);

    private void TitleBar_PaneToggleRequested(TitleBar sender, object args)
    {
        NavView.IsPaneOpen = !NavView.IsPaneOpen;
    }

    private void NavView_SelectionChanged(NavigationView sender, NavigationViewSelectionChangedEventArgs args)
    {
        if (args.IsSettingsSelected)
        {
            AppTitleBar.Title = "Settings";
            NavigateTo(typeof(SettingsPage));
            return;
        }

        if (args.SelectedItem is not NavigationViewItem item) return;

        var page = item.Tag?.ToString() switch
        {
            "dashboard" => typeof(DashboardPage),
            "websites" => typeof(WebsitesPage),
            "keywords" => typeof(KeywordsPage),
            "protection" => typeof(ProtectionPage),
            "scanner" => typeof(ScannerPage),
            "activity" => typeof(ActivityPage),
            _ => typeof(DashboardPage)
        };
        AppTitleBar.Title = item.Content?.ToString() ?? "PornGuard AI";
        NavigateTo(page);
    }
}
