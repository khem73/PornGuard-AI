# v0.15 Model Migration Proposal — Detector to Classifier

Date: 16 December 2026
Status: **PROPOSED / NOT APPROVED / NOT IMPLEMENTED.** No production extension
file, model, threshold, manifest or ZIP was changed. This document explains
what a future migration would require if the project owner later approves it.

---

## 1. Current production architecture (verified from the code)

```text
content.js (page)
  finds <img>, <video>, posters, CSS backgrounds
        |
        v
background.js (service worker)
  fetch image bytes locally -> base64 -> asks offscreen page
  stores media memory {explicit_score, suggestive_score, verdict, ts}
        |
        v
offscreen.js (hidden extension page)
  decode -> canvas resize to 320x320 (pad top-left, BGR) -> tensor
  ONNX Runtime Web WASM (1 thread) -> nudenet-320n.onnx
        |
        v
engine.js
  postprocess [1, 22, 2100] -> boxes + 18 NudeNet labels -> NMS
        |
        v
policy.js
  NudeNet labels -> explicit_score, suggestive_score
  low [0.45, 0.75], medium [0.30, 0.60], high [0.18, 0.45]
  -> verdict: explicit / suggestive / safe
        |
        v
background.js -> content.js
  verdict only; background deletes labels before replying
  content.js blurs or hides the whole <img>/<video> element (CSS filter)
```

**Key finding from reading the code:** the current product already blurs the
whole media element. It does not use detector boxes to blur regions, and
`background.js` deletes `labels` before the page sees them
(`if (result.labels) delete result.labels`). Detector boxes are used only
inside `engine.js` to build labels and scores.

That means the proposed migration is mainly a **scoring and model-adapter
change**, not a blur-UI redesign. The assignment's question "must blur change
from region-level to whole-image handling?" is answered: **no region-level blur
exists in the production code today; whole-element blur already matches a
classifier.**

---

## 2. Proposed clean separation

Do not force classifier outputs into the NudeNet detector schema
(`class`, `score`, `box`). Use four layers:

```text
1. MODEL-SPECIFIC INFERENCE ADAPTER          (new code, one per model)
   - input size, layout, channel order, scaling
   - ONNX Runtime Web session load and run
   - output validation; softmax if the graph does not include it
   - returns raw label probabilities or logits as numbers

2. NORMALISED MODEL OUTPUT                  (new shared shape)
   {
     "model_id": "owen-xs",
     "model_sha256": "8c28...",
     "policy_version": 1,
     "model_type": "classifier",
     "label_scores": { "NSFL": 0.03, "NSFW": 0.05, "SFW": 0.92 },
     "risk_scores": { "nsfw": 0.05, "nsfl": 0.03 },
     "input": { "width": 640, "height": 480 }
   }
   Detector output would use its own normalised form with boxes.

3. SHARED DECISION POLICY                    (policy.js, no model maths)
   - maps risk scores + sensitivity -> verdict (explicit / suggestive / safe)
   - keeps the existing invalid-score rule: invalid input is an error, never 0/safe
   - versioned so stored records can be checked

4. BROWSER PROTECTION RESPONSE               (mostly unchanged)
   - content.js applies blur/hide to the whole element
   - background.js remembers the verdict with policy/model version
   - popup/options show accurate status
```

### Proposed normalised risk values

| Model | Labels | Proposed risk score | Notes |
| --- | --- | --- | --- |
| OwenElliott XS | NSFL, NSFW, SFW | `P(NSFW)` = 0.05; optionally `P(NSFW)+P(NSFL)` as a separate gore-aware value | NSFL is gore, not sexual content. Product decision needed. |
| Marqo 384 | nsfw, safe | `P(nsfw)` | Two-class classifier. Softmax applied outside graph. |

Values above are examples from one harmless synthetic picture, not product
thresholds.

---

## 3. File-by-file impact (future work only)

| File | Current detector behaviour | Proposed classifier behaviour | Risk / note |
| --- | --- | --- | --- |
| `extension/offscreen.js` | Loads `models/nudenet-320n.onnx`; 320×320 padded BGR tensor; calls `classifyTensor`. | Loads the chosen ONNX file; model adapter builds the correct tensor (Owen 224×224 RGB 0..255; Marqo 384×384 RGB -1..1); returns normalised scores. Keep one thread and WASM. | Low technical risk; preprocessing changes per model. Must keep local only and no new permissions. |
| `extension/engine.js` | Detector decode `[1,22,2100]`, label threshold 0.2, NMS, `postprocess` returns labels with boxes; `classifyTensor` calls `scoreVerdict`. | Keep pure functions. Add classifier normalisation and validation; drop detector postprocess/NMS from the classifier path. Keep invalid output as error. | Medium: policy contract changes. Must not silently accept invalid shapes or NaN. |
| `extension/policy.js` | Labels -> explicit/suggestive scores; sensitivity thresholds low/medium/high; `scoreVerdict`, `verdictFromScores`, `rememberedVerdict`. | New threshold mapping for classifier probabilities. Keep `isScore` and fail-safe errors. Consider `policy_version` + `model_id` on records. | **High product impact:** thresholds cannot be copied from NudeNet. They need calibration on a governed dataset and approval. |
| `extension/background.js` | Memory record `{explicit_score, suggestive_score, verdict, ts}`; validates scores; deletes labels. | Store `{model_id, policy_version, risk_scores, verdict, ts}` or keep a translation layer; reject records from another model/policy version and rescan. Never treat an old/unreadable record as safe. | Medium: migration of existing user memory must be safe; old records should be ignored (fresh scan) rather than misread. |
| `extension/content.js` / `content.css` | Whole `<img>`/`<video>` element blur/hide; reveal for suggestive; pause video. | No structural blur change needed. Reveal-for-suggestive depends on whether the new policy still has a suggestive band. | Low for blur; product decision for reveal. |
| `extension/popup.html/js`, `options.html/js`, `settings.js` | Texts mention NudeNet/AI status indirectly; sensitivity labels low/medium/high. | Update status texts only if behaviour or scope changes (for example NSFL/gore not filtered). Keep sensitivity names conceptually consistent if thresholds are recalibrated. | Low to medium; avoid misleading claims. |
| `extension/manifest.json`, `build.py`, `dist/` | Manifest 0.14.1; `build.py` pins NudeNet URL and 30-file ZIP; model 12.15 MB. | Future version bump, new model URL, new file list, notices inside ZIP, package size check. | **NOT APPROVED.** Do not touch now. |
| Tests (`tools/`) | Parity, policy, memory, status, Edge smoke. | Add classifier contract tests, adapter determinism, policy boundary tests, memory version tests, Edge smoke and Track A rerun. | Required before release. |

### Package size impact (estimate only)

- OwenElliott XS ONNX is 13,137,569 bytes; removing NudeNet (12,150,158 bytes)
  and adding Owen XS changes the package by about +0.99 MB (about +1 MB).
- Marqo ONNX is 22,450,633 bytes; change about +10.3 MB.
- Existing v0.14.1 ZIP is 17,019,002 bytes (30 files). Actual future package
  size must be measured after an approved build; these are arithmetic estimates
  from file sizes only.

---

## 4. Sensitivity and verdict semantics

Current sensitivity is conceptually consistent: **low** is strict (less
blurring, higher gates), **high** is strict on content (more blurring, lower
gates). A classifier can keep the same three setting names, but the numbers
must change:

- **Option A — single risk band (recommended for a classifier):** verdict is
  `explicit` when `P(NSFW) >= t_explicit(sensitivity)`, otherwise `safe`.
  No separate "suggestive" band unless a second threshold is set below it.
  Consequence: the existing click-to-reveal "soft content" feature loses its
  NudeNet meaning unless the product defines a probability band for it.
- **Option B — two probability bands:** define `t_high(sensitivity)` and
  `t_low(sensitivity)` so that `P >= t_high` is `explicit` and
  `t_low <= P < t_high` is `suggestive`. This keeps the verdict vocabulary but
  is a **new product rule**, not a conversion of NudeNet thresholds.

**Do not map NudeNet thresholds directly.** NudeNet scores are per-body-part
detector confidences with different semantics from a whole-image classifier
probability. Any threshold change requires separate approval and calibration.

### Open product decisions

1. **NSFL / gore:** ignore it (keep adult-content scope), or treat it as
   explicit? Ignoring NSFL means a gore image predicted NSFL with low P(NSFW)
   could look "safe" to this product. The UI must not claim gore filtering.
2. **Suggestive content:** keep a revealable soft band or simplify to one
   blur gate? This changes user-visible behaviour.
3. **Whole-element blur:** already current behaviour; confirm it stays.

---

## 5. New regression tests required (future work)

1. **Contract tests:** input names/shapes/dtypes, channel order, value range,
   output shape and probability validity for the chosen model; invalid values
   raise, never become 0/safe.
2. **Policy tests:** boundary values at each sensitivity, NaN/Infinity/missing
   scores, unknown sensitivity fallback, versioned records.
3. **Memory tests:** old NudeNet record is not misread after migration; corrupt
   or wrong-version record triggers a fresh scan; remember rejects mismatched
   verdicts.
4. **Preprocessing parity:** browser canvas tensor vs a documented Python copy
   on the same harmless fixtures; report any gap. M3 already showed this matters
   on high-frequency noise.
5. **Edge smoke:** real Edge load, single-image inference, 100-scan stability,
   cold/warm timing and peak memory; compare against the approved 20% limit.
6. **Track A rerun:** 120 harmless synthetic fixtures, 3 runs each; point
   estimates against any separately approved targets. Precision, recall, TP,
   FN and FNR remain **NOT MEASURED** until a governed positive dataset exists.
7. **Packaging and notices:** ZIP contains licence notices, model hash matches,
   no research files or weights outside `models/`; frozen v0.14.1 unchanged.

---

## 6. Long-term architecture connections

The model adapter is one layer inside the broader proposals already prepared:

- `V015_DOMAIN_INTELLIGENCE.md` — licensed domain sources, signed updates,
  rollback, domain classification, URL/page metadata signals, local keyword
  filtering, local image analysis, separate video investigation, explicit
  unknown/uncertain states, false-positive reporting and privacy-preserving
  user reports. It rejects unrestricted crawling, browsing-history collection
  and cloud scanning; unknown domains are never called safe and are not all
  blocked by default.
- `V015_ACCOUNTABILITY_PROTECTED_MODE.md` — Accountability Center,
  trusted-person approval, time-limited requests, delayed setting changes,
  long confirmation phrases as friction (not security), administrator-managed
  Edge installation and InPrivate/Guest policies, standard Windows accounts,
  accurate protected/unprotected status, and legitimate recovery. It uses
  only supported Microsoft mechanisms and claims no tamper-proof protection.

Both remain **PROPOSED / NOT IMPLEMENTED**. This assignment does not add
advertising code, crawling, telemetry or new permissions.

---

## 7. Migration gates (do not start without each gate)

1. **Legal gate:** qualified review, licence evidence recorded, notices ready;
   no `LICENSING REVIEW REQUIRED` item unresolved.
2. **Product gate:** decision on NSFL, suggestive band, user-visible wording and
   whole-element blur.
3. **Evaluation gate:** calibration plan and governed dataset approval for
   thresholds; Track A rerun.
4. **Performance gate:** Edge results within the approved 20% provisional limit
   or a separately approved budget.
5. **Release gate:** separate approval of M7/new version, manifest, build and
   notices. Frozen v0.14.1 and history remain unchanged.

---

## 8. Limitations of this proposal

- It is based on reading the current code and the R6 research results. No
  migration code was written or tested.
- Package size changes are arithmetic estimates, not built packages.
- Thresholds, accuracy and real-page behaviour are not measured here.
- This is engineering planning, not legal advice.
