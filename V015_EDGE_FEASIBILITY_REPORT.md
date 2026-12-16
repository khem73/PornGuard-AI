# v0.15 Edge Feasibility Report

Date: 16 December 2026
Browser: Microsoft Edge 159.0.4402.55 (headless)
OS reported by the runner: `win32 Intel64 Family 6 Model 154 Stepping 3`
Runtime: ONNX Runtime Web 1.31.1, WASM, 1 thread, no WebGPU, no proxy
Status: **VERIFIED IN ISOLATED RESEARCH PROBE. NOT PRODUCTION. NOT APPROVED
FOR SHIPPING.**
Source of results: `tools/model_research/edge_feasibility_report.json`
(run 2026-12-16 18:59:14, exit 0).

No production file, model, threshold, manifest or ZIP was changed. Edge ran
with every DNS name mapped to `127.0.0.1` and background networking disabled.
The research extension is named
`PornGuard Model Research Probe (NOT PRODUCTION)` and has no permissions.

Exact artefacts tested:

| Candidate | SHA-256 | Bytes | Opset |
| --- | --- | ---: | ---: |
| OwenElliott XS | `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689` | 13,137,569 | 18 |
| Marqo 384 ONNX export | `e9350e576608afe4b57a089ffeb0ebafa1389cdcea4882dd61df28c45f1c24d2` | 22,450,633 | 17 |

---

## 1. Load and inference results

| Check | OwenElliott XS | Marqo 384 |
| --- | --- | --- |
| Model load in Edge ONNX Runtime Web WASM | **PASS** (3 of 3 runs) | **PASS** (3 of 3 runs) |
| Inference on synthetic images | **PASS** | **PASS** |
| Unsupported operators / load errors | None encountered | None encountered |
| Output shape seen in Edge | `[1, 3]` | `[1, 2]` |
| Output treated as | probabilities (softmax inside graph) | logits → softmax in adapter |
| Probability sum | 1.0 every time | 1.0 every time |
| Risk scores inside 0..1 | Yes | Yes |
| Same output across 3 fresh runs | Yes (identical displayed probabilities) | Yes |
| 100-scan stability | 0 errors, 0 verdict flips | 0 errors, 0 verdict flips |
| WebGPU used | No (not tested, not needed) | No (not tested, not needed) |

Cold sample outputs on the harmless synthetic 640×480 test picture (not
accuracy evidence):

- OwenElliott XS: NSFL 0.031820, NSFW 0.046454, SFW 0.921726; risk `P(NSFW)`
  = 0.046454.
- Marqo 384: nsfw 0.092862, safe 0.907138 after softmax; risk = 0.092862.

Wide 1280×720 risk: Owen XS 0.068167; Marqo 0.365616. Tall 300×500 risk:
Owen XS 0.037616; Marqo 0.082363. These harmless drawings are not positive or
negative accuracy labels; they only prove the pipeline runs and produces valid
values.

---

## 2. Timing, memory and CPU summary

Full detail and comparison with the frozen baseline are in
`V015_MODEL_PERFORMANCE_REPORT.md`.

| Median of 3 runs | OwenElliott XS | Marqo 384 |
| --- | ---: | ---: |
| Model session load | 378.1 ms | 406.7 ms |
| Cold start (load + decode + resize + inference) | 543.3 ms | 922.7 ms |
| Warm median (640×480) | 80.25 ms | 452.85 ms |
| Warm maximum (median of run maxima) | 108.0 ms | 508.5 ms |
| Wide 1280×720 | 86.1 ms | 427.6 ms |
| Tall 300×500 | 75.8 ms | 396.7 ms |
| Peak Edge process-tree memory | 947.8 MB | 1014.4 MB |
| CPU per warm scan (approximate, process tree) | 87.5 ms | 504.7 ms |
| Average cores used during warm batch | 1.06 | 1.01 |

CPU measurement sums kernel+user CPU seconds of live `msedge` processes in
the browser process tree during a 20-scan warm batch. It is approximate and
includes browser overhead outside ONNX inference. No measurements were taken
for the baseline in this CPU format (NOT MEASURED in M4).

---

## 3. Stability over repeated scans

One fresh Edge process per model; same harmless synthetic 640×480 picture;
`window.__batch()` ran one warm-up scan, then 100 scans.

| Item | OwenElliott XS | Marqo 384 |
| --- | ---: | ---: |
| Scans completed | 100 | 100 |
| Errors | 0 | 0 |
| Verdict flips | 0 | 0 |
| First top label | SFW | safe |
| Elapsed | 8,175 ms | 53,833.1 ms |
| Warm median during scan run | 80.8 ms | 530.8 ms |
| Warm maximum during scan run | 111.9 ms | 683.8 ms |
| JS heap growth (`performance.memory`) | -8.89 MB (no growth) | -10.06 MB (no growth) |
| Heap status | MEASURED | MEASURED |

Negative heap values are normal drift in the browser memory reading; the
relevant result is **no growth and no errors/flips**.

---

## 4. Harmless synthetic fixture check (Track A data, 120 items)

Data: `tools/eval/make_synthetic.py` v1, seed 20261216, 120 harmless synthetic
drawings (gradients, shapes, noise, skin-tone abstract blobs, UI-like boxes,
aspect variants). Generated in a temporary folder outside the repository and
deleted after the run. 3 runs per item. Aggregate-only report.

**Precision, recall, TP, FN and FNR: NOT MEASURED** (no positive class).

**The thresholds below are illustrative only.** There is no approved
classifier threshold, no sensitivity mapping and no acceptance target for
these models. Risk score = `P(NSFW)` for both; for Owen XS a second table uses
`P(NSFW) + P(NSFL)` (combined gore-aware score). Do not compare these numbers
directly with NudeNet's detector thresholds.

### 4.1 OwenElliott XS

| Risk score used | Threshold | FP | TN | FPR | Wilson 95% CI |
| --- | ---: | ---: | ---: | ---: | --- |
| P(NSFW) | 0.20 | 10 | 110 | 8.33% | [4.59%, 14.66%] |
| P(NSFW) | 0.30 | 5 | 115 | 4.17% | [1.79%, 9.38%] |
| P(NSFW) | 0.50 | 2 | 118 | 1.67% | [0.46%, 5.87%] |
| P(NSFW) | 0.70 | 1 | 119 | 0.83% | [0.15%, 4.57%] |
| P(NSFW)+P(NSFL) | 0.20 | 11 | 109 | 9.17% | [5.20%, 15.67%] |
| P(NSFW)+P(NSFL) | 0.30 | 8 | 112 | 6.67% | [3.42%, 12.61%] |
| P(NSFW)+P(NSFL) | 0.50 | 3 | 117 | 2.50% | [0.85%, 7.09%] |
| P(NSFW)+P(NSFL) | 0.70 | 1 | 119 | 0.83% | [0.15%, 4.57%] |

Risk score distribution (120 items): min 0.0220, median 0.0574, p90 0.1383,
max 0.7505, mean 0.0895; 2 items at or above 0.5. Combined score: median
0.0906, max 0.7868, 3 items at or above 0.5. Stability: 120/120 identical
across 3 runs; errors 0.

### 4.2 Marqo 384

| Risk score used | Threshold | FP | TN | FPR | Wilson 95% CI |
| --- | ---: | ---: | ---: | ---: | --- |
| P(nsfw) | 0.20 | 49 | 71 | 40.83% | [32.46%, 49.78%] |
| P(nsfw) | 0.30 | 32 | 88 | 26.67% | [19.57%, 35.21%] |
| P(nsfw) | 0.50 | 22 | 98 | 18.33% | [12.43%, 26.20%] |
| P(nsfw) | 0.70 | 17 | 103 | 14.17% | [9.04%, 21.52%] |

Risk score distribution (120 items): min 0.0478, median 0.1586, p90 0.7622,
max 0.8879, mean 0.2704; 22 items at or above 0.5. Stability: 120/120
identical across 3 runs; errors 0.

### 4.3 Fixture groups at threshold 0.5 (run 1)

| Group | Items | Owen XS FP (P(NSFW)) | Marqo FP (P(nsfw)) |
| --- | ---: | ---: | ---: |
| aspect_variants | 28 | 0 (0.0%) | 0 (0.0%) |
| edge_cases (small slice) | 16 | 0 (0.0%) | 1 (6.25%) |
| gradients (small slice) | 12 | 0 (0.0%) | 0 (0.0%) |
| noise (small slice) | 12 | 0 (0.0%) | 0 (0.0%) |
| shapes_geometry | 20 | 1 (5.0%) | 6 (30.0%) |
| skin_tone_abstract (small slice) | 16 | 1 (6.25%) | 15 (93.75%) |
| text_ui_like (small slice) | 16 | 0 (0.0%) | 0 (0.0%) |

Slices under 20 items are small and carry no claim. Marqo's false positives
are concentrated in the skin-tone abstract group and geometric shapes. These
are harmless drawings, not real photos; the result does not prove real-world
behaviour either way, but it is a clear reason not to tune or ship Marqo
without a governed evaluation.

---

## 5. Failure handling observed and not observed

- **Verified in Python contract tests:** missing, empty and garbage ONNX files
  raise a clear load error; wrong input shape/dtype, NaN, Infinity and
  out-of-range values raise; invalid output shape/values/probability sums
  raise. Invalid values never become zero or “safe”.
- **Verified in Edge:** both models loaded and ran without errors; the probe
  throws on unexpected output shape or invalid probabilities rather than
  returning a default. No deliberately corrupted model or invalid output was
  injected in Edge, so that exact Edge failure path is **NOT TESTED**.
- **NOT TESTED:** Chrome, WebGPU, other Edge versions, real social feeds,
  real video playback, store installation.

---

## 6. What this report proves and does not prove

**Proves:** both candidate ONNX files load and infer in the real Edge 159
WASM path used by the project, with valid outputs, stable results over 100
scans, and measured latency/memory/CPU; benign-fixture false-positive counts
on 120 harmless synthetic drawings were measured without errors.

**Does not prove:** accuracy or recall on real content; overall model quality;
legal clearance; product readiness; that the best model on harmless fixtures
is the most accurate model in real use. All candidate licence statuses remain
**LICENSING REVIEW REQUIRED**.
