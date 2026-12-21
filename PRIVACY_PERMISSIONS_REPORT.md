# Privacy and Permissions Report

Date: 21 December 2026

## Permissions

- `storage`: settings, cache, activity and diagnostics.
- `declarativeNetRequest`: site blocking and redirect rules.
- `alarms`: periodic blocklist refresh.
- `offscreen`: local ONNX inference document.

## Host permissions

- `<all_urls>` is required for content scanning, page text checks and DNR rule scope.
- Content scripts run in all frames to inspect images and video elements.

## Network behaviour

- Model inference runs locally in an offscreen document.
- `chrome.runtime.getURL(...)` fetches are internal extension resources, not external AI API calls.
- Optional blocklist refresh may fetch a remote ruleset.
- Build-time model download is separate from runtime inference.

## Privacy policy

- `store/privacy.html` remains marked DRAFT until claims are verified.
