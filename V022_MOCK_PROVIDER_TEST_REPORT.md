# PornGuard AI V022 — Mock Provider Test Report

Date: 17 December 2026
Status: RESEARCH/TEST. Mock provider is test-only, not shipped.

## 1. Test file

tools/v022_mock_provider.mjs (mock) + tools/v022_mock_provider_test.mjs (tests).

## 2. Results

Run: "$FREEBUFF_BUN" tools/v022_mock_provider_test.mjs
Result: 33 passed, 0 failed.

Scenarios covered:
- Successful init, safe/explicit/suggestive classification.
- AI unavailable representation.
- Init failure and recovery.
- Inference failure.
- Timeout and delayed response.
- Malformed result, invalid score, NaN, wrong verdict.
- Disposed provider cannot produce result.
- Stale async result ignored.
- Queue saturation (busy).
- Repeated init (no leak, single session).
- Repeated dispose (safe).
- Cached result validation (rememberedVerdict).
- 100 deterministic safe calls.
- 20 concurrent calls.

## 3. Shared validation boundary

Mock uses real policy.js (validateFreshResult, rememberedVerdict, verdictFromScores). Status: VERIFIED.

## 4. Conclusion

Mock provider exercises the contract and shared validation boundary without a real model. No production code changed.
