# Privacy Policy Draft — PornGuard AI (DRAFT — NOT PUBLISHED)

Date: 22 December 2026
Sprint: 41
Status: Draft for review. Not published. Not legally approved.

## 1. Operator identity (placeholder)

- Operator name: [OWNER-SUPPLIED FIELD — to be completed by project owner]
- Registered address: [OWNER-SUPPLIED FIELD]
- Contact email: [OWNER-SUPPLIED FIELD]
- Privacy request contact: [OWNER-SUPPLIED FIELD]
- Effective date: [TO BE SET ON PUBLICATION]

## 2. Product description

PornGuard AI is a browser extension (Manifest V3) that blocks and blurs adult images in the browser. The AI model runs on the user's device. The extension does not operate a cloud service.

## 3. Information processed

The extension processes the following:

- Image URLs from web pages the user visits, in order to classify images.
- Image bytes downloaded from those URLs, held in memory during classification.
- Verdicts (safe / explicit / suggestive) and scores produced by the model.
- Browser storage keys: settings, activity counters, media memory (URL, verdict, score, timestamp), stats, onboarding state, blocklist status, model bytes in IndexedDB.
- Page workload telemetry stored locally (scanned/blocked counts).
- Error and diagnostic information stored locally (error codes, latency).

The extension does not collect: names, email addresses, account credentials, browsing history beyond the image URLs it classifies, or payment data.

## 4. Image processing behavior

- The extension detects images on web pages using content scripts.
- It downloads image bytes from the image URL using the browser fetch API with credentials set to "omit" (no cookies sent).
- Image bytes are processed in an offscreen document on the user's device.
- The downloaded bytes are not uploaded to any server.
- After classification, the bytes are discarded from memory; only the verdict and score may be retained in local storage.

## 5. Local AI inference

- Inference runs locally in the browser using WebAssembly (ONNX Runtime Web).
- The model file is bundled with the extension or loaded by the user from a local file.
- No image data is sent to a remote inference service.

## 6. External image retrieval

- The extension makes one category of external network request: it fetches image bytes from the image's own URL in order to classify them.
- Credentials are omitted on this request and on any redirect.
- No other automatic external network requests are made by the extension.
- Remote blocklist updates are disabled in every build; no automatic download of blocklist data occurs.
- A manual signed-update mechanism exists but is not triggered automatically and requires a user-supplied manifest.

## 7. Browser permissions

- storage: stores settings, counters, memory, model bytes.
- declarativeNetRequest: applies the adult-domain blocklist.
- alarms: schedules internal tasks.
- offscreen: runs the WASM model in a normal page.
- host_permissions <all_urls>: needed to detect and classify images on any page and to apply the blocklist.

## 8. Storage practices

- All data is stored in chrome.storage.local and IndexedDB on the user's device.
- No data is sent to the extension operator's servers because no such servers exist.
- Users can clear data through the extension settings and through browser storage controls.

## 9. Diagnostics

- The extension records local counters: scanned, blocked, errors, latency, model-free status.
- These counters are stored locally and are not transmitted.
- No crash reporting or remote logging service is used.

## 10. Data retention

- Media memory retains up to a fixed number of URL/verdict entries locally, with timestamps.
- Activity counters are retained locally until cleared.
- Model bytes are retained in IndexedDB until cleared by the user.
- Retention periods and automatic expiry: [OWNER-SUPPLIED COMMITMENT — to be defined before publication].

## 11. Third-party components

- NotSoSafety vision nano model (Apache-2.0, publisher-declared) — runs locally.
- ONNX Runtime Web (MIT) — runs locally.
- Emscripten, musl, Public Suffix List (MPL-2.0) — bundled.
- StevenBlack/hosts (MIT) and OISD (GPL-3.0) — blocklist data.

Third-party components may have their own terms. See extension/THIRD_PARTY_NOTICES.md.

## 12. User controls

- Enable/disable the extension.
- Adjust sensitivity and moderation profile.
- Clear media memory.
- Clear activity counters.
- Remove the locally stored model.
- Uninstall the extension (removes all storage).

## 13. Children

The extension is not directed at children. It does not knowingly process data from children beyond the image URLs on pages they visit.

## 14. Changes to this policy

Changes will be published with a new effective date. [OWNER-SUPPLIED CONTACT FOR QUESTIONS.]

## 15. Contact and privacy requests

- Contact: [OWNER-SUPPLIED FIELD]
- Privacy requests: [OWNER-SUPPLIED MECHANISM]

This is a draft. It has not been reviewed or approved by a qualified legal reviewer. It is not published. Public distribution remains disabled.
EOF
echo done
---

## Phase 3 reconciliation note (23 December 2026)

Model-free claims in this document do not apply to the model-backed candidate.
The authoritative model-backed privacy policy is
`PRIVACY_POLICY_MODEL_BACKED_FINAL_DRAFT.md`. Reconcile any contradictions
before submission. `public_distribution_authorized=false`.
