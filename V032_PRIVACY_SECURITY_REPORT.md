# PornGuard AI V032 — Privacy and Security Report

Date: 19 December 2026

## Permissions

- Host permissions: <all_urls> (necessary for core content scanning; documented accepted risk).
- Permissions: storage, declarativeNetRequest, offscreen, alarms, etc.
- No unnecessary permissions identified beyond core function.

## Network requests

- Credentialed fetch: `fetch(url, { credentials: "include" })` in background.js classifyUrl. Sends user cookies to image origin only. Recommendation-only; not changed. Documented in V031_PRIVACY_ASSESSMENT.md (credentialed fetch trace).
- No PornGuard external endpoint. No analytics/telemetry.
- Remote blocklist updates disabled (REMOTE_UPDATES_ENABLED=false, REMOTE_BLOCKLIST_URL=""). Unsigned updates cannot activate.

## Credential handling

- No credentials stored by extension. Uses browser cookies implicitly via fetch.
- No login bypass or credential sharing.

## Local storage

- settings, ruleMode, ruleCount, mediaMemory (flagged verdicts only, max 5000, 30 days), cachedVerdicts.
- User rules stored locally.

## Media-memory retention

- Max 5000 entries, 30 days, flagged verdicts only. Disclosure added in dashboard + privacy assessment.

## Backup and restore

- Export/import round-trip tested (legacy export serializes hostname/scope; round-trip verified).
- Dashboard keyword add/edit enforces 120-char/200-entry caps.

## Dashboard and settings security

- Blocked page URL query exposes matched URL locally (documented minor).
- blocked.html web-accessible to all URLs (documented minor least-privilege).
- Dashboard bypasses Long Sentence/timer guard: FIXED (shared commitment.js).

## Privacy claims vs implementation

- Documented privacy claims match implementation. No data transmitted to PornGuard endpoints.
- Credentialed fetch documented as recommendation-only.

## Conclusion

Privacy/security posture documented. No critical vulnerabilities. Accepted risks documented (M-3, M-4, M-5, L-3, L-5).
EOF
echo done