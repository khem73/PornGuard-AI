# Privacy and Permissions Report — Sprint 28

Date: 21 December 2026

## Permissions

- `storage`: settings, cache, activity and diagnostics.
- `declarativeNetRequest`: site blocking and redirect rules.
- `alarms`: periodic blocklist refresh.
- `offscreen`: local ONNX inference document (model-backed profile only).

## Host permissions

- `<all_urls>` is required for content scanning, page text checks and DNR rule scope.
- Content scripts run in all frames to inspect images and video elements.

## Network behaviour

- Model inference runs locally in an offscreen document.
- `chrome.runtime.getURL(...)` fetches are internal extension resources, not external AI API calls.
- Optional blocklist refresh may fetch a remote ruleset (disabled by default in public beta).
- Build-time model download is separate from runtime inference.
- No runtime telemetry endpoint identified in shipped code; diagnostics stored locally.

## Data handling

- Page and media processing occurs locally in the browser.
- Persistent storage holds settings, cache, activity and diagnostics.
- Media memory is held in browser memory during processing; not transmitted.
- No external network request for inference.

## Privacy status

- Privacy review pending.
- `store/privacy.html` remains DRAFT until claims are verified.
- Consumer privacy notice updated to describe actual behaviour; remains draft.
EOF
echo done