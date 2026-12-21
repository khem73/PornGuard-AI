# Network Egress Inventory

**Project:** PornGuard AI
**Sprint:** 34
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. External network requests

| # | Location | Request | Purpose | Credentials |
|---|---|---|---|---|
| 1 | background.js:575 | fetch(url) | Fetch image for AI classification | credentials: omit |

This is the only external network request. It fetches an image URL that the user's browser can already access. No cookies or auth tokens are sent.

## 2. Local extension requests (not external)

| Location | Request | Purpose |
|---|---|---|
| background.js:205 | fetch(chrome.runtime.getURL(file)) | Load category rules |
| background.js:219 | fetch(chrome.runtime.getURL(BIG_META_FILE)) | Load big meta |
| background.js:243 | fetch(chrome.runtime.getURL(CATEGORIES_FILE)) | Load categories |
| background.js:637 | fetch(dataUrl) | Convert data URL to blob (local) |
| demo.js:76 | fetch(artifactFetchUrl) | Demo only |
| demo.js:489 | fetch(chrome.runtime.getURL("blocklist.txt")) | Demo only |
| model_notsosafety.js:69 | fetch(url) | Load model (local URL) |

## 3. No telemetry, analytics, or error reporting

- No Google Analytics, Sentry, or similar.
- No crash reporting endpoints.
- No usage statistics sent externally.
- All processing is local.

## 4. Conclusion

The extension makes one external network request: fetching an image for classification. No image data is sent to any server for processing. AI inference runs locally via WASM. No telemetry or analytics.