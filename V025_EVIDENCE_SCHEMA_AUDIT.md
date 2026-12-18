# PornGuard AI V025 — Normalized Evidence Schema Audit

Date: 18 December 2026
Status: IMPLEMENTED. Production boundary wired. No model changed. No thresholds changed.

## 1. V024 finding: the production gap

At V024 HEAD `3f862f2`, `extension/evidence.js` existed but was only used by
`tools/v024_evidence_test.mjs`. The real production path was:

```
content.js -> background.js classifyUrl()
  -> askOffscreen() {type:"classifyBytes"}
  -> offscreen.js queue
  -> model_nudenet.js classify()
  -> engine.js classifyTensor() -> postprocess() + scoreVerdict()
  -> {verdict, score, explicit_score, suggestive_score, reasons, labels, ms}
  -> background.js validateFreshResult() (flat scores only)
  -> remember() -> {explicit_score, suggestive_score, verdict, ts}
  -> content.js applyVerdict()
```

Answers to the Part 1 questions **before** this change:

1. No. NudeNet returned a flat score object, not normalized evidence.
2. No. `evidence.js` was used only in research tests.
3. It received the older flat provider result. `scoreVerdict` in `engine.js`
   produced NudeNet-specific `explicit_score`/`suggestive_score`.
4. Yes. NudeNet class interpretation was in `engine.js`, not `policy.js`.
5. Yes, the rounded per-class labels were returned in `labels`, but the page
   path dropped them and memory never stored them.
6. No. An unknown class label outside the 18 NudeNet labels was ignored by
   `scoreVerdict`, so it became SAFE.
7. Errors were distinct in `background.js` (`result.error`), unknown verdicts
   were rejected by `validateFreshResult`, but there was no schema status
   for unknown/unsupported evidence.
8. Provider id was in `ai_config.js` only; it was not on the result object.
9. Partially. Content script used a scan generation; the background cache
   had no model identity or age limit.
10. Partially. `validateFreshResult` validated flat scores; the evidence
    schema was not on the path.

## 2. What changed in production

- `extension/engine.js` owns the NudeNet adapter function
  `evidenceFromLabels(labels, {sensitivity, inputDims})`. It keeps the
  existing `scoreVerdict` rules unchanged and converts the result to
  normalized evidence (`provider`, `model`, `modelVersion`, `type:
  "detection"`, `category`, `explicitScore`, `suggestiveScore`, `score`,
  `classes`, `regions`, `inputDims`, `provenance`).
- `extension/model_nudenet.js` calls `evidenceFromLabels`, validates the
  evidence with `validateEvidence`, and returns the flat verdict fields plus
  `evidence`, `provider`, `model`, `modelVersion`.
- `extension/offscreen.js` checks the evidence object before answering
  (`checkProviderResult`). Missing or invalid evidence becomes
  `{error:"ai-failed", reason:"invalid-evidence:..."}`.
- `extension/background.js` `validateProviderResult()` requires valid
  evidence from the configured provider (`knownProviders` +
  `expectedModel`), calls the shared policy function
  `verdictFromEvidence()` from `policy.js`, and requires the flat verdict
  fields to agree with it.
- `extension/policy.js` gained `verdictFromEvidence(evidence, sensitivity)`.
  It still contains no NudeNet labels.

Production call flow after V025:

```
content.js scanMedia()
  -> chrome.runtime.sendMessage({type:"classify", url})
  -> background.js classifyUrl()
       fetch(url) -> bytes64
  -> askOffscreen({type:"classifyBytes", bytes64, mime, sensitivity})
  -> offscreen.js checkProviderResult()/queue.enqueue()
  -> model_nudenet.js classify()
       engine.js toTensorFromRGBA -> ort run -> postprocess
       engine.js evidenceFromLabels() -> normalized evidence
       validateEvidence(evidence, {knownProviders:["nudenet-320n"]})
  -> offscreen.js checkProviderResult() -> sendResponse
  -> background.js validateProviderResult()
       validateEvidence -> verdictFromEvidence() -> policy.js
  -> remember() stores {schemaVersion, provider, model, modelVersion,
                        explicit_score, suggestive_score, verdict, ts}
  -> content.js applyVerdict() (blur / hide)
```

## 3. Schema fields (final)

| Field | Purpose |
|---|---|
| `schema` | Fixed string `pornguard-evidence/1`. Unsupported value rejected. |
| `provider` | Provider id, pattern `[a-z0-9][a-z0-9._-]{0,63}`. |
| `model` | Model id or null. |
| `modelVersion` | Model version/revision or null. |
| `status` | `ok`, `unknown`, `unsupported`, `error`. |
| `type` | `detection`, `classification`, `multilabel`; required for `ok`. |
| `category` | `explicit`, `suggestive`, `safe`; required for `ok`, null otherwise. |
| `explicitScore` | Policy input, finite number 0..1 (required for `ok`). |
| `suggestiveScore` | Policy input, finite number 0..1 (required for `ok`). |
| `score` | Result score for `ok`, finite 0..1 when present. |
| `classes` | Array of `{label, score}` preserving model class identities. |
| `regions` | Array of `{label, score, box:[x,y,w,h]}` for detectors. |
| `inputDims` | `[width,height]` or null; positive integers <= 16384. |
| `provenance` | Small plain object (adapter, class order, diagnostics). |
| `error` | Error code string for `error`; optional otherwise. |

Object detection and whole-image classification are distinct through
`type` + `regions` + per-model `provenance`. Scores from different models
are never compared: each adapter sets its own `explicitScore` and
`suggestiveScore`, and shared thresholds in `policy.js` are still the only
thresholds (unchanged: low 0.45/0.75, medium 0.3/0.6, high 0.18/0.45).

## 4. Validation coverage

`extension/evidence.js` now checks:

- non-object / array evidence, missing or unsupported schema;
- unknown provider id format and providers outside the caller's allowed list;
- `model`/`modelVersion` type, `expectedModel` mismatch, unsupported model
  version when the caller passes `allowedVersions`;
- unknown status, unknown type, unknown category, category on non-ok status;
- NaN, Infinity, negative, above-one scores;
- missing/non-array `classes`/`regions`, invalid box length, negative or
  non-finite box values, boxes outside `inputDims`;
- invalid `inputDims` (zero, negative, fractional, too large);
- missing error message for `status: "error"`;
- oversized objects: >256 regions, >256 classes, >65,536 JSON characters,
  un-serializable/circular provenance.

Test: `tools/v025_evidence_schema_test.mjs` — **44 passed, 0 failed**.
`tools/v024_evidence_test.mjs` was updated to include `type` in its valid
fixture (schema now requires a type for `ok` evidence) — **6 passed**.

## 5. Fail-closed behaviour

- `status: "unknown"` -> `verdictFromEvidence` returns `unknown-evidence`.
- `status: "unsupported"` -> `unsupported-evidence`.
- `status: "error"` -> returns the error, never a verdict.
- Evidence category that disagrees with the scores -> `inconsistent-evidence`.
- Missing evidence in the production path -> `{error:"invalid-evidence"}`.
