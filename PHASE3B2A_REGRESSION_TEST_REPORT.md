# PHASE 3B.2A REGRESSION TEST REPORT

## Test suites
- `tools/onboarding_test.mjs`: 6/6 passed.
- `tools/consent_integrity_test.mjs`: 7/7 passed.
- `tools/consent_lifecycle_test.mjs`: 10/10 passed.
- Semgrep: 0 findings (217 rules, 77 files).
- Gitleaks: 0 leaks.
- Bandit: 6 medium findings (tooling-only, documented, not suppressed).

## A. Installation and onboarding
- Fresh installation without consent: pass.
- Legacy installation without current consent: pass.
- Close onboarding without accepting: pass.
- Decline consent: pass.
- Explicit acceptance: pass.

## B. Page lifecycle
- No DOM traversal before consent: pass.
- No observers before consent: pass.
- No page listeners before consent: pass.
- No workload writes before consent: pass.
- Observer starts once after acceptance: pass.
- Revocation disconnects observer: pass.
- Revocation removes page listeners: pass.
- Re-acceptance does not duplicate listeners: pass.

## C. Revocation races
- Workload save already scheduled: pass.
- Classification pending during revocation: pass (background generation checks).
- Background warmUp without consent: pass.
- rememberMedia revocation race: pass.
- cachedVerdicts revocation race: pass.
- activityEvent revocation race: pass.
- classifyUrl failure after revocation: pass.
- Stale results cannot change page elements: pass.

## D. Persistence
- No scan-related writes after revocation: pass.
- Restart without consent remains inactive: pass.
- Valid re-acceptance resumes protection: pass.

## Browser acceptance
- Chrome image 9/9, Edge image 9/9.
- Chrome video 13/13, Edge video 13/13.

## Failed assertions
- None.