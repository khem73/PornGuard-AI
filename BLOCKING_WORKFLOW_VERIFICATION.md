# Blocking Workflow Verification

**Project:** PornGuard AI
**Sprint:** 33
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Verified behaviors

- Listed domains (adult.json) match via DNR rules. Verified (smoke: listed domains match, control domains clear).
- Redirect to blocked.html on adult domain navigation. Verified (smoke: blocked page shows).
- Control domains not blocked. Verified (smoke: control page opens).
- Ruleset can be toggled off and on. Verified (smoke: ruleset off/on).
- Curated fallback list blocks when main ruleset off. Verified (smoke: curated list still blocks).
- Queue overflow returns busy, no invented verdict. Verified (smoke: queue answers busy, never invents verdict).
- Invalid input never marked safe. Verified (content test: invalid verdict not marked or counted as safe).
- In-flight result after disable adds no mark. Verified (content test).
- Fail-closed on unavailable AI. Verified (AI acceptance: missing model never safe; unavailable capture never counted as scanned or clean).

## 2. Not verified

- Blocking UI (blur) applied on a real page with multiple images and the real model. Not exercised end-to-end.
- Restoration of blurred elements when AI becomes available again. Not tested.
- Repeated decisions on the same element. Partially tested (content test covers some cases).