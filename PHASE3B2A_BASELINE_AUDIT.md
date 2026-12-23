# PHASE 3B.2A BASELINE AUDIT

## Branch and HEAD
- Branch: `work/sprint32-product-remediation-20261222`
- Pre-change HEAD (baseline): `57af3093634d61dd867e140d264cf8a797792fc8`
- Current HEAD after Phase 3B.2A: `674f1a0c077d3ac65ce646401725fabd588cfaed`

## Implementation / report commits (baseline)
- Implementation commit: `2779caf1ca512dc97fa8e09993a4519ec371897c`
- Report commit: `57af3093634d61dd867e140d264cf8a797792fc8`

## Working tree
- Clean after Phase 3B.2A commit; dist/ is gitignored.

## Existing test results (baseline)
- `tools/onboarding_test.mjs`: 6 passed.
- `tools/consent_integrity_test.mjs`: 7 passed.
- `tools/consent_lifecycle_test.mjs`: 7 passed.

## Confirmed defects (baseline)
1. Workload save after revocation: `stopProtection()` -> `clearAll()` -> `saveWorkload()` could persist `pageWorkload` after consent revocation.
2. Background consent races: `warmUp()` did not require consent; stale classification results could be returned; `rememberMedia` and `cachedVerdicts` lacked race-safe rechecks.
3. Fake DOM did not record observer creation, DOM traversal, or event listener operations.
4. SBOM hardcoded older source commit `94cd1919de4befc07544f425fe20cd240280bc00`.
5. Previous exact-package browser acceptance never granted consent, so image/video inference after consent was unverified.

## Reproduction evidence
- Revocation path calls `clearAll()`, which resets `workload` and calls `saveWorkload()`.
- `saveWorkload()` scheduled a 400 ms timer with no consent recheck.
- Background handlers enforced consent at entry but not after async gaps.

## Files requiring modification
- `extension/content.js`
- `extension/background.js`
- `tools/fake_dom.mjs`
- `tools/consent_lifecycle_test.mjs`
- `tools/generate_sbom.py`
- Browser acceptance test scripts

## Available browser testing environment
- Chrome 159.0.8154.113 at `C:/Program Files/Google/Chrome/Application/chrome.exe`
- Edge 159.0.4402.78 at `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`
- CDP-based automation via `tools/browser_smoke.py` (no Selenium/Playwright).