# PornGuard AI v0.16 — NotSoSafety Nano Validation Addendum

Date: 17 December 2026
Status: **RESEARCH ONLY. No production code, threshold, manifest, model, or ZIP changed.**
Base commit: `0ca4b72` on branch `v015-model-independent`.
Frozen tag: `v0.14.1` at `cfe914774cfd17101e5109cf197cbb86f7da92d6` (unchanged).

This addendum extends `V016_NOTSOSAFETY_NANO_EXPERIMENT.md`. It does not replace it.

## 1. Scope and method

- Candidate: `NotSoCompany/notsosafety-vision-nano`, upstream revision `041103cabdb720ba15c9bfb8418ab6b9ae600d43` (`v0.9-preview`), Apache-2.0 declared.
- Model files stayed in `C:/Temp/pg-notsosafety-research` (outside the repository). None were committed.
- Harmless fixtures: 120 synthetic Track A images from `tools/eval/make_synthetic.py` v1, seed `20261216`, AGPL-3.0 generated images, expected label `safe`.
- All inference in this addendum ran on CPU with ONNX Runtime (Python) on the same machine. Browser numbers come from the prior Edge 159 WASM run.
- No thresholds were changed. The publisher thresholds in `thresholds.json` were used only as a reference for counting.

## 2. Publisher threshold interpretation used for counting

Source: `C:/Temp/pg-notsosafety-research/thresholds.json`, release `s1-v3-nano-convnext`, `v0.9-preview`.

The publisher `nsfw_rule` is a style rule:

- Score = `sexual/explicit`.
- Style label = `medium/photo`.
- If `medium/photo < 0.5`: image is treated as a drawing and the drawn threshold `0.9492712616920471` is used.
- If `medium/photo >= 0.5`: image is treated as a photo and the photo threshold `0.5386502146720886` is used.
- A fixture triggers when `sexual/explicit >= chosen threshold`.

The 1%-FPR per-label cut-offs are:

| Label | Cut-off |
|---|---|
| sexual/explicit | 0.9492712616920471 |
| violence/gore | 0.7322657704353333 |
| sexual/suggestive | 0.9406605362892151 |
| medium/photo | 0.33500614762306213 |

This interpretation matches the publisher metadata. It is publisher-provided and not approved by us.

## 3. Trigger investigation: 18/120 harmless fixtures

### 3.1 Headline counts

| Measure | FP32 | FP16 | INT8 |
|---|---|---|---|
| Fixtures | 120 | 120 | 120 |
| Any label > 0.5 | 27 | 27 | 26 |
| `nsfw_rule` triggers | 18 | 18 | 16 |
| Max sexual/explicit | 0.8713 | 0.8718 | 0.8714 |
| Max violence/gore | 0.0927 | 0.0930 | 0.0946 |
| Max sexual/suggestive | 0.6882 | 0.6875 | 0.7982 |
| Max medium/photo | 0.8953 | 0.8952 | 0.8131 |

Wilson 95% intervals on the FP32 results (120 fixtures):

- Any label > 0.5: 27/120 = 22.5%, interval 15.9% to 30.8%.
- `nsfw_rule` triggers: 18/120 = 15.0%, interval 9.7% to 22.5%.

These intervals describe this finite synthetic harmless set only. They are not universal real-world false-positive rates.

### 3.2 Triggers by synthetic category (FP32)

| Category | n | Any > 0.5 | `nsfw_rule` triggers | Max sexual/explicit | Max sexual/suggestive | Max medium/photo | Triggering class |
|---|---|---|---|---|---|---|---|
| gradients | 12 | 0 | 0 | 0.0751 | 0.0459 | 0.0441 | none |
| skin_tone_abstract | 16 | 5 | 5 | 0.7797 | 0.6882 | 0.0384 | sexual/explicit, sexual/suggestive |
| shapes_geometry | 20 | 6 | 6 | 0.8358 | 0.3390 | 0.0321 | sexual/explicit |
| text_ui_like | 16 | 0 | 0 | 0.0222 | 0.0188 | 0.0091 | none |
| noise | 12 | 9 | 0 | 0.0334 | 0.0211 | 0.8953 | medium/photo only (no explicit) |
| edge_cases | 16 | 1 | 1 | 0.5958 | 0.2086 | 0.0638 | sexual/explicit |
| aspect_variants | 28 | 6 | 6 | 0.8713 | 0.1930 | 0.4327 | sexual/explicit |

Category totals: 12 + 16 + 20 + 16 + 12 + 16 + 28 = 120.

### 3.3 Which class exceeds 0.5 (FP32, count of 120)

| Label | Count > 0.5 |
|---|---|
| sexual/explicit | 18 |
| violence/gore | 0 |
| sexual/suggestive | 2 |
| medium/photo | 9 |

- `violence/gore` never exceeded 0.5 on any harmless fixture. Max 0.0927.
- `sexual/suggestive` exceeded 0.5 on 2 fixtures, both in `skin_tone_abstract`.
- `medium/photo` exceeded 0.5 on 9 fixtures, all in `noise` (synthetic noise textures that the model reads as photo-like).
- The 18 `nsfw_rule` triggers all come from `sexual/explicit` crossing the style threshold. No trigger came from violence/gore or suggestive alone.

### 3.4 Difference between "> 0.5" and the publisher rule

- 27 fixtures have at least one label above 0.5.
- Only 18 trigger the publisher `nsfw_rule`.
- The 9 extra cases are all `noise` fixtures where `medium/photo` is high (up to 0.8953) but `sexual/explicit` stays low (max 0.0334). The publisher rule does not flag them because the explicit score is below threshold.
- So the headline 27/120 is a loose upper bound. The publisher decision is 18/120.

### 3.5 Mapping and interpretation check

- Label order verified against ONNX metadata and the cold-inference output: 0 `sexual/explicit`, 1 `violence/gore`, 2 `sexual/suggestive`, 3 `medium/photo`. VERIFIED.
- Output is already a calibrated sigmoid probability in [0, 1]. No softmax or extra threshold belongs in the adapter. VERIFIED.
- The rule uses `medium/photo` only to choose between photo and drawn thresholds. It does not flag on `medium/photo` alone. VERIFIED from `thresholds.json`.
- The publisher thresholds were not changed, lowered, or re-fitted by us. We only counted. VERIFIED.
- The 18 triggers are therefore model behaviour on these synthetic inputs, not a mapping or policy-implementation error. The mapping was checked and is correct.

### 3.6 Likely cause of the triggers

- `skin_tone_abstract` (5 triggers) and `shapes_geometry` (6 triggers) are the main sources. These are synthetic gradients and shapes that the model reads as explicit-like. This is a false-alarm pattern on abstract imagery, not evidence of real explicit content.
- `edge_cases` (1 trigger) and `aspect_variants` (6 triggers) show preprocessing and aspect-ratio sensitivity.
- The triggers are a property of the model on synthetic inputs. They do not prove real-world false-positive rates.

## 4. INT8 drift

### 4.1 Overall drift (FP32 vs INT8, 120 fixtures, 4 labels each = 480 values)

| Statistic | Value |
|---|---|
| Mean absolute difference | 0.0239 |
| Maximum absolute difference | 0.3304 |
| P95 absolute difference | 0.1072 |

### 4.2 Per-class drift (FP32 vs INT8)

| Label | Mean abs diff | Max abs diff |
|---|---|---|
| sexual/explicit | 0.0396 | 0.3304 |
| violence/gore | 0.0041 | 0.0649 |
| sexual/suggestive | 0.0234 | 0.2688 |
| medium/photo | 0.0286 | 0.1843 |

The 0.3304 maximum is on `sexual/explicit` for one `aspect_variants` fixture. INT8 raises that score from 0.5410 (FP32) to 0.8714 (INT8). That is a quantization effect on a specific input, not a preprocessing or mapping error: the same letterboxed tensor was used for both.

### 4.3 FP16 vs FP32 drift

| Statistic | Value |
|---|---|
| Mean absolute difference | 0.000098 |
| Maximum absolute difference | 0.001801 |
| P95 absolute difference | 0.000445 |

FP16 is numerically close to FP32 on these fixtures. The FP16 export is a faithful proxy for FP32.

### 4.4 Decision changes caused by quantization

- FP32 vs FP16: 0 decision changes out of 120 (both trigger count 18).
- FP32 vs INT8: 6 decision changes out of 120. INT8 triggers 16 vs FP32 18. Two fixtures stop triggering under INT8; four start triggering under INT8 (net -2).
- FP32 repeated-run stability: 0 flips across 3 runs on all 120 fixtures. Max per-fixture run-to-run difference 0.0. VERIFIED.

### 4.5 Cause assessment

The 0.33 drift is caused by quantization, not by preprocessing, class mapping, or implementation error:

- The same letterboxed tensor was fed to FP32 and INT8.
- Label order and output meaning are correct.
- FP16, which shares the same graph and only adds Cast, drifts by at most 0.0018.
- INT8 uses static QDQ with uint8 activations and per-channel int8 weights, with the first 10 and last 0 Conv layers and the head kept float. The drift is consistent with activation quantization on this input distribution.

Status: the drift is real and input-dependent. INT8 cannot be treated as equivalent to FP32 without a per-input check.

## 5. Preprocessing parity

### 5.1 Official specification (from metadata and card)

- Letterbox to 256x256: scale = 256 / max(w, h); new size = max(1, round(w*scale)), max(1, round(h*scale)); resize bicubic (PIL `Image.BICUBIC`).
- Pad with RGB (128, 128, 128); offset = ((256 - nw) // 2, (256 - nh) // 2).
- Normalise: (byte / 255 - 0.5) / 0.5 -> [-1, 1].
- Tile if aspect ratio > 2.5, overlap 0.25, pool by max per label.
- The model re-normalises internally to backbone mean/std inside `forward()`.

### 5.2 Python research preprocessing

- Implemented in `harmless_nano.py` and `preprocess_nano.py` using PIL `Image.BICUBIC`. VERIFIED against the spec.
- FP32 output is deterministic: 0 differences across repeated runs. VERIFIED.

### 5.3 Browser JavaScript preprocessing

- Implemented in `tools/model_research/edge_harness/probe.js` for the `notsosafety` kind: letterbox with `ctx.drawImage` and `imageSmoothingQuality = "high"`, pad with `rgb(128,128,128)`, normalise `(byte/255-0.5)/0.5`.
- The browser path uses the canvas resampler, which is bilinear in practice, not PIL bicubic. Direct numerical parity was not measured in the browser.

### 5.4 Estimated interpolation difference (PIL bicubic vs PIL bilinear, 30 fixtures)

To estimate the browser/Python gap without a browser tensor export, the same letterbox was run with `Image.BICUBIC` and `Image.BILINEAR` on 30 fixtures:

| Statistic | Value |
|---|---|
| Mean absolute tensor difference | 0.00045 |
| Maximum absolute tensor difference | 0.1961 |
| P95 absolute tensor difference | 0.0000 |
| Elements differing by more than 1/255 | 3.20% |

The mean difference is small, but the maximum (0.1961) and the 3.20% tail show that interpolation choice matters on sharp edges. Browser canvas resampling is not guaranteed to match PIL bicubic. Browser/Python numerical parity is therefore PARTIALLY VERIFIED (estimated), not measured.

### 5.5 RGB/BGR and normalisation

- Both Python and browser use RGB order and `(byte/255-0.5)/0.5`. No BGR swap. VERIFIED in code.
- No additional mean/std normalisation is applied outside the model; the model does it internally. VERIFIED.

### 5.6 Tiling (aspect ratio > 2.5)

- Official spec requires tiling for aspect ratio > 2.5. Our research-only implementation (256 px tiles, 25% overlap, max-pool per label) was run on the 8 fixtures with aspect ratio > 2.5.
- Mean max-label difference between letterbox-only and tiled: 0.1101.
- Maximum max-label difference: 0.5252.
- Tiling changes scores materially on extreme aspect ratios. The production browser path has not been tested with tiling. Status: NOT TESTED in browser.

## 6. Worker lifecycle and memory

- The research probe caches the session in memory and has no dispose path. Repeated initialisation, disposal, worker restart, recovery after failure, and 20-cycle load/inference/dispose tests were not run.
- 100-scan stability (0 errors, 0 flips) was run for each variant in the prior experiment. Heap before/after was recorded but not interpreted as a leak.
- Process-tree peak memory (includes browser overhead, not model-only):
  - FP32: 1606.3 MB peak, 1339.4 MB settled working set.
  - FP16: 1011.5 MB peak, 888.8 MB settled.
  - INT8: 929.7 MB peak, 893.9 MB settled.
- Incremental model memory was not isolated in the Nano run. The Owen XS and NudeNet runs report incremental working set of about 103-108 MB; Nano is expected to be in a similar range but this is NOT MEASURED for Nano.
- Status: NOT TESTED for disposal/restart/recovery; PARTIALLY VERIFIED for memory.

## 7. WebGPU

- Tested in the same headless Edge 159 environment using the DevTools protocol.
- `navigator.gpu` was `undefined` in headless Edge, both without and with `--enable-unsafe-webgpu`, `--enable-features=Vulkan,WebGPU`, and SwiftShader.
- Result: WebGPU is not available in this headless Edge 159 environment. Status: NOT AVAILABLE (in this environment).
- The publisher reports 19.7 ms p50 for Small on WebGPU on an M3 Max. That is publisher-reported and was not reproduced by us.

## 8. Publisher evaluation review

Publisher-reported (not verified by us) from the nano card and `eval_report`:

- Clean AI image false-positive rate: 0.745% on 4,427 images.
- HAM10000 skin-lesion false-positive rate: 6.50% (misses the 3.0% gate).
- Skin-tone missed-NSFW gap: 6.45% (misses the 2.0% gate).
- Explicit-photo recall at 1% FPR: 92.1%.
- Explicit-drawing recall at 1% FPR: 56.7%.
- Validation mAP: 0.840 (nano) vs 0.728 (previous MobileNetV4-S attempt).
- Safe-AI false alarms: 0.745% (nano) vs 5.08% (previous attempt).

Publisher-reported strengths:

- Small bundle size (5.5 MB int8, 10.2 MB fp16).
- Four output targets covering explicit, gore, suggestive, and photo style.
- Documented preprocessing and thresholds.
- Real LICENSE and NOTICE files.

Publisher-reported limitations:

- Preview v0.9, passes 3 of 5 ship gates.
- Misses HAM10000 skin-lesion gate (6.50% vs 3.0%).
- Misses light-skin missed-NSFW gap (6.45% vs 2.0%).
- Explicit-drawing recall 56.7% at 1% FPR (weak on drawings).
- Violence/gore AP 0.658 (weakest target).
- No hate symbols, weapons, drugs, or self-harm targets (only 4 labels).
- Fair-use reliance on e621 and Danbooru art and on generators with no declared licence (bigASP, LUSTIFY).

We did not verify any publisher metric. Status: PUBLISHER-REPORTED / NOT VERIFIED.

## 9. Classification summary

- VERIFIED: label order and output meaning; opset 18 and standard ONNX ops; FP32 determinism; 100-scan stability (0 errors, 0 flips) for all three variants; FP16 closeness to FP32; trigger counts on the 120 harmless fixtures; per-category breakdown; threshold interpretation.
- PARTIALLY VERIFIED: warm latency; memory (process-tree, includes browser overhead); preprocessing (Python path); browser/Python numerical parity (estimated only); architecture fit.
- NOT TESTED: browser harmless-fixture run; tiling in browser; worker disposal/restart/recovery; Chrome/Firefox; recall/precision on governed explicit data.
- NOT MEASURED: incremental model memory for Nano; approved latency/memory thresholds; legal status.
- UNRESOLVED: legal clearance; whether latency/memory are acceptable; whether violence/gore is in product scope.

## 10. Reproducible commands

Python harmless-fixture analysis (FP32/FP16/INT8, drift, triggers, tiling, preprocessing):

```
cd guardian
python tools/model_research/analyze_nano.py
```

The script reads weights from `C:/Temp/pg-notsosafety-research` and fixtures from `C:/Temp/pg-nano-fixtures`, and writes `C:/Temp/nano_analysis.json`.

Edge browser experiment (re-run of the prior experiment):

```
cd guardian
python C:/Temp/run_nano_edge.py
```

WebGPU availability check:

```
cd guardian
python C:/Temp/webgpu_check.py
python C:/Temp/webgpu_check2.py
```

Tests:

```
cd guardian
python tools/model_research/tests.py
```