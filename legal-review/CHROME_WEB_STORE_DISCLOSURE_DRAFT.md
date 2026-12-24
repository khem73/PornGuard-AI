# Chrome Web Store Disclosure Draft — PornGuard AI 0.16.0 AI-enabled candidate

Date: 24 December 2026  
Status: DRAFT — NOT SUBMITTED; exact-store policy and legal review still required.  
Candidate source: `d83262e0a29d4df31f1d4e591b8ba76500ad3c33`  
Candidate ZIP SHA-256: `d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e`

## 1. Single purpose and product scope

PornGuard AI is a Chromium browser extension that uses a bundled on-device image model to classify supported images and sampled video frames, and applies user-configured website and keyword rules. This exact candidate does **not** include a preloaded adult-domain list. Do not describe it as comprehensive adult-domain blocking or claim measured real-world detection accuracy.

## 2. Permissions and access

- `storage`: stores settings, user-created rules, onboarding/consent state, activity data and media-verdict memory locally.
- `declarativeNetRequest`: supports the extension's dynamic blocking-rule controls; this candidate ships no default adult-domain ruleset.
- `alarms`: schedules internal maintenance tasks.
- `offscreen`: hosts local model inference through ONNX Runtime WebAssembly.
- `<all_urls>` host access: needed to inspect supported page/media elements and apply user-configured rules across websites and frames.

Final permission declarations must be checked against the exact submitted manifest and current store form.

## 3. Data handling and network behavior

- The extension may read the current page URL, document title and bounded visible text for enabled keyword checks. These checks are local and subject to the privacy-consent state.
- Supported images and sampled video frames may be fetched from their original media hosts for local classification. Browser credentials are omitted; the request does not upload media to a PornGuard-operated service. The original host receives the request and may observe ordinary request metadata.
- The bundled NotSoSafety Vision Nano model and ONNX Runtime Web assets are loaded from extension-local resources. No remote AI inference service is configured.
- The reviewed candidate does not configure project telemetry, analytics or remote error reporting.
- Settings, user rules, activity information, protection state and media-verdict memory are stored in browser extension storage. Media-verdict memory has a 30-day maximum age.
- The clear-data control deletes extension-managed user data and dynamic rules, disables protection and revokes consent; it retains a minimal disabled settings record and an unaccepted onboarding record.
- Remote blocklist and signed updates are disabled in this candidate.

## 4. AI functionality

The candidate bundles NotSoSafety Vision Nano v0.10-preview and ONNX Runtime Web for on-device inference. Classification is performed locally. Do not state a precision/recall percentage, claim complete video protection, or imply independent certification. Training-data provenance remains unresolved; model-weight redistribution permission does not independently clear training-image rights.

## 5. Privacy policy and review

The candidate-specific engineering disclosure is `store/privacy.html` and is explicitly marked as an unpublished review draft. Operator identity, address, privacy/support contacts, final retention commitments and independent privacy/store review remain outstanding. A public privacy-policy URL must be supplied and reviewed before any submission.

## 6. Release status

This document is not a submission authorization. `public_distribution_authorized=false`. Do not submit or publish until the responsible operator and qualified reviewers have completed the applicable rights, privacy, security and store-policy checks.
