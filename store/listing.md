# PornGuard AI — Internal Store-Disclosure Draft

<STATUS: INTERNAL REVIEW ONLY — NOT APPROVED, NOT FOR SUBMISSION>

Date: 24 December 2026
Candidate scope: 0.16.0 AI-enabled review candidate

This file replaces outdated marketing copy. It is a factual disclosure draft for review, not permission to publish. Do not copy it into a store listing until the responsible eligible adult operator and qualified reviewer approve the exact packaged build, privacy declarations, operator details and store eligibility.

## Product name

PornGuard AI — Local Content Filtering

## Short description draft

Browser-based content filtering with user-defined site rules and on-device image classification. Accuracy and coverage are not yet established.

## Single-purpose description draft

PornGuard AI provides browser content-filtering controls. Users can configure site and keyword rules. The review candidate also includes an experimental on-device image/video-frame classification path. It is not universal protection and does not guarantee detection of all unsuitable content.

## Functionality and limitations

- User-configured site and keyword rules are supported.
- The current AI review candidate bundles the pinned NotSoSafety Vision Nano v0.10-preview model and ONNX Runtime Web for local inference.
- The current candidate does not include a default bundled adult-domain blocklist. Do not claim coverage of hundreds of thousands of domains.
- The model is experimental for this project. Project-specific precision, recall and real-world accuracy have not been established.
- Synthetic browser fixtures verify selected inference and lifecycle paths only. They do not prove real-world accuracy, comprehensive feed coverage, or complete video protection.
- Do not claim that every image, video, site, or category will be detected or blocked.
- Do not describe the product as independently certified or legally approved.

## Data access and processing

The reviewed candidate requests access to all URLs and all frames. Its content script inspects page elements and relevant URL/title/visible-text data for filtering, and may fetch image bytes from the original media host for local model inference.

Image inference is intended to run locally in the browser. The reviewed candidate does not configure a PornGuard-operated analytics, telemetry, remote moderation, or image-upload endpoint. This is not a claim that the extension makes no network requests.

When an image is fetched from its original host, the request omits browser credentials/cookies and the page's Referer header. The original host still receives the media request and may observe the media URL and ordinary connection metadata, including the user's IP address. Authenticated media may fail to load.

## Local storage and controls

- Flagged-media memory: local browser storage; maximum 5,000 entries; each remembered verdict is limited to 30 days.
- Activity and page-workload counters: local browser storage; aggregate numeric data. No automatic expiry is currently established. They remain until reset, revoke-and-clear, or extension/browser-profile removal.
- Settings and user-defined rules: local browser storage; retained until changed/deleted or extension/profile removal.
- The dashboard's revoke-and-clear action revokes consent and removes flagged-media memory, activity counters, legacy totals and page-workload data while preserving settings and custom rules.
- The action does not delete browser history, website data, data held by original media hosts, or files the user separately downloaded.
- Diagnostic export is generated locally only when requested by the user.

## Permissions and access

| Permission or access | Purpose in the reviewed candidate |
|---|---|
| `storage` | Save user settings, user-defined rules, local counters and flagged-media memory. |
| `declarativeNetRequest` | Apply supported browser request-filtering rules. |
| `alarms` | Run scheduled internal maintenance. |
| `offscreen` | Host local model inference in an extension offscreen document. |
| `<all_urls>` and all frames | Inspect relevant page elements across sites so user-configured filtering and image/video inspection can operate on pages the user visits. |

## Third-party components

The model and ONNX Runtime have separate licences and notices. The model publisher has confirmed redistribution permission for the exact pinned model artifact, but that confirmation does not establish rights to every underlying training image. Independent training-data review remains outstanding.

OISD- and StevenBlack-derived domain feeds are excluded from the current 0.16.0 AI review candidate. Historical packages and derivations remain under review.

## Contact and privacy policy

Project contact route for ordinary questions: https://github.com/khem73/PornGuard-AI/issues

Do not use public issues for passwords, private images, sensitive personal information, or vulnerability details. A verified private security-reporting route and legally required operator identity/contact details have not yet been established. Do not publish this draft with placeholder or invented contact information.

A public privacy-policy URL is not approved or available in this draft.

## Submission status

- Chrome Web Store: NOT SUBMITTED.
- Microsoft Edge Add-ons: NOT SUBMITTED.
- Public distribution: NOT AUTHORIZED.
- Training-data rights: NOT CLEARED.
- AI accuracy: NOT ESTABLISHED.
- Independent privacy/store review: NOT RECEIVED.

This document is not a store submission, legal opinion, privacy approval, or distribution authorization.
