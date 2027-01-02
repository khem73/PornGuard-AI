using System.Security.Cryptography;

namespace PornGuardAI.Core.AI;

/// <summary>
/// Pins the exact NotSoSafety Nano v0.10-preview ONNX artifact that was
/// reviewed for this local-only engineering preview. This does not clear the
/// model's training-data rights for public redistribution.
/// </summary>
public static class NotSoSafetyNanoContract
{
    public const string ProviderId = "not-sosafety-nano";
    public const string ModelVersion = "v0.10-preview";
    public const string FileName = "notsosafety-vision-nano-v0.10-preview.onnx";
    public const long ExpectedFileLength = 19_870_256;
    public const string ExpectedSha256 =
        "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675";

    public const int InputWidth = 256;
    public const int InputHeight = 256;
    public const int InputChannels = 3;
    public const int OutputCount = 4;

    public static string ComputeSha256(string path)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);
        using var stream = File.OpenRead(path);
        return Convert.ToHexString(SHA256.HashData(stream)).ToLowerInvariant();
    }

    public static void ValidateArtifact(string path)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);
        var info = new FileInfo(path);
        if (!info.Exists)
        {
            throw new FileNotFoundException("The selected model file does not exist.", path);
        }

        if (info.Length != ExpectedFileLength)
        {
            throw new InvalidDataException(
                $"This file is not the pinned {ModelVersion} FP32 model. Expected {ExpectedFileLength} bytes; received {info.Length}.");
        }

        var hash = ComputeSha256(path);
        if (!string.Equals(hash, ExpectedSha256, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidDataException(
                $"The model SHA-256 does not match the pinned {ModelVersion} artifact. The file was not loaded.");
        }
    }
}
