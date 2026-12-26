# Chrome Web Store Privacy Declarations (Draft)

Status: DRAFT. Not submitted. Pending review.

## 1. Single purpose

PornGuard AI blurs or blocks adult content on web pages the user visits. The AI model runs locally on the user's device.

## 2. Permission justifications

- storage: save settings and verdict memory locally.
- declarativeNetRequest: apply the blocklist rules to requests.
- alarms: schedule background maintenance tasks.
- offscreen: run the local AI model in a background document.
- host_permissions <all_urls>: inspect and filter content on any web page.

## 3. Data access, processing and storage

After the user affirmatively accepts the in-extension privacy disclosure, the
extension processes the following information locally for its single content-
filtering purpose:

- The current page URL for URL-keyword rules, the page title for title-keyword
  rules, and visible non-editable text (bounded to 5,000 text nodes and 100,000
  characters per scan) only when the user enables the corresponding keyword
  scope. Form controls and editable content are excluded.
- Image URLs and supported media bytes for local classification; supported
  video is sampled into frames. Unsupported media, failed inference and
  uncertain results must not be described as safe.
- User settings, custom rules, activity counters and media-verdict metadata
  keyed by media URL in browser-local storage. Media-verdict entries have a
  30-day maximum age and a 5,000-entry memory limit.

Media bytes are fetched from the original media host with browser credentials
omitted, no referrer and no-store caching. The original host may still receive
ordinary request metadata such as the user's IP address, requested media URL
and User-Agent. Image bytes, page text, page URLs and verdicts are not uploaded
to a PornGuard-operated service. No telemetry, analytics or advertising SDK
is configured in the candidate.

The user can clear extension-managed data and revoke consent from the UI.
Revocation stops further page scanning, classification and protection; the
clear-data action also deletes extension-managed settings, activity, media
memory and dynamic blocking rules.


- PornGuard does not receive page content, image bytes, page URLs or verdicts at a PornGuard-operated server. Media requests are made to the original website hosts; those hosts may receive the user's IP address, requested media URL and User-Agent as described above.
- No telemetry, analytics, or error reporting is configured in the candidate.

## 4. Remote code

- No remote code is executed. All scripts are bundled in the extension. The model is a bundled ONNX file. ONNX Runtime Web is bundled.

## 5. Privacy policy URL

[PRIVACY POLICY URL — PLACEHOLDER; must be published and reviewed before submission.]

## 6. User data handling summary

- Data is processed locally.
- Data is stored locally (browser storage).
- Data is not sold or transferred to third parties.
- No data is used for advertising.

## 7. Notes

- Submission to the Chrome Web Store is not authorized by this document.
- All declarations must be verified against the actual package before submission.