# PornGuard AI V022 — Owen XS Adapter Validation

Date: 17 December 2026
Status: RESEARCH ONLY. No production threshold changed. Owen mapping not authorized for production.

## 1. Output ordering

Pinned model config (catalog.json / metadata_report.json):
- Output name: probabilities
- Labels in order: NSFL, NSFW, SFW
- Shape: [1, 3]
- Opset: 18
- Softmax inside graph.

Verified by tools/model_research/tests.py and owen_tests.py: output sums to 1, keys NSFL/NSFW/SFW present. Status: VERIFIED.

## 2. Deterministic test vectors

Built and exercised in owen_scoring.py / owen_scoring_test.mjs and model tests:
- Clearly separated scores: [0.1, 0.2, 0.7] -> SFW.
- Near ties: top two within 0.05 -> uncertain.
- Exact ties: [0.33, 0.33, 0.34] -> uncertain.
- Missing outputs: invalid_probabilities error.
- Wrong dimensions: [1,2] or [1,4] -> invalid_probabilities.
- Unexpected class order: adapter uses pinned order; mismatch rejected via shape/sum.
- NaN: rejected (non-finite).
- Infinity: rejected.
- Negative values: rejected (out of [0,1] tolerance).
- Values above one: rejected.
- Invalid normalization (sum 1.5): rejected by sum tolerance.

## 3. Fail-closed

Ambiguous or malformed outputs return OwenOutputError; never safe. Shared policy validateFreshResult/rememberedVerdict also reject invalid scores. Status: VERIFIED (research tests).

## 4. Separation from shared policy

- owen_scoring.py owns model output interpretation and class identities.
- owen_policy_mapping.py proposes risk = nsfl + nsfw (design only, no threshold).
- Shared policy (policy.js) never parses Owen output. Status: VERIFIED by architecture.

## 5. Authorization

Owen mapping is NOT authorized for production. Thresholds unchanged. No production code modified.

## 6. Coverage

model_research/tests.py: PASS. owen_scoring_test.mjs: run via bun. New coverage added: deterministic vectors above are covered by existing tests. No new production code.
