# Privacy Policy — Model-Free Single-Source Review Candidate (Draft)

Status: DRAFT — not published; requires owner decisions and independent privacy/legal review.
Product build: PornGuard AI 0.14.2, `public-stevenblack-only` profile.
Scope limitation: this document describes only the model-free site/keyword filtering candidate. It does not describe or approve any model-backed build.

Controller: [OPERATOR / LEGAL ENTITY NAME — PLACEHOLDER]
Privacy contact: [REAL PRIVACY CONTACT EMAIL — PLACEHOLDER]
Last updated: 22 December 2026

No operator identity, address, email address or retention commitment has been invented. Complete these fields with accurate information before publication.

## 1. What this build does

This candidate provides adult-domain blocking, URL-keyword blocking and user-configured keyword matching against the current page title and visible text. It does **not** provide AI image classification, AI video classification or model-backed moderation. No AI model or ONNX Runtime is bundled.

The product must not be described as providing AI image/video protection on this build.

## 2. What is inspected locally

The extension's content script runs on all sites and frames matched by its browser manifest. Depending on enabled settings, it reads:
- the current page URL (host, path, query and fragment) for URL keyword matching;
- the document title for user-configured title keyword rules;
- visible DOM text nodes for user-configured visible-text keyword rules;
- image/video element references and page DOM state to update local UI and workload counters.

Keyword comparisons are performed locally in the browser. Page text, URLs and media references are not sent to a PornGuard-operated moderation server by this candidate.

## 3. Image and video handling

The model-free runtime short-circuits image/video classification as unavailable before fetching image bytes. The candidate has no model inference engine, no offscreen AI document and no ONNX Runtime assets. Image and video elements may be observed for page UI/status bookkeeping, but this build does not classify their pixels or video frames.

This statement must be rechecked against the exact final ZIP and live browser behavior before release.

## 4. What is stored locally

The code uses `chrome.storage.local` for settings, user-configured block/allow lists and keywords, activity/statistics counters, protection state and numeric page-workload counters. The current candidate does not use `chrome.storage.sync`; no account-based synchronization is part of this build.

The current package build removes the unused local model-upload controls and IndexedDB model-storage helper because this profile cannot run a model. Verify this against the exact CI-generated ZIP before publication.

Data stored by the extension remains in browser extension storage until the user clears extension data or uninstalls the extension, subject to browser behavior. A final retention schedule must be approved by the operator and independently reviewed; this draft does not promise an automatic expiry that has not been implemented.

## 5. Network activity and third parties

The extension fetches its own packaged resources through browser extension URLs (for example, its local blocklist metadata and category data). Remote blocklist updates are disabled in this candidate. The model-free code path returns before the image-byte fetch used by model-backed builds.

The static source and exact-package scans are not runtime packet captures. No project telemetry or analytics endpoint was identified by those scans, but live Chrome and Edge network observation is still required before making an absolute no-network claim.

Ordinary browsing requests to websites remain visible to those websites as part of normal browser use. This extension requests broad host access and injects a content script across sites; its actual permission scope is listed below.

## 6. Browser permissions

The candidate manifest requests:
- `storage`: local settings and counters;
- `declarativeNetRequest`: static and user-configured site blocking rules;
- `alarms`: scheduled extension maintenance;
- host permission `<all_urls>`: operation on websites across the browser.

A content script is configured for all URLs and all frames. The breadth of this access needs clear store-listing justification and independent security/privacy review. The model-free candidate does not request the `offscreen` permission.

## 7. Components included and excluded

Included:
- the PornGuard AI project code under GNU AGPL-3.0;
- a pinned Public Suffix List component, with its MPL-2.0 notice;
- the pinned StevenBlack/hosts porn-only aggregated output, with the MIT licence notice and an explicit warning that upstream source-composition review remains incomplete.

Excluded from this candidate:
- OISD data and its GPL-3.0 notice;
- NotSoSafety model weights and model-specific licence/training-data materials;
- ONNX Runtime assets;
- NudeNet.

Exclusion from this candidate is not a legal clearance of those components for other builds.

## 8. User controls

Users can change protection settings, keywords, allow/block lists and related options, clear extension data through browser controls, disable the extension or uninstall it. Confirm the exact in-product reset controls and browser behavior during acceptance testing.

## 9. What this policy does not claim

This draft does not claim that:
- the project has zero network activity;
- no website can observe normal browser requests;
- the broad `<all_urls>` permission is risk-free;
- all upstream blocklist rights are cleared;
- the extension has completed independent privacy/security review;
- the candidate is authorized for store submission or public distribution.

## 10. Contact and publication

[REAL PRIVACY CONTACT EMAIL — PLACEHOLDER]

Before publication, the responsible operator must provide accurate contact details, approve actual retention behavior, confirm the exact package version/hash, and obtain independent privacy/security and legal review. Chrome Web Store and Edge Add-ons declarations must match the exact submitted package.
