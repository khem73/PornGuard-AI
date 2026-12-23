# PHASE 3B.2A REGRESSION TEST REPORT

## Test results
- `tools/onboarding_test.mjs`: 6/6 passed.
- `tools/consent_integrity_test.mjs`: 7/7 passed.
- `tools/consent_lifecycle_test.mjs`: 7/7 passed.
- Semgrep: 0 findings (217 rules, 77 files).
- Gitleaks: 0 leaks.
- Bandit: 6 medium findings (tooling-only, documented, not suppressed).

## Scenarios covered
Fresh install without consent, legacy install without current consent, closing onboarding, declining consent, accepting consent, revocation during active scanning, re-acceptance, no duplicate observers/listeners, no DOM scanning before consent, no workload writes before or after revocation, stale classification after revocation, warmUp without consent, rememberMedia revocation race, cachedVerdicts revocation race, activityEvent revocation race, classifyUrl failure after revocation.