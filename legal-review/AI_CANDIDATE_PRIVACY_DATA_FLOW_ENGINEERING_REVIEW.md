# PornGuard AI — AI Candidate Privacy Data-Flow Engineering Review

Date: 24 December 2026  
Review branch: `work/privacy-evidence-hardening-20261224`  
Candidate baseline: `work/ai-production-candidate-20261224`  
Review type: static source inspection and exact-package regression-test hardening  
Decision effect: evidence improvement only; **not a privacy approval or public-release authorization**

## Scope and method

This review inspected the candidate's extension manifest, background service worker, content script, onboarding/consent module, activity counters, candidate privacy-notice generator, and exact-package test harness. The observations below are tied to the source paths and line areas listed below. This is a static engineering review. It is not a packet capture, dynamic browser/network trace, complete source audit, legal opinion, or independent privacy assessment.

## Verified implementation observations

### 1. Website access and page processing

- `extension/manifest.json`: `host_permissions` is `<all_urls>`; the content script matches `<all_urls>` and runs in all frames (`all_frames: true`). This is broad website access and must be conspicuously disclosed before installation and in store/privacy materials.
- `extension/content.js`: keyword rules can inspect the current URL (host, path, query, and fragment), document title, and visible text. The visible-text scan is bounded to at most 5,000 text nodes per scan. The reviewed implementation performs keyword matching in the page context; this review did not find a transfer of the page's full text to a PornGuard server.
- The extension also inspects supported image elements and samples video frames for its on-device AI pipeline. This review does not establish accuracy or complete site/video coverage.

### 2. Media retrieval and AI processing

- `extension/background.js`: an image is fetched from its original media URL using `credentials: "omit"`, `referrerPolicy: "no-referrer"`, and `cache: "no-store"`.
- Therefore, this fetch is configured not to send the browser's cookies or the page URL as a Referer header. The original media host still receives the requested media URL and ordinary network connection information; the host may observe the client IP address.
- Media that depends on the browser's authenticated session may fail to load under this credential-free fetch. Fetch failures are recorded as failures, not successful clean scans. The extension does not intentionally treat a fetch failure as a clean AI verdict.
- The image bytes are passed to the offscreen document for local ONNX Runtime Web inference. The reviewed path does not send those bytes to a PornGuard-operated moderation endpoint.

### 3. Local storage and retention facts

- `extension/background.js`: flagged media verdict memory is keyed by media URL and stored in `chrome.storage.local`. Each record contains verdict/evidence metadata. The source caps memory at 5,000 URLs and defines a 30-day maximum age for a remembered verdict; expired or incompatible records are rejected and rescanned.
- A safe verdict removes an existing remembered entry; explicit/suggestive verdicts are retained. This means a flagged media URL can remain in local extension storage before its age limit is enforced.
- `extension/activity.js`: activity statistics are aggregate counters and bounded failure-code counts. The module explicitly says it does not store URLs, page text, frames, or matched text.
- `extension/content.js`: page-workload telemetry is designed as numeric workload statistics; it is gated by the privacy-consent state before persistence.
- The reviewed code does not establish a global automatic deletion period for all aggregate counters or every other setting. The final retention policy must distinguish these storage categories rather than applying the media-verdict 30-day limit to all stored data.

### 4. Remote communications

- Remote blocklist updates and signed updates are disabled in the current source. The blocklist refresh path clears/ignores remote list state and returns without making a remote update request.
- The reviewed implementation did not configure a PornGuard analytics, telemetry, or remote moderation endpoint. This observation is limited to the inspected files and is not a substitute for a complete dynamic network trace of the packaged extension.

### 5. Consent behavior

- `extension/onboarding.js`: absent consent defaults to not accepted; legacy onboarding state without the current disclosure is not implicitly accepted. The current disclosure version must be accepted to grant consent.
- The content script and background AI path check consent before protection/scanning and gate relevant activity and media-memory writes. Declining or revoking consent stops the protection path.
- This review has not established that revoking consent automatically erases all previously stored extension data. The UI and final policy must not imply that consent revocation is equivalent to data deletion unless a tested deletion flow is implemented.

## Changes made in this branch

1. `tools/build_ai_review_candidate.py`: expanded the generated engineering privacy notice to state the exact no-credentials/no-referrer media-fetch behavior, explain that the original host still receives the media request and may observe client IP metadata, disclose that authenticated media may fail to load, and clarify that failed fetches are not clean verdicts.
2. `tools/ai_review_candidate_test.py`: added exact-package checks tying several privacy claims to the packaged manifest and source: broad all-sites/all-frames permissions, media-fetch credential/referrer settings, disabled remote-update paths, media-memory cap/age, local persistence, and aggregate-only activity data.
3. `.github/workflows/ai-review-candidate.yml`: enabled this isolated branch in the same exact-package and Chrome/Edge candidate workflow.

These tests are source-contract regression checks, not proof of complete privacy compliance. They must be updated when the product's permissions, storage behavior, network behavior, or disclosure changes.

## Validation performed on the candidate

GitHub Actions run #23 completed successfully on 24 December 2026:
https://github.com/khem73/PornGuard-AI/actions/runs/51535857474

- Python/build-script compilation: passed.
- Exact candidate ZIP and corresponding-source integrity, member-map, and privacy-disclosure contract checks: passed.
- Distribution authorization flags remained false.
- Chrome exact-ZIP acceptance: 28/28 passed.
- Edge exact-ZIP acceptance: 28/28 passed.

Exact candidate from that run:
- ZIP SHA-256: `8978040399abfb23d5da4aadbff543241528714a95338a3e9926b60828892f30`
- Size: 24,635,988 bytes; 91 members.
- Corresponding source SHA-256: `9c22f6215ca9646f785fa46cfa4d10d9aad585433ab7588354596daa26a64c1c`
- Source size: 2,903,123 bytes; 97 members.

These checks validate the packaged source contract and browser operation. They do not perform the dynamic network trace or validate storage deletion behavior listed below. The browser fixtures remain harmless synthetic images; this is not a detection-accuracy test.

## Remaining work — not closed by this review

- Run a fresh dynamic browser network trace on the exact packaged ZIP, checking redirects, original-host requests, unexpected network destinations, and behavior when media requires authentication.
- Test consent decline/revocation and data deletion separately. Establish whether previously stored media URLs, activity counters, page-workload counters, settings, and other state remain after revocation, reset, or uninstall.
- Get the operator's accurate legal identity and privacy/support contact, and owner-approved retention/deletion commitments.
- Have a qualified independent reviewer examine the actual product, disclosures, browser permissions, store privacy declarations, and applicable law.
- Complete the separate AI disclosure and store-policy review.
- Do not claim that AI accuracy, false-positive rates, broad real-world coverage, comprehensive blocking, legal ownership, training-data rights, or distribution clearance has been established.

## Release status

The privacy-policy blocker remains **OPEN**. AI disclosure review remains **OPEN**. Training-data and other rights/ownership blockers remain separate. The final distribution gate remains **NO-GO**.

The following flags must remain unchanged:

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`


## Updated validation addendum — 24 December 2026

Commit: `2137f9caff73842846f8400178f91393df42be86`  
GitHub Actions run: https://github.com/khem73/PornGuard-AI/actions/runs/51553244117  
Result: build/package inspection PASS; Chrome 30/30 PASS; Edge 30/30 PASS.

The exact AI review candidate produced by this run is:
- ZIP SHA-256: `e345ad6120fd78e56ff5ec8c3858f8db61a88a343eb9ce173f6936820288199a`
- ZIP size: 24,636,720 bytes; 92 files.
- Corresponding-source ZIP SHA-256: `770179179985fe3a9e2b35947f179ec976f020f5294d032edc70377c54955a27`
- Corresponding-source size: 2,905,147 bytes; 98 files.
- `public_distribution_authorized=false` and `training_data_cleared=false`.

### Narrow synthetic browser-network observation

The exact-package acceptance harness now enables Chrome DevTools Protocol Network capture on 17 extension-page sessions and prints a redacted summary. In both Chrome and Edge runs above, the summary contained:
- HTTP(S) request events: 0.
- External HTTP(S) request events: 0.
- External hostnames: none.
- Redirects and loading failures: 0.

This result is deliberately narrow. The test uses extension pages and a harmless synthetic `data:` image for classification. It does **not** call the remote-media `classifyUrl()` fetch path, load a third-party website, inspect a real media host, exercise authenticated media, or validate every service-worker network path. Browser test flags also disable background networking and map host resolution locally. This is not a full dynamic privacy/network audit and does not close the privacy blocker.

### Corrected candidate dashboard disclosures

The packaged `dashboard.html` now states that the image-fetch path omits browser cookies, credentials and the page's Referer URL, while warning that the original media host still receives a request and may see the media URL and ordinary connection metadata (including client IP); authenticated media may fail. The stale claim that the browser's existing credentials/cookies may be sent was removed. The stale NudeNet model name was replaced with wording tied to the model bundled in the current build. The dashboard's site-protection label now identifies site rules as user-configured.

Exact-package regression checks now fail if the stale credential wording or stale NudeNet dashboard model name reappears. These are source/package consistency checks, not proof of legal compliance.

### Consent revocation versus data deletion — still unresolved

Inspection of the current source shows that declining/resetting the privacy disclosure revokes consent and disables protection, but does not itself clear previously stored local data:
- `resetPrivacyDisclosure()` updates onboarding consent and turns protection off.
- `forgetMemory` separately clears the in-memory media map and persisted `mediaMemory`.
- `resetActivity` separately resets `activity` and legacy `stats`; it does not clear the separately stored `pageWorkload` value.
- The reviewed UI does not provide one tested action that revokes consent and clears all of those categories together.

The current privacy disclosure must not imply that revoking consent automatically deletes prior records. An owner-approved deletion design and browser test are still required. Preserve user settings and custom blocking rules unless an explicit, documented deletion choice says otherwise.

## Updated remaining work

- Exercise the real `classifyUrl()` media fetch using a controlled local HTTP test host and verify the observed request omits Cookie and Referer headers, handles redirects safely, and reports authenticated-media failure accurately.
- Test consent decline/revocation separately from data deletion. Add and verify a clearly described local deletion path for media memory, activity/statistics and page-workload state, without silently deleting saved user rules/settings.
- Get accurate operator identity, privacy/support contact and owner-approved retention/deletion commitments.
- Obtain independent privacy/store-policy review and complete AI-disclosure review.
- Keep accuracy, false-positive/false-negative rates, broad real-world coverage, training-data rights and public distribution authorization unestablished until separately evidenced.

The release flags remain unchanged:
- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`
