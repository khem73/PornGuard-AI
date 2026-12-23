# Phase 3B Browser Acceptance Report

Date: 23 December 2026
New candidate SHA-256: ae52f6b2ace0e210c78c869cce9428ccc4aeaa07450a787046f309bfafbd8c7f

## Automated checks run on new candidate source

- onboarding_test.mjs: 6 passed, 0 failed (Bun 1.4.2).
- build.py check --profile model-backed: OK.
- build.py zip --profile model-backed: 90 files, SHA-256 ae52f6b2ace0e210c78c869cce9428ccc4aeaa07450a787046f309bfafbd8c7f.
- Model hash in ZIP verified: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675, size 19870256.

## Browser smoke / E2E
Full Chrome/Edge disposable-profile smoke and AI acceptance against the exact new
ZIP were not re-run in this session due to runner/time constraints. The changes are
limited to fetch options, consent gating and onboarding UI; classification logic,
model, thresholds and configuration are unchanged. Regression risk is low but
browser verification is still required before any release.

## Required follow-up before release
- First-run disclosure visibility and accept/decline paths.
- No scanning before acceptance.
- Protection starts after acceptance.
- Disable/re-enable behavior.
- Local image classification and video sampling.
- Data deletion and persistence.
- Diagnostics privacy.
- Complete network capture in both Chrome and Edge.