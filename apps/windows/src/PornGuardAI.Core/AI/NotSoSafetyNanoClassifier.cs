using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;

namespace PornGuardAI.Core.AI;

public sealed record NotSoSafetyNanoScores(
    float ExplicitScore,
    float OtherSafetyScore,
    float SuggestiveScore,
    float PhotoScore,
    string ModelVersion);

/// <summary>
/// CPU ONNX inference for the one pinned NotSoSafety Nano model. Model files
/// are user-imported into local app data; no model weights are bundled.
/// </summary>
public sealed class NotSoSafetyNanoClassifier : IDisposable
{
    private readonly InferenceSession _session;
    private readonly string _inputName;
    private readonly string _outputName;
    private readonly object _runLock = new();
    private bool _disposed;

    public NotSoSafetyNanoClassifier(string modelPath)
    {
        NotSoSafetyNanoContract.ValidateArtifact(modelPath);
        OrtEnv.Instance().DisableTelemetryEvents();

        _session = new InferenceSession(modelPath);
        try
        {
            if (_session.InputMetadata.Count != 1 || _session.OutputMetadata.Count != 1)
                throw new InvalidDataException("The model must expose exactly one input and one output tensor.");

            var input = _session.InputMetadata.Single();
            var output = _session.OutputMetadata.Single();

            if (!input.Value.IsTensor || input.Value.ElementType != typeof(float))
                throw new InvalidDataException("The model input must be a float tensor.");

            if (!HasExpectedInputShape(input.Value.Dimensions))
                throw new InvalidDataException("The model input shape is not compatible with the pinned 256x256 RGB model.");

            if (!output.Value.IsTensor || output.Value.ElementType != typeof(float))
                throw new InvalidDataException("The model output must be a float tensor.");

            if (!HasExpectedOutputShape(output.Value.Dimensions))
                throw new InvalidDataException("The model output shape is not compatible with the pinned four-score model.");

            _inputName = input.Key;
            _outputName = output.Key;
        }
        catch
        {
            _session.Dispose();
            throw;
        }
    }

    public NotSoSafetyNanoScores Classify(ReadOnlySpan<byte> rgbPixels, int width, int height)
    {
        ObjectDisposedException.ThrowIf(_disposed, this);
        var values = ImageTensorPreprocessor.CreateRgbLetterboxTensor(rgbPixels, width, height);
        var tensor = new DenseTensor<float>(values, [1, 3, 256, 256]);
        var input = NamedOnnxValue.CreateFromTensor(_inputName, tensor);

        lock (_runLock)
        {
            ObjectDisposedException.ThrowIf(_disposed, this);
            using var results = _session.Run([input], [_outputName]);
            var result = results.Single();
            var outputTensor = result.AsTensor<float>();
            var outputShape = outputTensor.Dimensions.ToArray();
            if (!HasExpectedOutputShape(outputShape))
                throw new InvalidDataException("The model returned an unexpected output tensor shape.");

            var output = outputTensor.ToArray();
            if (output.Length != NotSoSafetyNanoContract.OutputCount ||
                output.Any(value => !float.IsFinite(value) || value < 0f || value > 1f))
            {
                throw new InvalidDataException("The model returned invalid probabilities. The image was not given a safety verdict.");
            }

            // Model card order: explicit, other safety target, suggestive, photo.
            return new NotSoSafetyNanoScores(
                output[0],
                output[1],
                output[2],
                output[3],
                NotSoSafetyNanoContract.ModelVersion);
        }
    }

    private static bool HasExpectedInputShape(IReadOnlyList<int> dimensions) =>
        dimensions.Count == 4 &&
        IsDynamicOrOne(dimensions[0]) &&
        dimensions[1] == 3 &&
        dimensions[2] == 256 &&
        dimensions[3] == 256;

    private static bool HasExpectedOutputShape(IReadOnlyList<int> dimensions) =>
        dimensions.Count == 2 &&
        IsDynamicOrOne(dimensions[0]) &&
        dimensions[1] == NotSoSafetyNanoContract.OutputCount;

    private static bool IsDynamicOrOne(int dimension) => dimension is -1 or 0 or 1;

    public void Dispose()
    {
        if (_disposed) return;
        lock (_runLock)
        {
            if (_disposed) return;
            _session.Dispose();
            _disposed = true;
        }
    }
}
