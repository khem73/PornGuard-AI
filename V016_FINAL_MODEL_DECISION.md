# PornGuard AI v0.16 — Final Model Validation, Comparison and Decision

Date: 17 December 2026
Status: **RESEARCH ONLY. No production code, threshold, manifest, model, or ZIP changed.**
Branch: `v015-model-independent`. HEAD: `0ca4b72`.
Frozen tag: `v0.14.1` at `cfe914774cfd17101e5109cf197cbb86f7da92d6` (unchanged).

## 1. Purpose

This is the final decision document for the current development phase. It compares the candidates, states which are suitable for further research, and gives the next AI development decision. No model is selected for production.

## 2. Repository preservation

- Repository root verified: `.../guardian`.
- Branch: `v015-model-independent`.
- HEAD: `0ca4b72` (one commit since `b3badc9`: the Nano experiment).
- Working tree: clean before this commit.
- Frozen tag `v0.14.1`: unchanged.
- Frozen model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` (unchanged).
- Frozen ZIP SHA-256: `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` (unchanged).

## 3. Candidates compared

| # | Candidate | Type | Size | Licence (declared) | Status |
|---|---|---|---|---|---|
| 1 | NudeNet 320n (frozen v0.14.1 baseline) | Object detector, 18 labels + boxes | 12.15 MB | UNRESOLVED | TECHNICAL LIMITATION |
| 2 | Owen XS | Image classifier, NSFL/NSFW/SFW | 13.14 MB | MIT weights; Apache-2.0 base | PROMISING |
| 3 | Marqo 384 | Image classifier, nsfw/safe | 22.45 MB | Apache-2.0 declared | TECHNICAL LIMITATION |
| 4 | NotSoSafety Nano (FP32/FP16/INT8) | Image classifier, 4 targets | 19.9 / 10.2 / 5.5 MB | Apache-2.0 | RESEARCH ONLY |
| 5 | NotSoSafety Small (FP32/FP16/INT8) | Image classifier, 28 labels | 373 / 187 / 107 MB | Apache-2.0 | NOT TESTED |
| 6 | AdamCodd ViT base | Image classifier, nsfw/safe | 329 / 84 MB | Apache-2.0 declared | TECHNICAL LIMITATION |
| 7 | Viddexa nano | Image classifier, 5 classes | 16.3 MB (no ONNX) | Apache-2.0 declared | NOT SUITABLE |
| 8 | Falconsai ViT | Image classifier, nsfw/safe | 343 MB (no ONNX) | Apache-2.0 declared | NOT SUITABLE |
| 9 | deepghs NudeNet ONNX | Object detector, 18 labels | 12.15 MB | Apache-2.0 declared (does not override upstream) | NOT SUITABLE |

## 4. Measured comparison (same Edge 159, WASM, 1 thread, no WebGPU)

| Metric | NudeNet 320n | Owen XS | Nano FP32 | Nano FP16 | Nano INT8 |
|---|---|---|---|---|---|
| Model load (ms, median) | 378.2 | 395.5 | 318.3 | 399.1 | 406.9 |
| First inference total (ms, median) | 181.7 | 136.1 | 191.1 | 243.4 | 202.7 |
| Warm median total (ms) | 120.6 | 93.7 | 155.9 | 162.65 | 134.1 |
| Warm p95 total (ms) | 144.8 | 108.0 | 167.8 | 214.3 | 151.7 |
| Warm max total (ms) | 160.2 | 108.9 | 170.7 | 216.4 | 167.0 |
| Peak process-tree (MB) | 1063.1 | 985.2 | 1606.3 | 1011.5 | 929.7 |
| Incremental model WS (MB) | 103.3 | 108.4 | NOT MEASURED | NOT MEASURED | NOT MEASURED |
| 100-scan stability | not in this run | PASS (0 errors, 0 flips) | PASS (0 errors, 0 flips) | PASS (0 errors, 0 flips) | PASS (0 errors, 0 flips) |
| Harmless-fixture triggers (120) | not measured | 0 reported in earlier benign runs | 18 | 18 | 16 |
| Class coverage | 18 regions + boxes | NSFL/NSFW/SFW | explicit/gore/suggestive/photo | same | same |

NudeNet and Owen numbers are 5-run alternating benchmarks. Nano numbers are a single run per variant with 10 warm scans. The comparison is informational only and is PARTIALLY VERIFIED.

## 5. Licensing and provenance

- NudeNet 320n: rights UNRESOLVED (AGPL-3.0 evidence vs PyPI MIT). BLOCKED for commercial/ad-supported use.
- Owen XS: MIT weights, Apache-2.0 base. Rights NOT CLEARED because training data is proprietary and not released.
- Marqo 384: Apache-2.0 declared, no source LICENSE file, third-party export chain unverified.
- NotSoSafety Nano: Apache-2.0 with real LICENSE and NOTICE. Training data documented in detail, but relies on fair use for e621/Danbooru art and on generators with no declared licence. NOT CLEARED.
- NotSoSafety Small: Apache-2.0 declared, same training data as Nano/Large. NOT CLEARED.
- AdamCodd, Viddexa, Falconsai, deepghs: licence or data provenance unclear or blocked.

No candidate is legally cleared. No candidate may be distributed in a product today.

## 6. NotSoSafety Nano detailed findings

### 6.1 Technical feasibility

- All three exports load and run in Edge 159 WASM, 1 thread, no WebGPU. VERIFIED.
- 100 scans per variant: 0 errors, 0 flips. VERIFIED.
- Warm median: FP32 155.9 ms, FP16 162.65 ms, INT8 134.1 ms. PARTIALLY VERIFIED (single run).
- Peak process-tree memory: FP32 1606.3 MB, FP16 1011.5 MB, INT8 929.7 MB. PARTIALLY VERIFIED.
- FP32 is deterministic (0 differences across 3 runs). VERIFIED.

### 6.2 Harmless-fixture results

- 120 synthetic harmless images.
- 27/120 (22.5%, Wilson 95% 15.9%-30.8%) have at least one label above 0.5.
- 18/120 (15.0%, Wilson 95% 9.7%-22.5%) trigger the publisher `nsfw_rule`.
- Triggering class: sexual/explicit only. violence/gore never exceeds 0.5 (max 0.0927). sexual/suggestive exceeds 0.5 on 2 images. medium/photo exceeds 0.5 on 9 images but does not trigger alone.
- Main trigger sources: skin_tone_abstract (5), shapes_geometry (6), aspect_variants (6), edge_cases (1).
- The 9 images with medium/photo above 0.5 are synthetic noise textures and do not trigger the rule.

### 6.3 Quantization drift

- FP16 vs FP32: mean abs 0.000098, max 0.001801. FP16 is a faithful proxy.
- INT8 vs FP32: mean abs 0.0239, max 0.3304, p95 0.1072.
- Per-class max drift: sexual/explicit 0.3304, sexual/suggestive 0.2688, medium/photo 0.1843, violence/gore 0.0649.
- Decision changes: FP32 vs FP16 = 0; FP32 vs INT8 = 6 out of 120.
- Cause: quantization, not preprocessing or mapping. Same tensor was used for both.

### 6.4 Preprocessing

- Official letterbox spec verified and implemented in Python.
- Browser path uses canvas resampling (bilinear) instead of PIL bicubic. Estimated tensor difference: mean 0.00045, max 0.1961, 3.20% of elements differ by more than 1/255.
- Tiling is required by the official spec for aspect ratio > 2.5. On 8 such fixtures, tiling changes scores by up to 0.5252. Tiling is not tested in the browser.

### 6.5 WebGPU

- Not available in the headless Edge 159 environment used for this research. `navigator.gpu` is undefined.

### 6.6 Publisher evaluation (not verified by us)

- Clean AI image FPR 0.745% on 4,427 images.
- HAM10000 FPR 6.50% (misses 3.0% gate).
- Light-skin missed-NSFW gap 6.45% (misses 2.0% gate).
- Explicit-photo recall 92.1%, explicit-drawing recall 56.7% at 1% FPR.
- Violence/gore AP 0.658 (weakest target).

## 7. NotSoSafety Small assessment

Facts from the official card (publisher-reported unless noted):

- 93.0M parameters, SigLIP 2 Base at 256 px, plus one calibrated linear head.
- 28 output labels (explicit nudity, sexual acts, gore, weapons, drugs, hate symbols, medium/photo, etc.).
- Apache-2.0 for weights, ONNX exports, and loader. SigLIP 2 notices in NOTICE.
- Base model: `google/siglip2-base-patch16-256`.
- Training: same 493,051 images as Nano/Large, run `s1-v3-small`, 2x RTX 5090, 4h 41m.
- ONNX exports: FP32 373.1 MB, FP16 187.2 MB, INT8 106.7 MB (MatMulNBits, CPU/WASM only).
- Publisher benchmarks: 1,323 img/s on RTX 5090; 177 ms/image CPU FP32; 114 ms/image CPU INT8; 19.7 ms p50 WebGPU on M3 Max; 270 ms WASM on M3 Max (1 thread: 1,023 ms).
- Ship gates: passes 4 of 5. Misses false-alarm fairness gap by 0.14 points (2.14% vs 2.00%).
- Validation mAP 0.854 (Large 0.882). Explicit photo recall 97.5%, explicit drawing recall 73.9% at 1% FPR.
- int8 fails to load on WebGPU in onnxruntime-web 1.31.1.

Assessment:

- More labels and better recall than Nano, but much larger (107-373 MB vs 5.5-19.9 MB).
- WASM on a single thread is about 1,023 ms per image. That is too slow for our browser extension, which scans many images per page.
- WebGPU is required for acceptable speed. WebGPU is not available in our headless test environment and is not yet proven for our target users.
- The model is a preview (v0.9) and misses one ship gate.
- Training data and fair-use issues are the same as Nano.
- Decision: do not download or test Small in this phase. The expected WASM cost is too high and WebGPU is unproven for our users. Status: NOT TESTED (intentionally, due to size and WebGPU dependency).

## 8. Final production suitability (Part 5 questions)

1. Is NotSoSafety Nano suitable for further research?
   - Status: PROMISING (research only). Yes, as a research candidate. It is the smallest multi-label classifier with documented preprocessing and real licence files.
2. Should its FP32 export remain a candidate?
   - Status: PROMISING. Yes. FP32 is deterministic and close to the publisher reference. It is the safe reference for any future comparison.
3. Should FP16 be considered?
   - Status: PROMISING. Yes. FP16 is numerically faithful to FP32 (max drift 0.0018) and is half the size. It is the best balance if Nano advances.
4. Should INT8 be rejected pending a quantization investigation?
   - Status: TECHNICAL LIMITATION. Yes, INT8 should not be used until its 0.33 drift is understood. It is not equivalent to FP32.
5. Is NotSoSafety Small worth further testing?
   - Status: NOT TESTED. Not in this phase. It needs WebGPU and a smaller effective size. Revisit only if WebGPU becomes available and proven for our users.
6. Does Owen XS remain our strongest technical candidate?
   - Status: PROMISING. Yes. Owen XS has the best measured warm latency (93.7 ms median) and the most complete evidence in our own harness (contract validation, memory profile, 5-run alternating benchmark, harmless-fixture stability). Its rights are unresolved.
7. Is any candidate ready for integration?
   - Status: NOT SUITABLE FOR CURRENT REQUIREMENTS. No. All candidates have unresolved rights or technical limits.
8. What is the best zero-cost path forward?
   - Status: RESEARCH ONLY. Keep the current frozen v0.14.1 baseline in production. Continue research on Owen XS (rights review and adapter work) and on NotSoSafety Nano (preprocessing parity, tiling, WebGPU, 5-run benchmark, legal review). Do not integrate any model until a legal gate and a product gate pass.

## 9. Future experiment plan (Part 6)

For the strongest candidate (Owen XS) and for Nano if it advances:

- Required integration adapter: model-specific adapter that validates shape, finiteness, and range; no threshold in the adapter; maps to the normalised result.
- Input preprocessing: Owen XS uses direct resize to 224x224 RGB 0..255. Nano uses letterbox to 256, pad 128, normalise [-1, 1], plus tiling for aspect > 2.5.
- Output interpretation: Owen XS gives 3 probabilities (NSFL/NSFW/SFW). Nano gives 4 (explicit/gore/suggestive/photo). Multi-label policy needed for Nano.
- Shared policy compatibility: existing block/blur whole-element behaviour stays unchanged. New evidence mapping required. NudeNet thresholds must not be reused.
- Unknown/error behaviour: fail-closed. Invalid model output is an error, never safe or zero.
- Memory management: measure incremental model memory; test 20 load/inference/dispose cycles; test worker restart and recovery.
- Edge performance targets: to be set by the product owner. Current measured warm medians: Owen XS 93.7 ms, Nano INT8 134.1 ms, Nano FP32 155.9 ms, NudeNet 120.6 ms.
- Browser compatibility: Edge 159 tested. Chrome, Firefox, Safari NOT TESTED.
- False-positive evaluation method: Track A harmless synthetic fixtures (120 images) plus a governed benign set. Report Wilson intervals. Do not claim universal rates.
- Precision and recall measurement: requires a governed explicit dataset, which we do not have. NOT MEASURED.
- Model licence requirements: ship LICENSE and NOTICE; record model_id, model_sha256, policy_version in memory records; ignore and rescan old records.
- Release requirements: legal clearance, product gate, 5-run alternating benchmark, preprocessing parity, tiling, memory profile, browser compatibility.

## 10. Update to V016_MODEL_CANDIDATE_RESEARCH.md

New verified information added in a separate update (see section 11 of that document): Nano measured results (latency, memory, stability, harmless-fixture triggers, drift) and Small model card facts (size, labels, exports, benchmarks, ship gates). No candidate status changed to legally cleared.

## 11. Final recommendation

- Keep the frozen v0.14.1 baseline in production. Do not change it.
- Strongest technical candidate: Owen XS (best measured latency and evidence). Rights unresolved.
- Strongest documented licensing and transparency: NotSoSafety Nano. Technically feasible but slower, with quantization drift and preview status.
- Do not adopt any model for production now.
- Next phase: (a) legal review of Owen XS and NotSoSafety training data; (b) adapter and policy design for Owen XS; (c) if legal review permits Nano, complete preprocessing parity, tiling, WebGPU, 5-run benchmark, and memory profile before any integration test.

## 12. Confirmation

- Frozen v0.14.1 tag, model hash, and ZIP hash are unchanged.
- No production code, threshold, manifest, model, or ZIP was changed.
- No model weights were committed.
- No push was performed.