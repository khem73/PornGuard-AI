# Phase 3A Privacy Behavior Test Report

Date: 23 December 2026
Candidate SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492

## Network behavior (source-verified + test evidence)

- Image retrieval uses fetch(url, { credentials: "omit" }): no cookies or authorization headers.
- Requests go to the original image host, not to any PornGuard-operated endpoint.
- No analytics, telemetry or crash-reporting endpoint exists in the source.
- Remote blocklist updates are disabled by default (REMOTE_UPDATES_ENABLED=false,
  SIGNED_UPDATES_ENABLED=false, REMOTE_BLOCKLIST_URL="").
- No unintended external requests during model inference (model is bundled).
- Browser's own HTTP cache may retain fetched images; extension sets no cache directives
  on the original request beyond credentials. Extension package assets use cache:"no-store".
- Live network capture was not performed in this environment; evidence is source-based plus
  acceptance test (no private strings in storage, no sentinel leakage).

## Storage verification (before/after, acceptance test evidence)

- Media memory: URL, scores, verdict, timestamp; max 5000 entries; 30-day expiry
  (MEMORY_MAX_AGE_MS). Clear control sets mediaMemory={}.
- Activity/statistics: counters and timestamps; reset clears all counters.
- Settings/allowlists/keywords: stored in chrome.storage.local settings; cleared on reset.
- IndexedDB model storage: pornguard-local-models/models; SHA-256 verified on store; clearModel
  deletes the entry.
- Uninstall: browser removes extension storage and IndexedDB data.

## Retention results

- mediaMemory entries expire after 30 days during loadMemory cleanup.
- No automatic expiry for activity counters, stats, settings or IndexedDB model storage
  (stated as absent).

## Privacy-document inconsistencies found

- Original image host receives the image request even though PornGuard does not receive
  the image. Data-flow tables must distinguish: (a) info sent to original host,
  (b) info processed locally, (c) info stored locally, (d) info sent to project operator.
- store/privacy.html, FINAL_PRIVACY_POLICY_DRAFT.md, Chrome/Edge disclosure drafts contained
  model-free claims; reconciliation notes appended in Phase 3. Authoritative draft is
  PRIVACY_POLICY_MODEL_BACKED_FINAL_DRAFT.md.
- Operator identity and contact details remain owner-supplied placeholders.

## Corrected claims

- No image bytes, URLs, verdicts or scores are uploaded to a PornGuard-operated endpoint.
- Original image host receives a credential-less fetch.
- Processing is local (on-device ONNX).
- Local retention is limited to verdict memory (30 days), activity counters, settings and
  IndexedDB model bytes.