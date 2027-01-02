using Microsoft.UI;
using System.Text.Json;
using Microsoft.UI.Text;
using Microsoft.UI.Xaml;
using Microsoft.UI.Xaml.Controls;
using Microsoft.UI.Xaml.Media;
using Windows.UI;
using Windows.Graphics.Imaging;
using PornGuardAI.App.State;
using PornGuardAI.App.AI;
using PornGuardAI.Core.Rules;
using Windows.Storage.Pickers;
using WinRT.Interop;

namespace PornGuardAI.App.Pages;

internal static class PageUi
{
    public static (StackPanel Body, ScrollViewer View) CreatePage(string eyebrow, string title, string subtitle)
    {
        var body = new StackPanel
        {
            Spacing = 18,
            Margin = new Thickness(28, 24, 28, 40),
            MaxWidth = 1120,
            HorizontalAlignment = HorizontalAlignment.Stretch
        };
        body.Children.Add(new StackPanel
        {
            Spacing = 5,
            Children =
            {
                new TextBlock { Text = eyebrow.ToUpperInvariant(), FontSize = 12, FontWeight = FontWeights.SemiBold, CharacterSpacing = 120, Opacity = 0.72 },
                new TextBlock { Text = title, FontSize = 34, FontWeight = FontWeights.SemiBold },
                new TextBlock { Text = subtitle, FontSize = 15, Opacity = 0.78, TextWrapping = TextWrapping.Wrap, MaxWidth = 820 }
            }
        });
        var view = new ScrollViewer
        {
            Content = body,
            VerticalScrollBarVisibility = ScrollBarVisibility.Auto,
            HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled
        };
        return (body, view);
    }

    public static Border Card(params UIElement[] children)
    {
        var stack = new StackPanel { Spacing = 12 };
        foreach (var child in children) stack.Children.Add(child);
        return Card(stack);
    }

    public static Border Card(UIElement content)
    {
        return new Border
        {
            Padding = new Thickness(20),
            CornerRadius = new CornerRadius(16),
            BorderThickness = new Thickness(1),
            BorderBrush = Brush("CardStrokeColorDefaultBrush", Color.FromArgb(40, 128, 128, 128)),
            Background = Brush("CardBackgroundFillColorDefaultBrush", Color.FromArgb(16, 128, 128, 128)),
            Child = content
        };
    }

    public static TextBlock Text(string text, double size = 14, bool strong = false) =>
        new() { Text = text, FontSize = size, FontWeight = strong ? FontWeights.SemiBold : FontWeights.Normal, TextWrapping = TextWrapping.Wrap };

    public static TextBlock Muted(string text, double size = 13) =>
        new() { Text = text, FontSize = size, Opacity = 0.72, TextWrapping = TextWrapping.Wrap };

    public static Button Button(string label, RoutedEventHandler handler)
    {
        var button = new Button
        {
            Content = label,
            MinWidth = 120,
            Padding = new Thickness(16, 9, 16, 9),
            HorizontalAlignment = HorizontalAlignment.Left
        };
        button.Click += handler;
        return button;
    }

    public static StackPanel Field(string label, Control control) =>
        new() { Spacing = 6, Children = { Text(label, 13, true), control } };

    public static Border Metric(string label, string value, string detail) =>
        Card(new StackPanel { Spacing = 5, Children = { Muted(label, 13), Text(value, 28, true), Muted(detail, 12) } });

    public static void AddSection(StackPanel body, string title, string subtitle)
    {
        body.Children.Add(new StackPanel { Spacing = 4, Children = { Text(title, 18, true), Muted(subtitle) } });
    }

    private static Brush Brush(string key, Color fallback)
    {
        if (Application.Current.Resources.TryGetValue(key, out var value) && value is Brush brush) return brush;
        return new SolidColorBrush(fallback);
    }
}

public sealed class DashboardPage : Page
{
    public DashboardPage()
    {
        var state = AppState.Current;
        var (body, view) = PageUi.CreatePage(
            "Private protection workspace",
            "Good to have you here.",
            "Manage the rules and preferences stored on this Windows device.");

        body.Children.Add(PageUi.Card(
            PageUi.Text("Protection workspace", 19, true),
            PageUi.Text(state.Preferences.ProtectionEnabled ? "Your protection preference is switched on." : "Protection is currently switched off.", 15, true),
            PageUi.Muted("Important: this Windows preview stores your settings and evaluates rules you test manually. It does not yet filter browser traffic or other Windows apps. No system-wide protection is being claimed.")
        ));

        var metrics = new Grid { ColumnSpacing = 12 };
        for (var i = 0; i < 4; i++)
            metrics.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
        var cards = new[]
        {
            PageUi.Metric("WEBSITE RULES", state.WebsiteRules.Count.ToString(), "Your block and allow entries"),
            PageUi.Metric("KEYWORD RULES", state.KeywordRules.Count.ToString(), "Only selected scopes"),
            PageUi.Metric("LOCAL ACTIVITY", state.Activity.Count.ToString(), "Recent settings actions"),
            PageUi.Metric("AI CLASSIFIER", WindowsAiService.IsModelImported ? "Ready" : "Setup needed", WindowsAiService.IsModelImported ? "Local image checks available" : "Import the pinned model in Image check")
        };
        for (var i = 0; i < cards.Length; i++)
        {
            Grid.SetColumn(cards[i], i);
            metrics.Children.Add(cards[i]);
        }
        body.Children.Add(metrics);

        PageUi.AddSection(body, "Quick actions", "Go straight to the controls you use most.");
        body.Children.Add(new StackPanel
        {
            Orientation = Orientation.Horizontal,
            Spacing = 10,
            Children =
            {
                PageUi.Button("Manage websites", (_, _) => App.MainWindow?.NavigateTo(typeof(WebsitesPage))),
                PageUi.Button("Manage keywords", (_, _) => App.MainWindow?.NavigateTo(typeof(KeywordsPage))),
                PageUi.Button("Protection settings", (_, _) => App.MainWindow?.NavigateTo(typeof(ProtectionPage)))
            }
        });

        body.Children.Add(PageUi.Card(
            PageUi.Text("Private by design", 18, true),
            PageUi.Muted("Website rules, keyword rules, preferences and activity are saved locally. This build has no PornGuard account, cloud moderation, analytics or image-upload feature."),
            PageUi.Muted("AI image and video classification remains disabled until the model's redistribution and training-data review is complete.")
        ));
        Content = view;
    }
}

public sealed class WebsitesPage : Page
{
    private readonly TextBox hostInput = new() { PlaceholderText = "example.com", MinWidth = 280 };
    private readonly ComboBox actionInput = new() { Width = 150, SelectedIndex = 0 };
    private readonly CheckBox subdomainsInput = new() { Content = "Include subdomains", IsChecked = true };
    private readonly TextBlock addStatus = PageUi.Muted("");
    private readonly StackPanel rulesPanel = new() { Spacing = 8 };
    private readonly TextBox testInput = new() { PlaceholderText = "https://www.example.com/page" };
    private readonly TextBlock testResult = PageUi.Muted("Enter an address to test it against your saved rules.");

    public WebsitesPage()
    {
        var (body, view) = PageUi.CreatePage(
            "Rule manager",
            "Websites",
            "Add exact website rules. An allow entry overrides a matching block entry.");

        actionInput.Items.Add("Block");
        actionInput.Items.Add("Allow");
        actionInput.SelectedIndex = 0;

        var addForm = new StackPanel { Spacing = 10 };
        addForm.Children.Add(PageUi.Field("Website or hostname", hostInput));
        addForm.Children.Add(new StackPanel
        {
            Orientation = Orientation.Horizontal,
            Spacing = 18,
            Children = { PageUi.Field("Action", actionInput), subdomainsInput }
        });
        addForm.Children.Add(PageUi.Button("Add website rule", AddRule));
        addForm.Children.Add(addStatus);
        body.Children.Add(PageUi.Card(
            PageUi.Text("Add a rule", 18, true),
            PageUi.Muted("Use a hostname such as example.com. A rule does not match lookalike domains or text fragments."),
            addForm
        ));

        var testForm = new StackPanel { Spacing = 10 };
        testForm.Children.Add(PageUi.Field("Test a website address", testInput));
        testForm.Children.Add(PageUi.Button("Test against my rules", TestAddress));
        testForm.Children.Add(testResult);
        body.Children.Add(PageUi.Card(
            PageUi.Text("Rule tester", 18, true),
            PageUi.Muted("This is a local rule check only. It does not intercept or block the network request."),
            testForm
        ));

        PageUi.AddSection(body, "Saved rules", "You can remove or change an entry at any time.");
        body.Children.Add(rulesPanel);
        RefreshRules();
        Content = view;
    }

    private async void AddRule(object sender, RoutedEventArgs args)
    {
        if (!WebsiteRuleEvaluator.TryNormalizeHost(hostInput.Text?.Trim(), out var host))
        {
            addStatus.Text = "Enter a valid hostname, for example example.com.";
            return;
        }

        var action = actionInput.SelectedIndex == 1 ? WebsiteRuleAction.Allow : WebsiteRuleAction.Block;
        if (AppState.Current.WebsiteRules.Any(rule =>
            string.Equals(rule.Host, host, StringComparison.OrdinalIgnoreCase) && rule.Action == action))
        {
            addStatus.Text = "That rule already exists.";
            return;
        }

        AppState.Current.WebsiteRules.Add(new WebsiteRule(
            host, action, Enabled: true, IncludeSubdomains: subdomainsInput.IsChecked == true));
        await AppState.Current.RecordActivityAsync("Website rule", "A website rule was added.");
        hostInput.Text = "";
        addStatus.Text = "Saved locally.";
        RefreshRules();
    }

    private void TestAddress(object sender, RoutedEventArgs args)
    {
        var result = WebsiteRuleEvaluator.Evaluate(testInput.Text, AppState.Current.WebsiteRules);
        testResult.Text = result.Decision switch
        {
            WebsiteDecision.Blocked => $"BLOCK rule matched: {result.MatchedHost}. This is a test result only.",
            WebsiteDecision.Allowed => $"ALLOW rule matched: {result.MatchedHost}. This is a test result only.",
            WebsiteDecision.NoMatch => "No saved website rule matched this address.",
            _ => result.Reason
        };
    }

    private void RefreshRules()
    {
        rulesPanel.Children.Clear();
        if (AppState.Current.WebsiteRules.Count == 0)
        {
            rulesPanel.Children.Add(PageUi.Card(
                PageUi.Text("No custom website rules yet", 16, true),
                PageUi.Muted("Add a website above. Nothing is automatically added to this list.")));
            return;
        }

        foreach (var rule in AppState.Current.WebsiteRules.ToList())
        {
            var label = new StackPanel
            {
                Spacing = 3,
                Children =
                {
                    PageUi.Text(rule.Host, 15, true),
                    PageUi.Muted($"{rule.Action.ToString().ToUpperInvariant()} · {(rule.IncludeSubdomains ? "includes subdomains" : "exact host only")}")
                }
            };
            var row = new Grid { ColumnSpacing = 12 };
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            Grid.SetColumn(label, 0);
            row.Children.Add(label);
            var remove = PageUi.Button("Remove", async (_, _) =>
            {
                AppState.Current.WebsiteRules.Remove(rule);
                await AppState.Current.RecordActivityAsync("Website rule", "A website rule was removed.");
                RefreshRules();
            });
            Grid.SetColumn(remove, 1);
            row.Children.Add(remove);
            rulesPanel.Children.Add(PageUi.Card(row));
        }
    }
}

public sealed class KeywordsPage : Page
{
    private readonly TextBox phraseInput = new() { PlaceholderText = "Exact phrase to match" };
    private readonly ComboBox modeInput = new() { Width = 190, SelectedIndex = 0 };
    private readonly CheckBox urlScope = new() { Content = "Website address", IsChecked = true };
    private readonly CheckBox titleScope = new() { Content = "Page title" };
    private readonly CheckBox textScope = new() { Content = "Visible page text" };
    private readonly TextBlock status = PageUi.Muted("");
    private readonly StackPanel rulesPanel = new() { Spacing = 8 };

    public KeywordsPage()
    {
        var (body, view) = PageUi.CreatePage(
            "Rule manager",
            "Keywords",
            "Create precise keyword rules and choose exactly where each rule is checked.");

        modeInput.Items.Add("Exact phrase (recommended)");
        modeInput.Items.Add("Any word (broader)");
        modeInput.SelectedIndex = 0;

        var scopes = new StackPanel
        {
            Spacing = 8,
            Children = { PageUi.Text("Check only these parts", 14, true), urlScope, titleScope, textScope }
        };
        var form = new StackPanel { Spacing = 10 };
        form.Children.Add(PageUi.Field("Keyword or phrase", phraseInput));
        form.Children.Add(PageUi.Field("Match mode", modeInput));
        form.Children.Add(scopes);
        form.Children.Add(PageUi.Button("Add keyword rule", AddRule));
        form.Children.Add(status);
        body.Children.Add(PageUi.Card(
            PageUi.Text("Create a keyword rule", 18, true),
            PageUi.Muted("Exact phrase is the default. Any-word matching is broader and must be selected deliberately."),
            form
        ));

        PageUi.AddSection(body, "Saved keyword rules", "Visible text is never checked unless you select it on that rule.");
        body.Children.Add(rulesPanel);
        RefreshRules();
        Content = view;
    }

    private async void AddRule(object sender, RoutedEventArgs args)
    {
        var phrase = phraseInput.Text?.Trim() ?? "";
        if (phrase.Length is 0 or > 120)
        {
            status.Text = "Enter a phrase between 1 and 120 characters.";
            return;
        }

        var scopes = new List<KeywordScope>();
        if (urlScope.IsChecked == true) scopes.Add(KeywordScope.Url);
        if (titleScope.IsChecked == true) scopes.Add(KeywordScope.PageTitle);
        if (textScope.IsChecked == true) scopes.Add(KeywordScope.VisibleText);
        if (scopes.Count == 0)
        {
            status.Text = "Choose at least one place to check.";
            return;
        }

        if (AppState.Current.KeywordRules.Any(rule =>
            string.Equals(rule.Phrase.Trim(), phrase, StringComparison.OrdinalIgnoreCase)))
        {
            status.Text = "That keyword rule already exists.";
            return;
        }

        var mode = modeInput.SelectedIndex == 1 ? KeywordMatchMode.AnyWord : KeywordMatchMode.ExactPhrase;
        AppState.Current.KeywordRules.Add(new KeywordRule(phrase, scopes, mode, Enabled: true));
        await AppState.Current.RecordActivityAsync("Keyword rule", "A keyword rule was added.");
        phraseInput.Text = "";
        status.Text = "Saved locally.";
        RefreshRules();
    }

    private void RefreshRules()
    {
        rulesPanel.Children.Clear();
        if (AppState.Current.KeywordRules.Count == 0)
        {
            rulesPanel.Children.Add(PageUi.Card(
                PageUi.Text("No keyword rules yet", 16, true),
                PageUi.Muted("Your custom keyword rules will appear here.")));
            return;
        }

        foreach (var rule in AppState.Current.KeywordRules.ToList())
        {
            var scopes = string.Join(" · ", rule.Scopes.Select(scope => scope switch
            {
                KeywordScope.Url => "Address",
                KeywordScope.PageTitle => "Title",
                KeywordScope.VisibleText => "Visible text",
                _ => scope.ToString()
            }));
            var label = new StackPanel
            {
                Spacing = 4,
                Children = { PageUi.Text(rule.Phrase, 15, true), PageUi.Muted($"{rule.MatchMode} · {scopes}") }
            };
            var row = new Grid { ColumnSpacing = 12 };
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            Grid.SetColumn(label, 0);
            row.Children.Add(label);
            var remove = PageUi.Button("Remove", async (_, _) =>
            {
                AppState.Current.KeywordRules.Remove(rule);
                await AppState.Current.RecordActivityAsync("Keyword rule", "A keyword rule was removed.");
                RefreshRules();
            });
            Grid.SetColumn(remove, 1);
            row.Children.Add(remove);
            rulesPanel.Children.Add(PageUi.Card(row));
        }
    }
}

public sealed class ProtectionPage : Page
{
    private readonly TextBlock status = PageUi.Muted("");

    public ProtectionPage()
    {
        var state = AppState.Current;
        var (body, view) = PageUi.CreatePage(
            "Preferences",
            "Protection",
            "Choose your local preferences. This page identifies which controls are connected and which still need a separate integration.");

        var protectionSwitch = new ToggleSwitch
        {
            Header = "Protection preference",
            OnContent = "On",
            OffContent = "Off",
            IsOn = state.Preferences.ProtectionEnabled
        };
        protectionSwitch.Toggled += async (_, _) =>
        {
            if (!protectionSwitch.IsOn && state.IsProtectionLockActive)
            {
                protectionSwitch.IsOn = true;
                status.Text = $"The local settings lock is active until {state.Preferences.ProtectionLockUntilUtc?.ToLocalTime():g}.";
                return;
            }
            state.Preferences.ProtectionEnabled = protectionSwitch.IsOn;
            await state.RecordActivityAsync("Protection preference",
                protectionSwitch.IsOn ? "Protection preference switched on." : "Protection preference switched off.");
            status.Text = "Preference saved. The Windows enforcement integration is not connected in this preview.";
        };

        var suggestiveSwitch = new ToggleSwitch
        {
            Header = "Suggestive media preference",
            OnContent = "Blur selected items",
            OffContent = "No additional treatment",
            IsOn = state.Preferences.BlurSuggestiveItems
        };
        suggestiveSwitch.Toggled += async (_, _) =>
        {
            state.Preferences.BlurSuggestiveItems = suggestiveSwitch.IsOn;
            await state.SaveAsync();
            status.Text = "Preference saved. No image classifier is active in this build.";
        };

        body.Children.Add(PageUi.Card(
            PageUi.Text("Protection preferences", 18, true),
            protectionSwitch,
            suggestiveSwitch,
            status,
            PageUi.Muted("These switches save your choices only. This build does not intercept Windows network traffic or control other applications.")
        ));

        var duration = new ComboBox { Width = 210, SelectedIndex = 0 };
        duration.Items.Add("15 minutes");
        duration.Items.Add("1 hour");
        duration.Items.Add("4 hours");
        var lockStatus = PageUi.Muted(state.IsProtectionLockActive
            ? $"Settings lock active until {state.Preferences.ProtectionLockUntilUtc?.ToLocalTime():g}."
            : "No settings lock is active.");

        var lockPanel = new StackPanel { Spacing = 10 };
        lockPanel.Children.Add(PageUi.Field("Keep the protection preference on for", duration));
        lockPanel.Children.Add(PageUi.Button("Lock settings", async (_, _) =>
        {
            var span = duration.SelectedIndex switch
            {
                1 => TimeSpan.FromHours(1),
                2 => TimeSpan.FromHours(4),
                _ => TimeSpan.FromMinutes(15)
            };
            state.Preferences.ProtectionEnabled = true;
            state.Preferences.ProtectionLockUntilUtc = DateTimeOffset.UtcNow.Add(span);
            await state.RecordActivityAsync("Settings lock", "A local protection settings lock was enabled.");
            protectionSwitch.IsOn = true;
            lockStatus.Text = $"Settings lock active until {state.Preferences.ProtectionLockUntilUtc?.ToLocalTime():g}.";
        }));
        lockPanel.Children.Add(lockStatus);
        body.Children.Add(PageUi.Card(
            PageUi.Text("Accountability timer", 18, true),
            PageUi.Muted("This adds a short local pause before the saved preference can be switched off. It is an accountability aid, not an administrator lock or security boundary."),
            lockPanel
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("Not connected in this Windows preview", 18, true),
            PageUi.Muted("Website and keyword rules can be saved and manually tested, but they are not yet enforced against browser or app traffic."),
            PageUi.Muted("Shorts and Reels controls require the separate browser-extension integration."),
            PageUi.Muted("Local image evaluation is available after importing the hash-pinned model. AI results are advisory scores only; video and background scanning are not connected in this preview.")
        ));
        Content = view;
    }
}

public sealed class ScannerPage : Page
{
    private readonly TextBlock modelStatus = PageUi.Muted("");
    private readonly TextBlock result = PageUi.Muted("No image has been checked.");

    public ScannerPage()
    {
        var (body, view) = PageUi.CreatePage(
            "On-device AI",
            "Image check",
            "Run the pinned NotSoSafety Nano model against one image selected from this device.");

        body.Children.Add(PageUi.Card(
            PageUi.Text("AI model", 18, true),
            PageUi.Muted("Import the exact v0.10-preview FP32 ONNX model. The app checks its file size and SHA-256 before copying it into this Windows user's local app-data folder. No model is included in the installer."),
            PageUi.Button("Import verified ONNX model", ImportModel),
            modelStatus
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("Run a local image check", 18, true),
            PageUi.Muted("The selected image is decoded and classified locally. Image bytes are kept in memory for the scan and are not uploaded or saved to activity history."),
            PageUi.Button("Choose image and run AI", ChooseImage),
            result
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("Important limits", 18, true),
            PageUi.Muted("The scores are model outputs, not a guaranteed safety verdict. A low score does not prove an image is safe. This preview does not automatically blur images, block webpages, or scan videos or browser tabs."),
            PageUi.Muted("The model is enabled for local engineering evaluation only. The training-data rights review is still open, so model weights are not bundled or publicly redistributed.")
        ));

        RefreshModelStatus();
        Content = view;
    }

    private async void ImportModel(object sender, RoutedEventArgs args)
    {
        try
        {
            var picker = new FileOpenPicker();
            picker.FileTypeFilter.Add(".onnx");
            InitializeWithWindow.Initialize(picker, WindowNative.GetWindowHandle(App.MainWindow!));
            var file = await picker.PickSingleFileAsync();
            if (file is null)
            {
                modelStatus.Text = "Model import cancelled. No file was changed.";
                return;
            }

            modelStatus.Text = "Verifying the selected model file...";
            await WindowsAiService.ImportModelAsync(file.Path);
            modelStatus.Text = "Verified and installed locally. Model SHA-256: " +
                PornGuardAI.Core.AI.NotSoSafetyNanoContract.ExpectedSha256;
            result.Text = "AI model is ready. Choose an image to run a local check.";
        }
        catch (Exception ex)
        {
            modelStatus.Text = "Model import failed. The model was not enabled. " + ex.Message;
            result.Text = "No AI result is available.";
        }
    }

    private async void ChooseImage(object sender, RoutedEventArgs args)
    {
        if (!WindowsAiService.IsModelImported)
        {
            result.Text = "Import the verified ONNX model before running an image check.";
            RefreshModelStatus();
            return;
        }

        try
        {
            var picker = new FileOpenPicker();
            picker.FileTypeFilter.Add(".png");
            picker.FileTypeFilter.Add(".jpg");
            picker.FileTypeFilter.Add(".jpeg");
            picker.FileTypeFilter.Add(".webp");
            picker.FileTypeFilter.Add(".bmp");
            InitializeWithWindow.Initialize(picker, WindowNative.GetWindowHandle(App.MainWindow!));
            var file = await picker.PickSingleFileAsync();
            if (file is null)
            {
                result.Text = "No image selected. No scan was performed.";
                return;
            }

            result.Text = "Decoding and running the on-device model...";
            using var stream = await file.OpenAsync(Windows.Storage.FileAccessMode.Read);
            var decoder = await BitmapDecoder.CreateAsync(stream);
            var width = checked((int)decoder.OrientedPixelWidth);
            var height = checked((int)decoder.OrientedPixelHeight);
            if (width is < 1 or > 8192 || height is < 1 or > 8192 ||
                (long)width * height > 40_000_000)
            {
                throw new InvalidDataException("The selected image dimensions exceed this preview's scan limit.");
            }

            var pixelProvider = await decoder.GetPixelDataAsync(
                BitmapPixelFormat.Rgba8,
                BitmapAlphaMode.Ignore,
                new BitmapTransform(),
                ExifOrientationMode.RespectExifOrientation,
                ColorManagementMode.DoNotColorManage);
            var rgba = pixelProvider.DetachPixelData();
            var expectedRgbaLength = checked(width * height * 4);
            if (rgba.Length != expectedRgbaLength)
                throw new InvalidDataException("The image decoder returned an unexpected pixel buffer.");

            var rgb = new byte[checked(width * height * 3)];
            for (int source = 0, destination = 0; source < rgba.Length; source += 4, destination += 3)
            {
                rgb[destination] = rgba[source];
                rgb[destination + 1] = rgba[source + 1];
                rgb[destination + 2] = rgba[source + 2];
            }

            var scores = await WindowsAiService.ClassifyAsync(rgb, width, height);
            result.Text =
                "Model inference completed locally. These are model scores, not a final verdict:\n" +
                $"Explicit-content signal: {scores.ExplicitScore:P1}\n" +
                $"Suggestive-content signal: {scores.SuggestiveScore:P1}\n" +
                $"Photo/photorealistic signal: {scores.PhotoScore:P1}\n" +
                $"Model version: {scores.ModelVersion}\n\n" +
                "No image or webpage was blocked. A low score is not proof of safety.";

            await AppState.Current.RecordActivityAsync(
                "AI image check",
                "A local image check completed. No image pixels or file path were saved.");
        }
        catch (Exception ex)
        {
            result.Text = "AI check unavailable. No safety verdict was produced. " + ex.Message;
        }
    }

    private void RefreshModelStatus()
    {
        modelStatus.Text = WindowsAiService.IsModelImported
            ? "Verified model present in local app data. It will be re-hashed before first inference."
            : "No verified model is installed. Import the exact pinned ONNX file to enable local image checks.";
    }
}

public sealed class ActivityPage : Page
{
    private readonly StackPanel entries = new() { Spacing = 8 };

    public ActivityPage()
    {
        var (body, view) = PageUi.CreatePage(
            "Local history",
            "Activity",
            "A small local record of settings changes. Page addresses, page text and image content are not stored in this history.");

        body.Children.Add(PageUi.Card(
            PageUi.Text("Recent activity", 18, true),
            PageUi.Muted("The list is stored on this device and limited to the latest 100 events."),
            PageUi.Button("Refresh", (_, _) => RefreshEntries()),
            entries
        ));
        RefreshEntries();
        Content = view;
    }

    private void RefreshEntries()
    {
        entries.Children.Clear();
        if (AppState.Current.Activity.Count == 0)
        {
            entries.Children.Add(PageUi.Muted("Nothing recorded yet."));
            return;
        }
        foreach (var entry in AppState.Current.Activity)
        {
            var line = new StackPanel
            {
                Spacing = 3,
                Children =
                {
                    PageUi.Text(entry.Message, 14, true),
                    PageUi.Muted($"{entry.Category} · {entry.TimestampUtc.ToLocalTime():dd MMM yyyy, HH:mm}")
                }
            };
            entries.Children.Add(PageUi.Card(line));
        }
    }
}

public sealed class SettingsPage : Page
{
    private readonly TextBlock browserExportStatus = PageUi.Muted("");

    public SettingsPage()
    {
        var state = AppState.Current;
        var (body, view) = PageUi.CreatePage("Application", "Settings", "Appearance, local data and privacy controls.");

        var theme = new ComboBox { Width = 220 };
        theme.Items.Add("System");
        theme.Items.Add("Light");
        theme.Items.Add("Dark");
        theme.SelectedIndex = state.Preferences.Theme.ToLowerInvariant() switch
        {
            "light" => 1,
            "dark" => 2,
            _ => 0
        };
        theme.SelectionChanged += async (_, _) =>
        {
            state.Preferences.Theme = theme.SelectedItem?.ToString() ?? "System";
            App.MainWindow?.ApplyTheme(state.Preferences.Theme);
            await state.SaveAsync();
        };
        body.Children.Add(PageUi.Card(
            PageUi.Text("Appearance", 18, true),
            PageUi.Muted("System follows the Windows light or dark theme automatically."),
            PageUi.Field("Application theme", theme)
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("Local storage", 18, true),
            PageUi.Muted("Settings are saved in your Windows user profile. This preview has no account, cloud sync, analytics or remote moderation service."),
            PageUi.Muted($"Storage folder: {Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData)}\\PornGuardAI\\Windows")
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("Connect browser rules", 18, true),
            PageUi.Muted("Export your website block/allow rules and keyword rules to a JSON file. In the PornGuard AI browser extension, open Settings backup, choose the file, preview it, and apply the import. Only these three rule lists are updated; your other browser settings are preserved."),
            PageUi.Button("Export rules for Edge / Chrome", ExportBrowserRules),
            browserExportStatus
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("Privacy controls", 18, true),
            PageUi.Muted("Activity history contains settings events only. It does not record the websites you test, image file paths, page text or image content."),
            PageUi.Button("Clear activity history", async (_, _) =>
            {
                var dialog = new ContentDialog
                {
                    Title = "Clear activity history?",
                    Content = "This removes the locally stored settings-event history.",
                    PrimaryButtonText = "Clear history",
                    CloseButtonText = "Cancel",
                    XamlRoot = XamlRoot
                };
                if (await dialog.ShowAsync() == ContentDialogResult.Primary)
                    await state.ClearActivityAsync();
            }),
            PageUi.Button("Reset all local data", async (_, _) =>
            {
                var dialog = new ContentDialog
                {
                    Title = "Reset PornGuard AI?",
                    Content = "This removes saved website rules, keyword rules, preferences and activity history from this Windows user profile.",
                    PrimaryButtonText = "Reset everything",
                    CloseButtonText = "Cancel",
                    DefaultButton = ContentDialogButton.Close,
                    XamlRoot = XamlRoot
                };
                if (await dialog.ShowAsync() == ContentDialogResult.Primary)
                {
                    await state.ResetLocalDataAsync();
                    App.MainWindow?.ApplyTheme("System");
                }
            })
        ));

        body.Children.Add(PageUi.Card(
            PageUi.Text("About PornGuard AI", 18, true),
            PageUi.Text("Windows development preview · 0.1.0", 14, true),
            PageUi.Muted("A separate native Windows application. Browser-extension and Android releases are maintained independently.")
        ));
        Content = view;
    }

    private async void ExportBrowserRules(object sender, RoutedEventArgs args)
    {
        try
        {
            var state = AppState.Current;
            var timestamp = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
            var customBlock = state.WebsiteRules
                .Where(rule => rule.Action == WebsiteRuleAction.Block)
                .Select((rule, index) => new
                {
                    id = "windows-block-" + (index + 1),
                    hostname = rule.Host,
                    enabled = rule.Enabled,
                    includeSubdomains = rule.IncludeSubdomains,
                    createdAt = timestamp
                })
                .ToArray();
            var allowList = state.WebsiteRules
                .Where(rule => rule.Action == WebsiteRuleAction.Allow)
                .Select((rule, index) => new
                {
                    id = "windows-allow-" + (index + 1),
                    hostname = rule.Host,
                    enabled = rule.Enabled,
                    includeSubdomains = rule.IncludeSubdomains,
                    createdAt = timestamp
                })
                .ToArray();
            var customKeywords = state.KeywordRules
                .Select((rule, index) => new
                {
                    id = "windows-keyword-" + (index + 1),
                    text = rule.Phrase,
                    enabled = rule.Enabled,
                    scopes = rule.Scopes.Select(scope => scope switch
                    {
                        KeywordScope.Url => "url",
                        KeywordScope.PageTitle => "title",
                        KeywordScope.VisibleText => "visible_text",
                        _ => ""
                    }).Where(scope => scope.Length > 0).ToArray(),
                    matchMode = rule.MatchMode == KeywordMatchMode.AnyWord ? "any_word" : "exact_phrase"
                })
                .ToArray();

            var payload = new
            {
                schemaVersion = 1,
                source = "PornGuardAI.Windows",
                exportedAt = DateTimeOffset.UtcNow,
                customBlock,
                allowList,
                customKeywords
            };
            var json = JsonSerializer.Serialize(payload, new JsonSerializerOptions { WriteIndented = true });

            var picker = new FileSavePicker
            {
                SuggestedStartLocation = PickerLocationId.DocumentsLibrary,
                SuggestedFileName = "pornguard-windows-rules"
            };
            picker.FileTypeChoices.Add("JSON file", new List<string> { ".json" });
            InitializeWithWindow.Initialize(picker, WindowNative.GetWindowHandle(App.MainWindow!));
            var file = await picker.PickSaveFileAsync();
            if (file is null)
            {
                browserExportStatus.Text = "Export cancelled. No file was created.";
                return;
            }

            await File.WriteAllTextAsync(file.Path, json);
            browserExportStatus.Text = "Rules exported. Import this JSON in the browser extension Settings backup panel to apply them in Edge or Chrome.";
        }
        catch (Exception ex)
        {
            browserExportStatus.Text = "Could not export rules: " + ex.Message;
        }
    }
}
