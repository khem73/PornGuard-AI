# Privacy evidence register

## Processing
- Images and video frames: processed locally in the browser and offscreen document.
- Page context, captions and labels: used locally for context fusion.
- Model outputs: used locally for blur/block decisions.
- Cached verdicts and settings: stored in extension storage.
- Diagnostics: redacted.

## Network
- Model acquisition and blocklist refresh are documented network activities.
- No telemetry or analytics found.

## Permissions
- storage, declarativeNetRequest, alarms, offscreen, host_permissions <all_urls>.

## Gaps
- Privacy policy remains draft pending verification.
- Automated privacy tests cover selected guarantees only.