# PornGuard AI v0.16 — Model Experiment Plan

Date: 17 December 2026
Status: **PLAN ONLY. No experiment has been run. No model downloaded,
integrated, or measured in this phase. Research only.**

This plan covers the strongest technical candidate (Owen XS) and the
best alternative for a browser/ONNX experiment (NotSoSafety Vision Nano).
It is a zero-cost plan: no paid licences, APIs, datasets, or services.

---

## 1. Candidate under primary plan: Owen XS

Owen XS (`OwenElliott/image-safety-classifier-xs`, pinned revision
`2b33625727f94d117e9896bec2521d8fa030caa2`) is the strongest technical
candidate on measured evidence. It already has a completed qualification
programme documented in `V015_OWEN_LEARNING_GUIDE.md`. This plan lists
the remaining gaps and the next experiments needed before any integration
decision.

Already completed (do not repeat):
- Output contract validation (18 checks PASS).
- JavaScript adapter tests (54 checks PASS).
- Memory profile (median of 3 runs).
- Same-script benchmark vs frozen NudeNet (5 alternating runs).
- Harmless-fixture stability (168 fixtures, 3 runs each, 100 repeated
  scans).
- Licence and provenance review (LICENSING REVIEW REQUIRED).

---

## 2. Remaining experiments for Owen XS

### 2.1 Model input parity

Goal: prove the exact preprocessing path used in production.

- Choose one path: pinned README says direct 224x224 resize with bilinear
  intent; pinned config says bicubic with centre crop 0.95. These differ.
- Implement both paths in the research harness only.
- Compare output probabilities on a fixed set of harmless synthetic
  fixtures.
- Record which path is chosen and why, before any integration.
- Acceptance: one documented path, tested on at least 3 fixture sizes and
  3 aspect ratios, with max probability difference recorded.

### 2.2 Output interpretation

Goal: confirm how the three probabilities map to product behaviour.

- Verify class order NSFL (index 0), NSFW (index 1), SFW (index 2) from
  pinned config and README, since ONNX metadata is empty.
- Define the combined score (NSFW + NSFL) and the margin between top two
  classes.
- Define behaviour for exact ties (keep NSFL, NSFW, SFW order) and
  near-ties (margin <= 0.10, diagnostic only).
- Acceptance: adapter returns validated probabilities, risk scores, top
  label, margin, and error on invalid output. No threshold applied.

### 2.3 Edge compatibility

Goal: extend beyond the single tested configuration.

- Test in Chrome and Firefox (not tested).
- Test with WebGPU execution provider (not tested).
- Test on a lower-memory machine.
- Test with the production offscreen message path, not only the research
  probe page.
- Acceptance: load and 100 scans with 0 errors in each target browser.

### 2.4 Warm and cold inference latency

Goal: measure under production-like conditions.

- Cold model load: fetch local bytes + create session.
- First inference total and ONNX portion.
- Warm median, p95, and max over 25 scans per run, 5 runs, alternating
  order.
- Repeat with the production image sizes found in real pages (not only
  640x480 synthetic).
- Acceptance: median and p95 recorded with run count and machine details.

### 2.5 Peak memory usage

Goal: separate model cost from browser overhead.

- Measure working set, private bytes, and JS heap at stages: page open,
  model loaded, first inference, repeated scans, dispose.
- Record process count changes.
- Acceptance: incremental memory (after load minus before load) recorded
  for at least 3 runs.

### 2.6 Stability

Goal: confirm no drift or label flips.

- Re-run 168 harmless fixtures 3 times; require identical probabilities
  to 6 decimals.
- Run 100 scans in one process; require 0 errors and 0 top-label flips.
- Add new harmless fixture groups: medical images, sports, ordinary
  clothing, low-resolution images, illustrations. Use synthetic or public
  non-sensitive images only.
- Acceptance: 0 errors, 0 flips, max drift recorded.

### 2.7 False-positive measurements

Goal: measure false positives on benign categories.

- Use synthetic and public non-sensitive images only.
- Categories: ordinary clothing, sports, medical, educational, art,
  photographs, illustrations, low-resolution images.
- Record P(NSFW), P(NSFL), and combined score per category.
- Report Wilson 95% intervals for small groups.
- Acceptance: per-category counts and rates at illustrative thresholds
  (0.2, 0.3, 0.5). Thresholds remain illustrative only.

### 2.8 Precision and recall measurement methodology

Goal: define how to measure true positives and false negatives without
downloading explicit datasets.

- Use only appropriately governed datasets and procedures for any sensitive
  evaluation. This plan does not authorise downloading explicit data.
- Define the positive class (NSFW and/or NSFL) and the ground-truth
  labelling process.
- Define metrics: precision, recall, F1, false-positive rate, false-negative
  rate.
- Define a minimum sample size and a review process.
- Acceptance: a written evaluation protocol approved by the project owner
  before any sensitive data is used.

### 2.9 Preprocessing consistency

Goal: ensure Python and browser paths agree.

- Compare Python resize/normalise output with the Edge canvas path on the
  same fixtures.
- Record any difference as a method limitation.
- Acceptance: max pixel difference and max probability difference recorded.

### 2.10 Behaviour of uncertain predictions

Goal: define product behaviour near decision boundaries.

- Record score margin and near-tie cases.
- Define what the policy layer does when margin is small (no automatic
  allow or block).
- Define what happens on invalid output (error, not safe).
- Acceptance: policy returns UNKNOWN/ERROR for uncalibrated or invalid
  cases.

### 2.11 Integration effort

Goal: estimate the work for a safe integration.

- Adapter: new model-specific adapter returning normalised probabilities.
- Policy: new evidence mapping; no reuse of NudeNet thresholds.
- Memory: versioned records with `model_id`, `model_sha256`,
  `policy_version`; old records ignored and rescanned.
- Blur: whole-element blur stays unchanged.
- Product decisions needed: NSFL/gore handling, suggestive band, wording.
- Tests: adapter tests, contract tests, Edge tests, regression suite.
- Acceptance: a written integration proposal approved before any code
  change.

---

## 3. Alternative candidate: NotSoSafety Vision Nano

If Owen XS is rejected on legal grounds, the next browser/ONNX experiment
should use NotSoSafety Vision Nano. A zero-cost plan for it:

### 3.1 Model input parity

- Input: `pixels`, float32, NCHW RGB, 256x256.
- Preprocessing: letterbox to 256 (bicubic resize, pad with 128,128,128),
  scale (byte/255 - 0.5)/0.5, tile if aspect ratio over 2.5 with 0.25
  overlap and max pooling per label.
- Verify the tiling path separately; it changes output on wide/tall images.
- Acceptance: documented preprocessing matches the ONNX metadata JSON.

### 3.2 Output interpretation

- Output: `probs`, float32, [batch, 4], sigmoid probabilities with
  temperatures baked into the graph.
- Labels: sexual/explicit, violence/gore, sexual/suggestive, medium/photo.
- NSFW rule in publisher metadata: max over sexual/explicit labels; style
  label medium/photo with cut 0.5.
- Acceptance: adapter validates shape, finiteness, range [0, 1]; no
  threshold applied by the adapter.

### 3.3 Edge compatibility

- Test fp16 (10.2 MB) and int8 (5.5 MB, CPU/WASM only) exports in Edge.
- Test fp32 (19.9 MB) as reference.
- Record load time, first inference, warm latency, and memory.
- Acceptance: at least one export loads and runs 100 scans with 0 errors.

### 3.4 Warm and cold inference latency

- Same method as section 2.4, using the publisher preprocessing path.
- Acceptance: median and p95 recorded for each export variant.

### 3.5 Peak memory usage

- Same method as section 2.5.
- Acceptance: incremental memory recorded for each export variant.

### 3.6 Stability

- Use the publisher's 4,427 clean AI-generated images as a reference set
  only if access terms allow; otherwise use synthetic fixtures.
- Run 3 times; require identical probabilities.
- Acceptance: 0 errors, 0 flips.

### 3.7 False-positive measurements

- Use synthetic and public non-sensitive images.
- Categories: ordinary clothing, sports, medical, educational, art,
  photographs, illustrations, low-resolution.
- Record per-label rates and the publisher's nsfw_rule output.
- Acceptance: per-category counts and rates at publisher thresholds and at
  illustrative thresholds.

### 3.8 Precision and recall methodology

- Same constraints as section 2.8: governed datasets only, no download of
  explicit data in this phase.
- Acceptance: written protocol approved by project owner.

### 3.9 Preprocessing consistency

- Compare Python letterbox path with the Edge canvas path.
- Pay special attention to tiling on wide/tall images.
- Acceptance: max pixel and probability difference recorded.

### 3.10 Behaviour of uncertain predictions

- NotSoSafety publishes calibrated thresholds per label. These are
  publisher-provided, not approved by us.
- Policy must treat them as unapproved until calibrated on a governed
  dataset.
- Acceptance: policy returns UNKNOWN/ERROR for uncalibrated cases.

### 3.11 Integration effort

- New adapter for 4-label multi-label output.
- New policy for multi-label scoring and the nsfw_rule.
- New memory schema (same versioning approach).
- Product decisions: whether medium/photo style adjustment is used,
  whether violence/gore is in scope (product currently blocks adult
  content; gore handling is an open product question).
- Acceptance: written integration proposal approved before code change.

---

## 4. Shared zero-cost rules for all experiments

- No model weights committed to Git. Keep weights in a temporary folder
  outside the repository.
- No explicit datasets downloaded. Use synthetic fixtures or governed
  datasets only.
- No production file, threshold, manifest, or ZIP changed.
- No external requests to model publishers or rights holders.
- Record aggregate results only; no images in reports.
- Use harmless synthetic fixtures for preliminary tests.
- Any sensitive evaluation requires a separately approved governed
  dataset and procedure.

---

## 5. Decision gates

Before any integration, all of these must pass:

1. Legal gate: qualified legal review of training-data rights.
2. Product gate: decisions on NSFL/gore, suggestive band, wording, blur.
3. Evaluation gate: calibrated thresholds on a governed dataset.
4. Architecture gate: adapter and policy implementation in a separately
   approved change.
5. Release gate: separate approval of version, manifest, build, notices,
   and package size.

Frozen v0.14.1 and all historical ZIPs must remain unchanged.

---

## 6. What this plan does not do

- It does not run any experiment.
- It does not download any model or dataset.
- It does not change production code.
- It does not select a model for production.
- It does not claim any licensing issue is resolved.