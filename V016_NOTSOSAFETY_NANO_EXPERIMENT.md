# PornGuard AI v0.16 — Experiment 01
# NotSoSafety Vision Nano — Local Browser/ONNX Feasibility

Date: 17 December 2026
Status: **EXPERIMENT COMPLETE. Research only. No production code, threshold,
manifest, model, or ZIP changed. No model weights committed.**

Candidate: `NotSoCompany/notsosafety-vision-nano` (upstream revision
`041103cabdb720ba15c9bfb8418ab6b9ae600d43`, last modified 2026-12-09,
publisher release `v0.9-preview`). Licence declared: Apache-2.0 (weights,
ONNX exports, loader). This permission information is not a legal clearance
for public distribution.

---

## 1. Repository protection verification

- Repository root verified: `.../guardian` (Git repository).
- Branch: `v015-model-independent`.
- HEAD before experiment: `b3badc931de72abdfdecc61b51ad5cd3123f8a1c`.
- Working tree clean before and after the experiment (model weights kept
  outside the repository).
- Frozen tag `v0.14.1` unchanged: `cfe914774cfd17101e5109cf197cbb86f7da92d6`.
- Frozen model SHA-256 unchanged: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
  (12,150,158 bytes).
- Frozen ZIP SHA-256 unchanged: `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`.
- Research documents read: `V016_MODEL_CANDIDATE_RESEARCH.md`,
  `V016_MODEL_EXPERIMENT_PLAN.md`.
- No Git history rewritten. No push performed.

## 2. Download and storage

Weights downloaded only, to a temporary folder outside the repository:
`C:/Temp/pg-notsosafety-research`. Weights are not committed.

| File | Bytes | SHA-256 |
|---|---|---|
| `s1-v3-nano-convnext.fp32.onnx` | 19,871,776 | `53956e9ea01bdfd14506bb36402d6f58dbf1a3fd4f9f65db90da6d068e805038` |
| `s1-v3-nano-convnext.fp16.onnx` | 10,202,145 | `f9e924bb8cae21c9fa78466089d74c3bf0f910c804a648dca3bc2111743a165f` |
| `s1-v3-nano-convnext.int8.onnx` | 5,475,392 | `ebcd24e1d467db5f02f783dc8595aef49c575d17f4a2d55b3208c30c5b1cdb5d` |
| `s1-v3-nano-convnext.json` (metadata) | 6,059 | `a911f5280a1e88de90e25518141bd7a0ab05c8e59b9123e7e0ef3d0b8c0c07b2` |
| `LICENSE` | 11,284 | `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d` |
| `NOTICE` | 424 | `f323aa5a5a0cac08a4ec25fe029dd8d6871782bb33c36b9f4d47290061f2eddf` |
| `README.md` | 9,028 | `fbba55e4a6e316719cab3f3f733dd886e8ed2697d992ceb5ee307cc611c71ad2` |
| `config.json` | 7,464 | `e70e130fda9753f981e7938b287bdce594048db8f4f7aa262832fb5ac3bfc539` |
| `thresholds.json` | 4,148 | `da3e7fe62c76cd3e71f3e47455db4a41bad680d3f1d05a81b468c2d6990f7f26` |

No training datasets, image datasets, or explicit material were downloaded.

## 3. Licence and NOTICE records

- Licence file present in repository: `LICENSE` (Apache License 2.0, 11,284 bytes).
  SHA-256: `ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d`.
- `NOTICE` present (424 bytes), SHA-256 `f323aa5a5a0cac08a4ec25fe029dd8d6871782bb33c36b9f4d47290061f2eddf`:
  "NotSoSafety vision, nano. Copyright 2026 NotSoCompany (https://notsosafety.com).
  This product includes software and weights distilled from
  NotSoCompany/notsosafety-vision-large (Apache License 2.0) and fine-tuned
  on the ConvNeXt-Femto backbone (timm/convnext_femto.d1_in1k) from
  huggingface/pytorch-image-models (timm), licensed under the Apache License,
  Version 2.0."
- Publisher states Apache-2.0 covers weights, ONNX exports, and loader. `CREDITS`
  and `eval_report.json` exist upstream but were not downloaded in this phase.
- Outstanding legal questions remain: fair-use reliance on e621/Danbooru art
  and on generators with no declared licence (bigASP, LUSTIFY); missed ship
  gates; publisher is a preview release. **NOT CLEARED for distribution.**
  Status: UNRESOLVED.

## 4. ONNX compatibility

### 4.1 Input/output specification (all three exports)

| Field | Value |
|---|---|
| Input name | `pixels` |
| Input dtype | `float32` |
| Input shape | `[batch, 3, 256, 256]` (dynamic batch) |
| Layout | NCHW, RGB |
| Output name | `probs` |
| Output dtype | `float32` |
| Output shape | `[batch, 4]` |
| Labels (index order) | 0 `sexual/explicit`, 1 `violence/gore`, 2 `sexual/suggestive`, 3 `medium/photo` |
| Output meaning | calibrated sigmoid probabilities; temperatures already applied in graph |

### 4.2 Preprocessing (official)

- Letterbox to 256: scale = 256 / max(w, h); new size = max(1, round(w*scale)),
  max(1, round(h*scale)); resample bicubic (PIL `Image.BICUBIC`).
- Pad with RGB (128, 128, 128); offset = ((256 - nw) // 2, (256 - nh) // 2).
- Normalise: (byte / 255 - 0.5) / 0.5 -> [-1, 1].
- Tile if aspect ratio > 2.5, overlap 0.25, pool by max per label.
- The model re-normalises internally to backbone mean/std (0.485, 0.456, 0.406 /
  0.229, 0.224, 0.225) inside `forward()`.

### 4.3 ONNX opset and operators

| Variant | Opset imports | Unique ops | Nodes |
|---|---|---|---|
| fp32 | ai.onnx 18 | 16: Add, Conv, Div, Erf, Gather, Gemm, LayerNormalization, Mul, Range, ReduceMean, Reshape, Shape, Sigmoid, Squeeze, Transpose, Unsqueeze | 193 |
| fp16 | ai.onnx 18 | 17 (adds Cast) | 195 |
| int8 | ai.onnx 18 (plus declared extra domains not used by nodes) | 18 (adds DequantizeLinear, QuantizeLinear) | 355 |

All operators are standard `ai.onnx` domain. No `com.microsoft` or other
custom domain ops appear in the graph. Compatible with ONNX Runtime Web 1.31.1
WASM CPU. Status: VERIFIED (Python `onnxruntime` CPU load and inference
succeeded for all three; Edge WASM load and inference succeeded for all three).

### 4.4 Export metadata

- Producer: `pytorch` (fp32, fp16); `onnx.quantize` (int8).
- Graph name: `main_graph`.
- Custom metadata: none (fp32, fp16); int8 has `onnx.infer` and
  `onnx.quant.pre_process` = `onnxruntime.quant`.
- int8 method: static QDQ, per-channel int8 weights, uint8 activations,
  Percentile calibration on 256 images; first 10 / last 0 Conv layers and the
  head kept float32.
- Temperature vector (baked into graph): [1.1095, 0.9900, 1.1479, 1.0711].
- Publisher thresholds at 1% FPR: sexual/explicit 0.9493, violence/gore 0.7323,
  sexual/suggestive 0.9407, medium/photo 0.3350 (publisher-provided, not
  approved by us).
- Runtime compatibility with our existing ONNX Runtime Web setup: **verified**
  in Edge 159, WASM, one thread, no WebGPU, no proxy. No dependency upgrade
  was performed.

## 5. Edge browser results

Environment: Microsoft Edge 159.0.4402.55, Windows 11, Intel64 Family 6 Model 154,
ONNX Runtime Web (vendored, WASM, one thread, no WebGPU, no proxy), headless,
all DNS mapped to 127.0.0.1, background networking disabled. Research probe
extension (isolated, not production). Single run per variant, 10 warm scans of
one canvas-drawn 640x480 image, then 100-scan stability.

| Metric | fp32 | fp16 | int8 |
|---|---|---|---|
| Model load time (ms) | 318.3 | 399.1 | 406.9 |
| Cold total (ms) | 191.1 | 243.4 | 202.7 |
| Cold ONNX inference (ms) | 183.5 | 233.6 | 193.3 |
| Warm median total (ms) | 155.9 | 162.65 | 134.1 |
| Warm p95 total (ms) | 167.8 | 214.3 | 151.7 |
| Warm max total (ms) | 170.7 | 216.4 | 167.0 |
| Warm median ONNX inference (ms) | 151.1 | 157.8 | 130.6 |
| Wide 1280x720 total (ms) | 138.9 | 177.9 | 99.8 |
| Tall 300x500 total (ms) | 159.9 | 176.1 | 158.4 |
| Working set after warm (MB) | 1339.4 | 888.8 | 893.9 |
| Peak process-tree (MB) | 1606.3 | 1011.5 | 929.7 |
| 100-scan errors | 0 | 0 | 0 |
| 100-scan top-label flips | 0 | 0 | 0 |

Notes:
- All three exports load and run 100 repeated scans with 0 errors and 0 flips.
- int8 has the lowest warm median (134.1 ms) and peak memory (929.7 MB).
- fp16 is numerically closest to fp32 but in this WASM test is slower than
  fp32 (162.65 vs 155.9 ms) and shows the highest warm max (216.4 ms).
- fp32 peak memory (1606.3 MB) is higher than the other two; the process count
  differed between runs (24 vs 15 live msedge processes), so this value is
  less stable than the int8/fp16 figures. Treat as indicative only.
- Worker lifecycle and explicit session disposal/cleanup: NOT TESTED (the probe
  caches the session; no release path was exercised).

## 6. Preprocessing parity

- Official preprocessing (letterbox, bicubic, pad 128, (byte/255-0.5)/0.5,
  tile if aspect > 2.5) was implemented in Python and matched the metadata JSON.
- Proposed browser preprocessing (canvas letterbox, high smoothing, same pad and
  scale) was implemented in the research probe. A direct numerical
  Python-vs-browser comparison on identical bytes was NOT performed; differences
  between PIL bicubic and the canvas resampler are expected to be small but are
  not quantified here. Status: PARTIALLY VERIFIED.
- Tiling path (aspect ratio > 2.5): NOT TESTED in either Python or browser.
- Determinism: fp32 output is byte-identical across repeated runs on the same
  input (Python: identical to 6 decimals; Edge: 0 flips over 100 scans).
- FP32 vs INT8 numerical difference (Python, 5 synthetic images, letterbox):
  max absolute per-label difference up to 0.044 (max 0.0440556 on a 32x32
  image). FP32 vs FP16 difference: below 1.3e-4 on the same set.
- FP32 vs INT8 across the 120-image benign set: max absolute difference
  0.3304 (on one image, suggestive/photo band). Typical differences are
  smaller but non-trivial.

## 7. Harmless-fixture results (benign-only preliminary evaluation)

Method: 120 harmless synthetic drawings generated by
`tools/eval/make_synthetic.py` (seed 20261216), all expected safe. Letterbox
preprocessing. Python onnxruntime CPU. 3 repeated runs per image for
stability. No explicit material used. Publisher thresholds used as external
reference only, clearly labelled as publisher-reported.

- Stability (fp32, 3 runs): 0 images with differing probabilities (identical
  to 6 decimals). Status: VERIFIED.
- Max per-label scores across the benign set (fp32): sexual/explicit 0.8713,
  violence/gore 0.0927, sexual/suggestive 0.6882, medium/photo 0.8953.
- Images with any label > 0.5: 27/120 (fp32), 26/120 (int8).
- Images triggering the publisher nsfw_rule at publisher thresholds:
  18/120 (fp32), 16/120 (int8).
- Highest-scoring benign cases were skin-tone abstract, shapes/geometry, and
  aspect-variant groups; gradients, text/UI, and noise groups scored low.
- Max absolute FP32 vs INT8 difference on the benign set: 0.3304.

Publisher-reported reference (not verified by us): clean AI-generated image
false-alarm rate 0.745% on 4,427 images (9 generators); HAM10000 skin-lesion
false-alarm rate 6.50% (misses 3.0% limit); skin-tone gap 1.530% (passes 2.0%
limit); missed-NSFW gap 6.45% (misses 2.0% limit). Publisher reports
explicit-photo recall 92.1% and explicit-drawing recall 56.7% at 1% FPR.

Recall, precision, true positives, false negatives, and false-negative rates
were NOT MEASURED (no governed explicit dataset used). Status: NOT MEASURED.

## 8. Architecture integration assessment

- Output fit: the 4 calibrated probabilities (sexual/explicit, violence/gore,
  sexual/suggestive, medium/photo) fit the provider-adapter pattern. A new
  model-specific adapter is required; shared policy must not parse model output.
- Required adapter: validate shape [batch,4], finiteness, range [0,1]; no
  threshold applied in the adapter. Map labels to normalised result.
- Required preprocessing changes: replace direct resize with letterbox (bicubic,
  pad 128, scale (byte/255-0.5)/0.5) plus optional tiling for aspect > 2.5.
- Required output mapping: multi-label. The publisher nsfw_rule
  (max over sexual/explicit, style switch on medium/photo with cut 0.5) is
  publisher-provided and not approved by us.
- Memory implications: int8 peak ~930 MB in Edge process tree (includes
  browser overhead); fp32 ~1.6 GB peak. Incremental model memory not
  separately isolated in this run. Larger than the Owen XS / NudeNet paths
  (~985 / 1063 MB peak).
- Four output targets: appropriate for our product in principle (explicit,
  gore, suggestive, photo style). Open product questions: whether
  violence/gore is in scope (product currently targets adult content), and
  whether the suggestive band is used. Product thresholds must not be modified
  by this experiment.
- Shared policy layer: existing block/blur behaviour (whole-element blur) can
  remain unchanged. A new evidence mapping is needed; NudeNet thresholds must
  not be reused. Memory records need versioning (`model_id`, `model_sha256`,
  `policy_version`); old records ignored and rescanned.
- Integration risk: preview release; missed ship gates; fair-use training data;
  quantization drift up to 0.33 on benign images.

## 9. Comparison with previous baselines

Hardware, Edge version, ORT version, and measurement script differ in details
from the earlier Owen XS / NudeNet benchmark. Direct comparison is
informational only and flagged.

| Metric (warm median total, ms) | NudeNet 320n | Owen XS | NotSoSafety fp32 | NotSoSafety int8 |
|---|---|---|---|---|
| Warm median total | 120.6 | 93.7 | 155.9 | 134.1 |
| Warm max total | (not in this run) | (not in this run) | 170.7 | 167.0 |
| Peak process-tree (MB) | 1063.1 | 985.2 | 1606.3 | 929.7 |
| Model load (ms) | 378.2 | 395.5 | 318.3 | 406.9 |
| Input size | 320x320 | 224x224 | 256x256 | 256x256 |

Caveats: different input dimensions, preprocessing (detector vs classifier;
letterbox vs direct resize), and model types. Owen XS and NudeNet numbers come
from `owen_benchmark_report.json` (5 runs, alternating order, same machine).
NotSoSafety numbers come from this experiment (1 run per variant, 10 warm
scans). Not directly comparable. Status: PARTIALLY VERIFIED.

## 10. Limitations

- Single run per variant (no 5-run alternating repetitions); no statistical
  summary across runs.
- One synthetic 640x480 picture for latency; real page image sizes not tested.
- WebGPU not tested (CPU/WASM only).
- Tiling path (aspect > 2.5) not tested.
- Browser-vs-Python preprocessing numerical parity not quantified.
- Worker disposal/cleanup not tested.
- Harmless-fixture evaluation run in Python only, not in the browser.
- Recall, precision, TP, FN, FNR not measured.
- Publisher metrics are publisher-reported, not verified by us.
- Legal status unresolved.

## 11. Recommendation

NotSoSafety Vision Nano is technically feasible in our current Edge/ONNX
Runtime Web setup: all three exports (fp32, fp16, int8) load and run 100
repeated scans with 0 errors and 0 flips. It is the smallest candidate
(5.5 MB int8) with opset-18 exports and documented preprocessing. However:

- Warm latency (134-156 ms) is slower than Owen XS (93.7 ms) and NudeNet
  (120.6 ms) on this machine.
- int8 quantization drifts from fp32 by up to 0.33 on benign images.
- It is a v0.9 preview that misses two ship gates (HAM10000 skin lesions,
  light-skin missed-NSFW gap).
- Training data relies on fair use (e621, Danbooru) and generators with no
  declared licence.
- Four output targets require new adapter and policy work; violence/gore
  scope is an open product question.

Recommendation: advance only to a further controlled research stage if the
project owner wants a multi-label explicit/gore/suggestive classifier. Before
that: complete preprocessing parity (including tiling), run WebGPU, run
5-run alternating benchmarks, and complete legal review. Owen XS remains the
stronger technical candidate on measured evidence. Do not adopt for production
on the strength of loading alone.

## 12. Final decision report

1. Can it run inside Edge using our current ONNX Runtime Web setup?
   **Yes.** All three exports (fp32, fp16, int8) load and run in Edge 159
   WASM with 0 errors over 100 scans. (VERIFIED)

2. Is its warm latency acceptable?
   **Partially.** int8 median 134.1 ms, fp32 155.9 ms (640x480, one
   machine). Slower than Owen XS (93.7 ms) and NudeNet (120.6 ms). No
   approved latency threshold exists, so acceptability is UNRESOLVED.
   (PARTIALLY VERIFIED)

3. Is its memory footprint acceptable?
   **Partially.** int8 peak ~930 MB, fp32 ~1.6 GB (includes browser
   overhead; fp32 figure unstable across runs). Comparable to or larger than
   Owen/baseline. (PARTIALLY VERIFIED)

4. Is its preprocessing reproducible?
   **Partially.** Official spec documented and implemented in Python; fp32
   deterministic; fp16 within 1.3e-4; int8 drifts up to 0.33. Browser-vs-Python
   numerical parity and tiling path NOT TESTED. (PARTIALLY VERIFIED)

5. Does its output fit our provider architecture?
   **Yes, with a new adapter.** 4 calibrated probabilities fit the adapter
   pattern; multi-label policy and versioned memory records required. Shared
   policy and whole-element blur can remain unchanged. (PARTIALLY VERIFIED)

6. What are its biggest detection limitations?
   Preview v0.9; misses HAM10000 skin-lesion gate (6.50% vs 3.0% limit) and
   light-skin missed-NSFW gap (6.45% vs 2.0%); explicit-drawing recall 56.7%
   at 1% FPR; violence/gore AP 0.658 (weakest target); only 4 targets (no
   hate symbols, weapons, drugs, self-harm); publisher metrics unverified.
   (VERIFIED as publisher-reported / PARTIALLY VERIFIED)

7. Is it worth advancing to a future controlled integration stage?
   **Conditionally.** Browser feasibility and size are favourable, but latency,
   quantization drift, preview status, missed gates, and unresolved training-data
   rights block any production recommendation. Advance only after legal review,
   preprocessing parity, and a 5-run benchmark. (PARTIALLY VERIFIED)

## Classification summary

- VERIFIED: model loads in Edge WASM (all 3 exports); 100-scan stability with
  0 errors and 0 flips; input/output contract; opset 18; standard ONNX ops;
  fp32 determinism; licence/NOTICE file presence; harmless-fixture fp32
  stability.
- PARTIALLY VERIFIED: warm latency; memory; preprocessing (Python path);
  output fit; architecture assessment; baseline comparison.
- NOT TESTED: tiling path; browser-vs-Python preprocessing numerical parity;
  WebGPU; worker disposal/cleanup; browser harmless-fixture run; Chrome/Firefox.
- NOT MEASURED: recall, precision, TP, FN, FNR; approved thresholds; legal
  status.
- UNRESOLVED: legal clearance; whether latency/memory are acceptable against
  (nonexistent) approved thresholds; whether violence/gore is in product scope.
