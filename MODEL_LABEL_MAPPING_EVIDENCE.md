# Model Label Mapping Evidence

Date: 21 December 2026

Model: NotSoSafety Nano v0.10-preview

Publisher: NotSoCompany

Repository: `NotSoCompany/notsosafety-vision-nano`

Pinned immutable revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`

Model artifact: `onnx/notsosafety-vision-nano.fp32.onnx`

Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`

Model size: `19870256` bytes

Immutable metadata source: `https://huggingface.co/NotSoCompany/notsosafety-vision-nano/raw/2b91a4a71e722fd2029d9a6d06f63022a8750fe5/onnx/notsosafety-vision-nano.json`

Model card source: `https://huggingface.co/NotSoCompany/notsosafety-vision-nano/blob/2b91a4a71e722fd2029d9a6d06f63022a8750fe5/README.md`

## Verified mapping

ONNX tensor and metadata:

- Input tensor name: `pixels`
- Input dtype: `float32`
- Input shape: `[batch, 3, 256, 256]`
- Input layout: `NCHW RGB`
- Output tensor name: `probs`
- Output dtype: `float32`
- Output shape: `[batch, 4]`
- Output meaning: calibrated probabilities, `sigmoid(logits / temperature)`, temperatures already applied in the graph

Output index to label:

| Output index | ONNX output tensor | Label name | Moderation role |
| --- | --- | --- | --- |
| 0 | `probs[0]` | `vision/sexual/explicit` | Primary explicit-sexual score; max over explicit sexual labels |
| 1 | `probs[1]` | `vision/violence/gore` | Gore / graphic injury score |
| 2 | `probs[2]` | `vision/sexual/suggestive` | Suggestive / provocative score |
| 3 | `probs[3]` | `vision/medium/photo` | Photo / photorealistic routing score |

## Preprocessing contract

From immutable metadata and model card:

- Image size: `256 x 256`
- Letterbox: scale `size / max(width, height)`
- New size: `max(1, round(width * scale)), max(1, round(height * scale))`
- Resample: bicubic (`PIL Image.BICUBIC`)
- Padding RGB: `[128, 128, 128]`
- Offset: `((size - newWidth) // 2, (size - newHeight) // 2)`
- Normalisation: `(byte / 255 - 0.5) / 0.5` to `[-1, 1]`
- Mean: `0.5`
- Std: `0.5`
- Tile if aspect ratio over `2.5`, tile overlap `0.25`, tile pool `max per label`

The shipped extension preprocessing in `extension/model_notsosafety.js` performs the same letterbox, bicubic resize, gray padding, and normalisation. It does not implement tiling.

## Provider mapping

- Provider ID: `notsosafety-nano-experimental`
- Model ID: `notsosafety-nano`
- Model version: `v0.10-preview`
- Training run: `s1-v5.1-nano`
- Execution provider configured: `wasm`
- ONNX input name expected by provider: `pixels`
- ONNX output name expected by provider: `probs`
- Expected labels in provider: `["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"]`
- Threshold at 1% FPR:
  - `vision/sexual/explicit`: `0.9389947652816772`
  - `vision/violence/gore`: `0.8652719855308533`
  - `vision/sexual/suggestive`: `0.9313977360725403`
  - `vision/medium/photo`: `0.3620031774044037`

## Moderation policy category

The provider maps scores to policy categories using `approvedMapping` from `createApprovedMapping(sensitivity)`:

- `vision/sexual/explicit` is the primary NSFW score.
- `vision/medium/photo` at or above `0.5` marks the image as photo. Otherwise it is treated as drawn.
- Photo and drawn profiles use different explicit thresholds.
- `vision/sexual/suggestive` is reported as a separate category and can produce `suggestive`.
- `vision/violence/gore` is reported as a separate label; current policy verdict logic uses explicit and suggestive scores for the main verdict.

## Evidence status

This mapping is verified against immutable publisher metadata at the pinned revision. It is not inferred from `NOTSOSAFETY_LABELS` alone.

Remaining legal and quality limits are unchanged:

- Training-data rights and provenance are not independently audited.
- Publisher-declared Apache-2.0 licence is preserved; independent legal clearance is pending.
- Detection accuracy is not measured by the browser smoke suite.
