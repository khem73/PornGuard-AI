# Privacy Policy — PornGuard user-configured site-blocking beta (no AI)

**DRAFT — DO NOT PUBLISH OR SUBMIT.**  
Version scope: PornGuard 0.14.2 user-configured-only, model-free review candidate.  
Prepared: 24 December 2026.  
This draft must be reconciled with the final exact package, completed by the project operator, and reviewed by a qualified privacy/legal reviewer before publication.

## 1. Operator and contact details — owner completion required

- Legal operator name: [OWNER TO SUPPLY]
- Business/registered address: [OWNER TO SUPPLY]
- Privacy contact e-mail or web form: [OWNER TO SUPPLY]
- Contact for data-access/deletion requests: [OWNER TO SUPPLY]
- Effective date: [SET ONLY WHEN APPROVED AND PUBLISHED]

Do not infer or publish a personal residential address. The operator must decide and verify the lawful contact details.

## 2. Product and scope

This policy draft applies only to the isolated no-AI site-blocking review candidate. That build applies user-configured website and keyword rules locally, with no bundled adult-domain dataset in the browser. It may apply safe-search and Shorts/Reels page rules. It does not contain an image or video classification model and does not classify image or video pixels.

This policy does not apply to the historical model-backed build. The model-backed product has materially different media-processing and storage behavior and requires its own approved policy.

## 3. Information accessed and processed

After a user accepts the in-extension disclosure, the content script may access the following information on pages covered by the extension's all-sites match:

- Current page URL, hostname, path, query and fragment for URL-keyword rules.
- Page title when a user has configured title-keyword rules.
- Visible text nodes when a user has configured visible-text keyword rules. The scanner is bounded to 5,000 text nodes per scan and excludes script/style/noscript, form controls, editable content, and elements hidden by the implemented display/visibility checks.
- Image and video element presence and media URLs only to count nearby media items that are not scanned by this build. No media URL is fetched by this build; no image pixels or video frames are read or classified.
- User-configured website allow/block lists and custom keyword entries.

Page URLs, page titles, visible text, keyword matches, and media URLs are processed locally. The no-AI candidate does not transmit this information to the project operator or a PornGuard-operated server.

## 4. Local storage and retention

The extension stores information in the browser's `chrome.storage.local` area, including:
- User settings, custom website allow/block lists and custom keyword entries.
- Onboarding state and privacy-disclosure version/acceptance time.
- Local activity counters and scan/protection status.
- Rule status and a numeric page-workload summary.

The page-workload summary contains numeric counts and timing data. It is not designed to contain page URLs, titles, visible text, media URLs, image bytes, or video frames.

Settings and onboarding state remain until changed, reset, browser extension data is cleared, or the extension is removed. Activity and protection counters remain until reset or browser extension data is cleared. No separate server-side account or database is operated by this candidate.

Before publication, the operator must verify all storage keys and controls against the exact final package and state any retention period or expiry behavior that is actually implemented. Do not promise a fixed retention period unless code enforces it.

## 5. Network and sharing

The no-AI candidate's background code loads packaged files using extension-local URLs. Remote blocklist downloads and signed updates are disabled. This candidate does not fetch image/video URLs, send page content, or transmit activity counters to a PornGuard-operated analytics, advertising, crash-reporting, or moderation service.

Ordinary website navigation and network requests are made by the user's browser to the sites the user chooses to visit. Those requests are not requests to a PornGuard server.

The operator must re-check the exact packaged ZIP and, before publication, observe runtime network behavior in clean Chrome and Edge profiles. Do not make an absolute “no network” claim.

## 6. Permissions

The candidate uses browser storage and declarative network request rules. It includes broad all-sites host access and all-sites content-script matches so the user-enabled blocking rules can work across pages. The justification and scope of these permissions must be reviewed for the target store.

## 7. User controls

Users can adjust protection settings and their custom lists/keywords, reset available counters, clear browser extension data, or uninstall the extension. The operator must verify the exact controls and deletion effects in the final candidate before publication.

## 8. Children and age-related statements

Do not insert personal eligibility information into this policy. The operator must obtain a qualified review of any applicable age or child-directed service requirements and supply an accurate, lawful statement before publication.

## 9. Changes and requests

[OWNER TO SUPPLY] The operator must describe how users can contact it about this policy and submit privacy requests. The operator must confirm that it can actually receive and handle those requests before publishing this section.

## 10. Approval checklist

- [ ] Owner supplies verified legal operator identity and privacy contact.
- [ ] Exact final candidate package is scanned and runtime network behavior is observed in Chrome and Edge.
- [ ] Every retained key, reset control, and retention statement is verified against code.
- [ ] Chrome Web Store and Edge Add-ons declarations are reconciled with this exact candidate.
- [ ] Qualified reviewer approves the policy and the operator accepts the commitments.
- [ ] Public distribution is separately authorized after all release gates pass.

**Current decision: draft only. No publication or store submission is authorized.**
