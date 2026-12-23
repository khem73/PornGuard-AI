# Phase 3B.1 Browser Acceptance Report

Date: 23 December 2026
New candidate SHA-256: 2391921341ba25f1c5ee5a56125754697446711a74dc15df0e1cc0b78f18fb16

## Automated checks
- onboarding_test.mjs: 6 passed.
- consent_integrity_test.mjs: 7 passed.
- build.py check --profile model-backed: OK.
- build.py zip: 90 files, SHA-256 2391921341ba25f1c5ee5a56125754697446711a74dc15df0e1cc0b78f18fb16.
- Model hash in ZIP: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.

## Browser acceptance
Full disposable-profile Chrome/Edge smoke against the exact new ZIP was not re-run in this session due to runner constraints. Required follow-up: first-run disclosure, close/accept/decline, ruleset state, before-consent no-scan, image/video inference after consent, reset/revoke, restart persistence, diagnostics privacy, network privacy (Referer suppression and credentials omission).