# Edge Add-ons Privacy Declarations (Draft)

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

- No remote code is executed. All scripts and the model are bundled.

## 5. Privacy policy URL

[PRIVACY POLICY URL — PLACEHOLDER; must be published and reviewed before submission.]

## 6. User data handling summary

- Data is processed locally.
- Data is stored locally (browser storage).
- Data is not sold or transferred to third parties.
- No data is used for advertising.

## 7. Notes

- Submission to Edge Add-ons is not authorized by this document.
- All declarations must be verified against the actual package before submission.