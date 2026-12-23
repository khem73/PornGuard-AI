# Privacy Data Flow Final Audit

Date: 23 December 2026
Candidate package SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492
Source revision: 7a3793ae020efd15ee5ce169adeaf18136dc5c15
Status: Evidence preparation. Not legal advice.

## 1. Scope

This audit covers the model-backed package only. It does not reuse the model-free
privacy report. Data flows were traced from the exact source at the revision above.

## 2. Data inventory

| # | Data item | Origin | Component that reads it | Why needed | Leaves device? | Stored where | Retention | User deletion |
|---|---|---|---|---|---|---|---|---|
| 1 | Image URLs on a page | Page DOM (img/src, background-image, video poster) | content.js | Find media to classify | No (URL sent to background only) | None persistent for URL list | In-memory per page | Reload page |
| 2 | Image bytes | Original image host via fetch(url, {credentials:"omit"}) | background.js classifyUrl | Local AI classification | Request goes to original host, not to PornGuard servers | None persistent (blob in memory only) | Transient (request lifetime) | Automatic (GC) |
| 3 | Page URL / hostname / path | Browser tab / content script | content.js, background.js | Match block rules, scope detection | No | chrome.storage.local (activity, pageWorkload) | Until cleared | Clear data control |
| 4 | Page title | DOM document.title | content.js (if used for keywords) | Keyword filtering | No | None persistent | In-memory | Reload page |
| 5 | DOM structure / elements | Page DOM | content.js | Find media elements, blur overlays | No | None | In-memory | Reload page |
| 6 | AI scores and verdicts | Local model output | background.js, offscreen.js | Decide blur/block | No | chrome.storage.local mediaMemory (URL, scores, verdict, ts) | 30 days (MEMORY_MAX_AGE_MS) | Clear media memory |
| 7 | Media memory entries | Derived from classification | background.js remember() | Avoid re-scan, no flash on reload | No | chrome.storage.local mediaMemory (max 5000 URLs) | 30 days | Clear media memory control (options) |
| 8 | Activity counters | Derived events | activity.js / background.js | Diagnostics / stats | No | chrome.storage.local activity | Until cleared/reset | Reset activity |
| 9 | Scanned/blocked stats | Derived events | content.js / background.js | Popup/dashboard counts | No | chrome.storage.local stats | Until cleared | Reset stats |
| 10 | Settings | User input | settings.js / options.js | Configure behavior | No | chrome.storage.local settings | Until changed | Reset settings |
| 11 | Custom allowlist/keywords | User input | settings.js / content.js | User rules | No | chrome.storage.local settings | Until changed | Edit/remove in options |
| 12 | Remote blocklist (optional) | HTTPS JSON (disabled by default) | background.js updateBlocklist | Add sites without release | Yes, if enabled, to configured HTTPS URL | chrome.storage.local remoteBlocklist (max 20000) | Until replaced | Clear storage |
| 13 | IndexedDB model bytes | Packaged model file / user upload | local_model_loader.js | Run AI locally | No | IndexedDB pornguard-local-models / models | Until cleared | Clear model control |
| 14 | Model SHA-256/metadata | Packaged / computed | local_model_loader.js | Integrity check | No | IndexedDB entry | Until cleared | Clear model control |
| 15 | Onboarding state | User interaction | onboarding.js | First-run flow | No | chrome.storage.local onboarding | Until cleared | Clear storage |
| 16 | Page workload snapshot | Derived | content.js | Dashboard diagnostics | No | chrome.storage.local pageWorkload | Until cleared | Clear storage |
| 17 | AI site-exit tracking | In-memory tab map | background.js | Avoid duplicate redirects | No | In-memory Map (max 500 tabs) | 20 seconds per tab | Automatic on tab close |

## 3. Network behavior

- The extension fetches images from their original URLs using `fetch(url, { credentials: "omit" })`.
- No cookies or authorization headers are sent on any hop (credentials omitted).
- Redirects are followed by the browser's default fetch redirect handling; no PornGuard server is involved.
- No PornGuard-operated endpoint receives image bytes, URLs, or verdicts.
- Remote blocklist update is disabled by default (`REMOTE_UPDATES_ENABLED=false`, `SIGNED_UPDATES_ENABLED=false`).
- `REMOTE_BLOCKLIST_URL` is empty by default.
- Extension package assets are loaded via `chrome.runtime.getURL(...)` with `cache: "no-store"`.

## 4. Caching and retention

- Image bytes are held in memory only for the duration of classification (blob then Uint8Array). They are not written to persistent storage as image data.
- Browser HTTP cache may retain the fetched image independently of the extension; the extension does not control this and does not set cache directives on the original request beyond credentials.
- mediaMemory persists URL, scores, verdict and timestamp for up to 30 days (MEMORY_MAX_AGE_MS), max 5000 entries, in chrome.storage.local.
- Activity counters persist until reset.
- IndexedDB model storage persists until the user clears it.

## 5. Deletion controls

- Clear media memory: options page control sets `mediaMemory: {}`.
- Reset activity/stats: options/dashboard control.
- Clear model: clearModel() deletes IndexedDB entry.
- Full removal: uninstalling the extension removes chrome.storage.local and IndexedDB data (browser-managed).

## 6. Automatic expiry

- mediaMemory entries expire after 30 days (MEMORY_MAX_AGE_MS) during loadMemory cleanup.
- No automatic expiry is documented for activity counters, stats, settings, or IndexedDB model storage. If absent, stated as absent.

## 7. Findings

- F1: Browser HTTP cache may retain fetched images; extension does not purge it. (Informational; document in privacy policy.)
- F2: mediaMemory retains URLs and verdicts for 30 days; user control exists.
- F3: No encryption of local storage; relies on browser profile security.
- F4: Broad host permissions allow content script on all URLs.

## 8. Conclusion

All processing of image bytes occurs locally. No PornGuard server receives image data. Original image hosts receive a credential-less fetch. Local retention is limited to verdict memory (30 days), activity counters, settings and IndexedDB model bytes, each with documented deletion controls.