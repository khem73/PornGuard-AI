using PornGuardAI.Core.AI;
using Xunit;

namespace PornGuardAI.Core.Tests;

public sealed class ImageTensorPreprocessorTests
{
    [Fact]
    public void CreatesNchwTensorWithExpectedLengthAndFiniteValues()
    {
        byte[] pixels =
        [
            255, 0, 0,   0, 255, 0,
            0, 0, 255,   255, 255, 255
        ];

        var tensor = ImageTensorPreprocessor.CreateRgbLetterboxTensor(pixels, 2, 2);

        Assert.Equal(3 * 256 * 256, tensor.Length);
        Assert.All(tensor, value => Assert.True(float.IsFinite(value) && value >= -1f && value <= 1f));
    }

    [Fact]
    public void AddsNeutralGreyPaddingToWideImages()
    {
        byte[] pixels = [0, 0, 0, 255, 255, 255];
        var tensor = ImageTensorPreprocessor.CreateRgbLetterboxTensor(pixels, 2, 1);

        var plane = 256 * 256;
        var firstPixelInRedPlane = tensor[0];
        var contentPixelInRedPlane = tensor[(64 * 256) + 128];

        Assert.InRange(firstPixelInRedPlane, -0.0001f, 0.01f);
        Assert.NotEqual(firstPixelInRedPlane, contentPixelInRedPlane);
        Assert.InRange(tensor[plane], -0.0001f, 0.01f);
        Assert.InRange(tensor[2 * plane], -0.0001f, 0.01f);
    }

    [Fact]
    public void RejectsMismatchedPixelBuffers()
    {
        Assert.Throws<ArgumentException>(() =>
            ImageTensorPreprocessor.CreateRgbLetterboxTensor([1, 2, 3], 2, 2));
    }

    [Fact]
    public void RejectsInvalidDimensions()
    {
        Assert.Throws<ArgumentOutOfRangeException>(() =>
            ImageTensorPreprocessor.CreateRgbLetterboxTensor([], 0, 4));
    }

    [Fact]
    public void OutputIsDeterministic()
    {
        byte[] pixels = Enumerable.Range(0, 12).Select(i => (byte)(i * 17)).ToArray();

        var first = ImageTensorPreprocessor.CreateRgbLetterboxTensor(pixels, 2, 2);
        var second = ImageTensorPreprocessor.CreateRgbLetterboxTensor(pixels, 2, 2);

        Assert.Equal(first, second);
    }
}

public sealed class NotSoSafetyNanoContractTests
{
    [Fact]
    public void RejectsMissingModelFile()
    {
        Assert.Throws<FileNotFoundException>(() =>
            NotSoSafetyNanoContract.ValidateArtifact(Path.Combine(Path.GetTempPath(), Guid.NewGuid() + ".onnx")));
    }

    [Fact]
    public void RejectsWrongArtifactLengthBeforeHashing()
    {
        var path = Path.Combine(Path.GetTempPath(), Guid.NewGuid() + ".onnx");
        try
        {
            File.WriteAllBytes(path, [1, 2, 3]);
            Assert.Throws<InvalidDataException>(() => NotSoSafetyNanoContract.ValidateArtifact(path));
        }
        finally
        {
            if (File.Exists(path)) File.Delete(path);
        }
    }
}
