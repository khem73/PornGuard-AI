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

## 3. Data collection

- The extension does not collect or transmit personal data to a remote server.
- No telemetry, analytics, or error reporting.
- Image bytes are fetched from the image's original website for local classification (not uploaded).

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

## 24 December 2026 current-candidate reconciliation

The following replaces any broader or conflicting statements above for the 0.16.0 AI-enabled review candidate. This remains a draft and is NOT submitted or approved.

- The content script has broad access to all URLs and all frames. It inspects relevant page elements and URL/title/visible-text data for filtering; the disclosure must not say that page text is never inspected.
- The candidate's model inference is intended to run locally. The reviewed candidate does not configure a PornGuard-operated analytics, telemetry, remote moderation, or image-upload endpoint. Do not claim that no network requests occur.
- The extension may fetch image bytes from the original media host, omitting browser credentials/cookies and the page Referer. The original host still receives the request and may observe the media URL and ordinary connection metadata, including IP address. Authenticated media may fail.
- Flagged-media memory is local, capped at 5,000 entries and 30 days per remembered verdict. Activity/page-workload counters are local aggregate numeric data with no automatic expiry currently established; they remain until reset, revoke-and-clear, or extension/profile removal. Settings/custom rules persist until changed/deleted or extension/profile removal.
- Dashboard revoke-and-clear removes flagged-media memory, activity counters, legacy totals and page-workload data while preserving settings/custom rules. It does not delete browser history, website data, original-host data or user-downloaded files.
- Diagnostic export is generated locally only when requested.
- The current 0.16.0 AI candidate has no default bundled adult-domain list. Do not claim broad domain-list coverage.
- Project-specific AI accuracy is not established. Do not claim complete image/video coverage or measured precision/recall.
- OISD- and StevenBlack-derived feeds are excluded from this candidate; historical packages/derivations remain under review.
- A verified privacy-policy URL, operator identity/contact details, private security-reporting route and independent privacy/store review are still outstanding. Do not submit until these are resolved by the responsible eligible adult operator and qualified reviewer.
