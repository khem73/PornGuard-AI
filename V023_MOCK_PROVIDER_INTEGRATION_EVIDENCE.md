# PornGuard AI V023 — Mock Provider Integration Evidence

Date: 17 December 2026
Status: EVIDENCE REVIEW.

## 1. What the mock imports

tools/v022_mock_provider.mjs imports ONLY from extension/policy.js:
- isScore, verdictFromScores, validateFreshResult, rememberedVerdict.

## 2. Answers

1. Does mock use actual production shared result-validation? YES (validateFreshResult, rememberedVerdict).
2. Does it use actual shared policy boundary? YES (verdictFromScores).
3. Does it exercise real request/response message contract? NO. Queue and messaging are independently simulated in the mock. This is a gap.
4. Does it use same result representation? YES (verdict, explicit_score, suggestive_score, error).
5. Are queue/lifecycle shared or simulated? Simulated (createQueue duplicates offscreen.js logic). Gap identified.
6. Which parts are only documented, not implemented? Provider lifecycle (create/load/dispose) is implemented in mock but not as a shared production module; offscreen.js has its own. Contract in V022_AI_PROVIDER_CONTRACT.md is documentation, not code.

## 3. Gap

The mock exercises policy.js validation but does not exercise the real offscreen.js queue or background-to-offscreen messaging. Refactoring to reuse those would require extracting a shared queue module; not done in V023 to avoid production changes without a demonstrated defect. Documented as a limitation.

## 4. Isolation

Mock is test-only (tools/), not shipped, not in production UI. VERIFIED.

## 5. Conclusion

Mock proves the shared validation boundary works; queue/messaging remain independently simulated. Status: PARTIALLY VERIFIED.
