# v0.15 Owen XS Integration Readiness Design

Date: 16 December 2026
Status: **PROPOSED / NOT APPROVED / NOT IMPLEMENTED.**
No production file, model, threshold, manifest or ZIP was changed. This
document is a design proposal for a future, separately approved migration.
Owen XS remains **LICENSING REVIEW REQUIRED**.

---

## 1. What problem is being investigated

How could Owen XS connect to PornGuard AI if the project owner later approves a
migration? The design must cover:

- a model-specific inference adapter;
- a normalised score output;
- validation of every model output;
- a shared policy interface;
- sensitivity calibration requirements;
- local memory representation;
- whole-image blur behaviour;
- existing error and retry handling.

This is a design document plus a research-only adapter prototype. No
production integration was done.

## 2. Programming concepts involved

- **Interface / contract:** a fixed agreement about what a function takes and
  returns. Here: model input shape `[1, 3, 224, 224]` and output probabilities
  for NSFL, NSFW and SFW.
- **Adapter:** a small model-specific layer that hides model details (input
  size, colour order, scaling, softmax) from the rest of the program. A
  classifier adapter is not the same as a detector adapter.
- **Normalisation:** converting raw model output into one shared, checked
  result shape before policy code uses it. It does **not** mean image
  normalisation here; it means result shape normalisation.
- **Fail closed:** if a score is missing, NaN, Infinity or out of range, return
  an error. Never treat bad data as zero or as "safe".
- **Versioned record:** a saved memory entry includes model id and policy
  version, so an old record is not misread after a change.
- **Calibration:** choosing decision thresholds from a governed evaluation
  dataset, then approving them. It is not copying numbers from another model.

## 3. How the current production architecture works (verified by reading code)

```text
content.js (page)
  finds <img>, <video>, posters, CSS backgrounds
        |
        v
background.js (service worker)
  fetches image bytes locally -> base64 -> asks offscreen page
  stores media memory {explicit_score, suggestive_score, verdict, ts}
        |
        v
offscreen.js (hidden extension page)
  decode -> canvas resize 320x320 padded (top-left, BGR) -> tensor
  ONNX Runtime Web WASM (1 thread) -> nudenet-320n.onnx
        |
        v
engine.js
  postprocess [1, 22, 2100] -> boxes + 18 NudeNet labels -> NMS
        |
        v
policy.js
  NudeNet labels -> explicit_score, suggestive_score
  thresholds low [0.45, 0.75], medium [0.30, 0.60], high [0.18, 0.45]
  -> verdict explicit / suggestive / safe
        |
        v
background.js -> content.js
  background deletes labels before replying
  content.js blurs or hides the whole <img>/<video> element (CSS filter)
```

**Key finding from earlier code review (unchanged):** the product already
blurs the **whole media element**. Detector boxes are used only inside
`engine.js` for scoring; `background.js` deletes `labels`. Therefore a
classifier does **not** require a change from region-level blur to whole-image
blur. The migration is mainly a model adapter, scoring, policy and memory
schema change.

## 4. Proposed clean layers

```text
1. MODEL-SPECIFIC INFERENCE ADAPTER          (new code, one per model)
   - Owen: input 224x224 RGB 0..255, NCHW, normalisation + softmax in graph
   - validate raw output: one output named probabilities, shape [1,3],
     finite, 0..1 (small float tolerance), sum about 1
   - return raw label probabilities only; no thresholds

2. NORMALISED MODEL RESULT                   (shared shape)
   {
     "model_id": "owen-xs",
     "model_sha256": "8c28c49d...b689",
     "output_kind": "probabilities",
     "labels": ["NSFL", "NSFW", "SFW"],
     "probabilities": [p_nsfl, p_nsfw, p_sfw],
     "label_scores": {"NSFL": ..., "NSFW": ..., "SFW": ...},
     "risk_scores": {
       "nsfw": P(NSFW),
       "nsfl": P(NSFL),
       "nsfw_or_nsfl": P(NSFW) + P(NSFL)
     },
     "top_label": "SFW",
     "top_probability": ...,
     "probability_sum": ...
   }

3. SHARED DECISION POLICY                    (policy.js, no model maths)
   - maps risk score(s) + sensitivity -> verdict
   - keeps invalid-score rule: invalid input is an error, never 0/safe
   - records policy_version and model_id with stored verdicts

4. BROWSER PROTECTION RESPONSE               (mostly unchanged)
   - content.js blurs/hides the whole element
   - background.js remembers the verdict with model/policy version
   - popup/options show accurate status
```

The research prototype of layers 1 and 2 is:

- JS: `tools/model_research/qual_harness/owen_scoring.js` (pure validation and
  score conversion, used by the Edge probe);
- Python reference: `tools/model_research/owen_scoring.py` (mirrors the same
  checks for tests and report generation).

It does **not** choose thresholds and does **not** use NudeNet fields. It
returns an error for missing outputs, wrong shapes, NaN, Infinity, out-of-range
values, bad sums and malformed result objects.

## 5. Exact Owen XS contract verified from the file

| Item | Verified value |
| --- | --- |
| File SHA-256 / size | `8c28c49d...b689` / 13,137,569 bytes |
| Opset | 18 |
| Input name / type | `image` / float32 |
| Input shape | `[batch_size, 3, 224, 224]` (dynamic batch) |
| Input layout / order | NCHW / RGB |
| Input range | 0..255 float32 pixels |
| Input normalisation | inside ONNX graph (pinned README) |
| Preprocessing | direct resize to 224x224, bilinear intent (pinned ONNX usage) |
| Output name | `probabilities` |
| Output shape | `[batch_size, 3]` (real probe `[1, 3]`) |
| Output kind | probabilities; Softmax node present in graph; sums to 1 |
| Class order | NSFL (gore), NSFW (pornographic/highly suggestive), SFW (other) |
| Class order source | pinned `config.json` `label_names` and pinned README; ONNX custom metadata is empty |
| Model role | whole-image classifier, no boxes |

Note: `config.json` keeps timm training settings (`interpolation: bicubic`,
`crop_pct: 0.95`). The pinned README ONNX usage uses a direct 224x224 resize
with bilinear intent. The probe follows the ONNX usage. A future integration
must pin and test this exact preprocessing path.

## 6. Proposed shared policy interface

The policy should receive only a validated result. Example proposed function
names for future approved work:

```text
policy.evaluateClassifierResult(normalisedResult, sensitivity)
  -> { verdict, score, risk_score_used, sensitivity, policy_version, reasons }
  or { error: "invalid-result" | "invalid-score" | "invalid-record" }
```

Proposed checks inside policy:

- `model_id` must be known and `policy_version` must match;
- `probabilities` must be three finite numbers in 0..1, sum about 1;
- the chosen risk score must be in 0..1;
- unknown sensitivity falls back to the existing medium policy (same as today);
- no valid result means no "safe" verdict; return error so the caller can
  retry or leave media unprocessed.

### Threshold and sensitivity rules (do not copy NudeNet numbers)

NudeNet thresholds are per-body-part detector confidences. Owen scores are
whole-image class probabilities. They are **not** interchangeable. No
classified threshold is approved.

Future calibration must choose, on a separately approved governed dataset:

- whether the main gate uses `P(NSFW)` or `P(NSFW) + P(NSFL)`;
- the low/medium/high mapping, or a different product setting;
- whether a "suggestive" band exists at all (Owen has no suggestive class);
- a false-positive budget on benign images and a recall target on positives
  under a governed, lawful dataset.

The existing `low`, `medium`, `high` names can stay only if product behaviour
remains understandable. The numbers must be new and approved.

### Open product decisions

1. **NSFL / gore:** Should gore produce an explicit/blur verdict, be ignored
   because scope is adult content, or need a separate label? Ignoring NSFL
   means an image predicted NSFL with low P(NSFW) could look "safe". The UI
   must not claim gore filtering unless gore is handled.
2. **Suggestive band:** Keep a click-to-reveal soft band with newly defined
   probability ranges, or simplify to one blur gate? Owen has no suggestive
   class; a soft band would be a new product rule.
3. **Whole-element blur:** Current behaviour; propose to keep it unchanged.
4. **Wording:** Do not claim the extension detects all NSFW/NSFL content or
   that it is more accurate until governed evaluation proves it.

## 7. Local memory representation and privacy

Current `background.js` memory record holds roughly `{explicit_score,
suggestive_score, verdict, ts}`. Proposed future record:

```text
{
  "model_id": "owen-xs",
  "model_sha256": "8c28c49d...b689",
  "policy_version": 1,
  "verdict": "explicit" | "suggestive" | "safe",
  "risk_scores": { "nsfw": ..., "nsfl": ..., "nsfw_or_nsfl": ... },
  "score": ...,
  "ts": ...
}
```

Rules:

- No image bytes, thumbnails or per-page content are stored. Keep the existing
  local-only memory habit.
- On upgrade, old NudeNet records (`explicit_score` / `suggestive_score` only)
  must **not** be reinterpreted as Owen probabilities. Ignore them and rescan.
- A record with missing/wrong `model_id` or `policy_version` triggers a fresh
  scan. It is never treated as safe.
- Existing `rememberedVerdict` fail-safe validation should stay.

## 8. Error and retry handling

Keep the existing error path and extend it carefully:

- Model load failure: report AI unavailable; never return a safe verdict.
- Missing model file: same as today (smoke test checks missing model is not
  safe).
- Inference error or invalid output: return an error to `background.js`;
  current retry/queue behaviour stays; no zero/fake score.
- Timeout/busy queue: existing `busy` response and queue limit stay.
- Session lifecycle: current offscreen page closes after idle time. Owen
  session release should be called on close if supported by the ORT build
  (`InferenceSession.release()` exists in the vendored build; observed in the
  qualification memory profile).
- Preprocessing decode error: return error; do not classify an empty picture.

## 9. File-by-file migration requirements (future work only)

| File | Requirement | Risk / note |
| --- | --- | --- |
| `extension/offscreen.js` | Load selected ONNX model; use Owen 224x224 RGB 0..255 preprocessing (direct resize, bilinear intent); call classifier adapter; keep WASM one thread and local only; release session on close if supported. | Medium; must not break existing detector mode until cutover is approved. |
| `extension/engine.js` | Keep pure functions. Add classifier normalisation/validation path; detector postprocess/NMS stays only for detector mode or is removed at cutover. | Medium; contract change. |
| `extension/policy.js` | New classifier score mapping and thresholds after calibration; keep `isScore` fail-safe; add model/policy version check. Do not copy NudeNet numbers. | **High product impact.** |
| `extension/background.js` | Versioned memory record; reject old model records; never treat invalid record as safe; keep deleting labels before page reply. | Medium; migration safety. |
| `extension/content.js` / CSS | Whole-element blur stays; reveal-for-suggestive depends on product decision; pause video stays. | Low for blur; product decision for reveal. |
| popup / options / README / notices | Update wording only if behaviour/scope changes; add MIT + Apache-2.0 + ONNX Runtime + AGPL notices inside future package. | Low/medium; avoid misleading claims. |
| `manifest.json`, build script, `dist/` | Future separately approved version bump, new model URL/file list, notices inside ZIP, package size check. | **NOT APPROVED NOW.** |
| Tests | Add contract tests, adapter determinism, policy boundaries, memory version tests, Edge smoke, Track A rerun. | Required before release. |

### Package size arithmetic estimate

- Frozen NudeNet model: 12,150,158 bytes.
- Owen XS: 13,137,569 bytes.
- Difference: +987,411 bytes (about +0.99 MB model file, about +0.94 MiB ZIP
  estimate). No new ZIP was built.
- Frozen v0.14.1 ZIP is 17,019,002 bytes, 30 files. “30 files” comes from the
  frozen release test.

## 10. Migration gates (each requires separate approval)

1. **Legal gate:** qualified legal review of training-data provenance and
   rights; licence evidence and notices confirmed. Until then status stays
   `LICENSING REVIEW REQUIRED`.
2. **Product gate:** decision on NSFL, suggestive band, user-visible wording
   and whole-element blur.
3. **Evaluation gate:** separately approved governed dataset and calibration
   plan; Track A rerun; precision/recall are NOT MEASURED until then.
4. **Performance gate:** Edge benchmark evidence reviewed; no production
   acceptance rule is approved yet. Research results in
   `V015_OWEN_BENCHMARK_REPORT.md` are not a product speedup claim.
5. **Release gate:** separate approval for version, manifest, build, notices
   and package. Frozen v0.14.1 and history stay unchanged.

## 11. What changed in the research code

- Added `owen_scoring.py` and `qual_harness/owen_scoring.js` as research-only
  model-specific adapter prototypes (validation + result normalisation, no
  thresholds).
- Added `owen_scoring_test.mjs` and tests in `owen_tests.py`.
- Added `owen_policy_mapping.py` as a research-only policy-evidence mapping
  proposal (three class scores preserved, model prediction, score margin,
  near-tie diagnostic, invalid result as UNKNOWN/ERROR, no production verdict).
- Added licensing resolution, policy mapping and final performance reports.
- No production integration code was written. No model, threshold, manifest,
  ZIP or production file changed.

## 12. How the tests work

- `owen_scoring_test.mjs` (Bun) and `owen_tests.py` feed valid and malformed
  tensors to the adapter. They check shape, missing outputs, NaN, Infinity,
  out-of-range values, bad sums, label order, score conversion, malformed result
  objects, determinism and error codes.
- `owen_tests.py` also checks isolation (research manifest says NOT PRODUCTION,
  no permissions), no remote-network tokens in probe code, frozen hashes and
  clean `extension/` and `dist/`.
- The Edge qualification probe (`qual_harness/qual_probe.js`) uses the same
  validation in the real browser path for output validation, memory, benchmark
  and stability runs.

## 13. Migration architecture details (PROPOSED — NOT IMPLEMENTED)

Everything in this section is a design proposal. No production feature flag,
model selector, threshold, policy rule or migration code was added.

### 13.1 Why the two models need different adapters

Owen XS is a whole-image **classifier**: input 224x224 RGB 0..255 NCHW,
output `[1, 3]` Softmax scores for NSFL, NSFW and SFW, no boxes. NudeNet 320n
is an **object detector**: input 320x320 padded BGR, raw output `[1, 22, 2100]`
that becomes boxes and 18 body-part labels. Their tensor shapes, colour order,
resize behaviour and output structures differ. A model-specific adapter hides
that difference from shared code. It validates raw output and returns a
normalised result. See `owen_scoring.py`, `qual_harness/owen_scoring.js` and
`owen_policy_mapping.py`.

The five proposed layers are:

1. **Model inference** — load pinned ONNX bytes, decode image, resize, run
   ONNX Runtime Web (one thread, WASM, local only).
2. **Model-output validation** — require one output named `probabilities`,
   shape `[1, 3]`, finite values, valid range and sum; reject invalid output
   with an error code.
3. **Model-specific evidence mapping** — preserve NSFL, NSFW and SFW scores,
   name the highest-scoring class as a model prediction (not guaranteed truth),
   compute score margin and near-tie diagnostic, map separate signals. No
   threshold and no final protection verdict.
4. **Shared policy interpretation** — apply separately approved calibrated
   rules and sensitivity mapping to the evidence. Keep fail-closed invalid
   rules; never copy NudeNet thresholds onto Owen probabilities.
5. **Protection response** — apply the existing whole-element blur/hide;
   store only a versioned verdict record; show accurate status.

### 13.2 Invalid output and shared policy preservation

- Invalid or missing output returns `error` and `UNKNOWN`, never zero or
  `SAFE`. This includes missing output, wrong shape or length, non-numeric
  values, NaN, positive/negative Infinity, out-of-range scores, bad probability
  sums and malformed normalised result fields.
- `policy.js` currently has pure functions and fail-closed checks
  (`isScore`, `verdictFromScores`, `rememberedVerdict`). The migration should
  keep those safety rules and add a classifier policy path only after
  thresholds are calibrated and approved. Policy receives checked evidence,
  not raw ONNX tensors.
- Unknown sensitivity should keep the existing medium fallback only if that
  product rule is approved; it must not silently treat bad data as safe.
- Near ties are diagnostic evidence only. They do not decide blur or allow.

### 13.3 Whole-image blur reuse

Current `content.js` blurs or hides the whole `<img>`/`<video>` element and
`background.js` removes detector labels before replying. No region blur exists
today. The classifier therefore reuses the existing whole-image response
without changing CSS blur behaviour. Whether a reveal-for-suggestive button
stays depends on the product decision about a suggestive band; Owen has no
suggestive class.

### 13.4 Memory storage change and schema versioning

Current detector memory record in `background.js`:

```text
url -> { explicit_score, suggestive_score, verdict, ts }
```

A future classifier record must include model identity, policy version and
record schema so old and new values cannot be mixed:

```text
url -> {
  schema_version: 2,
  model_id: "owen-xs",
  model_sha256: "8c28...b689",
  policy_version: 1,
  verdict: "explicit" | "suggestive" | "safe" | "unknown",
  class_scores: { NSFL, NSFW, SFW },
  score_margin: ...,
  ts: ...
}
```

Rules: keep local storage only and never store image bytes or thumbnails; old
NudeNet records must be ignored and rescanned, never read as probabilities; a
record with missing/wrong schema or model id triggers a fresh scan; new
policy/model versions invalidate old cached verdicts; remember only validated
verdicts.

### 13.5 Queue and recovery behaviour

Current verified behaviour in frozen v0.14.1:

- `offscreen.js` loads one model session lazily, has a serial promise queue
  with limit `MAX_QUEUE = 8`, returns `{error: "busy"}` when full, keeps a
  cached `unavailable` reason on load failure, and closes after 5 idle minutes.
- `background.js` opens the offscreen page, retries once if the page closed,
  returns `ai-unavailable` on failure, and deletes `labels` before replying.
- `content.js` retries a failed check up to `MAX_RETRY = 2` times, then stops;
  a missing verdict or error is never treated as safe.

Proposed classifier path keeps the same bounded queue, busy response and
fail-closed retry rules. On session close, call `InferenceSession.release()`
when supported by the vendored ONNX Runtime Web build. Invalid output or load
failure returns an error; the page may retry a bounded number of times, but
never becomes `safe`. Do not add unbounded retries or a background retry loop.

### 13.6 Existing tests that need migration (future work)

| Existing test area | Needed migration work |
| --- | --- |
| `tools/policy_test.mjs` | Keep frozen detector policy tests. Add classifier policy boundary tests only after thresholds are approved: invalid score, unknown sensitivity, versioned record, NSFL/NSFW/SFW separation. |
| `tools/parity_test.py` / `tools/parity_run.mjs` | Keep NudeNet parity against frozen v0.14.1. Add Owen Python/browser adapter parity on harmless pictures and exact input preprocessing. |
| `tools/browser_smoke.py` | Add Owen hash/file checks, missing-model fail-closed check, valid output check, queue/busy behaviour and one inference. Keep existing NudeNet smoke frozen. |
| `tools/memory_test.mjs` | Keep detector record tests. Add old-record rejection, wrong model/policy version rejection, remember validation and no-image-storage checks for classifier record. |
| `tools/content_test.mjs`, `status_test.mjs` | Verify whole-element blur still applies, no detector labels reach page, error/unknown not shown as safe, status wording matches scope. |
| `tools/eval/` and Track A fixtures | Rerun after governed dataset approval; harmless synthetic fixtures remain NOT accuracy evidence. Precision, recall, TP, FN and FNR stay NOT MEASURED until then. |
| `tools/model_research/owen_tests.py`, `owen_scoring_test.mjs` | Keep adapter and mapping tests green; extend only for approved migration behavior. |

### 13.7 Model switching and rollback strategy

- **No production feature flag now.** No model selector or dual-model runtime
  is added in this phase. Cutover requires separate gates and approval.
- **Keep the frozen baseline.** Preserve `v0.14.1`, its tag, `dist/pornguard-ai-0.14.1.zip`,
the NudeNet model file and its SHA-256 unchanged. Do not reuse or rename that
artifact for Owen.
- **Hash check at load.** A future classifier package must pin the Owen ONNX
  SHA-256 (`8c28c49d...b689`) and byte size. A mismatch or missing file must
  fail closed (`ai-unavailable`/error), never return safe.
- **Rollback by previous release.** If a future release regresses, the user or
  maintainer can reinstall the frozen v0.14.1 package. Its detector code and
  model are untouched. Test this path before any future release.
- **Storage compatibility on rollback.** Old v0.14.1 `rememberedVerdict`
  requires `explicit_score` and `suggestive_score`; classifier records without
  those fields are rejected/dropped and rescanned. The classifier path must
  likewise ignore old NudeNet records. Never reinterpret one model's scores as
  another model's scores.
- **No silent downgrade of protection.** If rollback occurs while model files
  or records are missing, the extension must report an error or unavailable
  state, not show media as processed or safe.
- **Optional future dual-model test mode** (if separately approved) would need
  explicit `model_id` in every message and cache record. It is not designed
  or implemented here.

## 14. What remains uncertain

- Real-world accuracy, precision, recall, TP, FN and FNR: **NOT MEASURED**.
- Correct thresholds and sensitivity mapping: **NOT APPROVED / NOT CALIBRATED**.
- NSFL handling and suggestive-band product decisions: **OPEN**.
- Legal clearance and training-data rights: **LICENSING REVIEW REQUIRED**.
- Chrome, WebGPU, real feeds, real video and store installation: **NOT TESTED**.
- Long-session memory/leak behaviour beyond the measured short runs: not
  proven. See `V015_OWEN_MEMORY_PROFILE.md`.
- This design is based on code reading and isolated research tests; no
  production integration was implemented or tested.
