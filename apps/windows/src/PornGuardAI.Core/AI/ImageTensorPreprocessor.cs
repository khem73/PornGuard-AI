namespace PornGuardAI.Core.AI;

/// <summary>
/// Converts packed RGB8 pixels into the NotSoSafety Nano 256x256 NCHW float
/// input. The image is aspect-preserving letterboxed with RGB 128 padding,
/// bicubic-resized (Catmull-Rom, a=-0.5), then normalised to [-1, 1].
/// </summary>
public static class ImageTensorPreprocessor
{
    public const int TensorLength = 1 * 3 * NotSoSafetyNanoContract.InputWidth * NotSoSafetyNanoContract.InputHeight;

    public static float[] CreateRgbLetterboxTensor(ReadOnlySpan<byte> rgbPixels, int width, int height)
    {
        if (width is < 1 or > 8192) throw new ArgumentOutOfRangeException(nameof(width));
        if (height is < 1 or > 8192) throw new ArgumentOutOfRangeException(nameof(height));

        var expectedBytes = checked(width * height * 3);
        if (rgbPixels.Length != expectedBytes)
        {
            throw new ArgumentException("RGB pixel buffer length does not match the supplied dimensions.", nameof(rgbPixels));
        }

        const int size = NotSoSafetyNanoContract.InputWidth;
        var canvas = new byte[size * size * 3];
        Array.Fill(canvas, (byte)128);

        var scale = size / (double)Math.Max(width, height);
        var resizedWidth = Math.Clamp((int)Math.Round(width * scale), 1, size);
        var resizedHeight = Math.Clamp((int)Math.Round(height * scale), 1, size);
        var offsetX = (size - resizedWidth) / 2;
        var offsetY = (size - resizedHeight) / 2;

        for (var y = 0; y < resizedHeight; y++)
        {
            var sourceY = ((y + 0.5) * height / resizedHeight) - 0.5;
            for (var x = 0; x < resizedWidth; x++)
            {
                var sourceX = ((x + 0.5) * width / resizedWidth) - 0.5;
                var destinationPixel = ((offsetY + y) * size) + offsetX + x;
                var destinationIndex = destinationPixel * 3;

                for (var channel = 0; channel < 3; channel++)
                {
                    canvas[destinationIndex + channel] = ResizeChannel(
                        rgbPixels, width, height, sourceX, sourceY, channel);
                }
            }
        }

        var tensor = new float[TensorLength];
        var planeSize = size * size;
        for (var pixel = 0; pixel < planeSize; pixel++)
        {
            tensor[pixel] = (canvas[pixel * 3] / 127.5f) - 1f;
            tensor[planeSize + pixel] = (canvas[(pixel * 3) + 1] / 127.5f) - 1f;
            tensor[(2 * planeSize) + pixel] = (canvas[(pixel * 3) + 2] / 127.5f) - 1f;
        }

        return tensor;
    }

    private static byte ResizeChannel(
        ReadOnlySpan<byte> source,
        int width,
        int height,
        double sourceX,
        double sourceY,
        int channel)
    {
        var left = (int)Math.Floor(sourceX);
        var top = (int)Math.Floor(sourceY);
        double total = 0;
        double weightTotal = 0;

        for (var dy = -1; dy <= 2; dy++)
        {
            var sampleY = Math.Clamp(top + dy, 0, height - 1);
            var weightY = CubicWeight(sourceY - (top + dy));
            for (var dx = -1; dx <= 2; dx++)
            {
                var sampleX = Math.Clamp(left + dx, 0, width - 1);
                var weight = weightY * CubicWeight(sourceX - (left + dx));
                var sampleIndex = ((sampleY * width) + sampleX) * 3 + channel;
                total += source[sampleIndex] * weight;
                weightTotal += weight;
            }
        }

        if (Math.Abs(weightTotal) < 1e-12) return 128;
        var value = Math.Round(total / weightTotal, MidpointRounding.ToEven);
        return (byte)Math.Clamp(value, 0, 255);
    }

    private static double CubicWeight(double distance)
    {
        const double a = -0.5;
        var x = Math.Abs(distance);
        if (x < 1)
        {
            return ((a + 2) * x * x * x) - ((a + 3) * x * x) + 1;
        }
        if (x < 2)
        {
            return (a * x * x * x) - (5 * a * x * x) + (8 * a * x) - (4 * a);
        }
        return 0;
    }
}
