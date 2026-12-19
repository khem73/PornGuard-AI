# PornGuard AI V031 — Privacy assessment

Evidence-based: every claim is tied to the implementation files cited. Where the
code was not verified, the item is marked NOT VERIFIED.

## 1. Summary

- All detection runs on the device. The model and ONNX Runtime load from
  packaged `chrome-extension://` files (manifest `web_accessible_resources`
  only exposes `blocked.html`; model/runtime are read via `chrome.runtime.getURL`
  inside the extension context).
- No telemetry, analytics or upload endpoint was found in the audited code
  paths (`grep` over `extension/*.js` for `http://`/`https://` outside
  comments; only `chrome.runtime.getURL` local reads and the disabled remote
  blocklist URL constant).
- The only network-capable code path is image fetching inside `classifyUrl`
  (`background.js`), which fetches the image bytes from the page's own URL
  using `credentials: "include"` to run local inference. See section 4.
- Remote blocklist updates are disabled (`REMOTE_UPDATES_ENABLED = false`).
- Data is stored in `chrome.storage.local` only. No sync storage is used.

## 2. Data categories

### 2.1 Page URLs and page text

- What: URLs of images/media being classified; hostnames in user lists.
- Why: to decide whether to scan an image and to apply per-site rules.
- Where: background service worker (`background.js` `classifyUrl`) and content
  script (`content.js`).
- Leaves device: No. Image bytes are fetched from the origin server that
  already serves them, then processed locally; nothing is uploaded.
- Stored: `mediaMemory` (chrome.storage.local key `mediaMemory`) stores the
  flagged URL and verdict metadata (provider, model, scores, verdict, timestamp)
  for up to 5,000 entries / 30 days. Only flagged verdicts are retained; clean
  results are not remembered.
- Control: "Clear media memory" control in the dashboard (popup/options). See
  `background.js` handler `mediaMemory.clear` and `dashboard.js`.

### 2.2 Images and video

- What: image bytes of page media selected for classification.
- Why: local AI inference.
- Where: fetched in `background.js`, sent as base64 to the offscreen document
  (`offscreen.js`) running ONNX Runtime Web; inference on device.
- Leaves device: No. Bytes are not transmitted to any PornGuard server.
  Note: fetching uses `credentials: "include"`, so the origin server receives
  the same authenticated request it would for normal page loading (see
  security assessment, credentialed fetch).
- Stored: image bytes are not persisted; only the verdict metadata is stored
  in `mediaMemory` (URL + verdict), not the image.
- Control: disable AI (`enabled`/`blockAdult` settings) stops scanning.

### 2.3 Local model inference

- What: model inputs/outputs (scores, verdict, latency).
- Why: classification.
- Where: on-device via ONNX Runtime Web WASM.
- Leaves device: No.
- Stored: verdict metadata in `mediaMemory` (flagged only) and aggregate
  activity counters (scanned/blocked counts) in `chrome.storage.local`
  (`activity`).
- Control: clear media memory; reset activity (where exposed).

### 2.4 Browser storage

- Keys used: `settings`, `activity`, `mediaMemory`, `stats`, `remoteBlocklist`.
- Area: `chrome.storage.local` only (no `chrome.storage.sync`, no cookies).
- Retention: settings persist until uninstalled/cleared; activity persists;
  mediaMemory max 5,000 entries / 30 days (see `MEMORY_LIMIT`,
  `MEMORY_MAX_AGE_MS` in `background.js`).

### 2.5 User-configured keywords and rules

- What: custom keywords (text, enabled, scopes, matchMode), custom block/allow
  website lists, categories, shorts platform choices, commitment settings
  (`longSentence`, `lockUntil`).
- Why: to apply user rules.
- Where: stored in `settings` in `chrome.storage.local`.
- Leaves device: No.
- Stored: indefinitely in local storage until removed/uninstalled.
- Control: edit/delete in dashboard or legacy options; export/import for
  websites (legacy options).

### 2.6 Logs and error handling

- What: activity counters and diagnostic state; errors returned as
  `{ error: "fetch-failed" }` etc. are counted, not logged with URLs.
- Why: UI status and troubleshooting.
- Leaves device: No.
- Stored: `activity` in local storage.
- Control: none beyond uninstall/clear.

### 2.7 Network requests and external services

- What: none by default. `REMOTE_BLOCKLIST_URL` is empty and
  `REMOTE_UPDATES_ENABLED = false`.
- Image fetches in `classifyUrl` go to the image's own origin (the page's
  media URL), not to a PornGuard endpoint.
- No analytics, crash reporting or update pings are implemented.
- Leaves device: image requests go to the origin that already serves the media;
  no PornGuard-controlled endpoint receives data.

### 2.8 Update mechanisms

- Extension updates: via browser store (Edge/Chrome) standard mechanism.
  PornGuard does not run its own update server.
- Blocklist updates: disabled pending authentication.

### 2.9 Data retention and deletion

- mediaMemory: max 5,000 entries, 30 days, flagged verdicts only.
- Settings/activity: persist until user clears or uninstalls.
- Uninstall: browser removes extension storage (standard Chrome behaviour);
  NOT VERIFIED by an explicit test in this repository.

## 3. Distinction: verified local vs. external

| Processing | Location | Verified |
|---|---|---|
| Model inference | on-device (offscreen WASM) | Yes (code path + tests) |
| Image fetch | origin server of the media | Yes (fetch in background.js) |
| Storage | chrome.storage.local | Yes |
| External upload | none implemented | Yes (no endpoint found) |
| Telemetry | none implemented | Yes (no endpoint found) |

## 4. Credentialed fetch (privacy/security trade-off)

`background.js` `classifyUrl` calls `fetch(url, { credentials: "include" })`.
This sends the user's cookies for the image origin with the request. This is
required for scanning authenticated media (e.g. logged-in social feeds), but it
means the image origin sees the same authenticated request as normal browsing.
Recommendation (not applied in this patch): consider `credentials: "omit"` for
third-party media, but this may break authenticated scans and cause failed
inference (returned as `fetch-failed`, counted as failed, never clean). The
change is recommendation-only; credentials were not changed in this patch.

## 5. Controls available to the user

- Enable/disable protection and AI (`enabled`, `blockAdult`).
- Sensitivity and reveal-suggestive setting.
- Clear media memory (dashboard).
- Commitment: Long Sentence confirmation and timer lock for weakening changes.
- Export/import website lists (legacy options).
- Uninstall removes extension data (standard browser behaviour).

## 6. Privacy claims supported by evidence

- "AI runs on your device" — supported by on-device WASM inference path.
- "No telemetry" — supported by absence of analytics endpoints in code.
- "Media memory stores flagged URLs/verdicts only, max 5000 / 30 days" —
  supported by `MEMORY_LIMIT`/`MEMORY_MAX_AGE_MS` and `remember()` storing only
  flagged verdicts.

## 6b. Credentialed fetch trace (detailed)

| Field | Value |
|---|---|
| Initiating component | background.js `classifyUrl` (service worker) |
| Destination origin | The page's own image/media URL origin (original media host) |
| Credentials mode | `credentials: "include"` |
| Headers | Standard fetch headers for the origin; no custom PornGuard headers |
| Payload | None (GET image bytes) |
| Cookies/auth | User's cookies for the image origin are sent (same as normal browsing) |
| Redirect behaviour | Follows standard fetch redirect handling |
| Information transmitted externally | Image request to origin only; bytes processed locally in offscreen WASM; no PornGuard endpoint |
| Error handling | Failed fetch -> `{ error: "fetch-failed" }`, counted as failed inference, never clean |
| Retention | Image bytes not persisted; only verdict metadata in mediaMemory (flagged URLs) |

No browsing information or page content is transmitted to external services beyond the image origin.

## 7. Limits / not verified

- Exact behaviour of storage deletion on uninstall is browser-defined and was
  not tested.
- Whether any third-party library phones home is not fully audited beyond
  source grep; the ORT WASM binary was not reverse-engineered.
- Chrome storage quotas were not tested.
