# PornGuard AI V034 — Privacy and Credential Hardening Report

Branch: feature/v034-release-gate-closure
V034 HEAD: 682965678fbe88ca1e35139dd5e4c6fc272ccdfc

## Change

`extension/background.js` `classifyUrl`: `fetch(url, { credentials: "include" })` → `fetch(url, { credentials: "omit" })`.

## Rationale

The extension does not need the page's cookies to classify an image. Sending them exposed session data to the image host and created a capability risk (a page could cause credentialed requests to arbitrary URLs). With `credentials: "omit"`, no cookies are sent on any redirect hop.

## Impact

- Ordinary public images still classified (smoke test PASS on Chrome and Edge).
- Authenticated images behind login walls may no longer classify; they return fetch-failed / unavailable, never safe. This is acceptable (fail-closed).
- No exfiltration path was found; response bytes go only to local inference.

## Tests

- `tools/model_free_bg_test.mjs` (mediaFetches === 0 in model-free mode) PASS.
- Chrome/Edge smoke PASS.

## Redirect behavior

Browser default redirect follow is retained; with credentials omit, no cookies leak on redirects. Redirect-based SSRF to internal hosts remains a residual risk; deferred to a future hardening pass (redirect: "error" considered but not applied to avoid breaking CDN-hosted images).

Status: Implemented, Tested, Verified (smoke).