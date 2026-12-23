# Phase 3B Privacy Implementation Report

Date: 23 December 2026
Branch: work/sprint32-product-remediation-20261222
Starting HEAD: 56ac8d94411134193e6aab2861fa53e8467d6724
New candidate SHA-256: ae52f6b2ace0e210c78c869cce9428ccc4aeaa07450a787046f309bfafbd8c7f

## 1. Data flow reconciliation

### Page information accessed
- Page URL is checked against the block list and adult-word rules (background.js applyRules).
- Page title/hostname are not separately retained beyond rule matching.
- No page text, forms, passwords or browsing history are read.

### Image and video information accessed
- Image URLs are fetched and bytes classified locally by the bundled NotSoSafety model.
- Video frames are sampled and classified locally.
- Verdicts (verdict, score, sensitivity, model, timestamp) are stored in media memory keyed by URL.

### What stays in local browser storage
- settings (chrome.storage.local)
- mediaMemory (up to 5000 entries, 30 days)
- activity counters
- onboarding state including privacyDisclosure
- stored model in IndexedDB

### What reaches the project operator or third party
- Nothing reaches a PornGuard-operated endpoint.
- Original image hosts receive normal request metadata (see Referer section).
- Optional remote blocklist download only if user configures a URL (disabled by default).

### Referer finding (Phase 3A.1)
The Chrome CDP capture recorded a `Referer` header on the image fetch. Its value is
the page URL (the page that contained the image), because the fetch originated in
a context tied to that page. This exposes the page URL/origin to the image host.

Mitigation implemented: fetch now uses `referrerPolicy: "no-referrer"` (and
`cache: "no-store"`) in both classifyUrl and classifyDataUrl. This removes the
Referer header from the image request. Credentials remain omitted. Redirects are
still followed by the browser default; credentials omitted on every hop.

The image host can still observe: request IP, requested image URL, User-Agent and
other browser-generated headers. These are unavoidable for an HTTP request to that
host.

Cross-browser: the same Chromium network stack applies; Edge uses the same fetch
semantics. Non-Chromium browsers are not targeted.

## 2. First-run privacy disclosure

Implemented in extension/onboarding.html and extension/onboarding.js.

- Added a privacy disclosure section with 8 plain-English points.
- Added an unchecked checkbox "I have read and understood the privacy disclosure".
- "Enable protection" button is disabled until the checkbox is checked.
- "Do not enable protection" button always available.
- acceptPrivacyDisclosure() records privacyDisclosure {version, accepted:true, acceptedAt, reviewedAt}
  and enables protection.
- declinePrivacyDisclosure() records accepted:false and disables protection.
- Protection (AI scanning, domain rules) is gated on isPrivacyConsentGranted() in
  background.js (classifyUrl, classifyDataUrl, applyRules).
- Existing completed installs are grandfathered as consented to avoid disabling
  protection for current users; new installs require explicit consent.
- Reset/review helpers added: resetPrivacyDisclosure, isPrivacyConsentGranted,
  message types getPrivacyConsent and resetPrivacyDisclosure.

## 3. Privacy policy

store/privacy.html updated to remove contradictory "sends nothing" claims. It now
documents original-host image requests, Referer mitigation, local storage and
retention, browser HTTP cache limitations, deletion controls, optional remote
blocklist, and third-party components. Operator email remains a placeholder.

## 4. Deletion behavior

Controls verified present:
- Clear media memory (popup forgetMemory; dashboard).
- Reset activity (dashboard resetActivity).
- Clear stored model (local_model_loader clearModel).
- Disable protection (settings enabled=false; decline path).
- Re-enable protection (settings; accept path).
- Reset onboarding/disclosure state (resetPrivacyDisclosure).
- Uninstall removes browser-managed storage.

Protection does not silently restart: applyRules and classify paths check consent;
disable persists in settings and onboarding state.

## 5. Unresolved owner inputs
- Operator identity and contact details remain placeholders.
- Published policy URL remains owner-supplied.