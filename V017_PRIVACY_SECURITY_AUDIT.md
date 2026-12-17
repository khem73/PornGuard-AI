# PornGuard AI v0.17 — Privacy and Security Audit

Date: 17 December 2026
Status: **RESEARCH ONLY. No production code changed.**

## 1. Network operations found

| Operation | Data accessed | Destination | Local or network | Retention |
|---|---|---|---|---|
| `fetch(chrome.runtime.getURL(file), { cache: "no-store" })` | extension bundle files | local extension origin | local | none |
| `fetch(url, { credentials: "include" })` in `classifyUrl` | image bytes from original host | original image host | network | memory Map keyed by URL; persisted to storage |
| `fetch(dataUrl)` in `classifyDataUrl` | data URL | local browser | local | none (not remembered) |
| `chrome.runtime.sendMessage` | control messages, scores, verdicts | extension service worker / offscreen | local | none |
| `chrome.tabs.create` | onboarding/blocked URLs | browser | local | none |

No `sendBeacon`, `WebSocket`, analytics, telemetry, or third-party service calls were found in the extension source.

## 2. Image fetch behaviour

- `classifyUrl` fetches the image from its original host with `credentials: "include"`.
- This means cookies for that host may be sent. The extension does not set or read cookies itself.
- No custom headers are added. Referrer and Origin follow browser defaults for the extension context.
- Redirects follow browser default fetch behaviour.
- MIME type comes from `blob.type`; no strict MIME allow-list was found.
- Maximum image size: 12 MB (`MAX_IMAGE_BYTES`). Larger images are rejected.
- Fetch errors return `fetch-failed`. Empty images return `empty`.

## 3. Data retention

- Verdicts are stored in an in-memory `Map` keyed by image URL.
- `scheduleSave` persists memory to `chrome.storage`.
- Cached entries are reused on later visits.
- URLs and verdicts therefore persist across sessions.
- No image bytes are stored. Only URL, score, verdict, timestamp, and model metadata are retained.

## 4. Privacy findings

1. Image URLs and verdicts are retained locally. This is expected for a blocker, but it is browsing-history-like data.
2. Fetching with `credentials: "include"` can send host cookies. This is needed for some images, but it increases exposure.
3. Image bytes are processed locally in the offscreen document. They do not leave the browser. VERIFIED by source inspection.
4. No analytics or telemetry. VERIFIED by source inspection.

## 5. Security findings

- Manifest permissions: `storage`, `declarativeNetRequest`, `alarms`, `offscreen`. Host permission `<all_urls>`.
- Content script runs on all URLs and messages the service worker.
- DNR rules are bundled in `rules/adult.json`; no remote rule updates are active.
- CSP for extension pages: `script-src 'self' 'wasm-unsafe-eval'; object-src 'self'`.
- No external messaging API (`chrome.runtime.onMessageExternal`) was found.

## 6. Serious defect assessment

No critical remote-data leak was found. The main privacy risk is local retention of URLs and verdicts. No urgent code change is proposed in this research phase. If a remediation is later required, the minimal change would be to make caching opt-in or to clear cached entries on demand. That is not implemented here.

## 7. Conclusion

The full build keeps image bytes local. It does not send image data to a remote service. The main privacy considerations are local URL/verdict retention and cookie-inclusive fetches. These should be disclosed in the privacy policy. No production change was made.