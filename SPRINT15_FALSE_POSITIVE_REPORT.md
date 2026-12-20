# Sprint 15 — False-Positive Report

Regression suite: `tools/sprint15_moderation_integration_test.mjs`.

Covered scenarios:
- Fashion, gym, swimwear with high explicit scores but safe category: not blocked.
- Ordinary affection: allowed.
- Clothing/appearance alone cannot produce explicit verdict (policy only blocks when evidence category is explicit).

## Result
All false-positive checks passed (21 passed, 0 failed in integration suite).
