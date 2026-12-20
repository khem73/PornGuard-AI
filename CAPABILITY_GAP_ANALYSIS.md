# Capability Gap Analysis: NudeNet 320n

## Current Detector Capability

NudeNet 320n is an object detector. It can establish:

- Presence of trained NudeNet labels in an image.
- Approximate region boxes for detected labels.
- Detection confidence scores for those labels.
- A normalized moderation category through the PornGuard adapter: explicit, suggestive, safe, or uncertain.

The current adapter uses 9 of the 18 raw labels:

- Explicit: `FEMALE_GENITALIA_EXPOSED`, `MALE_GENITALIA_EXPOSED`, `ANUS_EXPOSED`, `FEMALE_BREAST_EXPOSED`, `BUTTOCKS_EXPOSED`
- Suggestive: `FEMALE_GENITALIA_COVERED`, `FEMALE_BREAST_COVERED`, `BUTTOCKS_COVERED`, `BELLY_EXPOSED`

The remaining 9 labels are not used by the current moderation adapter.

## Current Limitations

NudeNet cannot establish:

- Scene context or intent.
- Whether nudity is sexual, medical, educational, artistic, or documentary.
- Whether a person is an adult.
- Whether an image is consensual.
- Temporal or video-level meaning across frames.
- Whole-image safety without region detections.

NudeNet is image-only. It has no validated video capability. It does not understand context.

## Future Context Model Requirements

A future context-aware model must provide evidence for:

- Scene classification beyond body-region detection.
- Context labels with calibrated scores.
- Age-appropriateness or adult-context evidence under lawful protocol.
- Temporal consistency for video.
- Region-to-scene relationships.
- False-positive and false-negative measurements on authorized evaluation data.

## Evidence Required Before "Context-Aware" Claim

Before any model is called context-aware, PornGuard AI needs:

- Approved model weights and licence.
- A documented preprocessing and inference contract.
- Capability metadata with raw labels and normalized categories.
- Independent benchmark results on harmless fixtures.
- Authorized, lawful evaluation protocol for sensitive-content accuracy.
- Browser end-to-end evidence.
- No unsupported accuracy claims.

## Measurement Plan

False positives and false negatives will be measured only through an authorised evaluation process with qualified adult oversight. No sensitive media will be collected, downloaded, inspected or labelled in this repository. Accuracy remains NOT MEASURED until valid independent evidence exists.