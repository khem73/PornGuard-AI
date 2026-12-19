# PornGuard AI V031 — Security assessment

Findings are classified as CONFIRMED (code evidence), THEORETICAL (plausible
but not demonstrated) or HARDENING (recommendation). Nothing is described as
fixed unless test/code evidence demonstrates it.

## 1. Permissions review

Manifest permissions: `storage`, `declarativeNetRequest`, `alarms`, `offscreen`.
Host permissions: `<all_urls>`.

- `<all_urls>` host permission is required for content-script injection and
  domain blocking on all sites. This is broad but necessary for the product.
  Classification: THEORETICAL risk (least-privilege could be tightened to
  specific hosts, but core function needs all URLs).
- `offscreen` is required for WASM inference. Verified present (build check).
- No `tabs`, `webRequest`, `cookies` or `history` permission is requested.
  Cookies are not read by the extension; image fetches use `credentials:
  "include"` at the network layer only.

## 2. Content-script / background communication

- Content script (`content.js`) and background (`background.js`) communicate
  via `chrome.runtime.sendMessage`. Trust boundary: background validates
  message type and payload shape before acting.
- Findings: message handlers should reject unknown types. NOT VERIFIED by a
  dedicated fuzz test in this repository.

## 3. Message validation and trust boundaries

- `validateProviderResult` (background.js) rejects invalid evidence, verdicts
  and scores; invalid evidence is never treated as safe (fail-closed for the
  verdict). Classification: CONFIRMED (code + tests).
- Storage writes go through `saveSettings` with keyword validation.
- Website import validates hostnames and rejects public suffixes.

## 4. Offscreen document behaviour and queue handling

- Offscreen document hosts ONNX inference. Queue handling in `queue.js`.
- Concurrency/timeout behaviour covered by V027 tests (timeout recovery).
- Classification: VERIFIED by existing tests; not re-run here for Chrome.

## 5. Storage and user-rule integrity

- Settings stored as a single object in `chrome.storage.local`.
- Website lists migrated from legacy strings to objects with hostname/scope.
- Keyword validation: max 120 chars, max 200 entries, no silent truncation,
  inline errors, duplicate detection (shared `keywords.js`). Classification:
  CONFIRMED (unit + browser tests).
- Commitment (timer lock + Long Sentence confirmation) shared via
  `commitment.js` across dashboard and legacy options for protected writes.
  Classification: CONFIRMED (unit + browser tests).

## 6. Dynamic rule generation

- DNR rules generated from blocklist and custom keywords. Grouping of custom
  URL keyword rules covered by V02A tests.
- Risk: rule count limits (Chrome DNR static + dynamic limits). Monitored
  via build checks; NOT VERIFIED under load in this assignment.

## 7. Import/export validation

- Legacy website export serializes hostname and scope (`=host` exact,
  `!host` disabled, `!=host` disabled exact). Block/allow separated.
- Import validates hostnames, rejects public suffixes, reports invalid lines.
- Round-trip verified by `browser_hardening_acceptance_test.py` (25/0).
  Classification: CONFIRMED.

## 8. Model-file integrity and provenance

- Model SHA-256 verified against the pinned value at build time (build check
  reads the file). Classification: CONFIRMED (audit).
- Provenance unresolved (NudeNet). See MODEL_PROVENANCE_AND_LICENSING.md.
- Model is loaded from packaged file only; no remote model download.
  Classification: CONFIRMED.

## 9. Dependency and supply-chain risks

- ONNX Runtime Web pinned to 1.31.1 and downloaded from jsdelivr; build
  verifies file presence but not hash of downloaded ORT files against an
  independent source. Classification: THEORETICAL (supply chain).
- No package manager (npm) is used; no node_modules. Lower supply-chain
  surface.
- Licence texts downloaded from upstream and stored verbatim.

## 10. External network communication

- Only network-capable code: `fetch(url, { credentials: "include" })` in
  `classifyUrl` (image bytes from origin) and disabled remote blocklist.
- No telemetry/analytics endpoint found by source grep.
- Classification: CONFIRMED for absence of PornGuard endpoints; THEORETICAL
  for third-party library behaviour (ORT WASM not reverse-engineered).

## 11. Error handling and fail-open/fail-closed

- Failed fetch → `{ error: "fetch-failed" }`, counted as failed inference,
  never clean. Classification: CONFIRMED (code).
- Empty/too-large → error, never clean.
- AI unavailable → error, never clean.
- Invalid evidence → error, never clean.
- Model-free build → `ai-unavailable`, never clean (pictures not marked safe).
- Fail-closed for verdict: a processing failure is never interpreted as a
  successful clean result. Classification: CONFIRMED.

## 12. Credentialed fetch risk

- `credentials: "include"` sends cookies to the image origin. This is
  required for authenticated media but leaks the user's session context to
  that origin (which already receives it for normal page loads).
- Recommendation (not applied): evaluate `credentials: "omit"` for
  cross-origin media; trade-off is broken authenticated scans.
- Classification: CONFIRMED behaviour; remediation is recommendation-only.

## 13. mediaMemory disclosure

- Full URLs of flagged media are retained locally for up to 30 days / 5,000
  entries. This is now disclosed in the dashboard and in this assessment.
- Classification: CONFIRMED (code); disclosure added in hardening patch.

## 14. Chrome-specific

- Chrome was NOT TESTED in this assignment (no Chrome binary available).
- Manifest declares `minimum_chrome_version: 116`. Parity with Edge is assumed
  but not verified here.
- Classification: NOT TESTED.

## 15. Summary of findings

| ID | Severity | Status | Description |
|---|---|---|---|
| LIC-01 | High (licensing/compliance, not cybersecurity) | UNRESOLVED | NudeNet model licence/provenance unresolved; public redistribution blocked. Moved from SEC-01 to a clearly identified licensing/compliance finding. |
| SEC-02 | Medium | CONFIRMED (mitigated) | Credentialed fetch sends cookies to image origin |
| SEC-03 | Medium | THEORETICAL | Broad `<all_urls>` host permission |
| SEC-04 | Low | THEORETICAL | ORT supply-chain hash not independently verified |
| SEC-05 | Low | CONFIRMED (disclosed) | mediaMemory retains full flagged URLs locally |
| SEC-06 | Low | NOT TESTED | Chrome parity not verified |
| SEC-07 | Info | CONFIRMED | No telemetry endpoints found |
| SEC-08 | Info | CONFIRMED | Fail-closed verdict handling |
