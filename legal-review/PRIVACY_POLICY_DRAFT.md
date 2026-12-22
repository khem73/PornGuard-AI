# Privacy Policy (Draft)

Status: DRAFT — pending owner information and independent review before publishing.
Product: PornGuard AI (browser extension, model-free v0.14.1 and model-backed v0.14.2 review candidate)
Controller: [OWNER / LEGAL ENTITY NAME — PLACEHOLDER]
Contact: [PRIVACY CONTACT EMAIL — PLACEHOLDER]
Last updated: 22 December 2026

This draft reflects the actual implementation of the extension. It is not legal advice and must be reviewed before publishing. No legal entity, business address, or privacy contact has been invented; placeholders are used where owner information is required.

## 1. What this extension does

PornGuard AI is a browser extension that blurs or blocks adult content on web pages. The AI model runs on your device, not in the cloud. The extension reads web page content to decide what to blur or block. It does not upload page content or images to a remote moderation server operated by this project.

## 2. What is inspected locally

- Web page text, image URLs, and media metadata are inspected locally in the browser to classify content.
- When an image is classified, the extension fetches the image bytes from the image's original website (using the browser's network stack, with credentials omitted) and runs the model locally in an offscreen document.
- Page content inspected by content scripts runs entirely on your device.

## 3. What is stored

- Verdict memory (URL -> classification result) is stored in chrome.storage.local to avoid re-classifying the same image.
- Settings (sensitivity, moderation profile, blocklist preferences) are stored in chrome.storage.local / chrome.storage.sync per browser storage semantics.
- Activity counters (counts of blocked/allowed items) are stored locally.
- No page content, images, or browsing history are stored beyond the verdict memory keyed by URL.

## 4. What is transmitted

- The extension fetches image bytes from the image's original website (the same URL the page references) to classify them locally. This is not an upload to a remote moderation server. The request is made with credentials omitted (no cookies sent).
- No page content, images, or verdicts are transmitted to any server operated by this project. There is no telemetry or analytics endpoint.
- The extension does not send data to a remote moderation API.

## 5. What is NOT collected

- No account or identity information.
- No browsing history transmitted off-device.
- No telemetry or analytics.
- No error reporting to a remote server.
- No advertising identifiers.
- No payment data.

## 6. Browser permissions

The extension requests broad permissions. These are required for the extension to work on all websites:

- storage: to save settings and verdict memory locally.
- declarativeNetRequest: to apply the blocklist rules.
- alarms: to schedule background tasks.
- offscreen: to run the local AI model in a background document.
- host_permissions <all_urls>: to inspect and filter content on any web page the user visits.

The broad host permission is required because adult content can appear on any website. The extension does not use this permission to collect or transmit browsing data.

## 7. Data retention

- Verdict memory and settings persist in browser storage until the user clears extension data or uninstalls the extension.
- Uninstalling the extension removes its stored data (subject to browser behaviour).
- No server-side retention (no server operated by this project).

## 8. User controls

- Settings page (options) lets the user change sensitivity and moderation profile.
- The extension can be disabled or uninstalled at any time via the browser.
- Clearing browser extension data clears stored verdicts and settings.

## 9. Third parties

- The extension includes third-party components (ONNX Runtime Web, Public Suffix List, blocklist data). Their licences are shipped with the extension.
- The model (notsosafety-nano) is a third-party artifact under a publisher-declared licence (Apache-2.0). Its training-data attributions are shipped in CREDITS.jsonl.gz.
- No third-party analytics or advertising SDK is included.

## 10. Children

The extension is not directed at children. It does not knowingly collect personal data from children.

## 11. Changes to this policy

This draft will be updated before publishing. The published version must be reviewed by a qualified reviewer.

## 12. Contact

[PRIVACY CONTACT — PLACEHOLDER] (must be a real address before publishing; do not invent).

Note: This policy must be reviewed before publishing. It reflects the implementation as of 22 December 2026. No legal entity, business address, or privacy contact has been invented.