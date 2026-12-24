# Microsoft Edge Add-ons Disclosure Draft — PornGuard AI 0.16.0 AI-enabled candidate

Date: 24 December 2026  
Status: DRAFT — NOT SUBMITTED; exact-store policy and legal review still required.  
Candidate source: `d83262e0a29d4df31f1d4e591b8ba76500ad3c33`  
Candidate ZIP SHA-256: `d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e`

## 1. Product description and scope

PornGuard AI is a Chromium browser extension that uses a bundled on-device image model to classify supported images and sampled video frames, alongside user-configured website and keyword rules. This exact candidate has no preloaded adult-domain list. Do not claim comprehensive adult-domain blocking or measured real-world accuracy.

## 2. Permissions

- `storage`: local settings, user rules, onboarding/consent state, activity information and media-verdict memory.
- `declarativeNetRequest`: dynamic blocking-rule support; no default adult-domain rules are shipped in this candidate.
- `alarms`: internal maintenance.
- `offscreen`: local ONNX Runtime WebAssembly inference.
- `<all_urls>` host access: supported page/media inspection and user-configured rules across websites and frames.

Verify all permissions against the exact package and current Edge Add-ons submission form.

## 3. Data and network disclosures

- Depending on enabled keyword settings, the extension may read the current page URL, document title and bounded visible text locally, subject to privacy consent.
- Supported media may be fetched from its original host for local classification. Browser credentials are omitted. Media is not uploaded to a PornGuard-operated moderation service; the original host receives the request and may observe ordinary request metadata.
- The model and ONNX Runtime assets are bundled and loaded locally. No remote AI inference endpoint is configured.
- The reviewed candidate does not configure project telemetry, analytics or remote error reporting.
- Settings, user-created rules, activity information, protection state and media-verdict memory are stored locally. Media-verdict memory has a 30-day maximum age.
- The clear-data control removes extension-managed user data and dynamic rules, disables protection and revokes consent, retaining only a minimal disabled settings record and unaccepted onboarding record.
- Remote blocklist and signed updates are disabled.

## 4. AI functionality and limitations

NotSoSafety Vision Nano v0.10-preview runs locally through ONNX Runtime Web. Do not claim a measured accuracy percentage, complete video protection or independent certification. Training-data provenance remains unresolved and must not be described as cleared.

## 5. Privacy policy and release status

The candidate-specific engineering disclosure is `store/privacy.html`, an unpublished review draft. Operator identity/address, privacy and support contacts, final retention commitments and independent privacy/store review remain outstanding. A reviewed public privacy-policy URL is required before submission.

`public_distribution_authorized=false`. This draft is not permission to submit or publish.
