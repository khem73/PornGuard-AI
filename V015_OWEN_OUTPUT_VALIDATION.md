# v0.15 Owen XS Output Validation

Date: 16 December 2026
Model: `OwenElliott/image-safety-classifier-xs`
Pinned revision: `2b33625727f94d117e9896bec2521d8fa030caa2`
Artifact: `onnx/image-safety-classifier-xs.onnx`
SHA-256: `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`
Size: 13,137,569 bytes
Status: **VERIFIED CONTRACT AND VALIDATION IN RESEARCH CODE. NOT PRODUCTION.**
No production file changed. No threshold was chosen. Owen XS remains
**LICENSING REVIEW REQUIRED**.

Evidence:
`tools/model_research/owen_output_validation_report.json`,
`tools/model_research/owen_scoring.py`,
`tools/model_research/qual_harness/owen_scoring.js`,
`tools/model_research/owen_scoring_test.mjs`,
`tools/model_research/owen_tests.py`.

---

## 1. What problem is being investigated

A wrong model contract can give wrong scores without a load error. We must
verify the exact Owen XS ONNX file and its documentation before any adapter
or policy can trust its output. This task checks:

- input and output tensor names and shapes;
- channel order and input normalisation;
- class order and class meaning;
- whether output is logits or probabilities;
- whether the scores sum to about one;
- how to reject malformed results safely;
- how to convert output into a model-specific score proposal.

## 2. Programming concepts involved

- **ONNX tensor:** a named multi-dimensional array. The model reads one input
  tensor and writes one output tensor.
- **NCHW:** array order `[batch, channels, height, width]`.
- **Channel order:** RGB means red is channel 0, green is 1, blue is 2. If the
  model expects RGB and receives BGR, the scores can be wrong with no error.
- **Normalisation:** scaling pixel values to the range the model expects. For
  Owen, the model card says this step is inside the ONNX graph.
- **Probabilities vs logits:** probabilities are values from 0 to 1 that sum
  to 1. Logits are raw unrestricted scores. Softmax turns logits into
  probabilities.
- **Contract validation:** checks before and after inference. Bad data raises
  an error; it never becomes zero or "safe".
- **Graph operators:** the maths steps stored in the ONNX file. A small
  protobuf reader counted them without adding a new package.

## 3. What was verified about the exact model

### 3.1 Input contract

| Field | Verified value |
| --- | --- |
| Input name | `image` |
| Input type | float32 (`tensor(float)`) |
| Declared shape | `[batch_size, 3, 224, 224]` (dynamic batch) |
| Layout | NCHW |
| Colour order | RGB (documented by pinned model card and ONNX usage) |
| Value range | 0..255 float32 pixels |
| Resize | direct resize to 224x224, bilinear intent in pinned ONNX usage |
| Normalisation | baked into the ONNX graph (pinned README) |

How this was checked:

- ONNX Runtime CPU read the real input metadata.
- A deterministic Python preprocessing copy built tensors from a red picture
  and a white picture. Red gives channel 0 = 255 and channels 1 and 2 = 0,
  which confirms the RGB ordering in the test copy.
- The pinned README says: "normalization and softmax are part of the graph, so
  you just need to resize your image and pass pixel values in 0-255 range."
- The graph operator list has 1 `Sub` and 35 `Div` operators plus `Mul`/`Add`
  and 1 `Softmax` node.

**Small documentation gap:** pinned `config.json` keeps the timm training
settings `interpolation: bicubic`, `crop_pct: 0.95`, centre crop. The pinned
README ONNX usage uses a direct resize to 224x224 with bilinear intent. The
research probe follows the ONNX usage (canvas resize with smoothing quality
`low`). The production owner must decide and test one exact preprocessing
path if a migration is later approved. This difference is recorded, not
hidden.

**Pinned filename note:** the README ONNX example names the root file, but the
pinned repository tree stores the artifact at
`onnx/image-safety-classifier-xs.onnx`. The tested file hash and byte size
match `catalog.json`.

### 3.2 Output contract

| Field | Verified value |
| --- | --- |
| Output name | `probabilities` |
| Output type | float32 (`tensor(float)`) |
| Declared shape | `[batch_size, 3]` |
| Real probe shape | `[1, 3]` on every deterministic probe |
| Output kind | probabilities, not logits |
| Softmax | 1 `Softmax` node inside the graph |
| Sum of probabilities | 1.0 on every deterministic probe (within tolerance 1e-3) |
| Class order | index 0 = NSFL, index 1 = NSFW, index 2 = SFW |
| Class meaning | NSFL = gore; NSFW = pornographic or highly suggestive; SFW = everything else |
| Class order source | pinned `config.json` `pretrained_cfg.label_names` and pinned README |
| ONNX custom metadata | empty (no class names stored inside the file) |

We did not guess class meaning from the `[1, 3]` shape. The names come from
the pinned documentation. The ONNX metadata does not repeat them, so the
adapter must keep the order fixed and test it.

### 3.3 Deterministic probe results (not accuracy evidence)

All probes are harmless: seeded uniform pixels, a Python-preprocessed grey
image, black, white, red, green, blue and grey solid pictures. Every probe
returned shape `[1, 3]`, finite values in 0..1 and a sum of 1.0. Example:

| Probe | NSFL | NSFW | SFW | Top label |
| --- | ---: | ---: | ---: | --- |
| seeded_uniform | 0.045515 | 0.169777 | 0.784708 | SFW |
| zeros_rgb | 0.045218 | 0.238564 | 0.716218 | SFW |
| white_rgb | 0.036179 | 0.070610 | 0.893212 | SFW |
| red_rgb | 0.028874 | 0.056523 | 0.914603 | SFW |
| python_preprocessed_gray | 0.029224 | 0.036046 | 0.934730 | SFW |

These values only prove the pipeline returns valid probabilities. They do not
measure accuracy.

Graph operator summary: 362 nodes total, including `Mul` 76, `Add` 65,
`Conv` 61, `Div` 35, `Erf` 20, `MatMul` 20, `Concat` 16, `Clip` 12, `Expand`
12, `ReduceL2` 12, `Reshape` 8, `Transpose` 8, `BatchNormalization` 5,
`ReduceSum` 4, `Gemm` 2, `Relu` 2, `ReduceMean` 1, `Shape` 1, `Softmax` 1,
`Sub` 1. All 18 report checks passed.

## 4. Scoring pipeline

```text
image bytes
  -> decode (createImageBitmap)
  -> direct resize to 224x224 (bilinear intent)
  -> read RGB pixels 0..255
  -> NCHW float32 tensor [1, 3, 224, 224]
  -> ONNX graph: normalisation -> SwiftFormer XS -> softmax
  -> output tensor named "probabilities", shape [1, 3]
  -> adapter validation:
       one output only, name probabilities, shape [1, 3]
       values are numbers, finite, 0..1 (tiny float32 tolerance 1e-4)
       sum is 1 (tolerance 1e-3)
       clip tiny overshoot, renormalise
  -> named result:
       NSFL = probabilities[0]
       NSFW = probabilities[1]
       SFW  = probabilities[2]
       risk_scores.nsfw = NSFW
       risk_scores.nsfl = NSFL
       risk_scores.nsfw_or_nsfl = NSFW + NSFL
       top_label = highest probability (ties keep first class order)
  -> policy (NOT defined here; no threshold chosen)
```

Why two risk views? `nsfw` matches the model's adult-content class.
`nsfw_or_nsfl` is a separate gore-aware value for the product owner to
consider. The adapter reports both. It does not guess how policy should treat
gore.

## 5. Model-specific scoring adapter proposal

Proposed adapter contract (implemented in the research copies):

- Name: Owen-specific classifier adapter (`owen-xs`).
- Input contract: 224x224 RGB 0..255 NCHW float32.
- Output result: normalised result object with `model_id`, `output_kind`,
  `labels`, `probabilities`, `label_scores`, `risk_scores`, `top_label`,
  `top_probability`, `probability_sum`.
- It does **not** create NudeNet fields (`class`, `score`, `box`) and does
  **not** apply thresholds.
- It rejects missing output, unexpected extra outputs, wrong shape, wrong
  dtype/non-numeric data, NaN, Infinity, out-of-range values, bad sums and
  malformed normalised result objects. Invalid output never becomes zero or a
  "safe" result.
- No policy threshold is chosen. The sensitivity mapping is a separate
  product and calibration decision.

Tolerance choice: float32 softmax output can sit a hair outside 0..1. A small
tolerance of `1e-4` for range and `1e-3` for the sum accepts normal numerical
noise. Larger errors raise. After clipping, the vector is re-normalised to sum
to 1.

## 6. What changed in the research code

Created (all under `tools/model_research/`, research only):

- `owen_scoring.py`: Python model-specific adapter: tensor/result validation
  and score conversion with stable error codes.
- `qual_harness/owen_scoring.js`: browser-side copy with the same logic, used
  by the Edge qualification probe.
- `validate_owen_outputs.py`: inspects the real ONNX file, reads graph
  operators, runs deterministic probes, checks outputs and writes
  `owen_output_validation_report.json`.
- `owen_scoring_test.mjs`: 54 deterministic JavaScript checks (Bun).
- Tests in `owen_tests.py`: Python checks for the same cases plus report,
  isolation and frozen-release checks.

No production file changed. `models.py` from the earlier phase was reused.

## 7. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/validate_owen_outputs.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_owen_qualification_weights"
bun tools/model_research/owen_scoring_test.mjs
python tools/model_research/owen_tests.py
```

What the tests feed to the adapter:

- valid `[1, 3]` probability vectors and numpy and typed arrays;
- wrong shapes `[1, 2]`, `[3]`, `[1, 1, 3]`, non-integer dimensions and wrong
  data length;
- missing output key, missing result map, extra output key and null tensor;
- string and boolean values, NaN, positive and negative Infinity;
- negative values and values above 1 outside the tolerance;
- sums that are too low or too high;
- wrong class order, wrong label scores, wrong risk scores, wrong top label,
  wrong top probability and wrong probability sum record;
- missing required fields in a normalised result;
- determinism (two calls give the same result);
- tie handling (first class in NSFL, NSFW, SFW order wins);
- RGB channel order and input range in the Python preprocessing copy.

Verified results in this phase:

- `validate_owen_outputs.py`: 18 checks PASS, 0 FAIL, exit 0.
- `bun tools/model_research/owen_scoring_test.mjs`: 54 PASS, 0 FAIL, exit 0.
- `owen_tests.py`: see final report / benchmark section for the complete run
  result after all reports exist.

What the tests prove: contract details are correct for the pinned file;
malformed output is handled with errors; helper logic is deterministic.
What they do not prove: real-world accuracy, recall, product safety or legal
clearance.

## 8. What remains uncertain

- **Accuracy:** precision, recall, TP, FN and FNR are **NOT MEASURED**. Harmless
  probes and synthetic fixtures have no positive class.
- **Thresholds:** no approved classifier threshold exists. The adapter does
  not choose one. NudeNet thresholds must not be copied.
- **Preprocessing mismatch:** pinned `config.json` training settings and
  pinned README ONNX usage differ (bicubic/centre crop vs direct bilinear
  resize). A future production integration must pick one and test it against
  the governed evaluation.
- **Class names inside file:** ONNX custom metadata is empty. The order comes
  from pinned documentation. A wrong order would be a silent error; keep the
  adapter class order fixed and tested.
- **NSFL scope:** gore is under-represented in training and its product role
  is not decided.
- **Licensing:** weight licence is MIT, base Apache-2.0, but training-data
  rights remain unresolved. Overall status stays **LICENSING REVIEW REQUIRED**.
- **Real Edge failure injection:** the Edge probe validates outputs, but a
  deliberately corrupted model or invalid output injection inside Edge was
  not run. Invalid-output handling is verified by deterministic Python/JS
  contract tests. Chrome, WebGPU, real feeds and store install are **NOT
  TESTED**.
