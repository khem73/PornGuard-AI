using PornGuardAI.App.State;
using PornGuardAI.Core.AI;

namespace PornGuardAI.App.AI;

/// <summary>
/// Manages a user-imported, hash-pinned ONNX model in the current Windows
/// profile. The model is never downloaded or bundled by the app.
/// </summary>
public static class WindowsAiService
{
    private static readonly string ModelDirectory = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "PornGuardAI", "Windows", "Models");
    private static readonly string ModelPath = Path.Combine(
        ModelDirectory, NotSoSafetyNanoContract.FileName);
    private static readonly SemaphoreSlim OperationLock = new(1, 1);
    private static readonly object ClassifierLock = new();
    private static NotSoSafetyNanoClassifier? _classifier;

    public static bool IsModelImported =>
        string.Equals(
            AppState.Current.Preferences.AiModelSha256,
            NotSoSafetyNanoContract.ExpectedSha256,
            StringComparison.OrdinalIgnoreCase) &&
        File.Exists(ModelPath);

    public static string ModelVersion => NotSoSafetyNanoContract.ModelVersion;

    public static async Task ImportModelAsync(string sourcePath, CancellationToken cancellationToken = default)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(sourcePath);
        await OperationLock.WaitAsync(cancellationToken);
        var incomingPath = ModelPath + ".incoming";
        try
        {
            await Task.Run(
                () => NotSoSafetyNanoContract.ValidateArtifact(sourcePath),
                cancellationToken);

            Directory.CreateDirectory(ModelDirectory);
            if (File.Exists(incomingPath)) File.Delete(incomingPath);
            File.Copy(sourcePath, incomingPath, overwrite: true);

            await Task.Run(
                () => NotSoSafetyNanoContract.ValidateArtifact(incomingPath),
                cancellationToken);

            DisposeClassifier();
            File.Move(incomingPath, ModelPath, overwrite: true);

            AppState.Current.Preferences.AiModelSha256 = NotSoSafetyNanoContract.ExpectedSha256;
            await AppState.Current.SaveAsync();
        }
        catch
        {
            if (File.Exists(incomingPath)) File.Delete(incomingPath);
            throw;
        }
        finally
        {
            OperationLock.Release();
        }
    }

    public static async Task<NotSoSafetyNanoScores> ClassifyAsync(
        byte[] rgbPixels,
        int width,
        int height,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNull(rgbPixels);
        await OperationLock.WaitAsync(cancellationToken);
        try
        {
            cancellationToken.ThrowIfCancellationRequested();
            var classifier = GetClassifier();
            return await Task.Run(
                () => classifier.Classify(rgbPixels, width, height),
                cancellationToken);
        }
        finally
        {
            OperationLock.Release();
        }
    }

    public static async Task ClearModelFileAsync(CancellationToken cancellationToken = default)
    {
        await OperationLock.WaitAsync(cancellationToken);
        try
        {
            DisposeClassifier();
            if (File.Exists(ModelPath)) File.Delete(ModelPath);
            var incoming = ModelPath + ".incoming";
            if (File.Exists(incoming)) File.Delete(incoming);
        }
        finally
        {
            OperationLock.Release();
        }
    }

    private static NotSoSafetyNanoClassifier GetClassifier()
    {
        lock (ClassifierLock)
        {
            if (_classifier is not null) return _classifier;
            if (!IsModelImported)
                throw new InvalidOperationException("No verified AI model is installed for this Windows user.");

            NotSoSafetyNanoContract.ValidateArtifact(ModelPath);
            _classifier = new NotSoSafetyNanoClassifier(ModelPath);
            return _classifier;
        }
    }

    private static void DisposeClassifier()
    {
        lock (ClassifierLock)
        {
            _classifier?.Dispose();
            _classifier = null;
        }
    }
}
