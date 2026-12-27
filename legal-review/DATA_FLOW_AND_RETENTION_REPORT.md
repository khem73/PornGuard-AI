# Data Flow and Retention Report

Date: 27 December 2026  
Scope: PornGuard AI 0.16.0 AI-enabled review candidate; source commit
`45e5739c4e61d001870ee265c05dbb133ac564b9`  
Status: Source-code reconciliation for the exact review candidate. Not an
independent privacy review, legal opinion, operator commitment or release
approval.

## 1. Purpose and scope

This report describes the data flows and retention behavior found in the
0.16.0 AI-enabled review candidate. It is specific to that candidate and must
be rechecked against any later package before distribution. It does not claim
absolute privacy or zero data processing.

## 2. Data flow inventory

### 2.1 Website and page access

- The content script runs on matching pages and frames under the extension's
  broad host permissions.
- Depending on enabled features, it reads media element URLs and page DOM
  information needed for image/video selection, blocking UI, and local rules.
- The candidate's privacy notice also discloses local use of the current page
  URL, document title and bounded visible text for keyword rules.
- The extension must not be described as having no page access. Review the
  exact manifest permissions and content-script behavior for each release.

### 2.2 Image retrieval

- The background worker retrieves image bytes from the media URL for local
  classification.
- The request uses `fetch(imageUrl, { credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store" })`.
- The extension does not add browser cookies or authentication headers to
  that fetch. The original media host still receives a normal request and can
  observe request metadata such as the requesting IP address and URL.
- The extension does not upload those bytes to a PornGuard-operated
  moderation endpoint in this candidate.

### 2.3 Local image and video processing

- Image bytes are passed to the offscreen extension document for inference.
- Supported video handling samples frames for local inference.
- The pinned NotSoSafety Nano v0.10-preview model runs with ONNX Runtime Web
  using WebAssembly (WASM) in the browser.
- Model inputs and inference outputs are processed locally. No network request
  is required by the inference operation itself.

### 2.4 Other network behavior

- The candidate has no configured telemetry, analytics, crash-reporting or
  remote moderation endpoint.
- Automatic remote blocklist updates are disabled.
- Signed updates are disabled pending provisioning; the presence of update
  helper code is not evidence of an automatic network update.
- Ordinary page requests and media retrieval from original website hosts still
  occur and are outside the extension operator's control.

### 2.5 Browser-local storage

- `chrome.storage.local` stores settings, activity/statistics, onboarding and
  consent state, block-rule status, user-created rules, and media-verdict
  memory.
- IndexedDB stores the local model record (model bytes and associated hash,
  revision, version, size and timestamp metadata) when model storage is used.
- These records are local browser-extension data; this report found no
  automatic upload of those storage records to a PornGuard-operated service.

### 2.6 Activity and diagnostics

- Scan/block/error/latency counters and rule status are stored locally.
- The reviewed candidate does not transmit these counters to a telemetry or
  diagnostics service.

## 3. Retention behavior

### 3.1 Media-verdict cache

- The cache stores flagged media URLs with verdict/evidence metadata.
- The implementation limits the cache to 5,000 records when it persists the
  cache.
- Each record is considered invalid after 30 days. The 30-day maximum age is
  enforced when a cached verdict is validated; an expired verdict is rejected
  and the media is eligible for a fresh scan.
- During cache loading, invalid/expired records are skipped and a storage save
  is scheduled to persist the pruned cache. During lookup, an expired record
  is removed from the in-memory map and a save is scheduled.
- This is expiry-on-next-load/access, not a guaranteed timed deletion at the
  instant a record reaches 30 days. If the extension is unused, stale bytes
  may remain in browser storage until the next cache load/access or until the
  user clears the cache.
- The popup exposes a **Clear media memory** control that clears the cache
  sooner.

### 3.2 Other local data

- Settings, user-created rules and onboarding/consent state remain until the
  user changes or clears them, or browser storage is removed.
- Activity and statistics remain until reset/cleared by the user.
- The locally stored model remains until the user removes it or browser
  storage is removed.
- Browser-specific data deletion on uninstall has not been independently
  verified for every supported browser/version.

## 4. Summary

| Data | Accessed/created | Processing/storage | Leaves device? | Retention |
|---|---|---|---|---|
| Media URL | Read from page media | Local cache; sent in ordinary request to original media host when fetching | URL/request metadata reaches original host | Cache entry invalid after 30 days; physical pruning on next load/access/save; manual clear available |
| Image bytes | Retrieved from original media URL | In-memory/offscreen processing | Not sent to a PornGuard-operated service | Not intentionally persisted by extension |
| Video frames | Sampled from supported media | In-memory/offscreen processing | Not sent to a PornGuard-operated service | Not intentionally persisted by extension |
| Verdict/evidence metadata | Generated locally | `chrome.storage.local` media cache | No automatic project-server upload observed | Same expiry and cleanup behavior as media URL cache |
| Settings/rules | User-created or changed | `chrome.storage.local` | No automatic project-server upload observed | Until user reset/clear or browser storage removal |
| Activity/statistics | Generated locally | `chrome.storage.local` | No telemetry upload observed | Until user reset/clear |
| Model bytes | Pinned model package or stored local model | Extension package / IndexedDB | No model upload observed | Until removed or browser storage removal |

## 5. User controls and caveats

- The popup's **Clear media memory** control clears the media-verdict cache.
- Settings and activity/statistics have separate controls where exposed.
- Browser storage cleanup after uninstall follows browser behavior; it has not
  been independently verified for every browser.
- The extension requests broad host access to operate across pages and frames;
  the justification and user-facing disclosures need platform review.
- The product must not be described as making no external network requests:
  image retrieval generates requests to original media hosts.
- The product must not claim absolute privacy, zero page access or zero data
  processing.
- A published privacy policy still requires accurate operator identity,
  contact details, approved retention commitments and independent review.
