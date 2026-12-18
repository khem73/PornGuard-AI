# PornGuard AI V025 — Golden NudeNet Parity Report

Date: 18 December 2026
Status: PARITY VERIFIED. No production threshold changed.

## 1. Method

Two paths are compared for every valid fixture:

- **Old path:** `engine.js scoreVerdict(labels, sensitivity)` (the V024 and
  earlier decision function; still unchanged inside `engine.js`).
- **New path:** `engine.js evidenceFromLabels(labels, {sensitivity, inputDims})`
  -> `validateEvidence()` -> `policy.js verdictFromEvidence(evidence, sensitivity)`.

A fixture passes only when both return no error, the same verdict, the
same score, and the same explicit/suggestive scores.

## 2. Results

`tools/v025_golden_parity_test.mjs`: **39 passed, 0 failed**.
`tools/v024_golden_parity_test.mjs`: **6 passed, 0 failed**.
`tools/policy_test.mjs`: **127 passed, 0 failed** (unchanged).

Covered cases:

| Case | Result |
|---|---|
| Score below thresholds | same safe decision |
| Score at explicit threshold (medium 0.3, low 0.45, high 0.18) | same explicit |
| Score above threshold | same explicit |
| All five explicit classes | same explicit, max score |
| Covered classes and paired min rule (`min(breast,genitalia)*1.2`) | same suggestive |
| Belly `*0.9` rule | same suggestive |
| Non-relevant known labels (FACE_*, FEET_*) | same safe |
| Multiple detections, same class max | same explicit |
| Overlapping detections (NMS in postprocess + max per class) | same decision |
| Empty detections `[]` | same safe |
| Malformed detections (null, non-array, missing class, bad item) | old error, new error status, never safe |
| Invalid numeric values (NaN, Infinity, negative, >1, string, missing) | old `invalid-score`; new status `error`; verdict is error, never safe |
| Unknown label outside the 18 NudeNet labels | **changed, see section 3** |
| Missing classes / inconsistent tensor dims | rejected as error, never safe |
| Invalid bounding box (negative or outside input dims) | evidence schema `invalid-region`; production path rejects |
| Synthetic raw tensor `[1, 22, 2]` -> `postprocess` -> evidence -> policy | same explicit decision |
| Evidence category tampered to `safe` | rejected as `inconsistent-evidence` |

## 3. Identified difference (intentional fail-closed correction)

Input: `[{ class: "NEW_CLASS", score: 0.9 }]` (a class name outside the 18
NudeNet labels).

- Old behaviour: `scoreVerdict` ignored unknown classes. The verdict was
  `safe` with scores 0/0.
- New behaviour: `evidenceFromLabels` marks the evidence `status:
  "unsupported"`, `error: "unsupported-class"`. `verdictFromEvidence`
  returns `{error:"unsupported-evidence"}`. It is not `safe`.
- Classification: intentional correction, not a regression. A model class
  the adapter does not know must never look like a clean picture.
- Production impact: none for the frozen NudeNet model. `postprocess`
  maps every detection through the fixed `LABELS` list, so the production
  adapter cannot emit an unknown label. The change only affects malformed
  or future model output.
- Test: `tools/v025_golden_parity_test.mjs` "unknown label is unsupported,
  not safe" and "unknown label verdict is error".

No other semantic difference was found. All valid NudeNet fixtures keep
the same protection decision.
