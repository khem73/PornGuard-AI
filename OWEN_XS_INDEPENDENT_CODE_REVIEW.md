# Owen XS Independent Code Review

Date: 20 December 2026
Scope: `extension/engine_owen_xs.js`, `extension/model_owen_xs.js`, `extension/ai_config_owen_xs.js`, `extension/provider_factory_experimental.js`
Status: **RESEARCH ONLY — NOT MERGED — NOT APPROVED FOR PRODUCTION**

## 1. Interface compliance

| Check | Result |
|---|---|
| Provider satisfies `validateProviderDescriptor` contract | PASS (metadata matches) |
| `load`, `classify`, `dispose`, `isReady`, `isLoading` present | PASS |
| `evidenceSchema === EVIDENCE_SCHEMA` | PASS |
| Capabilities declared as classification / whole-image / no regions | PASS |
| Experimental factory mirrors production allowlist pattern | PASS |

## 2. Metadata consistency

| Check | Result |
|---|---|
| `OWEN_PROVIDER` id consistent across engine/factory/config | PASS |
| `OWEN_MODEL` consistent | PASS |
| `OWEN_MODEL_VERSION` consistent (`research-xs`) | PASS |
| Factory `OWEN_ENTRY` matches provider descriptor | PASS |
| Label count in config (3) matches `LABELS.length` | PASS |

## 3. Input validation

| Check | Result |
|---|---|
| `riskFromProbabilities` rejects non-array | PASS |
| `riskFromProbabilities` rejects wrong length | PASS |
| `riskFromProbabilities` rejects NaN / Infinity | PASS |
| `riskFromProbabilities` rejects out-of-range | PASS |
| `classifyProbabilities` returns error object on invalid input | PASS |
| `toTensorFromRGBA` handles any dimensions (no validation) | FINDING F1 |

**F1 (minor):** `toTensorFromRGBA` does not validate that `rgba.length === width*height*4`. A mismatched buffer silently reads out of range or truncates. Recommend adding a length check returning an error. Not a safety issue because invalid input yields NaN/undefined which later fails probability validation, but it is a robustness gap.

## 4. Output validation

| Check | Result |
|---|---|
| `classifyProbabilities` validates every probability | PASS |
| `evidenceFromProbabilities` validates via `validateEvidence` | PASS |
| `model_owen_xs.js` validates evidence before returning | PASS |
| Invalid evidence throws (never safe) | PASS |

## 5. Provider lifecycle

| Check | Result |
|---|---|
| `load` deduplicates concurrent calls | PASS |
| `loading` reset in `finally` | PASS |
| `dispose` releases session and clears canvas/ctx | PASS |
| `isReady` / `isLoading` reflect state | PASS |
| Duplicate init returns same session | PASS (mocked test) |
| Init failure leaves session null | PASS (mocked test) |
| Reinit after dispose works | PASS (mocked test) |

## 6. Error handling

| Check | Result |
|---|---|
| Model HTTP failure throws | PASS (code path) |
| `createImageBitmap` failure propagates | PASS (no catch, propagates) |
| Invalid evidence throws `invalid-evidence:` | PASS |
| Evidence status not ok throws | PASS |

## 7. Evidence generation

| Check | Result |
|---|---|
| `type: "classification"` | PASS |
| `inputDims: [224, 224]` | PASS |
| `regions: []` (no boxes) | PASS (makeEvidence default) |
| Original class probabilities preserved in `classes` | PASS |
| Provenance recorded | PASS |

## 8. Policy compatibility

| Check | Result |
|---|---|
| Uses `verdictFromScores(risk, 0, sensitivity)` with risk = NSFL+NSFW | FINDING F2 |
| Maps result to `category: explicit` only when verdict explicit | PASS |
| NSFL not auto-classified as safe | PASS (risk includes NSFL) |
| Unsupported/unknown status never becomes safe | PASS |

**F2 (design, not a code bug):** The adapter collapses NSFL and NSFW into a single risk score (`probabilities[0] + probabilities[1]`) and feeds it as `explicitScore`, with `suggestive_score = 0`. This invents a mapping that the mission explicitly warns against: "Do not invent separate explicit and suggestive probabilities." Here the explicit score is a sum of two classes, not an independently measured explicit probability. The mapping is not semantically defensible without evaluation. This must remain experimental and must not be used for production policy until a governed evaluation supports it. Evidence status is `ok`, which allows a verdict; given the unverified mapping, consider marking evidence `unknown` until approved (as the V025 Owen adapter does).

## 9. Hidden dependency on NudeNet constants

| Check | Result |
|---|---|
| No import of `engine.js` NudeNet constants | PASS |
| No use of `EXPLICIT_CLASSES` / `SUGGESTIVE_CLASSES` | PASS |
| No use of NudeNet label list | PASS |
| No use of NudeNet input size (320) | PASS (uses 224) |

## 10. External code execution / dynamic loading

| Check | Result |
|---|---|
| No `eval` / `new Function` | PASS |
| No arbitrary module loading beyond static `import` | PASS |
| `provider_factory_experimental.js` uses dynamic `import("./model_owen_xs.js")` only for the registered entry | PASS (static path, allowlisted) |
| No webpage-selectable provider id | PASS (config-driven, not message-driven) |

## 11. Additional findings

- **F3 (correctness risk):** `model_owen_xs.js` applies `softmax` to the model output unconditionally. If the model already outputs probabilities, this double-applies softmax. See metadata report. Severity: high for correctness, but only affects real inference (not tested here).
- **F4 (preprocessing):** `toTensorFromRGBA` uses RGB order (R, G, B). The SwiftFormer base may expect a different channel order or ImageNet normalization. Unverified. Severity: high for correctness.
- **F5 (letterboxing):** Preprocessing letterboxes with black padding and low-quality smoothing. Training preprocessing unknown. Severity: medium.
- **F6 (NSFL handling):** The mission says "Do not automatically classify NSFL as adult content." The current mapping treats NSFL as part of the explicit risk. This is a policy decision requiring evaluation, not a code defect, but it must be revisited. Severity: medium (policy).
- **F7 (uncertainty):** There is no defined behavior for uncertain predictions (near-tie between classes). The V025 adapter computes a near-tie margin but the engine does not use it. Severity: medium.
- **F8 (suggestive):** `suggestive_score` is hardcoded to 0. The model has no suggestive class. This loses the suggestive distinction. Severity: medium (design limitation of a 3-class classifier).

## 12. Resolved defects

None in this review. The code review is read-only. Defects are recorded as findings for the owner. No production files were changed.

## 13. Summary

The adapter is structurally sound and follows the provider contract. The main risks are correctness (preprocessing/softmax unverified) and policy semantics (collapsing NSFL+NSFW into one risk score without evaluation). These are tracked in `OWEN_XS_RISK_REGISTER.md`. The branch must remain unmerged.