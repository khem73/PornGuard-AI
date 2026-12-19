# PornGuard AI — Updated User Guide (Phases 2C, 2D, 2E)

This guide covers the local development build with the seven-section dashboard,
independent Shorts/Reels controls, the AI Protection dashboard and Activity &
Diagnostics. It is a local development build, not a public store release.

## 1. Build and verification files

Local model-backed development build files:

- `dist/pornguard-ai-v031-dev.zip` — installable ZIP (47 files, 17,117,048 bytes)
  - SHA-256: `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd`
- `dist/pornguard-ai-v031-dev/` — the same build as an unpacked folder; you can
  load this folder directly in Edge.
- `dist/pornguard-ai-v031-dev.sha256.txt` — the ZIP checksum.
- `tools/final_dev_build_manifest.json` — file list and key file checksums.
- `tools/final_dev_build_verification.json` — real-Edge verification results.

To check the ZIP checksum on Windows PowerShell:

```
Get-FileHash -Algorithm SHA256 .\pornguard-ai-v031-dev.zip
```

Expected value: `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd`.

Bundled model and runtime files:

- `models/nudenet-320n.onnx` — 12,150,158 bytes, SHA-256
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
  (the existing NudeNet model, unchanged).
- `vendor/ort/ort.wasm.min.mjs` — SHA-256
  `c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234`
- `vendor/ort/ort-wasm-simd-threaded.mjs` — SHA-256
  `30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3`
- `vendor/ort/ort-wasm-simd-threaded.wasm` — SHA-256
  `4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d`

Frozen V030 release remains unchanged:

- Branch `v030-final-product-acceptance` HEAD:
  `fff48b1f150af2448918786a7c60b6b13894555c`
- `dist/pornguard-ai-v030.zip` SHA-256:
  `6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda`
- The frozen `v0.14.1` tag and historical ZIPs were not modified.

## 2. Install in Microsoft Edge (unpacked development build)

Step 1. Extract `pornguard-ai-v031-dev.zip` to a folder you will keep, for
example `C:\Users\YourName\pornguard-ai-v031-dev`. Do not delete that folder;
Edge reads the extension from it. Alternatively use the already-unpacked
`dist/pornguard-ai-v031-dev/` folder.

Step 2. Open Microsoft Edge and go to `edge://extensions`.

Step 3. Turn on **Developer mode**.

Step 4. Click **Load unpacked** and select the build folder. The extension
**PornGuard AI - Content Blocker** appears in the list.

Step 5. Pin the extension. Click the puzzle-piece icon in the toolbar and pin
PornGuard AI.

Step 6. Open the settings page from the toolbar popup (Options / Settings), then
click **Open dashboard** to open the seven-section dashboard. The legacy
settings page stays available from the dashboard sidebar (**Open legacy
settings**).

## 3. Dashboard sections

### 3.1 Overview

Shows the live protection state, AI build type and runtime state, site-rule
mode, custom website/keyword counts, Shorts/Reels status and activity totals.
Click **Refresh** to read the current state again.

### 3.2 Website Blocking

Manage blocked websites and Trusted Exceptions (allowlist), including exact
host or host-plus-subdomains scope, search/filter, bulk preview/import and
export. Trusted Exceptions have precedence over block rules. The 200-entry
limit remains.

### 3.3 Keyword Blocking

Add, edit, delete, enable or disable keywords. Match modes are exact phrase and
any word; scopes are URL, page title and visible page text. Changes apply
without reinstalling.

### 3.4 Shorts & Reels

Controls:

- **Master switch** — turns all three platform protections off or back on.
  Turning it off keeps each platform's saved choice; turning it on restores
  those saved choices.
- **YouTube Shorts** — hides Shorts shelves/cards, navigation entry points and
  Shorts player pages on `youtube.com` hosts.
- **Instagram Reels** — hides Reels cards/links, navigation entry points and
  Reels player pages on `instagram.com` hosts.
- **Facebook Reels** — hides Reels cards/links, navigation entry points and
  Reels player pages on `facebook.com` hosts.

Normal videos, posts, messaging and unrelated navigation are preserved. Each
platform runs separately so one platform fault does not disable the others.
Settings persist across browser restarts.

Verification status shown in the dashboard: **YouTube PARTIAL, Instagram
PARTIAL, Facebook PARTIAL**. Synthetic fixtures pass in real Edge for switches,
master semantics, dynamic content, single-page navigation, cleanup, isolation,
changed structures and restart persistence. Live service page structures were
not verified because normal public access is limited or requires login; no
login requirements were bypassed. Treat all three platforms as PARTIAL.

### 3.5 AI Protection

Build type and runtime state are separate:

- **Build type**: `model-backed` or `model-free`. The model-backed build
  bundles the NudeNet model and ONNX Runtime; the model-free build bundles
  neither.
- **Runtime state**: `Initializing`, `Ready`, `Partially available`,
  `Unavailable`, `Disabled`. Model files in a package do not prove inference is
  working; the runtime state reflects the live engine.

Capabilities are shown separately: Website filtering, URL keyword blocking,
Page-title and visible-text matching, Image scanning, Video poster scanning and
Video frame sampling.

Buttons: **Start / warm up local model** and **Refresh status**.

Performance information shown when available: model initialization outcome and
time, ONNX execution provider (`wasm`), average and maximum inference latency,
completed/failed inference counts, timeouts, queue failures and successful scan
rate. Runtime metrics describe the current offscreen engine session and reset
when that page closes; activity totals persist until reset.

Accuracy is marked **NOT MEASURED**. No precision, recall or accuracy
percentage is invented because no suitably licensed and documented labelled
evaluation is included.

The existing NudeNet model, thresholds and inference path are unchanged. All
analysis is local; images, video frames, page text and matched text are not
uploaded or retained for statistics.

### 3.6 Activity & Diagnostics

All counters are **scan attempts, not unique media items**. A shared image URL
is requested once per page load; each classification request is one attempt.

Counters and definitions:

- **Successfully scanned images** — image classification requests that returned
  a valid local verdict; poster images count as images.
- **Flagged images** — successful image scans whose verdict was explicit or
  suggestive.
- **Successfully captured and scanned video frames** — a frame captured from a
  video element and classified with a valid local verdict; one count per frame
  attempt.
- **Flagged video frames** — scanned frames whose verdict was explicit or
  suggestive.
- **Failed inference attempts** — requests that reached the AI path but did not
  return a valid verdict (for example engine error, invalid result, fetch/decode
  failure, busy queue or timeout). Never counted as clean.
- **Unavailable captures** — video sampling points where the browser could not
  provide frame pixels (for example a cross-origin video). Counted once per
  video per page load.
- **Items not scanned** — media elements seen on a page that were not sent to
  the model because AI image detection was unavailable or turned off. Counted
  once per element per page load. Never counted as clean.
- **Model-unavailable attempts** — classification requests received while the
  build or engine reported the model unavailable (for example a model-free
  build).

The dashboard also shows average inference latency (valid verdicts only) and
successful scan rate (valid scans divided by valid scans plus failed inference
attempts; this is not accuracy).

Buttons: **Reset activity** clears all counters and the legacy scan counters.
**Refresh** reloads counters. Counters persist across browser restarts until
reset.

Diagnostics: **Generate preview** and **Download diagnostic JSON** produce a
privacy-safe report containing counts, states, build type, capability flags,
Shorts choices, runtime metrics and error categories only. It contains no URLs,
domains, keywords, custom messages, page text, matched text, images or frames.

### 3.7 General Settings

Switches connected to the live extension settings and engine:

- **Protection master switch** — stops website rules, keyword checks, Shorts
  protection and AI image checks when off; keeps saved choices.
- **Adult content protection** — controls adult websites plus AI picture/video
  checks.
- **Force SafeSearch** on supported search engines.
- **Motivational quotes** on blocked pages.
- **Click to reveal soft (suggestive) content**.
- **Sensitivity** — Low, Medium, High (existing thresholds unchanged).
- **Block style** — Blur or Hide.

If the Long Sentence commitment is active, dashboard controls show a lock
notice and do not save changes. Settings locking, custom block message,
redirect URL, import/backup and other legacy controls remain on the legacy
settings page until their replacements pass acceptance.

## 4. Safe acceptance checks

Use harmless pages only. Do not use explicit material and do not bypass login
requirements.

1. Load the build in Edge and confirm the dashboard opens with all seven
   sections.
2. In **Website Blocking**, check normal sites load and a blocked test host is
   redirected/blocked.
3. In **Keyword Blocking**, add a harmless test keyword on a local test page.
4. In **Shorts & Reels**, toggle each platform and the master switch; verify the
   status column and saved choices. This is synthetic/local verification only
   until live services are tested.
5. In **AI Protection**, confirm build type and runtime state, wait for
   **Ready** on the model-backed build, and read the runtime table. Accuracy
   must show NOT MEASURED.
6. In **Activity & Diagnostics**, scan a harmless local image, confirm counters
   increase and failed/unavailable counters stay separate, reset activity, and
   generate the diagnostic preview to confirm no private values appear.
7. In **General Settings**, toggle the master switch and confirm site blocking
   changes in the engine; restore it.

## 5. Known limitations and status

- **Google Chrome: NOT TESTED.** Chrome is not installed on this machine. The
  build uses standard WebExtension APIs, but Chrome was not run.
- **Shorts/Reels: YouTube PARTIAL, Instagram PARTIAL, Facebook PARTIAL.**
  Synthetic Edge fixtures pass; live service structures and login-gated pages
  were not tested.
- **Model-backed dev build is local only.** `dist/pornguard-ai-v031-dev*` is a
  development artifact; do not publish it.
- **NudeNet licensing is unresolved.** Public redistribution of a package that
  contains the NudeNet model remains blocked pending written rights-holder
  clarification and qualified legal review. Do not submit to any store.
- **Model-free build**: website and keyword filtering work; AI image and video
  scanning are unavailable and reported explicitly. Pictures are never marked
  safe or scanned.
- **Cross-origin video capture may be unavailable**; it is counted under
  Unavailable captures and is not treated as clean. Video frame sampling and
  poster scanning are separate capabilities.
- **Activity counters are scan attempts, not unique media.** A page reload or
  repeated attempt can add counts.
- **Runtime performance metrics reset** when the offscreen engine page closes
  after idle time; persistent totals remain in Activity.
- **Accuracy, precision and recall are NOT MEASURED.** No labelled evaluation
  dataset is included.
- **Legacy settings remain** for lock settings, custom message, redirect URL,
  import/backup and some categories until replacements pass acceptance.
- **V031-dev naming** is only the local development artifact name; the manifest
  version stays `0.14.1` and V030 source/release is unchanged.

## 6. Test and acceptance evidence

- Unit/regression tests and Edge acceptance commands are listed in
  `PHASE_2C_2D_2E_FINAL_REPORT.md`.
- Dashboard screenshots are in `evidence/phase2d/`; final build verification
  screenshots are in `evidence/phase2e/`.
- V030 stays frozen at branch `v030-final-product-acceptance`, commit
  `fff48b1f150af2448918786a7c60b6b13894555c`.

## 7. V031 acceptance hardening additions

### 7.1 Commitment: Long Sentence and timer lock

The dashboard and the legacy settings page share one authorization rule for
changes that weaken protection:

- Protected settings: master protection switch, adult content protection,
  Shorts/Reels master switch, SafeSearch, and category switches.
- If **Long Sentence** is active, changing a protected setting requires typing
  the confirmation sentence `I choose to protect myself.` (case-sensitive).
- If a **timer lock** is active (`lockUntil` in the future), protected
  changes are refused until the timer expires. The dashboard shows a lock
  notice and does not save.
- The same rule applies on the legacy settings page, so the two surfaces
  cannot bypass each other.
- Trusted Exceptions (allowlist) changes and keyword changes also honour the
  lock and confirmation where applicable.

### 7.2 Keyword validation

- Maximum 120 characters per keyword.
- Maximum 200 keyword entries.
- Empty, over-long, or duplicate keywords show an inline error and are not
  saved. There is no silent truncation.
- Editing at the limit is allowed; adding beyond the limit is rejected with an
  inline message.
- Shared validation in `keywords.js` (`validateCustomKeywordText`,
  `validateCustomKeywordsList`) is used by both the dashboard and legacy
  settings.

### 7.3 Media memory disclosure

- The extension remembers verdicts for flagged media only, to avoid
  re-scanning the same image.
- Maximum 5,000 entries, retained for 30 days.
- Stored data: the media URL and verdict metadata (provider, model, scores,
  verdict, timestamp). Images and video frames are not stored.
- A **Clear media memory** control is available in the dashboard.
- Media memory is local to the browser profile (`chrome.storage.local`).

### 7.4 Legacy website export and import

- The legacy settings page can export blocked and allowed website lists.
- Export serializes hostname and scope: `=host` (exact), host (host plus
  subdomains), `!host` (disabled), `!=host` (disabled exact).
- Block and allow lists are exported separately.
- Import validates hostnames, rejects public suffixes, and reports invalid
  lines instead of silently dropping them.
- Round-trip preserves exact/subdomain scope and enabled/disabled state.

### 7.5 Credentialed fetch (network transparency)

- To scan images on authenticated pages, the extension fetches image bytes
  using `credentials: "include"`. This sends the origin's own cookies with the
  request to that origin. No PornGuard server receives the data.
- Remote blocklist updates are disabled (`REMOTE_UPDATES_ENABLED = false`).
- No telemetry or analytics endpoint is implemented.

### 7.6 Privacy and security documentation

- Privacy assessment: `V031_PRIVACY_ASSESSMENT.md`.
- Security assessment: `V031_SECURITY_ASSESSMENT.md`.
- Third-party notices: `extension/THIRD_PARTY_NOTICES.md` and
  `extension/third_party_licenses/`.
- Model provenance: `MODEL_PROVENANCE_AND_LICENSING.md`.

