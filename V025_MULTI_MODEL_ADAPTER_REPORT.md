# PornGuard AI V025 — Multi-Model Adapter Report

Date: 18 December 2026
Status: RESEARCH / SYNTHETIC ONLY. No new model weights downloaded.
No real candidate integrated. Thresholds unchanged.

Test file: `tools/v025_multi_model_adapter_test.mjs` — **53 passed, 0 failed**.
Adapters: `tools/v025_adapters.mjs` (not imported by the extension, not in
any build).

## A. NudeNet detector adapter (production)

Uses the real `engine.js evidenceFromLabels`. Bounding-box/class output is
converted to detection evidence. The shared policy verdict equals the old
`scoreVerdict` decision. Regions and provider identity are preserved. Unknown
labels become `unsupported`, never safe.

## B. Owen XS classifier adapter (research only)

- Reuses the pinned research mapping `qual_harness/owen_scoring.js`.
- Exact class order verified: `["NSFL", "NSFW", "SFW"]`.
- Clearly separated scores `[0.02, 0.05, 0.93]`: valid evidence, class
  order and scores preserved, top label SFW, not a near tie.
- Near tie `[0.05, 0.5, 0.45]`: margin 0.05, near tie flagged (diagnostic).
- Exact tie `[0.5, 0.5, 0]`: top label follows class order (NSFL), exact
  tie flagged.
- Invalid outputs (NaN, Infinity, negative, above one, bad sum, wrong
  length, non-array): error evidence, never safe.
- Because no calibrated threshold or product policy is approved for Owen,
  valid output has `status: "unknown"` and shared policy returns
  `unknown-evidence`. It can never become SAFE.

## C. NotSoSafety Nano multilabel adapter (research only)

- Labels (pinned metadata order): `sexual/explicit`, `violence/gore`,
  `sexual/suggestive`, `medium/photo`.
- Input vector `[batch, 4]` calibrated sigmoid probabilities represented
  accurately as four scores.
- Each class keeps its identity and score. The vector is NOT collapsed into
  one policy verdict: `type: "multilabel"`, `status: "unknown"`, no
  category. Shared policy returns `unknown-evidence`.
- Publisher thresholds at 1% FPR are stored as reference only
  (`NOT_APPROVED_NOT_APPLIED`); they are not used.
- Invalid length, NaN, negative, above one, wrong type: error evidence,
  never safe.

## D. Hypothetical future adapter

Invented provider `synthetic-grid-v1`, output `{cells: [4 probabilities]}`.
Its adapter maps max cell to `explicitScore` and lets the shared policy
decide the verdict. Verified:

- safe, explicit and sensitivity-dependent verdicts come from shared
  `verdictFromScores` / `verdictFromEvidence`;
- invalid grid is error evidence, never safe;
- `extension/ai_config.js` does not contain the synthetic provider;
- `extension/content.js` has no provider-specific code;
- `extension/background.js` has no model class labels;
- `extension/policy.js` has no NudeNet labels.

Adding a future provider needs its own adapter + output mapping + the
existing evidence interface. The tests confirm that content.js, shared
policy and background orchestration do not need model-specific changes
(apart from the provider selection in `ai_config.js` / offscreen import
when a real model is eventually approved).
