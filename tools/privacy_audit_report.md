# Privacy and data-flow audit

## Permissions
- `storage`: settings, activity, cached verdicts, remembered media.
- `declarativeNetRequest`: local adult-domain and keyword blocking.
- `alarms`: periodic blocklist refresh.
- `offscreen`: local ONNX inference in an offscreen document.
- `host_permissions: <all_urls>`: required for content-script injection and image candidate discovery.

## Data flow
- Images and video frames: read in the browser, processed in memory, sent to the local offscreen document for ONNX inference. No image bytes leave the device.
- Page context, captions and accessible labels: used locally for context fusion. Not transmitted.
- Model outputs: used locally for blur/block decisions.
- Cached moderation results: stored locally in extension storage.
- User preferences: stored locally.
- Diagnostics: redacted according to diagnostics tests.
- Network requests: model acquisition and documented blocklist refresh only. No telemetry or analytics.

## Clearing data
- Extension storage can be cleared by removing the extension or clearing browser storage.
- Remembered media and activity can be cleared through extension controls.

## Privacy policy
- `store/privacy.html` still carries a draft warning. It must remain draft until every statement is verified for both candidate profiles.

## Conclusion
No external image inference or telemetry was found. Privacy claims should remain qualified.