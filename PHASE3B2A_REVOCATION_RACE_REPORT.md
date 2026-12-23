# PHASE 3B.2A REVOCATION RACE REPORT

## Scope
Fix workload writes after consent revocation in `extension/content.js`.

## Changes
- `saveWorkload()` now returns immediately when `privacyConsent` is false and cancels any pending timer.
- The delayed save callback rechecks `privacyConsent` before writing `pageWorkload`.
- `clearAll()` cancels pending workload-save timers before resetting state and only persists workload when consent is granted.
- `stopProtection()` cancels pending workload-save timers before cleanup.
- `startProtection()` resets `workload` to `emptyWorkload()` and cancels any pending timer on (re)acceptance.

## Race coverage
- A save already scheduled when revocation occurs is cancelled; no `pageWorkload` write happens after revocation.
- Re-acceptance resets workload tracking instead of reusing stale data.

## Verification
- `tools/consent_lifecycle_test.mjs`: 7/7 passed.
- `tools/onboarding_test.mjs`: 6/6 passed.