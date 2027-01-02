using System.Collections.ObjectModel;
using System.Text.Json;
using System.Text.Json.Serialization;
using PornGuardAI.Core.Rules;

namespace PornGuardAI.App.State;

public sealed class AppPreferences
{
    public bool ProtectionEnabled { get; set; }
    public bool BlurSuggestiveItems { get; set; }
    public string Theme { get; set; } = "System";
    public string ActiveProfile { get; set; } = "Default";
    public DateTimeOffset? ProtectionLockUntilUtc { get; set; }
    public string? AiModelSha256 { get; set; }
}

public sealed record ActivityEntry(DateTimeOffset TimestampUtc, string Category, string Message);

public sealed class AppStorageDocument
{
    public AppPreferences Preferences { get; set; } = new();
    public List<WebsiteRule> WebsiteRules { get; set; } = [];
    public List<KeywordRule> KeywordRules { get; set; } = [];
    public List<ActivityEntry> Activity { get; set; } = [];
}

public sealed class AppState
{
    private static readonly JsonSerializerOptions JsonOptions = CreateJsonOptions();
    private static readonly SemaphoreSlim SaveLock = new(1, 1);
    private static readonly string StorageDirectory = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "PornGuardAI",
        "Windows");
    private static readonly string StoragePath = Path.Combine(StorageDirectory, "settings.json");

    public static AppState Current { get; } = Load();

    public AppPreferences Preferences { get; }
    public ObservableCollection<WebsiteRule> WebsiteRules { get; }
    public ObservableCollection<KeywordRule> KeywordRules { get; }
    public ObservableCollection<ActivityEntry> Activity { get; }

    public bool IsProtectionLockActive =>
        Preferences.ProtectionLockUntilUtc is { } until && until > DateTimeOffset.UtcNow;

    private AppState(AppStorageDocument data)
    {
        Preferences = data.Preferences ?? new AppPreferences();
        WebsiteRules = new ObservableCollection<WebsiteRule>(data.WebsiteRules ?? []);
        KeywordRules = new ObservableCollection<KeywordRule>(data.KeywordRules ?? []);
        Activity = new ObservableCollection<ActivityEntry>(
            (data.Activity ?? []).OrderByDescending(item => item.TimestampUtc).Take(100));
    }

    private static AppState Load()
    {
        try
        {
            if (File.Exists(StoragePath))
            {
                var json = File.ReadAllText(StoragePath);
                var data = JsonSerializer.Deserialize<AppStorageDocument>(json, JsonOptions);
                if (data is not null) return new AppState(data);
            }
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
        catch (JsonException) { }

        return new AppState(new AppStorageDocument());
    }

    public async Task SaveAsync()
    {
        await SaveLock.WaitAsync();
        try
        {
            Directory.CreateDirectory(StorageDirectory);
            var data = new AppStorageDocument
            {
                Preferences = Preferences,
                WebsiteRules = WebsiteRules.ToList(),
                KeywordRules = KeywordRules.ToList(),
                Activity = Activity.ToList()
            };
            var json = JsonSerializer.Serialize(data, JsonOptions);
            var tempPath = StoragePath + ".tmp";
            await File.WriteAllTextAsync(tempPath, json);
            File.Move(tempPath, StoragePath, overwrite: true);
        }
        finally
        {
            SaveLock.Release();
        }
    }

    public async Task RecordActivityAsync(string category, string message)
    {
        Activity.Insert(0, new ActivityEntry(DateTimeOffset.UtcNow, category, message));
        while (Activity.Count > 100) Activity.RemoveAt(Activity.Count - 1);
        await SaveAsync();
    }

    public async Task ClearActivityAsync()
    {
        Activity.Clear();
        await SaveAsync();
    }

    public async Task ResetLocalDataAsync()
    {
        WebsiteRules.Clear();
        KeywordRules.Clear();
        Activity.Clear();
        Preferences.ProtectionEnabled = false;
        Preferences.BlurSuggestiveItems = false;
        Preferences.Theme = "System";
        Preferences.ActiveProfile = "Default";
        Preferences.ProtectionLockUntilUtc = null;
        await PornGuardAI.App.AI.WindowsAiService.ClearModelFileAsync();
        Preferences.AiModelSha256 = null;
        await SaveAsync();
    }

    private static JsonSerializerOptions CreateJsonOptions()
    {
        var options = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            WriteIndented = true
        };
        options.Converters.Add(new JsonStringEnumConverter());
        return options;
    }
}
