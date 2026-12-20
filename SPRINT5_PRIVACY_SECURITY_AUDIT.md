# Sprint 5 Privacy and Security Audit

## Network requests

- `background.js` fetches only packaged extension files via `chrome.runtime.getURL`.
- Image fetch uses `fetch(url, { credentials: "omit" })`.
- Remote block list updates disabled (`REMOTE_UPDATES_ENABLED = false`).
- Signed updates disabled (`SIGNED_UPDATES_ENABLED = false`).

## Storage

- Activity stored in `chrome.storage.local` under `activity`.
- Media memory stored under `mediaMemory`, max 5000 entries, 30-day expiry.
- Clear-memory path: `forgetMemory` clears map and sets `mediaMemory: {}`.

## Findings

- Raw images and frames are not uploaded; inference runs in offscreen document.
- No hidden analytics or telemetry endpoint found in reviewed code.
- Permissions: storage, declarativeNetRequest, alarms, offscreen, host_permissions all_urls. Justified for blocking and scanning.
- No remote executable code loaded (remote updates disabled).

## Limits

- Whole-browser process memory not measured as extension-only.
- Audit is code-level; not a formal security certification.
