# PHASE_RELEASE_15_PRIVACY_AND_STORE_COMPLIANCE

## Data processed
- Images and video frames from web pages are fetched by the extension for on-device classification.
- One external request fetches the image URL the browser can already access, with credentials omitted.
- No telemetry, analytics, crash reporting, or usage statistics are sent externally.

## On-device processing
- AI inference runs locally via WASM.
- Activity, workload, and settings are stored in chrome.storage.local.
- Diagnostics export excludes URLs and canary values.

## Permissions
- storage, declarativeNetRequest, alarms, offscreen
- host_permissions: <all_urls>

## Consent
- Consent is required before protection, scanning, workload persistence, and model warmup.
- Decline and revocation stop scanning and cancel pending writes.
- Re-acceptance restores protection.

## Storage and deletion
- Data is stored locally in the browser profile.
- Clearing extension data or uninstalling removes stored data.
- No remote backup.

## Privacy policy status
- Drafts exist: `PRIVACY_POLICY_MODEL_BACKED_FINAL_DRAFT.md`, `legal-review/FINAL_PRIVACY_POLICY_DRAFT.md`.
- Placeholders remain for owner-supplied contact details.
- No store submission has been made.

## Placeholders and owner inputs required
- Contact email/address for privacy policy.
- Store developer account details.
- Final legal review of policy wording.

## Store compliance
- Chrome Web Store and Edge Add-ons requirements not yet submitted.
- Store listing must not claim unsupported privacy or security guarantees.
- "Nothing leaves your computer" must not be used unless verified for every code path.

## Conclusion
Privacy disclosures are substantially prepared but require owner-supplied contact details and final legal review before submission.