# Microsoft Edge Add-ons Disclosure Draft — PornGuard AI (DRAFT — NOT SUBMITTED)

Date: 22 December 2026
Sprint: 41
Status: Draft for review. Not submitted.

## 1. Product description

PornGuard AI is a browser extension that blocks and blurs adult images in Microsoft Edge. The AI model runs on the user's device. It is not a cloud service.

## 2. Permission justification

- storage: user settings, counters, verdict memory, locally loaded model.
- declarativeNetRequest: adult-domain blocklist.
- alarms: internal scheduled tasks.
- offscreen: run the WASM AI model.
- host_permissions <all_urls>: detect images and apply blocklist on any site.

## 3. Privacy disclosures

- The extension fetches image bytes from the image's own URL (credentials omitted) to classify them locally.
- No image data is uploaded to a remote server.
- No telemetry, analytics or crash reporting.
- Counters and memory stored locally on the device.
- Remote blocklist updates disabled in every build.
- See privacy policy draft: legal-review/FINAL_PRIVACY_POLICY_DRAFT.md.

## 4. AI functionality description

- Local AI model (NotSoSafety nano v0.10-preview) runs in the browser via WebAssembly.
- Classifies images as safe, suggestive or explicit.
- Classification on device; no image sent to cloud AI.
- Model-free builds ship no model; only the domain blocklist applies.

## 5. Third-party component information

- NotSoSafety vision nano (Apache-2.0, publisher-declared).
- ONNX Runtime Web 1.31.1 (MIT).
- Emscripten, musl (bundled in ORT).
- Public Suffix List (MPL-2.0).
- StevenBlack/hosts (MIT) and OISD (GPL-3.0) blocklist data.
- Full list: extension/THIRD_PARTY_NOTICES.md and legal-review/THIRD_PARTY_COMPONENT_COMPLIANCE_MATRIX.md.

## 6. Disclosures to avoid

- No accuracy percentage claims.
- No claim of complete video protection.
- No implication of independent security certification.
- No claim that the extension makes no external network requests.

## 7. Reviewer notes

- Model rights and training-data provenance unresolved.
- Public distribution not authorized.
EOF
echo done
---

## Phase 3 reconciliation note (23 December 2026)

Model-free claims in this document do not apply to the model-backed candidate.
The authoritative model-backed privacy policy is
`PRIVACY_POLICY_MODEL_BACKED_FINAL_DRAFT.md`. Reconcile any contradictions
before submission. `public_distribution_authorized=false`.
