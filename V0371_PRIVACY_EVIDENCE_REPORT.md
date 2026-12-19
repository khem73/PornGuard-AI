# PornGuard AI V037.1 — Privacy Evidence Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Investigation date: 2026-12-19

## 1. Scope

This report checks the actual implementation against the privacy policy, data usage declaration, permissions justification, remote-code declaration, local storage behaviour, network requests, telemetry and analytics claims. It distinguishes extension data transmission from ordinary browser page loads.

## 2. Evidence sources

- `extension/manifest.json` (public build target; source manifest).
- `extension/background.js` (remote blocklist functions).
- `extension/content.js` (content script).
- `build.py` (public profile removes model, offscreen, ORT).
- `release/edge-addons/privacy-policy.md`, `permissions-justification.md`, `remote-code-declaration.md`, `data-usage-declaration.md`.
- `store/privacy.html`.
- `PUBLIC_BETA_PRIVACY_NOTICE.md`.
- `tools/model_free_bg_test.mjs` (tests remote fetch disabled).

## 3. Findings

### 3.1 Permissions requested (public build)

Source manifest (`extension/manifest.json`): `storage`, `declarativeNetRequest`, `alarms`, `offscreen`, host `<all_urls>`.

Public build (`build.py` prepare_stage, public profile) removes `offscreen` from permissions. So the shipped public package requests: `storage`, `declarativeNetRequest`, `alarms`, host `<all_urls>`.

Evidence: `build.py` line `manifest["permissions"] = [p for p in manifest.get("permissions", []) if p != "offscreen"]`.

### 3.2 Remote code

- `release/edge-addons/remote-code-declaration.md`: "No, PornGuard AI does not use remote code."
- Public build CSP: `script-src 'self'; object-src 'self'` (no wasm-unsafe-eval in public profile).
- All JavaScript, CSS, HTML, rules and data ship inside the package.
- No script is fetched at runtime. Confirmed by `build.py` public profile checks and artifact validator (39 PASS).

Status: SUPPORTED.

### 3.3 Remote blocklist updates

- `extension/background.js`:
  - `remoteSourceUrl()` returns `""`.
  - `disableRemoteUpdates()` clears `remoteBlocklist` and sets `remoteStatus` to disabled.
  - `refreshBlocklist()` calls `disableRemoteUpdates()` only; makes no fetch.
- Test: `tools/model_free_bg_test.mjs` checks `refreshBlocklist makes no fetch`, `refreshBlocklist does not fetch`, `refreshBlocklist reports disabled`. Result 33/33 PASS (includes these).
- `PUBLIC_BETA_PRIVACY_NOTICE.md`: "Remote blocklist updates are disabled by default."

Status: SUPPORTED. No remote request is made for blocklist updates.

### 3.4 Network requests made by the extension

The extension itself makes one type of request:
- `fetch(chrome.runtime.getURL(CATEGORIES_FILE), { cache: "no-store" })` in `readCategories()` — a local, packaged file request. Not a network request to a server.

The browser makes ordinary page loads while the user browses. These are user-initiated requests, not extension data transmission. The extension does not intercept, log or upload them. DNR rules redirect or block based on domain; no data is sent to an extension server.

Status: The only extension-originated request is to a packaged local file. Ordinary page loads are browser/user activity, not extension data transmission.

### 3.5 Local storage

- Settings, custom block/allow lists, timer lock and lock state are stored in `chrome.storage.local` on the device.
- Media memory (flagged addresses) is NOT present in the public build because no AI runs. The privacy policy in `release/edge-addons/privacy-policy.md` lists only settings, lists, timer and long-sentence lock state.
- Uninstalling the extension deletes the stored data.

Status: SUPPORTED. Data stays on the device.

### 3.6 Telemetry and analytics

- No analytics SDK, no ad SDK, no tracking code found in `extension/`.
- `code_search` for `telemetry`, `analytics`, `fetch(` in extension JS found only the local `fetch` to a packaged file and `remoteSourceUrl`/`refreshBlocklist` (disabled).
- Privacy policy states no telemetry, no analytics, no ads.

Status: SUPPORTED. No telemetry or analytics.

### 3.7 AI image detection and video analysis (public build)

- Public build removes the model, ONNX Runtime, offscreen page and AI engine files.
- `ai_config.js` sets `provider: "none"`, `MODEL_FREE = true`.
- Manifest public build has no `offscreen` permission.
- `PUBLIC_BETA_PRIVACY_NOTICE.md`: "It does not load an AI model or perform image or video inference."
- No pictures are checked, stored or copied in this build.

Status: SUPPORTED. AI detection is unavailable; no image processing occurs.

### 3.8 Privacy policy and store declarations

- `release/edge-addons/privacy-policy.md`: matches the implementation (no server, no data upload, no model download, no remote code, only local storage).
- `store/privacy.html`: describes media memory (flagged addresses) which does NOT apply to the public build. This is a discrepancy: the store privacy page describes AI media memory that the public build does not have.
- `PUBLIC_BETA_PRIVACY_NOTICE.md`: matches the public build.
- `release/edge-addons/data-usage-declaration.md`: "Personal data collected: none." Supported.

Discrepancy found: `store/privacy.html` mentions media memory (addresses of flagged pictures/videos with scores). The public build has no AI and no media memory. The store privacy page should be updated to remove the media-memory section for the public build, or a separate public-build privacy page should be used. This is a documentation item, not a code change. Owner should confirm which privacy page is submitted.

### 3.9 Permission justifications

- `release/edge-addons/permissions-justification.md`: justifies `storage`, `declarativeNetRequest`, `alarms`, `<all_urls>`. Matches the public build (no `offscreen`).
- The `alarms` permission is used for the timer lock and periodic rule re-application. Remote updates are disabled, so the alarm makes no network request. This is stated in the justification.

Status: SUPPORTED.

## 4. Summary table

| Item | Claim | Code evidence | Status |
|---|---|---|---|
| No telemetry | "No telemetry, analytics or ads" | No analytics SDK in extension/ | SUPPORTED |
| No data upload | "Nothing is sent to a server" | No server endpoint; remoteSourceUrl() returns "" | SUPPORTED |
| No remote code | "No remote code" | CSP script-src 'self'; all code shipped | SUPPORTED |
| No remote blocklist update | "Remote updates are disabled" | refreshBlocklist() calls disableRemoteUpdates() only | SUPPORTED |
| No AI in public build | "No AI image detection" | Model, ORT, offscreen removed; ai_config provider none | SUPPORTED |
| No model download | "No model is bundled or downloaded" | No model files in ZIP (artifact test 39 PASS) | SUPPORTED |
| Local storage only | "All data stays on the device" | chrome.storage.local only | SUPPORTED |
| Permissions | storage, DNR, alarms, all_urls | Matches public manifest | SUPPORTED |
| Privacy policy match | release/edge-addons/privacy-policy.md | Matches implementation | SUPPORTED |
| store/privacy.html | Mentions media memory | Does NOT match public build (no AI) | DISCREPANCY — documentation item |

## 5. Conclusion

Privacy and data-handling claims are supported by the code for the model-free public build, with one documentation discrepancy: `store/privacy.html` describes media memory that does not exist in the public build. No broad privacy promise is made beyond what the code supports. The privacy policy submitted to the store must match the actual build.

Owner action: confirm which privacy page is submitted and remove the media-memory section if the public build is submitted.