# v0.15 Owen XS Policy-Evidence Mapping Proposal

Date: 16 December 2026
Model: `OwenElliott/image-safety-classifier-xs`
Pinned revision: `2b33625727f94d117e9896bec2521d8fa030caa2`
ONNX SHA-256: `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`
Status: **PROPOSED / NOT APPROVED / NOT IMPLEMENTED. RESEARCH ONLY.**
No production threshold is selected. No production file changed.

The research implementation is `tools/model_research/owen_policy_mapping.py`.
It accepts the validated three-class output from `owen_scoring.py`, preserves
the three class scores and returns evidence only. It never returns a final
production protection verdict.

---

## 1. What problem is being investigated

Owen XS returns three whole-image class scores: **NSFL**, **NSFW** and **SFW**.
NudeNet returns detector boxes and 18 body-part labels. PornGuard AI must not
force classifier output into the NudeNet schema. It must not silently merge
NSFL (gore) into NSFW (adult content) or treat an SFW top score as automatic
permission to show media.

The proposal answers:

- what each Owen output means;
- how a classifier differs from the detector;
- what responsibilities belong in each architecture layer;
- how model-specific scores are validated;
- how class scores, score margin and near-tie diagnostics are kept;
- what happens for near ties, unsupported categories and invalid output;
- how memory records must differ and why schema versioning is required;
- which product-policy questions must be decided separately.

## 2. Programming concepts involved

- **Classifier:** gives one whole-image label distribution. Owen returns
  `[1, 3]` probabilities with no boxes.
- **Object detector:** finds objects with boxes. NudeNet returns
  `[1, 22, 2100]` raw data that becomes boxes, scores and 18 labels.
- **Softmax:** turns raw logits into values that are positive and sum to 1:
  `softmax(z)_i = exp(z_i) / sum(exp(z_j))`.
- **Calibration:** making score values match observed real outcomes on a
  governed dataset. Softmax alone does not guarantee this.
- **Adapter:** model-specific code that validates raw output and returns a
  normalised result. It knows model maths, not product thresholds.
- **Policy evidence:** mapped signals for a policy layer. It carries source
  labels, scores, margin and states, but no final verdict.
- **Score margin:** difference between the highest and second-highest class
  scores. A small margin means the model is unsure between two classes.
- **Near tie:** a small score margin, reported only as diagnostic evidence.
- **Schema version:** a field that tells readers which record shape is stored.
  It lets a future version reject old or incompatible records safely.
- **Fail closed / UNKNOWN:** invalid or unsupported state never becomes
  `SAFE`. It returns an error or `UNKNOWN`.

## 3. Separation of responsibilities

| Layer | Responsibility | Does not do |
| --- | --- | --- |
| 1. Model inference | Load the pinned ONNX file, decode image, resize to 224x224 RGB, build tensor, run ONNX Runtime Web | No thresholds, no verdict, no boxes |
| 2. Model-output validation | Check one output named `probabilities`, shape `[1, 3]`, finite values, range, sum and renormalise tiny float32 overshoot | No label guessing, no silent zero or safe |
| 3. Model-specific evidence mapping | Preserve three class scores, choose highest-scoring class as model prediction, calculate margin and near-tie diagnostic, map separate signals | No final protection decision, no merge of NSFL and NSFW |
| 4. Shared policy interpretation | Apply separately approved calibrated thresholds and product rules to evidence; keep invalid/unknown states | No model maths, no NudeNet thresholds for Owen |
| 5. Protection response | Blur/hide whole media element, cache verdict with model/policy version, show status | No direct raw model scores in page DOM |

The research module covers layers 2 and 3 only as a proposal. Shared policy
(layer 4) and protection response (layer 5) are design only.

## 4. Model outputs preserved as three distinct values

| Model output | Meaning from pinned documentation | What it is | What it is not |
| --- | --- | --- | --- |
| `NSFL` | gore | Separate score `P(NSFL)` | Not adult content; not SFW; not a policy verdict |
| `NSFW` | pornographic or highly suggestive content | Separate score `P(NSFW)` | Not a body-part detector score; not a calibrated threshold |
| `SFW` | everything else | Separate score `P(SFW)` | Not automatic product SAFE |

Class order is fixed by the pinned config and README and must stay:

```text
index 0 = NSFL
index 1 = NSFW
index 2 = SFW
```

The adapter keeps all three in `labels` and `label_scores`. The mapping module
keeps the same three values in `class_scores`, in fixed `class_order`. Derived
`risk_scores.nsfw_or_nsfl` (NSFW + NSFL) is optional evidence, not a model
class and not the default gate.

## 5. Why Softmax outputs are not necessarily calibrated probabilities

Owen's graph contains Softmax, so outputs are valid probability values that
sum to 1. This is a mathematical property, not a calibration guarantee:

- Softmax converts relative logits to a normalised vector. It does not know
  the real-world base rate of explicit images on user pages.
- A model can be overconfident. A score of 0.90 may not mean 90 out of 100
  images are positive.
- Training data is web-scraped and noisy. It includes synthetic drawings,
  memes, AI images, screenshots and under-represented NSFL examples.
- Class imbalance and label checking errors can bias confidence.
- The pinned README uses direct 224x224 resize, while training config keeps
  bicubic and centre-crop settings. Preprocessing differences can change
  scores.

Therefore the policy needs calibration on a separately approved governed
dataset. **No production threshold is chosen in this document.**

## 6. Classifier compared with NudeNet detector

| Item | Frozen NudeNet 320n (detector) | Owen XS (classifier) |
| --- | --- | --- |
| Input | 320x320, top-left pad, BGR convention in frozen engine | 224x224 direct resize, RGB, 0..255, NCHW |
| Output | Boxes and 18 NudeNet labels from `[1, 22, 2100]` | One probability vector `[1, 3]` |
| Meaning | Where and what body parts / classes appear | Whole-image class distribution |
| Postprocessing | Box decoding, confidence filter, NMS | Validate shape/range/sum, keep three scores |
| Policy inputs | `explicit_score`, `suggestive_score` from detector labels | `P(NSFL)`, `P(NSFW)`, `P(SFW)` evidence |
| NudeNet thresholds | `low [0.45, 0.75]`, `medium [0.30, 0.60]`, `high [0.18, 0.45]` (frozen) | **NOT APPROVED — must be calibrated independently** |
| Suggestive class | Has covered/adjacent body-part labels | No dedicated suggestive class |
| Blur behaviour | Whole `<img>`/`<video>` element | Same whole-element blur possible; no boxes needed |

Do not compare NudeNet detector confidence with Owen whole-image probability
as if they meant the same thing. Do not copy or scale NudeNet thresholds.

## 7. Mapping evidence schema (research proposal)

`policy_evidence_from_outputs(output_map)` validates raw ORT-style outputs
through the adapter and maps them. `policy_evidence_from_result(result)`
validates an already normalised adapter result. Both return one of two
schemas.

### 7.1 Valid evidence (`status: "EVIDENCE_ONLY"`)

```json
{
  "schema": "pornguard-owen-policy-evidence-proposal/1",
  "policy_mapping_version": 1,
  "model_id": "owen-xs",
  "model_sha256": "8c28...b689",
  "status": "EVIDENCE_ONLY",
  "output_kind": "classifier_probabilities",
  "class_order": ["NSFL", "NSFW", "SFW"],
  "class_scores": {"NSFL": 0.2, "NSFW": 0.3, "SFW": 0.5},
  "highest_scoring_class": "SFW",
  "highest_scoring_score": 0.5,
  "score_margin": 0.2,
  "diagnostic_information": {
    "margin_between_top_two_classes": 0.2,
    "near_tie": false,
    "exact_tie": false,
    "near_tie_margin_used_for_diagnostic_only": 0.10,
    "tie_break_order": ["NSFL", "NSFW", "SFW"]
  },
  "model_prediction": {
    "class": "SFW",
    "is_guaranteed_truth": false
  },
  "policy_decision": {
    "verdict": "UNKNOWN",
    "status": "NOT_EVALUATED",
    "thresholds_approved": false
  },
  "thresholds_approved": false,
  "signals": {
    "adult": {"source_labels": ["NSFW"], "probability": 0.3, "state": "NOT_CALIBRATED", "threshold": "NOT_APPROVED"},
    "gore": {"source_labels": ["NSFL"], "probability": 0.2, "state": "PRODUCT_SCOPE_OPEN", "threshold": "NOT_APPROVED"},
    "suggestive": {"source_labels": [], "probability": null, "state": "UNSUPPORTED_BY_MODEL", "threshold": "NOT_APPROVED"},
    "combined_nsfw_or_nsfl": {"source_labels": ["NSFW", "NSFL"], "probability": 0.5, "state": "DERIVED_OPTIONAL_NOT_DEFAULT", "threshold": "NOT_APPROVED"}
  }
}
```

The example omits some explanatory note fields for brevity. All three class
scores are preserved. `highest_scoring_class` is a **model prediction**, not
a guaranteed truth and not a policy verdict.

### 7.2 Score margin and near tie

The score margin is the highest score minus the second-highest score:

```text
[NSFL 0.20, NSFW 0.30, SFW 0.50] -> highest SFW, margin 0.20 (not near tie)
[NSFL 0.50, NSFW 0.50, SFW 0.00] -> highest NSFL (first in class order), margin 0.00 (exact tie)
[NSFL 0.10, NSFW 0.46, SFW 0.44] -> highest NSFW, margin 0.02 (near tie)
```

- Exact tie means margin at most `1e-12`. The highest class follows class
  order NSFL, NSFW, SFW.
- Near tie uses diagnostic margin `0.10`. **This is a diagnostic value only,
  not a production threshold.** It flags model uncertainty for review.
- A near tie never triggers a blur, allow, or safe decision by itself.

### 7.3 Invalid evidence (`status: "ERROR"`)

Invalid input returns `class_scores: null`, `highest_scoring_class: null`,
`score_margin: null`, `diagnostic_information: null`,
`policy_decision: {"verdict": "UNKNOWN", "status": "ERROR"}` and an `error`
code from the adapter. It never becomes SAFE.

## 8. Unsupported categories and invalid scores

### 8.1 Unsupported category

If a product category has no model support, policy must say
`UNSUPPORTED_BY_MODEL` (or `PRODUCT_SCOPE_OPEN` when the model can score it
but product scope is undecided). It must not invent a score or reuse another
class:

- **Suggestive:** Owen has no dedicated suggestive class. A soft band would be
  a new calibrated product rule. Do not pretend Owen classifies suggestive
  separately.
- **NSFL / gore:** Owen has a real NSFL class, but product scope is open. If
  the product decides not to filter gore, preserve NSFL evidence, do not map
  it to NSFW or SFW, and do not claim gore filtering in UI text.
- **Unknown product category:** return unsupported or unknown state, not SAFE.

### 8.2 Invalid scores stay UNKNOWN/ERROR

| Invalid condition | Adapter / mapping result | Must not become |
| --- | --- | --- |
| Missing output or missing values | `missing_output` / `invalid_probabilities` error | SAFE |
| Extra output | `unexpected_outputs` error | SAFE |
| Wrong length / shape | `wrong_shape` / `invalid_probabilities` | SAFE |
| Non-number, bool or malformed data | `invalid_type` / `invalid_output` | SAFE |
| NaN or positive/negative Infinity | `non_finite` error | SAFE |
| Negative score or score above 1 | `out_of_range` error | SAFE |
| Bad probability sum | `invalid_sum` error | SAFE |
| Malformed normalised result | `missing_field` / `score_mismatch` / etc. | SAFE |
| Policy thresholds not approved | evidence only, verdict `UNKNOWN` | SAFE |

## 9. Model-specific memory records and schema versioning

Current production memory in `background.js` stores only flagged URLs:

```text
url -> { explicit_score, suggestive_score, verdict, ts }
```

That record is detector-specific. It has no model id, no class scores and no
schema version. A future classifier record must be different, for example:

```text
url -> {
  schema_version: 2,
  model_id: "owen-xs",
  model_sha256: "8c28...b689",
  policy_version: 1,
  evidence_status: "EVIDENCE_ONLY" | "ERROR",
  verdict: "explicit" | "suggestive" | "safe" | "unknown",
  class_scores: { NSFL, NSFW, SFW },
  score_margin: ...,
  signals: { adult, gore, suggestive, combined_nsfw_or_nsfl },
  ts: ...
}
```

Why schema versioning is required:

- Old NudeNet records have `explicit_score` and `suggestive_score`; those
  values are detector confidences, not Owen probabilities. Reusing them would
  silently mix incompatible score meanings.
- If an old package reads a new record, or a new package reads an old record,
  the record must be ignored and rescanned, never treated as safe.
- Future calibration or model changes need a new `policy_version` or
  `schema_version` so old cached verdicts are re-evaluated.
- No image bytes, thumbnails or per-page content should be stored. Keep the
  existing local-only habit.
- A cached `safe` verdict should not hide a new invalid model output path;
  fresh scans still use fail-closed validation.

## 10. Product-policy implications (separate from model mapping)

These are **product decisions**, not model facts. They need project-owner
approval before migration:

1. **NSFL / gore scope:** Should gore produce an explicit/blur verdict, be
   outside scope, or have a separate control? If ignored, gore-only images
   with low `P(NSFW)` could pass. Wording must match chosen scope.
2. **Suggestive band:** Keep a click-to-reveal soft band or simplify to one
   blur gate? Owen has no suggestive class; a soft band needs an approved
   probability range and calibration.
3. **Single combined gate:** Use `P(NSFW)` alone or `P(NSFW)+P(NSFL)`? This
   is a policy choice; both exist as separate evidence.
4. **Sensitivity names:** `low`, `medium`, `high` can stay user-facing names
   only if meaning stays clear. Their thresholds must be calibrated
   separately, not copied from NudeNet.
5. **Whole-image response:** Production already blurs the whole
   `<img>`/`<video>` element. Keep it. No region-blur change is needed.
6. **User wording:** Do not claim gore filtering, "all NSFW" coverage, or
   better accuracy before governed evaluation. Accuracy, precision, recall,
   TP, FN and FNR are **NOT MEASURED**.
7. **False positives and sensitive content:** Health education, art, anatomy
   and drawings can score high on a web-trained classifier. A benign
   false-positive budget and user appeal/reveal behaviour belong in policy
   review.
8. **Caching and settings changes:** If sensitivity, policy version or model
   version changes, cached verdicts must be re-evaluated or rescanned.

## 11. What changed in the research code

- Completed `tools/model_research/owen_policy_mapping.py`: research-only
  mapping from validated result or probability vector to evidence only; keeps
  three class scores, selects highest-scoring class as model prediction,
  calculates score margin, reports exact/near ties as diagnostics, marks
  unsupported suggestive and open gore scope, rejects invalid result to
  `UNKNOWN`/`ERROR`, and chooses no thresholds.
- Added tests in `owen_tests.py` for NSFL/NSFW/SFW mapping, class order,
  highest class, margin, exact tie, near tie, malformed vectors and results,
  error states and no production verdict.
- No production `policy.js`, `engine.js`, `background.js`, threshold, model,
  manifest or ZIP changed.

## 12. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/owen_tests.py
bun tools/model_research/owen_scoring_test.mjs
```

Tests call both `policy_evidence_from_result()` with valid and malformed
adapter results and `policy_evidence_from_probabilities()` with vectors for
wrong length, missing values, NaN, positive/negative Infinity, negative
scores, scores above 1 and bad sums. They check class order, exact and near
ties, margin calculation, diagnostic-only status and that no valid or invalid
case ever becomes a production verdict.

## 13. What remains uncertain

- **Thresholds:** none are approved or calibrated. Sensitivity mapping is
  open.
- **Real-world calibration:** score calibration on real pages is NOT
  MEASURED.
- **Accuracy:** precision, recall, TP, FN and FNR are NOT MEASURED because no
  governed positive dataset was used.
- **NSFL and suggestive product scope:** open decisions.
- **Preprocessing mismatch:** pinned training config and ONNX README usage
  differ; pick and test one exact path in a future approved evaluation.
- **Near-tie margin:** 0.10 is a diagnostic choice for now; it has not been
  validated on real content and is not a production threshold.
- **Policy implementation:** shared classifier policy is design only; no
  production policy code exists or was tested.
- **Licensing:** training-data rights unresolved; status remains
  `LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION`. No
  migration may start before all gates pass.
