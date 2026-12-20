# Sprint 7 Preprocessing and Metadata Report

Date: 20 December 2026

Branch: `feature/ai-v2-owen-correctness-sprint7`

## 1. Pinned contract (README at revision 2b33625727f94d117e9896bec2521d8fa030caa2)

| Property | Documented value | Status |
|---|---|---|
| Input name | `image` | DOCUMENTED |
| Image dimensions | 224 × 224 | DOCUMENTED |
| Tensor shape | `[1, 3, 224, 224]` | DOCUMENTED |
| Tensor type | float32 | DOCUMENTED |
| Pixel range | 0–255 | DOCUMENTED |
| Resize | bilinear | DOCUMENTED |
| Normalization | baked into graph | DOCUMENTED |
| Softmax | baked into graph | DOCUMENTED |
| Output labels | NSFL, NSFW, SFW (in order) | DOCUMENTED |

## 2. Implementation changes

- `toTensorFromRGBA`: no `/255`; raw 0–255. RGB channel order. NCHW layout. Buffer length validated. Invalid dimensions rejected.
- `model_owen_xs.preprocess`: bilinear resize to 224×224 (stretch, no letterboxing). Black fill removed (stretch covers whole canvas).
- No duplicate softmax. Output validated for range and sum (~1).
- Input name validated (`image`).
- Output tensor dimensions and element count validated.

## 3. Preprocessing parity test

`tools/owen_xs_preprocessing_parity_test.mjs`: 16/16 PASS.

Coverage:
- 224×224 dimensions.
- RGB channel ordering.
- NCHW tensor layout.
- float32 output.
- Raw input range 0–255.
- Input byte-length validation.
- Invalid dimensions.
- Transparent input handling (alpha ignored, RGB preserved).
- Consistency between implementation and reference implementation (pixel-level, tolerance 0).

## 4. Metadata verification status

| Property | Status | Note |
|---|---|---|
| Input name, dims, tensor shape/type | DOCUMENTED (README) | NOT VERIFIED by direct protobuf inspection |
| Pixel range, resize, normalization, softmax | DOCUMENTED (README) | NOT VERIFIED by direct protobuf inspection |
| Output label order NSFL/NSFW/SFW | DOCUMENTED (README + config.json label_names) | NOT VERIFIED by direct protobuf inspection |
| Actual artifact SHA-256 | NOT VERIFIED | No weights downloaded (prohibited) |
| Input/output node names from artifact | NOT VERIFIED | No weights downloaded |
| ONNX opset / metadata | NOT VERIFIED | No weights downloaded |

Any property requiring direct artifact inspection remains NOT VERIFIED without the model file. Documentation-level verification is not represented as direct ONNX protobuf inspection.

## 5. Label casing

`LABELS` changed from lowercase `nsfl/nsfw/sfw` to uppercase `NSFL/NSFW/SFW` to match the pinned metadata and the qual harness (`tools/model_research/qual_harness/owen_scoring.js`). No production file uses these labels.