# PHASE 3B.2A BACKGROUND CONSENT REPORT

## Scope
Fix consent races in `extension/background.js`.

## Changes
- Added a consent generation counter (`consentGeneration`) incremented whenever the granted state changes.
- `isPrivacyConsentGranted()` now refreshes and tracks consent state.
- `warmUp()` requires consent before initializing the model.
- `classifyUrl()` and `classifyDataUrl()` capture the consent generation at entry, recheck consent after each async boundary, and return a skipped result instead of a usable verdict when consent changed.
- `rememberMedia()` rechecks consent after loading memory and refuses to persist after revocation.
- `cachedVerdicts` handler returns an empty verdict map when consent changed mid-flight.
- `activityEvent` handler and `mutateActivity()` recheck consent before writing activity.
- `loadMemory()`, `scheduleSave()`, and `saveNow()` are gated on consent.
- `engineStatus()` returns a no-consent status without loading memory when consent is missing.

## Verification
- `tools/consent_integrity_test.mjs`: 7/7 passed.
- `tools/consent_lifecycle_test.mjs`: 7/7 passed.