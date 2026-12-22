# Privacy Storage API Source Audit

Date: 22 December 2026
Branch: work/distribution-salvage
Audit base: Path A recovery branch f1542bffc2e7db206db2d3286d3939621c4fc27b
Status: PARTIAL SOURCE AUDIT. Not a legal/privacy approval.

## 1. Finding

The existing DATA_FLOW_AND_RETENTION_REPORT.md states that some settings are stored in `chrome.storage.local / chrome.storage.sync`. The current source files inspected for this audit show `chrome.storage.local` usage and no `chrome.storage.sync` calls in the inspected modules. The statement about sync storage is therefore not supported by the inspected source and appears stale or overbroad.

This is a partial scoped audit, not a claim that every source file in every profile has been exhaustively scanned.

## 2. Files inspected

| File | Observed storage API |
|---|---|
| extension/background.js | chrome.storage.local |
| extension/settings.js | chrome.storage.local |
| extension/options.js | chrome.storage.local |
| extension/dashboard.js | chrome.storage.local |
| extension/popup.js | chrome.storage.local |
| extension/activity.js | chrome.storage.local |
| extension/onboarding.js | chrome.storage.local |
| extension/content.js | chrome.storage.local |
| extension/signed_update.js | chrome.storage.local |
| extension/local_model_loader.js | IndexedDB |
| extension/manifest.json | `storage` permission; no distinct sync permission |

Additional inspected files with no direct chrome.storage.sync call:
- extension/offscreen.js
- extension/commitment.js
- extension/blocked.js
- extension/site_export.js
- extension/domains.js
- extension/ai_status.js
- extension/backup.js
- extension/diagnostics.js
- extension/engine.js

## 3. Network behavior observed in source

In extension/background.js, image classification fetches the image URL using `fetch(url, { credentials: "omit" })`. The request is to the original image host. This supports the existing warning that the remote image host receives a request (including the request IP and requested URL); it is not an upload to a PornGuard-operated moderation server.

The source also reads packaged extension files using `chrome.runtime.getURL(...)`. That is local package access, not an external network request.

## 4. What this audit does NOT establish

- It does not prove that every file in every build profile has been scanned.
- It does not independently observe live browser network behavior.
- It does not decide whether broad `<all_urls>` permission is proportionate or accepted by browser stores.
- It does not establish an operator identity, privacy contact or legal entity.
- It does not set retention periods for media-memory URLs, counters or stored model bytes.
- It does not replace qualified privacy review or browser-store disclosure review.

## 5. Required next work

1. Run a repository-wide static scan for `chrome.storage.sync`, `chrome.storage.local`, IndexedDB, localStorage, fetch, XMLHttpRequest, WebSocket, sendBeacon and external URLs across each staged package profile.
2. Compare those results to the exact ZIP inventories, not only the source tree.
3. Perform live browser network observation on clean profiles for Chrome and Edge.
4. Update DATA_FLOW_AND_RETENTION_REPORT.md to remove or qualify the unsupported sync-storage claim only after the full scan.
5. Reconcile the final privacy policy, storage/retention schedule, manifest permissions, Chrome Web Store declarations and Edge Add-ons disclosures.
6. Have a qualified reviewer approve the finished policy and disclosures before publication.

No user identity, address, contact details or retention promise has been invented. Public distribution remains unauthorized.
