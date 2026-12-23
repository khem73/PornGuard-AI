# Chrome Web Store Disclosure Draft — PornGuard AI (DRAFT — NOT SUBMITTED)

Date: 22 December 2026
Sprint: 41
Status: Draft for review. Not submitted.

## 1. Single-purpose description

PornGuard AI is a content blocker that detects and blurs adult images in the browser. The AI model runs on the user's device.

## 2. Permissions justification

- storage: store user settings, activity counters, verdict memory and the locally loaded model.
- declarativeNetRequest: apply the adult-domain blocklist.
- alarms: schedule internal maintenance tasks.
- offscreen: run the WebAssembly AI model in a normal page because service workers do not support WASM well.
- host_permissions <all_urls>: required to detect images on any page and to apply the blocklist on any site.

## 3. Host-permission explanation

The extension needs access to all URLs because users can encounter adult images on any website. It does not use this access to collect page content. It reads image element URLs and applies blur/block UI.

## 4. Data-use declarations

- The extension fetches image bytes from the image's own URL with credentials omitted, in order to classify the image locally.
- No image data is uploaded to a remote server.
- No telemetry, analytics or crash reporting is sent.
- Counters and memory are stored locally on the user's device.
- Remote blocklist updates are disabled in every build.

## 5. Privacy-policy reference

Privacy policy: [OWNER-SUPPLIED URL — to be published before submission]. (Draft: legal-review/FINAL_PRIVACY_POLICY_DRAFT.md)

## 6. AI functionality description

- The extension uses a local AI model (NotSoSafety nano v0.10-preview) that runs in the browser via WebAssembly.
- The model classifies images as safe, suggestive or explicit.
- Classification happens on the user's device. No image is sent to a cloud AI service.
- In model-free builds, no AI model is bundled and classification is not performed; only the domain blocklist applies.

## 7. Disclosures to avoid

- Do not state that image or video detection is accurate at a particular percentage.
- Do not advertise complete video protection.
- Do not imply independent security certification.
- Do not claim the extension makes no external network requests (it fetches image bytes).

## 8. Reviewer notes

- Model rights and training-data provenance are unresolved. See legal-review/MACHINE_READABLE_MODEL_RIGHTS_STATUS.json.
- Public distribution is not authorized.
EOF
echo done
---

## Phase 3 reconciliation note (23 December 2026)

Model-free claims in this document do not apply to the model-backed candidate.
The authoritative model-backed privacy policy is
`PRIVACY_POLICY_MODEL_BACKED_FINAL_DRAFT.md`. Reconcile any contradictions
before submission. `public_distribution_authorized=false`.
