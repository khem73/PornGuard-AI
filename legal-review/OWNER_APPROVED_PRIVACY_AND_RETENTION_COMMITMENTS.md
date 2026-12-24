# Owner-Approved Privacy and Retention Commitments

Date: 24 December 2026
Project: PornGuard AI 0.16.0 AI-enabled review candidate
Status: Owner-approved engineering commitments; not an independent legal/privacy approval.

The project owner approved adopting the commitments below in this conversation. These commitments describe the reviewed implementation and must be rechecked against every release package before publication.

## Data categories and retention

| Data category | Where it is stored | Retention commitment |
| --- | --- | --- |
| Flagged-media memory | Browser extension local storage only | Maximum 5,000 entries; each remembered verdict is limited to 30 days. Safe verdicts remove an existing remembered entry. |
| Activity counters and bounded failure-code counts | Browser extension local storage | Aggregate numeric counters only. No automatic expiry is currently established; retained until the user resets activity, uses the dashboard's revoke-and-clear action, or removes the extension/browser profile. |
| Latest page-workload counters | Browser extension local storage | Numeric workload data only. No automatic expiry is currently established; retained until replaced, the user uses revoke-and-clear, or removes the extension/browser profile. |
| Settings, custom site rules, allowlist and keyword rules | Browser extension local storage | Retained until the user changes/deletes them or removes the extension/browser profile. The revoke-and-clear scan-data action intentionally preserves these preferences. |
| Diagnostic export | Generated locally only when the user requests a download | No project-operated upload or server retention is part of the reviewed implementation. The user controls the downloaded file. |

## Processing and network commitments

- Image/video model inference is intended to run locally in the browser using the model and ONNX Runtime bundled with the extension.
- The reviewed implementation does not configure a PornGuard-operated analytics, telemetry, or remote moderation endpoint. This is not a guarantee that every future build or every browser/network path has no external communication.
- When the extension fetches media from its original host, it omits browser credentials/cookies and the page's Referer header. The original media host still receives the media request and may observe the media URL and ordinary connection metadata, including the client's IP address. Authenticated media may fail to load.
- The project does not intentionally upload image bytes, video frames, page text, matched text, or media-memory URLs to a PornGuard-operated server in the reviewed candidate.
- Website access is broad (<all_urls> and all frames); URL/title/visible-text keyword matching and image/video inspection must be clearly disclosed before consent and in store materials.
- Protection remains off until the current privacy disclosure is explicitly accepted. Revocation stops protection. The separate dashboard action revokes consent and clears flagged-media memory, activity counters, legacy totals and page-workload data, while preserving settings and custom rules.
- The project does not delete browser history, website data, data held by original media hosts, or files the user separately downloaded.

## User controls

Users must be told where to:
1. Decline the privacy disclosure (protection remains off).
2. Revoke consent and clear local scan data from the dashboard.
3. Reset activity counters.
4. Review or delete their saved site/keyword rules and settings.
5. Generate a diagnostic export and inspect it before sharing.

## Contact route and identity limitation

Project contact route for ordinary questions: https://github.com/khem73/PornGuard-AI/issues

Users must not post passwords, private images, sensitive personal information, or vulnerability details in public issues. A private security-reporting channel must be configured and verified before the project advertises one.

This repository contact route is not a substitute for the operator's legally required identity, business address, or privacy contact details where applicable. Those details must be verified privately by an eligible adult operator and qualified reviewer before any public store listing or distribution. Do not invent a legal name, postal address, company, or email address.

## Owner approval and limits

The owner approved these engineering retention and handling commitments in the ChatGPT conversation dated 24 December 2026. This records the owner's direction; it is not a signed legal declaration, independent audit, legal opinion, or store-policy approval.

Before public distribution, an eligible adult operator must verify the operator identity/contact disclosures and accept responsibility for operating the product. A qualified independent reviewer must compare this document, the packaged code, the privacy notice, store declarations, applicable law, and actual network/storage behavior.

The following release flags remain unchanged until the separate evidence is obtained:
- public_distribution_authorized=false
- training_data_cleared=false
- ai_accuracy_established=false