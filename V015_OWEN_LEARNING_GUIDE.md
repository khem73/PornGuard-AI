# v0.15 Owen XS Qualification — Beginner Learning Guide

Date: 16 December 2026 (section 12 added 17 December 2026)
Status: **LEARNING GUIDE — research only. No production behaviour changed.**
Everything here was measured on this computer with Microsoft Edge
159.0.4402.55 unless it is clearly marked as uncertain.

This guide explains the words and ideas behind the Owen XS qualification
phase. It is written for a beginner coder. Read one section at a time.

---

## 1. What problem is being investigated in this phase

The earlier phase found that Owen XS is a promising candidate. It also found
uncertainties. This phase asks:

1. Do we understand exactly what the Owen XS ONNX file takes and returns?
2. Can we reject malformed output safely?
3. What did the reported 947.8 MB memory number really mean?
4. Is Owen XS faster or slower than frozen v0.14.1 when both are measured by
   the **same script**?
5. Is output stable on harmless synthetic images of different sizes/shapes?
6. What licence and training-data questions remain?
7. What would a future safe integration need?

None of this approves a production change. Owen XS stays
`LICENSING REVIEW REQUIRED`. No threshold is chosen. No production file,
model, manifest or ZIP is changed.

---

## 2. Output contract and scoring adapter

### 2.1 What problem is being investigated

If a model receives the wrong input or its output is misread, the program can
give wrong answers with no error. We must verify the real model contract and
make the adapter reject bad data.

### 2.2 Programming concepts

- **ONNX:** an open file format for a trained maths model. It stores operations
  and weights.
- **Tensor:** an array of numbers with a shape. A picture tensor often has
  shape `[batch, channels, height, width]` (NCHW).
- **RGB vs BGR:** the order of colour channels. Owen expects RGB.
- **Normalisation:** scaling pixel values to the expected range. For Owen,
  scaling (mean/std) is inside the ONNX graph, so we pass 0..255 pixels.
- **Logits vs probabilities:** logits are raw scores. Softmax turns logits into
  probabilities from 0 to 1 that sum to 1. Owen's graph already contains
  Softmax.
- **Contract validation:** checks on input and output. Invalid values raise an
  error; they never become 0 or "safe".
- **Adapter:** a small model-specific layer that hides model details from the
  rest of the program. It returns a normalised result that policy code can
  use.

### 2.3 Verified contract

| Item | Verified value |
| --- | --- |
| Input | name `image`, float32, `[batch, 3, 224, 224]`, RGB, 0..255 |
| Input resize | direct 224x224, bilinear intent in the pinned ONNX usage |
| Normalisation | inside the ONNX graph |
| Output | name `probabilities`, float32, `[batch, 3]`, real shape `[1, 3]` |
| Output kind | probabilities, not logits; Softmax node exists in graph |
| Sum | 1.0 on every deterministic probe |
| Class order | index 0 = NSFL (gore), 1 = NSFW (adult/suggestive), 2 = SFW |
| Class order source | pinned `config.json` and pinned README; ONNX metadata is empty |

Probe rules: accept a tiny float32 range overshoot up to `1e-4`, require sum
within `1e-3` of 1, clip tiny overshoot and re-normalise. Anything bigger
raises an error.

Score conversion proposal:

```text
risk_scores.nsfw        = P(NSFW)
risk_scores.nsfl        = P(NSFL)
risk_scores.nsfw_or_nsfl = P(NSFW) + P(NSFL)
top_label               = highest probability (ties keep NSFL, NSFW, SFW order)
```

The adapter does not create NudeNet `class`/`score`/`box` fields and does not
apply thresholds.

### 2.4 How the code works

- `tools/model_research/validate_owen_outputs.py` loads the real ONNX file,
  reads metadata, counts graph operators with a small protobuf reader, runs
  harmless probes and validates each output. It wrote
  `owen_output_validation_report.json` (18 checks PASS).
- `tools/model_research/owen_scoring.py` is the Python reference adapter.
- `tools/model_research/qual_harness/owen_scoring.js` is the JavaScript copy
  used in Edge.
- Both validate shape, missing outputs, unexpected outputs, types, NaN,
  Infinity, range, sum, labels, score fields and result fields.

### 2.5 How the tests work

- `bun tools/model_research/owen_scoring_test.mjs`: 54 checks PASS.
- `python tools/model_research/owen_tests.py`: tests the same cases in Python
  plus report, isolation and frozen-release checks.
- Deterministic probes include black, white, red, green, blue, grey and seeded
  random tensors.

### 2.6 What remains uncertain

No real-world accuracy is measured. The pinned `config.json` training settings
(bicubic, centre crop 0.95) differ from the pinned README ONNX usage (direct
resize, bilinear intent). A future integration must pick and test one exact
preprocessing path. Class names are not inside the ONNX metadata; they come
from pinned documentation, so the fixed order must stay tested. Edge failure
injection with a deliberately corrupted model was not run; malformed-output
handling is proven in unit tests.

---

## 3. Memory profile

### 3.1 What problem is being investigated

The earlier report said "peak memory 947.8 MB". Is that the model? No. We
measured total Edge memory and incremental memory separately.

### 3.2 Programming concepts

- **Process:** a running program with its own memory. Edge uses several
  `msedge` processes.
- **Working set:** physical memory pages assigned to a process. Shared pages
  can be counted more than once when summed across processes.
- **Private bytes:** private committed memory of a process.
- **Peak working set:** the highest level a process reached. Summing
  per-process peaks gives a whole-browser high-water mark, not model size.
- **Incremental memory:** difference between after model load and before model
  load. It is a better clue for added model cost, though it still includes
  browser noise.
- **JS heap:** JavaScript objects memory, read with CDP
  `Runtime.getHeapUsage`.
- **WASM memory:** memory used by WebAssembly. It lives inside the renderer
  process and is not a separate browser API counter.

### 3.3 How the measurement works

`owen_memory_profile.py` starts a new Edge process/profile per repetition and
measures these stages: Edge only, page open with no model, after model load,
after first inference, after 5 rounds of 40 scans, after
`InferenceSession.release()` before and after forced GC, and after closing the
probe page. It sums working set, private bytes and per-process peak for the
`msedge` tree and records JS heap for the probe page.

### 3.4 Measured result (median of 3 runs)

| Stage | Working set | Private bytes | JS heap |
| --- | ---: | ---: | ---: |
| Edge only (no extension/model) | 788.2 MB | 408.5 MB | not measured |
| Page open, no model | 805.9 MB | 441.1 MB | 0.60 MB |
| Model loaded | 916.2 MB | 551.8 MB | 2.43 MB |
| After first inference | 972.2 MB | 579.0 MB | 2.77 MB |
| After 200 scans | 762.4 MB | 427.5 MB | 2.70 MB |

Incremental after model load: **+110.3 MB working set / +110.7 MB private**.
After first inference: **+166.5 MB working set** above page-before-load.
Across 5 rounds (200 scans), JS heap stayed about 2.6–2.8 MB (+0.2 MB first to
last round). Working set/private fell in later rounds because the Edge process
count fell from 15–16 to 12 (helper processes exited); that is not the model
shrinking. `InferenceSession.release()` is supported and was called. Model
input tensor estimate is 0.574 MB and canvas RGBA buffer estimate is
0.191 MB; neither is separately measurable from the renderer.

### 3.5 What changed in the research code

Added `qual_harness/`, `qual_common.py`, `owen_memory_profile.py` and the
aggregate report `owen_memory_profile_report.json`. No production file
changed.

### 3.6 What remains uncertain

Short run only (200 scans × 3). No multi-hour leak test or browser restart
test. Process-tree sums include browser, GPU and renderer overhead. WASM
linear memory cannot be isolated with standard browser APIs. Forced GC is not
available in a normal user browser. One machine and Edge version only.

---

## 4. Comparable benchmark

### 4.1 What problem is being investigated

Previously Owen XS was compared with an archived baseline measured by another
probe script. That was approximate. This phase measures both models with one
script, alternating order, at least five repetitions, and separates model
loading from inference.

### 4.2 Programming concepts

- **Cold model load:** fetch local extension model bytes + create ONNX
  session, before any inference. Not the same as inference!
- **First inference:** first classification after loading: decode +
  preprocess + ONNX run + postprocess.
- **Warm scan:** classification with the session already loaded.
- **Median:** middle sorted value; robust to one fast/slow run.
- **p95:** nearest-rank 95th percentile over 25 measured warm scans per run;
  report uses median of the five run p95 values.
- **Alternating order:** repetition 1 baseline→Owen, repetition 2 Owen→
  baseline, and so on to reduce drift.
- **Parity check:** the temporary baseline adapter is compared with production
  `classifyImage()` output on the same picture; all 5 passed.

### 4.3 How the measurement works

`owen_benchmark.py` puts the frozen v0.14.1 JS/model (extracted from the
verified ZIP) and Owen ONNX in one temporary research extension outside the
repo. A temporary copy of `offscreen.js` gets two extra exports for timing;
production files are untouched. Each model gets a fresh Edge process/profile
per repetition, 5 discarded warm-up scans and 25 measured 640x480 harmless
synthetic classifications. Same generator/seed as `perf_probe.js`.

### 4.4 Measured result (median of 5 alternating repetitions)

| Metric | v0.14.1 | Owen XS | Owen / baseline |
| --- | ---: | ---: | ---: |
| Cold model load | 378.2 ms | 395.5 ms | 1.046× |
| First inference total | 181.7 ms | 136.1 ms | 0.749× |
| First inference ONNX portion | 172.8 ms | 128.9 ms | 0.746× |
| Warm median total | 120.6 ms | 93.7 ms | 0.777× |
| Warm p95 total | 144.8 ms | 108.0 ms | 0.746× |
| Warm max total | 160.2 ms | 108.9 ms | 0.680× |
| Peak total process-tree memory | 1063.1 MB | 985.2 MB | 0.927× |
| Incremental model working set | 103.3 MB | 108.4 MB | 1.049× |
| Incremental model private bytes | 106.4 MB | 108.1 MB | 1.016× |
| Errors (all 5 runs) | 0 | 0 | — |
| Output consistent within/across runs | Yes | Yes | — |

Owen load breakdown: local fetch ~24.7 ms, session create ~370.2 ms. First
outputs: baseline verdict `safe`; Owen top label `SFW`, identical probabilities
across all 5 fresh runs (max difference 0.0).

**Why the old ratio changed:** archived M4 baseline was 2156.3 ms cold and
279.1 ms warm. This same-script run got 378.2 ms load + 181.7 ms first
inference and 120.6 ms warm median. The old cross-probe comparison was
approximate. The new ratios are information only and **not a product speedup
claim**.

### 4.5 What changed in the research code

Added `qual_harness/owen_scoring.js`, `qual_probe.js`, `baseline_adapter.js`,
manifest/no-permission probe page, `qual_common.py`, `owen_benchmark.py` and
`owen_benchmark_report.json`. Temporary extension lives outside repo and is
deleted after the run.

### 4.6 What remains uncertain

Research probe page, not production offscreen message path. Single machine,
single Edge version, one-thread WASM, no WebGPU, one synthetic picture. Real
feeds/video/Chrome/WebGPU are NOT TESTED. Precision/recall are NOT MEASURED.
No approved performance acceptance rule exists for a new model.

---

## 5. Stable output on harmless fixtures

### 5.1 What problem is being investigated

Does Owen give valid, repeatable output on images of different sizes, shapes,
noise, gradients, abstract shapes and uniform backgrounds? Only harmless
synthetic drawings are used; recall cannot be measured.

### 5.2 Programming concepts

- **Fixture:** a test image generated by code with a known expected label
  (`safe`).
- **Running multiple variants:** same item classified 3 times; stable means
  identical probabilities rounded to 6 decimals.
- **False positive / FPR:** harmless item flagged at a threshold, divided by
  harmless items. Only meaningful with a stated threshold.
- **Illustrative threshold:** summary value only; not approved product setting.
- **Wilson 95% interval:** uncertainty range for a rate from a small sample.
- **Repeated inference:** 100 scans in one process to find errors, label flips
  or drift.

### 5.3 How the tests work

`owen_stability.py` generates the existing 120 fixtures
(`tools/eval/make_synthetic.py` v1, seed 20261216) plus 48 new harmless
fixtures (`make_owen_fixtures.py` v1, seed 20261216) in a temporary folder
outside the repo. New groups cover uniform backgrounds, gradients/abstract
shapes, noise textures and extra aspect/size cases. All 168 are scored 3 times
in real Edge. Then a fresh Edge process does 1 warm-up + 100 measured scans.
The temp fixture folder is deleted after the run. Report is aggregate only.

### 5.4 Measured result

- 168/168 fixtures valid, 0 errors; 168/168 stable across 3 runs; max
  probability drift 0.0; probability sums 1.0.
- Repeated inference: 100/100 scans, 0 errors, 0 top-label flips, all outputs
  identical, warm median total 107.5 ms, p95 113.2 ms, max 118.4 ms.
- P(NSFW) median 0.0574, p90 0.1356, max 0.7505; 2 items ≥ 0.5.
- Combined P(NSFW)+P(NSFL) median 0.0917, p90 0.1740, max 0.7868; 3 items ≥ 0.5.
- Illustrative threshold 0.5 P(NSFW): 2/168 FP = 1.19%; combined: 3/168 =
  1.79%. At 0.3: 2.98% / 4.76%. At 0.2: 5.95% / 7.74%. These thresholds are
  illustrative only; no threshold was tuned or approved.
- False positives at 0.5 were in `shapes_geometry` (1/20) and
  `skin_tone_abstract` (1/16); all other groups had 0 P(NSFW) false positives
  at 0.5. Slices under 20 items are small and carry no claim.
- By shape at 0.5: square 1/60 (1.67%), tall 1/46 (2.17%), wide 0/62 (0%).
- By size at 0.5: small 0/15, medium 2/122 (1.64%), large 0/31.

### 5.5 What changed in the research code

Added `make_owen_fixtures.py`, `owen_stability.py` and
`owen_stability_report.json`. No production file changed; Track A generator
is unchanged.

### 5.6 What remains uncertain

Precision, recall, TP, FN and FNR are **NOT MEASURED** (no positive class).
Synthetic drawings are not real photos or real feeds. 168 items is a small
sample. Long-session behaviour, real video, Chrome, WebGPU and store install
are NOT TESTED. Thresholds are not calibrated.

---

## 6. Licence and provenance review

### 6.1 What problem is being investigated

Can a free, ad-supported Edge extension redistribute Owen XS? We must separate
weight licence, base licence, ONNX export, runtime dependency and training data.

### 6.2 Programming/evidence concepts

- **Provenance:** history and origin of a file/model.
- **Pinned revision:** fixed commit hash so the tested artifact cannot change
  silently.
- **SHA-256:** byte fingerprint.
- **MIT licence:** allows use, modification and commercial redistribution with
  the copyright and permission notice.
- **Apache-2.0:** allows commercial use with notices, licence text, change
  statements and patent terms.
- **Training-data rights:** permission to use the pictures used to train the
  model. A weight licence does not prove this.

### 6.3 Verified facts

- Weight licence: MIT, `Copyright (c) 2026 Owen Elliott`, real `LICENSE` file at
  pinned revision; pinned README states MIT for fine-tuned weights.
- Base: `timm/swiftformer_xs.dist_in1k`, SwiftFormer/timm Apache-2.0;
  `LICENSE-APACHE-SwiftFormer` included; original SwiftFormer GitHub LICENSE is
  Apache-2.0; timm LICENSE Apache-2.0.
- ONNX export: same repository revision and MIT LICENSE; no separate export
  licence file; pinned repo tree stores `onnx/image-safety-classifier-xs.onnx`
  (README example names root file; tested file hash matches catalog).
- Runtime: ONNX Runtime Web 1.31.1 MIT, already vendored.
- Training data: about 320,000 web-scraped images, proprietary, not released;
  no source list, consent record or dataset card; NSFW/SFW labels checked with
  Marqo/nsfw-image-detection-384 and manual review; NSFL under-represented.
  **Rights unresolved.**

### 6.4 What changed in the research code

No production change. Added licence checks in `owen_tests.py` that keep status
`LICENSING REVIEW REQUIRED`, training rights `UNRESOLVED`, commercial text
`NOT CLEARED`, recommendation `NO-GO` for production now, and MIT copyright.
No external request sent; no paid licence bought; earlier clarification drafts
remain DRAFT / NOT SENT.

### 6.5 What remains uncertain

Training-data rights need qualified legal review. Scraped images may include
real people, copyrighted material or sensitive content. The ONNX artifact's
coverage by the repository MIT licence has no separate export grant. Notices
must be prepared and checked in any future package. Commercial redistribution
is **NOT CLEARED**. Silence is not permission.

---

## 7. Integration readiness

### 7.1 What problem is being investigated

How could Owen XS connect later without forcing its output into NudeNet's
detector schema and without breaking fail-safe behaviour?

### 7.2 Programming concepts

- **Separate layers:** model adapter → normalised result → shared policy →
  browser response. Each layer has one job.
- **Fail closed:** invalid score is an error, never 0/safe.
- **Versioned memory:** store model id and policy version so old records are
  ignored/rescanned, not misread.
- **Calibration:** choosing thresholds on an approved governed dataset; not
  copying NudeNet numbers.
- **Whole-element blur:** current `content.js` blurs the whole `<img>`/`<video>`
  element; boxes are only used inside `engine.js` for scoring. A classifier
  does not require changing blur from region to whole-image, because the
  product already blurs whole elements.

### 7.3 Proposed design summary

- Adapter returns normalised probabilities/risk scores and validates output.
- Policy handles sensitivity and verdict, keeps invalid-score error, adds
  model/policy version checks. Thresholds must be calibrated and approved.
- Memory record adds `model_id`, `model_sha256`, `policy_version`; old NudeNet
  records are ignored and rescanned.
- Error/retry handling stays fail-closed; missing model or invalid output
  returns error, never safe.
- Whole-element blur stays; product must decide NSFL/gore handling and whether
  a suggestive band exists (Owen has no suggestive class).
- Package estimate: +0.99 MB model file (about +0.94 MiB ZIP arithmetic
  estimate). No new ZIP built.

### 7.4 What changed in the research code

Research-only adapter prototypes (`owen_scoring.py`,
`qual_harness/owen_scoring.js`) and design document
`V015_OWEN_INTEGRATION_READINESS.md`. No production integration code.

### 7.5 What remains uncertain

Production integration is not implemented or tested. Thresholds are not
calibrated. Real-world accuracy is NOT MEASURED. Product decisions on NSFL,
suggestive band and wording are open. Legal gate is not passed. Long-session
memory behaviour is not proven.

---

## 8. How to run the tests and reports

From `guardian/`:

```bash
# Validate the exact ONNX file and write the output report.
python tools/model_research/validate_owen_outputs.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_owen_qualification_weights"

# JavaScript adapter tests.
bun tools/model_research/owen_scoring_test.mjs

# Python qualification tests (include reports, isolation, frozen release).
python tools/model_research/owen_tests.py

# Earlier research tests (must also stay green).
python tools/model_research/tests.py
```

Long Edge scripts (run one at a time; they use real Edge):

```bash
python tools/model_research/owen_memory_profile.py --weights-dir "<temp-weights>"
python tools/model_research/owen_benchmark.py --weights-dir "<temp-weights>"
python tools/model_research/owen_stability.py --weights-dir "<temp-weights>"
```

Weights must stay in a temporary folder outside the repository. Never commit
ONNX files, images or fixtures to Git. Reports are aggregate-only.

---

## 9. Small glossary

| Word | Simple meaning |
| --- | --- |
| ONNX | Open file format for a trained model. |
| Tensor | Multi-dimensional array of numbers. |
| NCHW | Batch, channels, height, width order. |
| Probability | Number 0..1; class probabilities sum to 1. |
| Logit | Raw score before softmax. |
| Softmax | Formula that turns logits into probabilities. |
| Classifier | Gives whole-image class scores; no boxes. |
| Object detector | Gives class scores and bounding boxes. |
| Adapter | Small model-specific layer that validates and normalises output. |
| Contract | Agreed input/output shape and rules. |
| Working set | Physical memory pages of a process. |
| Private bytes | Private committed memory of a process. |
| Incremental memory | Difference between two memory measurements. |
| JS heap | Memory for JavaScript objects. |
| WASM | WebAssembly; fast compiled code in the browser. |
| Cold load | Loading model file and creating ONNX session. |
| First inference | First classification after load. |
| Warm scan | Classification with session already loaded. |
| Median | Middle sorted value. |
| p95 | Value near the slow end of a distribution. |
| FPR | False-positive rate on harmless items. |
| Wilson interval | Uncertainty range for a rate. |
| Precision / recall | Positive-class quality measures; NOT MEASURED here. |
| Provenance | Origin and history of a file or model. |
| MIT / Apache-2.0 | Permissive software licences with notice conditions. |
| `LICENSING REVIEW REQUIRED` | Not cleared for distribution; qualified review needed. |
| Schema version | Number in a saved record that tells the reader which record shape it has. |
| Evidence mapping | Turning validated model scores into labelled evidence for policy, without a final decision. |
| Policy separation | Keeping model maths and validation apart from product rules and thresholds. |
| Redistribution rights | Permission to give copies of a model file to users. Training-data rights are separate. |
| Browser compatibility | Whether the model runs correctly in the target browser and runtime. |
| Maintenance | The work needed to keep the model, policy, notices and tests correct over time. |

---

## 10. Final status in one paragraph

The Owen XS contract, output validation, memory profile, same-script
benchmark, harmless-fixture stability, licensing resolution, policy-evidence
mapping and integration design are documented and tested in research code. No
production file, threshold, model, manifest or ZIP changed. Precision,
recall, TP, FN and FNR are NOT MEASURED. Real feeds, video, Chrome, WebGPU and
store install are NOT TESTED. Owen XS remains **LICENSING REVIEW REQUIRED**
because training-data rights are unresolved. Stop for project-owner review
before any integration.

---

## 11. Core concept refresher with small examples

This section explains each term in simple English. For every concept it says
what the term means, why PornGuard AI needs it, where it appears in the
project and what can go wrong.

### 11.1 Classifier versus object detector

- **What it means:** A classifier gives one label and score for the whole
  picture. An object detector finds each object with a box and a label.
- **Why PornGuard AI needs it:** NudeNet is a detector. Owen XS is a
  classifier. They do not return the same kind of answer.
- **Where it appears:** `engine.js` decodes NudeNet boxes. `owen_scoring.py`
  reads Owen's three whole-image scores `[NSFL, NSFW, SFW]`.
- **What can go wrong:** Treating three class scores as if they were body-part
  boxes, or copying detector thresholds to a classifier, gives wrong policy.

```text
NudeNet detector: boxes + 18 labels, for example [1, 22, 2100] raw
Owen XS classifier: one row, three scores, for example [1, 3]
```

### 11.2 Tensor shapes

- **What it means:** A tensor is a grid of numbers. Its shape says how many
  values are in each direction.
- **Why PornGuard AI needs it:** The model rejects or misreads a picture if
  the tensor shape is wrong.
- **Where it appears:** `CONTRACTS` in `models.py`; input `[1, 3, 224, 224]`,
  output `[1, 3]` in `owen_scoring.py`.
- **What can go wrong:** Sending `[1, 224, 224, 3]` instead of `[1, 3, 224, 224]`
  gives wrong results or a runtime error.

```python
batch = 1
channels = 3
height = width = 224
print(batch * channels * height * width)  # 150528 float values
```

### 11.3 NCHW layout

- **What it means:** NCHW order is `[batch, channels, height, width]`.
- **Why PornGuard AI needs it:** ONNX Runtime expects the input in this
  order for Owen XS.
- **Where it appears:** `models.py` `CONTRACTS['owen-xs']['input_layout']` is
  `NCHW`; canvas pixel data is rearranged to planar channels.
- **What can go wrong:** Swapping height/width or mixing pixels and channels
  can scramble the image without any error.

```python
# One pixel has RGB values [r, g, b]. NCHW stores all red values,
# then all green values, then all blue values.
```

### 11.4 RGB image data

- **What it means:** RGB means red is channel 0, green is channel 1 and blue
  is channel 2.
- **Why PornGuard AI needs it:** Owen XS expects RGB. NudeNet's frozen code
  uses BGR convention.
- **Where it appears:** `owen_scoring.py` input contract; test red picture
  checks channel 0 is 255 and channels 1 and 2 are 0.
- **What can go wrong:** Passing BGR swaps red and blue and changes scores
  with no error.

```python
red_pixel = (255, 0, 0)  # R=255, G=0, B=0 in RGB
```

### 11.5 Float32

- **What it means:** Float32 is a 32-bit number that can hold decimals.
- **Why PornGuard AI needs it:** The ONNX graph expects `tensor(float)`
  (float32) input and returns float32 output.
- **Where it appears:** `models.py` validates `tensor.dtype == np.float32`;
  browser code creates `Float32Array`.
- **What can go wrong:** Sending 8-bit integers or float64 causes a contract
  error or bad numbers if converted incorrectly.

```python
import numpy as np
pixels = np.array([0, 128, 255], dtype=np.float32)
```

### 11.6 Normalisation

- **What it means:** Scaling or shifting input values to the range the model
  expects. For Owen XS, normalisation is already inside the ONNX graph, so
  pixels stay 0..255.
- **Why PornGuard AI needs it:** Double-scaling or using the wrong mean and
  standard deviation gives the model wrong inputs.
- **Where it appears:** `models.py` contract says Owen range `[0, 255]` and
  normalisation is inside the graph; pin README confirms it.
- **What can go wrong:** Applying ImageNet mean/std in JavaScript before Owen
  would normalise twice and produce poor scores.

```text
Owen XS:  pixel 0..255 -> ONNX graph normalisation -> model
Bad:      pixel 0..255 -> extra manual normalisation -> wrong input
```

### 11.7 Logits versus Softmax probabilities

- **What it means:** Logits are raw unrestricted scores. Softmax turns them
  into positive numbers that sum to 1. Softmax values are valid probabilities
  in form, but they are not automatically calibrated real-world probabilities.
- **Why PornGuard AI needs it:** Owen's graph already contains Softmax, so the
  adapter must expect probabilities, not apply Softmax again.
- **Where it appears:** `validate_owen_outputs.py` found 1 Softmax node;
  `owen_scoring.py` validates the `probabilities` output and checks sum 1.
- **What can go wrong:** Applying Softmax twice makes values too flat. Reading
  logits as probabilities can make range/sum checks fail or hide wrong output.

```python
import math
logits = [2.0, 1.0, 0.0]
exp = [math.exp(x) for x in logits]
probs = [e / sum(exp) for e in exp]
print([round(p, 3) for p in probs])  # [0.665, 0.245, 0.09]
```

### 11.8 Class ordering

- **What it means:** The position of each class in the output row is fixed:
  index 0 NSFL (gore), index 1 NSFW (adult/suggestive), index 2 SFW (other).
- **Why PornGuard AI needs it:** Reading index 0 as SFW would reverse safety
  meaning and cause real harm.
- **Where it appears:** `OWEN_LABELS = ("NSFL", "NSFW", "SFW")` in
  `owen_scoring.py`; fixed order in `owen_policy_mapping.py`; pinned config
  and README are the source because ONNX metadata is empty.
- **What can go wrong:** Guessing order or reordering outputs silently maps
  gore to adult content or safe content.

```python
labels = ["NSFL", "NSFW", "SFW"]
scores = [0.10, 0.80, 0.10]
for label, score in zip(labels, scores):
    print(label, score)
```

### 11.9 Model-output validation

- **What it means:** Checking shape, type, range, sum and required fields
  before policy uses a score. Bad data raises an error.
- **Why PornGuard AI needs it:** A broken model output must never look like a
  clean picture or zero risk.
- **Where it appears:** `owen_scoring.py` and `qual_harness/owen_scoring.js`;
  errors like `wrong_shape`, `non_finite`, `out_of_range`, `invalid_sum`.
- **What can go wrong:** Clamping missing/NaN values to 0 turns an error into
  `safe`. An invalid shape can cause silent garbage or a crash later.

```python
def valid_probabilities(values):
    if values is None or len(values) != 3:
        raise ValueError("invalid_probabilities")
    if any(v < 0 or v > 1 or v != v for v in values):
        raise ValueError("invalid_value")
    if abs(sum(values) - 1.0) > 1e-3:
        raise ValueError("invalid_sum")
    return True
```

### 11.10 Score margin

- **What it means:** The difference between the highest and second-highest
  class scores. A tiny margin is a near tie or exact tie.
- **Why PornGuard AI needs it:** It shows when the model is unsure between two
  classes. It is diagnostic evidence, not a verdict.
- **Where it appears:** `owen_policy_mapping.py` returns `score_margin` and
  `diagnostic_information` with `exact_tie` and `near_tie`.
- **What can go wrong:** Treating a near tie as `explicit` or `safe` by itself
  would make an uncalibrated diagnostic act like a product threshold.

```python
scores = {"NSFL": 0.10, "NSFW": 0.46, "SFW": 0.44}
top_two = sorted(scores.values(), reverse=True)[:2]
margin = round(top_two[0] - top_two[1], 12)  # 0.02
print(margin <= 0.10)  # True: near tie, diagnostic only
```

### 11.11 Model-specific adapters

- **What it means:** A small layer that knows one model's input rules, output
  shape and score conversion, then returns a shared result shape.
- **Why PornGuard AI needs it:** Detector and classifier use different maths.
  Shared policy should not contain model-specific parsing.
- **Where it appears:** `owen_scoring.py` and `qual_harness/owen_scoring.js`;
  `owen_policy_mapping.py` maps validated scores to evidence.
- **What can go wrong:** Mixing model maths into `policy.js` or producing
  NudeNet fields for a classifier creates bugs that are hard to test.

```javascript
// Research adapter entry point (not production):
// makeOwenResult(outputs) -> validated named result with NSFL/NSFW/SFW
```

### 11.12 Policy-evidence separation

- **What it means:** Model layer reports facts and uncertainty. Policy layer
  applies separately approved product rules and thresholds.
- **Why PornGuard AI needs it:** No classifier threshold is approved yet.
  Model evidence must not silently become a block/allow decision.
- **Where it appears:** `owen_policy_mapping.py` returns `status:
  EVIDENCE_ONLY`, `policy_decision.verdict: UNKNOWN`, separate NSFL/NSFW/SFW
  scores, and `UNSUPPORTED_BY_MODEL` for suggestive.
- **What can go wrong:** Turning highest SFW into SAFE or highest NSFW into
  BLOCK before calibration gives false confidence. Collapsing NSFL into NSFW
  hides gore. Invalid results must stay UNKNOWN/ERROR.

```python
# Research mapping result (short example):
# status: EVIDENCE_ONLY
# highest_scoring_class: SFW  -> model prediction, not truth
# policy_decision: {verdict: UNKNOWN, thresholds_approved: False}
```

### 11.13 Memory profiling

- **What it means:** Measuring memory at stages: Edge only, page open, model
  loaded, first inference, repeated scans, dispose. Working set, private bytes
  and JS heap are different numbers.
- **Why PornGuard AI needs it:** A browser uses hundreds of MB before any
  model loads. We must not call total browser memory the model size.
- **Where it appears:** `owen_memory_profile.py`, `qual_common.py`,
  `V015_OWEN_MEMORY_PROFILE.md`; earlier 947.8 MB was whole Edge tree peak,
  not model memory.
- **What can go wrong:** Reporting total process-tree memory as model
  footprint misleads reviewers. Ignoring process-count changes can look like
  a fake memory drop.

```text
Incremental memory = value after model load - value before model load
Still includes renderer/WASM overhead; it is not model bytes alone.
```

### 11.14 Cold and warm benchmarking

- **What it means:** Cold load reads model bytes and creates a session. First
  inference is the first classification. Warm scans reuse the loaded session.
- **Why PornGuard AI needs it:** Users feel first-use delay and repeated-scan
  cost differently. We report them separately with median and p95.
- **Where it appears:** `owen_benchmark.py` and
  `V015_OWEN_BENCHMARK_REPORT.md`; 5 alternating repetitions, 5 warm-ups,
  25 measured warm scans per run.
- **What can go wrong:** Mixing load time with inference time, using one run,
  or comparing different probe scripts produces misleading speed claims.
  Research probe results are not guaranteed production performance.

```text
cold load -> first inference -> 5 warm-up scans (discarded)
-> 25 warm scans (report median, p95, max)
```

### 11.15 What remains uncertain after this guide

Precision, recall, TP, FN and FNR are **NOT MEASURED**. Thresholds are not
calibrated or approved. The near-tie margin 0.10 is diagnostic only. Licensing
remains `LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION`.
No production integration was implemented.

---

## 12. Worked examples: adapter, schema versioning, evidence mapping and policy separation

Date added: 17 December 2026. These examples are research-only. No production
code uses them. Status stays `LICENSING REVIEW REQUIRED — NOT CLEARED FOR
PUBLIC REDISTRIBUTION`.

### 12.1 One picture through the four layers

Use this sample Owen XS output for the fixed class order
`[NSFL, NSFW, SFW]`:

```text
probabilities = [0.10, 0.80, 0.10]
```

**Step 1 — Adapter.** `owen_scoring.py` and `owen_scoring.js` validate the raw
output and convert it to a normalised result:

```text
raw output: {probabilities: shape [1, 3], data [0.10, 0.80, 0.10]}
   |
   v  check: one output, shape [1, 3], finite, 0..1, sum about 1
   |
   v
{
  "model_id": "owen-xs",
  "labels": ["NSFL", "NSFW", "SFW"],
  "probabilities": [0.10, 0.80, 0.10],
  "label_scores": {"NSFL": 0.10, "NSFW": 0.80, "SFW": 0.10},
  "risk_scores": {"nsfw": 0.80, "nsfl": 0.10, "nsfw_or_nsfl": 0.90},
  "top_label": "NSFW",
  "top_probability": 0.80,
  "probability_sum": 1.00
}
```

The adapter does no thresholds, no blur and no `BLOCK` decision. It does not
create NudeNet box or label fields.

Bad inputs give an error, never zero or safe:

```text
[0.10, NaN, 0.90]  -> error non_finite
shape [1, 2]       -> error wrong_shape
[0.50, 0.50]       -> error invalid_probabilities
sum 0.70           -> error invalid_sum
```

**Step 2 — Evidence mapping.** `owen_policy_mapping.py` takes the validated
result and returns evidence only:

```text
status: "EVIDENCE_ONLY"
class_order: ["NSFL", "NSFW", "SFW"]
class_scores: {"NSFL": 0.10, "NSFW": 0.80, "SFW": 0.10}
highest_scoring_class: "NSFW"     # model prediction, not truth
score_margin: 0.70                # 0.80 - 0.10
diagnostic_information:
  near_tie: false
  exact_tie: false
signals:
  adult:      P(NSFW)=0.80, NOT_CALIBRATED, threshold NOT_APPROVED
  gore:       P(NSFL)=0.10, PRODUCT_SCOPE_OPEN, threshold NOT_APPROVED
  suggestive: probability=null, UNSUPPORTED_BY_MODEL
  combined:   P(NSFW)+P(NSFL)=0.90, DERIVED_OPTIONAL_NOT_DEFAULT
policy_decision: {verdict: "UNKNOWN", status: "NOT_EVALUATED", thresholds_approved: false}
```

Highest NSFW is **not** a `BLOCK` verdict. If the scores are
`[0.10, 0.10, 0.80]`, highest SFW is **not** a `SAFE` verdict. If the scores are
`[0.80, 0.10, 0.10]`, NSFL stays separate from NSFW and is still not a `BLOCK`.

Near tie and exact tie examples:

```text
[0.10, 0.46, 0.44] -> highest NSFW, margin 0.02, near_tie true
[0.50, 0.50, 0.00] -> highest NSFL (first in class order), margin 0.00,
                      exact_tie true
```

The margin limit 0.10 is a diagnostic value only. Both examples still have
verdict `UNKNOWN`. Bad input `[0.2, null, 0.8]` gives `status: "ERROR"`,
`error: "invalid_type"`, `class_scores: null` and verdict `UNKNOWN`.

**Step 3 — Policy separation.** In a future approved design, shared policy
would read only the evidence and apply thresholds that were calibrated and
approved separately:

```text
# Pseudo-code only. No threshold exists or is approved now.
def decide(evidence, sensitivity, policy_version):
    if evidence.status != "EVIDENCE_ONLY":
        return {verdict: "error"}          # invalid stays error, not safe
    limit = APPROVED_THRESHOLDS[policy_version][sensitivity]
    if evidence.signals.adult.probability >= limit:
        return {verdict: "explicit", policy_version: policy_version}
    return {verdict: "safe", policy_version: policy_version}
```

The adapter and evidence mapper hold model facts. Policy holds product rules.
Do not copy NudeNet thresholds to Owen. No classifier threshold is approved,
and this function is not in production.

### 12.2 Schema versioning with an old and a new memory record

Old production NudeNet record:

```text
url -> {
  "explicit_score": 0.30,
  "suggestive_score": 0.10,
  "verdict": "safe",
  "ts": 0
}
```

Proposed Owen XS record (design only):

```text
url -> {
  "schema_version": 2,
  "model_id": "owen-xs",
  "model_sha256": "8c28c49d...b689",
  "policy_version": 1,
  "evidence_status": "EVIDENCE_ONLY",
  "verdict": "unknown",
  "class_scores": {"NSFL": 0.10, "NSFW": 0.80, "SFW": 0.10},
  "score_margin": 0.70,
  "signals": {
    "adult": 0.80,
    "gore": 0.10,
    "suggestive": null,
    "combined_nsfw_or_nsfl": 0.90
  },
  "ts": 0
}
```

What can go wrong without versioning: new code could read old
`explicit_score: 0.30` and treat a detector confidence as Owen `P(NSFW)`.

How the reader should behave:

```text
record has schema_version 2, model_id "owen-xs", matching policy_version
  -> use it for this model and policy version
record has schema_version 1 or model_id "nudenet-320n"
  -> ignore it and rescan; never treat it as safe
model or policy changes
  -> increase the version; old records are ignored and rescanned
```

Do not store image bytes, thumbnails or per-page content in the record. Keep
the existing local-only habit.

### 12.3 Quick self-check

| Situation | Correct behaviour | Wrong behaviour |
| --- | --- | --- |
| Valid `[0.10, 0.80, 0.10]` | `EVIDENCE_ONLY`, highest NSFW, verdict `UNKNOWN` | Verdict `BLOCK` |
| Valid `[0.10, 0.10, 0.80]` | `EVIDENCE_ONLY`, highest SFW, verdict `UNKNOWN` | Verdict `SAFE` |
| Valid `[0.50, 0.50, 0.00]` | Highest NSFL by class order, `exact_tie` true, verdict `UNKNOWN` | Highest SFW or `BLOCK` |
| `[0.10, NaN, 0.90]` | `ERROR`, verdict `UNKNOWN` | `SAFE` or score 0 |
| Old record with `explicit_score` only | Ignore and rescan | Reuse as Owen `P(NSFW)` |
| Threshold not approved | Verdict `UNKNOWN` | Blur or allow by itself |

---

## 13. Practical examples: reading the three-path decision matrix

Date added: 17 December 2026. These examples explain the criteria in
`V015_NEXT_PHASE_DECISION_MATRIX.md`. No model is selected. No production
behaviour changed.

The matrix compares three paths: retain NudeNet, adopt Owen XS, or investigate
another permissive model. It uses eight criteria. Each example shows what the
criterion means and how it changes the decision.

### 13.1 Redistribution rights

**Meaning:** permission to give copies of the exact model file to users. This
is separate from permission to use the training images.

**Example:** Owen XS has a real MIT `LICENSE` file for its weights. That is
good evidence for copying the weights. It does **not** answer whether the
320,000 training images were used with permission. So the redistribution status
is still `NOT CLEARED`.

**NudeNet example:** the repository says AGPL-3.0, while PyPI metadata says
MIT. When two sources disagree, the safe record is `UNRESOLVED`, not "pick the
one we like".

### 13.2 Training-data provenance

**Meaning:** where the training images came from, who owns them, and what
permission applied.

**Example:** a good provenance record would list the image sources and the
licence or consent for each source. Today both NudeNet and Owen XS have
`UNRESOLVED` provenance. "We scraped the web" is a statement of method, not
proof of permission.

### 13.3 Edge performance

**Meaning:** how long the model takes in the browser. Measure load, first use
and warm scans separately.

**Example from the same-script benchmark:**

```text
                    NudeNet 320n    Owen XS
cold model load     378.2 ms        395.5 ms   (Owen ~4.6% slower)
first inference     181.7 ms        136.1 ms   (Owen faster)
warm median         120.6 ms        93.7 ms    (Owen ~22% faster)
warm p95            144.8 ms        108.0 ms
```

One number is not enough. Owen loads a little slower but classifies faster.
These are research probe results, not a production speed promise.

### 13.4 Memory requirements

**Meaning:** how much memory the model adds. Do not confuse total browser
memory with model memory.

**Example:** the measured whole-browser peak was 1063.1 MB for NudeNet and
985.2 MB for Owen. That does not mean Owen's model is 985 MB. The incremental
model load was 103.3 MB working set for NudeNet and 108.4 MB for Owen. The
smaller whole-browser peak comes from fewer helper processes, not a smaller
model.

### 13.5 Model output structure

**Meaning:** the shape and meaning of what the model returns.

**Example:** NudeNet is a detector. It returns raw `[1, 22, 2100]` data that
becomes boxes and 18 labels. Owen is a classifier. It returns `[1, 3]`
probabilities for NSFL, NSFW and SFW, with no boxes. You cannot copy NudeNet
thresholds to Owen because the numbers mean different things.

### 13.6 Browser compatibility

**Meaning:** whether the exact model file runs in the target browser with the
existing runtime.

**Example:** NudeNet runs in the current Edge production path. Owen XS ran in
Edge 159 with the same ONNX Runtime Web WASM build, opset 18, and passed
stability checks. Chrome, WebGPU and video were NOT TESTED. "Works in Edge
WASM" does not prove "works everywhere".

### 13.7 Expected implementation effort

**Meaning:** how much code, testing and review is needed before a safe
release.

**Example:** NudeNet is already integrated. If its rights clear, the code work
is small and the main work is legal review and notices. Owen XS needs a new
policy, product decisions, calibrated thresholds, versioned memory records and
new tests. That is much more work even though the research code exists.

### 13.8 Long-term maintenance

**Meaning:** the ongoing work to keep the model, policy, notices and tests
correct after release.

**Example:** if a future version changes the model or policy, old memory
records must have a new `model_id` or `policy_version`. The code ignores old
records and rescans. Without that, a cached "safe" verdict from an old model
could be trusted by mistake. A fallback model may also add conversion tools
and less documented dependencies.

### 13.9 How to use the matrix

1. Check legal gates first. A fast model with no redistribution rights is not
   a usable option.
2. Read measured values as evidence, not promises. `NOT MEASURED` is not zero.
3. Compare implementation effort and maintenance only after the legal gate.
4. Remember the rule: no model selected now; keep v0.14.1 frozen; wait for
   parent/guardian approval and qualified legal review before any contact.
