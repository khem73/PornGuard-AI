namespace PornGuardAI.Core.Rules;

/// <summary>
/// Media outcomes are deliberately scoped to the individual item.
/// This policy has no page-block action and cannot turn an image signal
/// into a full-screen or navigation block.
/// </summary>
public static class MediaModerationPolicy
{
    public static MediaPolicyResult Evaluate(
        MediaSignal signal,
        bool blurSuggestive = false)
    {
        return signal switch
        {
            MediaSignal.ClearExplicit => new MediaPolicyResult(
                signal,
                MediaTreatment.BlurThisItem,
                BlocksWholePage: false,
                "A clear signal may blur this media item only."),

            MediaSignal.Suggestive when blurSuggestive => new MediaPolicyResult(
                signal,
                MediaTreatment.BlurThisItem,
                BlocksWholePage: false,
                "The optional suggestive setting blurs this media item only."),

            MediaSignal.Suggestive => new MediaPolicyResult(
                signal,
                MediaTreatment.NoChange,
                BlocksWholePage: false,
                "Suggestive signal: no automatic page block; optional item blur is off."),

            MediaSignal.Uncertain => new MediaPolicyResult(
                signal,
                MediaTreatment.NotEvaluated,
                BlocksWholePage: false,
                "Uncertain result: no safety verdict and no automatic block."),

            MediaSignal.Unavailable => new MediaPolicyResult(
                signal,
                MediaTreatment.NotEvaluated,
                BlocksWholePage: false,
                "AI unavailable: no classification was performed."),

            _ => new MediaPolicyResult(
                signal,
                MediaTreatment.NotEvaluated,
                BlocksWholePage: false,
                "No classification result is available.")
        };
    }
}
