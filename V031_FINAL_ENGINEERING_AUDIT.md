# PornGuard AI V031 — Final Engineering, Security, Privacy and Release-Readiness Audit

Date: 19 December 2026
Auditor role: independent read-only engineering audit
Audited baseline: branch `feature/user-dashboard-and-user-rules`, commit `afc621c6122d9d89a9f8eead7230f062ade69a62`
Build under audit: `dist/pornguard-ai-v031-dev.zip` and `dist/pornguard-ai-v031-dev/`
Status words used: **VERIFIED PASS**, **CONFIRMED ISSUE**, **PARTIAL**, **NOT TESTED**, **UNRESOLVED** (plus **NOT MEASURED** where required for accuracy).

## 1. Executive verdict

**Personal product acceptance: ACCEPT WITH CONDITIONS. Public release or store submission: NOT READY / BLOCKED.**

- The baseline is frozen and clean at `afc621c6122d9d89a9f8eead7230f062ade69a62`. There are no commits after it.
- The V031 development ZIP is byte-for-byte consistent with the unpacked folder and with the tracked `extension/` files. All 47 files, the manifest, the model hash and the ONNX Runtime hashes are valid.
- One clean, sequential `tools/run_validation.py` run completed with **overall exit code 0**. All 50 required checks passed with exit code 0.
- All detection stays local. The model and ONNX Runtime load from packaged `chrome-extension://` files. No telemetry, analytics or upload endpoint was found in the audited code paths.
- Technical AI performance is good on harmless fixtures: 3 of 3 fresh initializations succeeded; 108 valid inference attempts completed with 0 failed warm attempts; warm median 118.9 ms, P95 143.1 ms, maximum 173.6 ms.
- The build is **not** cleared for public redistribution. The NudeNet 320n weight licence and training-data rights remain **UNRESOLVED**. The packaged third-party notice pack is also incomplete for the bundled ONNX Runtime WASM files.
- Three non-blocking engineering/documentation findings need attention before relying on the product as a final release: (1) full URLs of flagged media are kept locally in `mediaMemory`, which is not clearly disclosed in the guide; (2) dashboard Long Sentence / lock enforcement is inconsistent with the legacy options page; (3) legacy options bulk export is broken for migrated website objects.
- Accuracy, precision and recall remain **NOT MEASURED**. YouTube Shorts, Instagram Reels and Facebook Reels remain **PARTIAL**. Chrome remains **NOT TESTED**.

No source code, model, threshold, blocking policy or V030 artifact was changed during this audit. The only added files are this audit report and audit evidence under `evidence/v031_audit/`. No contract commit was created.

## 2. Final branch and commit identity

| Item | Observed value | Classification |
|---|---|---|
| Branch | `feature/user-dashboard-and-user-rules` | VERIFIED PASS |
| HEAD | `afc621c6122d9d89a9f8eead7230f062ade69a62` | VERIFIED PASS |
| Commits after HEAD | 0 (`git rev-list --count afc621c..HEAD` = 0) | VERIFIED PASS |
| Baseline working tree | Clean before validation; no tracked source edit made during audit | VERIFIED PASS |
| Validation side-effect cleanup | Generated test reports/screenshots were archived then restored to HEAD; source files untouched | VERIFIED PASS |
| V030 branch `v030-final-product-acceptance` | `fff48b1f150af2448918786a7c60b6b13894555c` | VERIFIED PASS |
| V030 ZIP `dist/pornguard-ai-v030.zip` SHA-256 | `6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda` | VERIFIED PASS |
| Tag `v0.14.1` object | `cfe914774cfd17101e5109cf17cbb86f7da92d6` | VERIFIED PASS |
| Existing model hash | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | VERIFIED PASS |
| New audit deliverables after audit | `V031_FINAL_ENGINEERING_AUDIT.md` and `evidence/v031_audit/` are untracked; no tracked source changed | VERIFIED PASS (audit artifacts only) |

The earlier concurrent timing failure and validation-runner cleanliness failure were **not reproduced** in this clean sequential run.

## 3. ZIP integrity and manifest verification

Independent checks were made from the actual ZIP, not copied from the manifest.

| Check | Expected | Measured | Classification |
|---|---:|---:|---|
| ZIP size | 17,117,048 bytes | 17,117,048 bytes | VERIFIED PASS |
| ZIP SHA-256 | `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd` | Same | VERIFIED PASS |
| Packaged file count | 47 | 47 | VERIFIED PASS |
| ZIP CRC integrity (`ZipFile.testzip`) | None | None | VERIFIED PASS |
| Duplicate ZIP names | 0 | 0 | VERIFIED PASS |
| Sum of unpacked file sizes | 37,436,625 bytes | 37,436,625 bytes | VERIFIED PASS |
| Manifest `fileCount`/`zipBytes`/`zipSha256` | 47 / 17,117,048 / matching SHA | All match | VERIFIED PASS |
| Key-file hash entries in manifest | 14 | 14/14 match actual ZIP bytes | VERIFIED PASS |
| ZIP vs `dist/pornguard-ai-v031-dev/` | Identical | 47/47 identical, no missing file | VERIFIED PASS |
| ZIP vs tracked `extension/` | Identical | 47/47 identical, including `manifest.json` and `ai_config.js` | VERIFIED PASS |
| Model size | 12,150,158 bytes | 12,150,158 bytes | VERIFIED PASS |
| Model SHA-256 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | Same, read from ZIP entry `models/nudenet-320n.onnx` | VERIFIED PASS |
| `vendor/ort/ort.wasm.min.mjs` SHA-256 | `c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234` | Same | VERIFIED PASS |
| `vendor/ort/ort-wasm-simd-threaded.mjs` SHA-256 | `30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3` | Same | VERIFIED PASS |
| `vendor/ort/ort-wasm-simd-threaded.wasm` SHA-256 | `4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d` | Same | VERIFIED PASS |
| Third-party notices | Present | `THIRD_PARTY_NOTICES.md` present in ZIP (3,667 bytes) | VERIFIED PASS (presence); notice completeness CONFIRMED ISSUE (see Section 9) |

Key-file hashes were recalculated directly from ZIP entries and matched all 14 manifest entries:

`manifest.json`, `background.js`, `content.js`, `dashboard.html`, `dashboard.js`, `offscreen.js`, `activity.js`, `ai_status.js`, `shorts_settings.js`, `diagnostics.js`, `models/nudenet-320n.onnx`, and the three `vendor/ort/` files.

**Manifest correction:** None needed. The manifest accurately describes the delivered ZIP. One documentation wording issue remains: the user guide calls the manifest a “file list and key file checksums”, but it contains the file count plus 14 key-file hashes, not a full 47-file listing (CONFIRMED ISSUE, documentation, minor).

## 4. Clean sequential validation results

Method:

1. Verified clean tracked tree at `afc621c6122d9d89a9f8eead7230f062ade69a62`.
2. Checked no other Edge test or test Python process was running. Only the user's normal Edge browser was open.
3. Ran `python tools/run_validation.py` sequentially, with no source edits and no parallel Edge tests.
4. Captured full output to `evidence/v031_audit/final_validation.log` and exit code to `evidence/v031_audit/final_validation.exit.txt`.
5. Rechecked Git status. The runner updated tracked generated evidence/report files; these were copied to `evidence/v031_audit/` and restored to HEAD. No source file was modified.

**Overall runner exit code: 0. Final line: `All required checks passed`.**

| # | Suite | Result | Exit code |
|---:|---|---|---:|
| 01 | Bun `bun test` | PASS | 0 |
| 02 | Bun `tools/v020_backup_restore.mjs` | PASS | 0 |
| 03 | Bun `tools/v020_diagnostic_privacy.mjs` | PASS | 0 |
| 04 | Bun `tools/domains_keywords_test.mjs` | PASS | 0 |
| 05 | Bun `tools/rules_test.mjs` | PASS | 0 |
| 06 | Bun `tools/custom_keywords_test.mjs` | PASS | 0 |
| 07 | Bun `tools/backup_custom_keywords_test.mjs` | PASS | 0 |
| 08 | Bun `tools/keyword_consistency_test.mjs` | PASS | 0 |
| 09 | Bun `tools/content_test.mjs` | PASS | 0 |
| 10 | Bun `tools/diagnostics_build_type_test.mjs` | PASS | 0 |
| 11 | Bun `tools/shorts_settings_test.mjs` | PASS | 0 |
| 12 | Bun `tools/activity_ai_status_test.mjs` | PASS | 0 |
| 13 | Bun `tools/model_free_bg_test.mjs` | PASS | 0 |
| 14 | Bun `tools/policy_test.mjs` | PASS | 0 |
| 15 | Bun `tools/v022_mock_provider_test.mjs` | PASS | 0 |
| 16 | Bun `tools/v024_golden_parity_test.mjs` | PASS | 0 |
| 17 | Bun `tools/v024_evidence_test.mjs` | PASS | 0 |
| 18 | Bun `tools/v025_evidence_schema_test.mjs` | PASS | 0 |
| 19 | Bun `tools/v025_golden_parity_test.mjs` | PASS | 0 |
| 20 | Bun `tools/v025_provider_conformance_test.mjs` | PASS | 0 |
| 21 | Bun `tools/v025_multi_model_adapter_test.mjs` | PASS | 0 |
| 22 | Bun `tools/v025_pipeline_test.mjs` | PASS | 0 |
| 23 | Bun `tools/v025_cache_test.mjs` | PASS | 0 |
| 24 | Bun `tools/v025_security_test.mjs` | PASS | 0 |
| 25 | Bun `tools/v026_provider_factory_test.mjs` | PASS | 0 |
| 26 | Bun `tools/v026_provider_conformance_test.mjs` | PASS | 0 |
| 27 | Bun `tools/v026_adapter_gate_test.mjs` | PASS | 0 |
| 28 | Bun `tools/v026_cache_provider_change_test.mjs` | PASS | 0 |
| 29 | Bun `tools/v026_provider_lifecycle_test.mjs` | PASS | 0 |
| 30 | Bun `tools/v026_security_test.mjs` | PASS | 0 |
| 31 | Bun `tools/v027_timeout_recovery_test.mjs` | PASS | 0 |
| 32 | Bun `tools/v027_privacy_test.mjs` | PASS | 0 |
| 33 | Bun `tools/v028_page_text_test.mjs` | PASS | 0 |
| 34 | Python `tools/model_research/tests.py` | PASS | 0 |
| 35 | Python model-free build tests | PASS | 0 |
| 36 | Python build required-files tests | PASS | 0 |
| 37 | Python v026 build boundary tests | PASS | 0 |
| 38 | Browser `browser_status_test.py` | PASS | 0 |
| 39 | Browser `browser_content_test.py` | PASS | 0 |
| 40 | Browser `browser_lifecycle_test.py` | PASS | 0 |
| 41 | Browser `browser_smoke.py` | PASS | 0 |
| 42 | Browser `browser_model_free_test.py` | PASS | 0 |
| 43 | Browser `browser_provider_pipeline_test.py` | PASS | 0 |
| 44 | Browser `browser_timeout_recovery_test.py` | PASS | 0 |
| 45 | Browser `browser_real_nudenet_pipeline_test.py` | PASS | 0 |
| 46 | Browser `browser_page_text_test.py` | PASS | 0 |
| 47 | Browser `browser_fallback_test.py` | PASS | 0 |
| 48 | Browser `browser_keyword_acceptance_test.py` | PASS | 0 |
| 49 | Browser `browser_shorts_acceptance_test.py` | PASS | 0 |
| 50 | Browser `browser_ai_acceptance_test.py` | PASS | 0 |
| 51 | Browser `browser_website_acceptance_test.py` | PASS | 0 |
| — | SUMMARY | All required checks passed | **0** |

Counts printed by the browser suites: website 141/0, AI 100/0, shorts 56/0, keyword 22/0, content 16/0, model-free 20/0, status 18/0, fallback 9/0, lifecycle 22/0, page-text 14/0, timeout recovery 14/0, provider pipeline 32/0, real NudeNet pipeline 30/0, smoke passed. Full logs and reports are in `evidence/v031_audit/`.

## 5. Security and permissions review

### 5.1 Manifest permissions and scope

Source: packaged `manifest.json`.

| Declaration | Why it is required | Assessment |
|---|---|---|
| `storage` | Stores settings, site/keyword lists, activity counters, media verdict memory and rule status | Required; least privilege appropriate |
| `declarativeNetRequest` | Applies adult-domain static ruleset and dynamic allow/block/safe-search/keyword rules | Required for network blocking without a proxy |
| `alarms` | Wakes the worker every 12 hours to reapply rules and run the disabled remote-refresh path | Used for rule maintenance; low risk |
| `offscreen` | Hosts ONNX Runtime WASM inference outside the service worker | Required for model-backed build |
| Host permission `<all_urls>` | Required to inspect media/keywords on arbitrary pages and apply network rules to arbitrary sites | Broad by design; core capability, but high trust |
| Content script `<all_urls>`, `all_frames: true`, `document_idle` | Scans top and embedded frames for media, keywords and Shorts/Reels | Broad by design; core capability |
| Background service worker module | Rules, messaging, offscreen orchestration, media memory | Normal MV3 architecture |
| Offscreen document `offscreen.html` | Local model host | Correct for this build |
| Web-accessible resource `blocked.html` for `<all_urls>` | Used as block/redirect page | Works, but broad exposure; only a local extension page with text-only rendering; could be narrowed if DNR redirect tests allow |
| CSP `script-src 'self' 'wasm-unsafe-eval'; object-src 'self'` | Required by ONNX Runtime WebAssembly | Appropriate; no `unsafe-eval`, no remote script source, no inline script permission |
| Absent permissions | No `tabs`, `scripting`, `webRequest`, `cookies`, `history`, `bookmarks`, `downloads`, `identity`, `management` | VERIFIED PASS; no unnecessary sensitive permission declared |

`chrome.tabs.create` is used only for extension-internal pages (`options.html`, `dashboard.html`, `onboarding.html`) and does not require the `tabs` permission.

**Assessment:** Broad host/content access is inherent to a content blocker that scans all sites. No unnecessary browser API permission was found. `blocked.html` web exposure is a minor least-privilege observation, not a demonstrated exploit.

### 5.2 Input and rendering security

Inspected packaged files: `dashboard.js`, `dashboard.html`, `options.js`, `options.html`, `blocked.js`, `blocked.html`, `content.js`, `backup.js`, `rules.js`.

- No `innerHTML` with user data. The only `innerHTML` assignments are `tbody.innerHTML = ""` / `capBody.innerHTML = ""` to clear a table before appending DOM nodes with `createElement` and `textContent`.
- No `eval`, `new Function`, `document.write`, `srcdoc`, or `javascript:` sink was found in project code. The only dynamic-code engine is the permitted ONNX Runtime WASM path under CSP `wasm-unsafe-eval`.
- Custom keywords: rendered with `textContent` in `dashboard.js` (for example line 101). Matching is local normalization in `content.js` / `keywords.js`. No HTML or script execution path found.
- Website entries: normalized with `normalizeDomain`, rendered with `textContent` (`dashboard.js`, `options.js`); allowlist public suffixes rejected; maximum 200 entries in dashboard/options/backup.
- Custom block message: rendered with `textContent` in `blocked.js` line 55. HTML cannot execute.
- Blocked host display: parsed from URL and written with `textContent` in `blocked.js` line 43.
- Redirect URL: only accepted if it matches `^https?://[^\s]+$` in `options.js` lines 263–269 and again in `rules.js` `redirectTarget()` lines 165–169. Invalid values fall back to the packaged block page. No `javascript:` redirect accepted.
- Imported backup: `backup.js` `validateBackup()` restricts to approved keys, validates arrays, booleans, numbers, keyword objects (120-character limit, 200-entry limit), domain normalization, public-suffix rejection for allowlist, 200-entry website cap, known Shorts platform IDs with boolean values. File size capped at 1 MiB in `options.js`. Invalid backup returns errors and does not apply.
- Activity/diagnostic render: `dashboard.js` builds rows with `createElement`/`textContent`; diagnostic preview uses `pre.textContent`.
- **CONFIRMED ISSUE (low, input consistency):** Dashboard keyword add/edit (`dashboard.js` `kwAdd` handler and edit `prompt`) does not enforce the 120-character / 200-entry limits that `backup.js` enforces. A local user can store oversized keyword arrays through the dashboard. This is local self-input only, not remote injection; no XSS or privilege escalation was found.
- **CONFIRMED ISSUE (low, functional):** Legacy `options.js` bulk export uses `entries.join("\n")` on `settings.customBlock` / `allowList`. After settings migration those arrays contain objects, so the exported file can contain `[object Object]` lines. Dashboard export maps hostnames correctly. This is a legacy UI bug, not a security defect.

## 6. Privacy and network-activity review

### 6.1 Outbound network requests initiated by the extension

Search covered project code for `fetch(`, `XMLHttpRequest`, `WebSocket`, `sendBeacon`, `EventSource`, remote URLs and manifest host access. Vendor ORT internals were inspected for configured paths.

| Source file / function | Destination | Purpose | User information or browsing content transmitted? |
|---|---|---|---|
| `background.js` `readLines()`, `bigListCount()`, `readCategories()` (lines 180, 194, 218) | `chrome.runtime.getURL(...)` | Load packaged blocklist, count metadata, categories | No external destination; local packaged files only |
| `background.js` `classifyUrl()` line 542 | The page's image/poster URL, via `fetch(url, { credentials: "include" })` | Fetch image bytes for local AI classification | Sends an HTTP request to the original media host, including cookies available to the extension (`credentials: include`). Bytes go to local offscreen, never to a third party. This is an extension-initiated credentialed request to a URL selected by page content. |
| `background.js` `classifyDataUrl()` line 603 | `data:` URL | Decode local image/video frame data URL | Local in-memory only |
| `model_nudenet.js` `load()` lines 47–48 | `chrome.runtime.getURL(modelFile)` | Load packaged `models/nudenet-320n.onnx` | Local packaged file only |
| `model_nudenet.js` / ORT configuration line 22 | `chrome.runtime.getURL("vendor/ort/")` | WASM runtime load | Local packaged files only; no CDN URL is configured |
| `background.js` remote blocklist constants/functions lines 36–43, 225–246 | None (`REMOTE_BLOCKLIST_URL=""`, `REMOTE_UPDATES_ENABLED=false`, `remoteSourceUrl()` returns `""`) | Remote updates are disabled pending authentication | **No remote request is made**; stored URLs are ignored |
| `background.js` DNR rules `/ rules.js` `redirectTarget()` | User-configured `redirectUrl` if set, otherwise packaged `blocked.html?u=\0` | Block page redirect | If the user sets a custom redirect URL, the browser navigates to that user-selected URL. Default does not contact an external service. |
| `dashboard.js`, `options.js`, `popup.js`, `background.js` | `chrome.runtime.getURL("options.html" / "dashboard.html" / "onboarding.html")` | Open extension UI tabs | Local extension pages only |

No telemetry, analytics, advertising SDK, remote logging, `WebSocket`, `EventSource` or `sendBeacon` path was found. Model and runtime are loaded from packaged local files.

**Network evidence limitation (PARTIAL):** These conclusions are from complete code-path inspection, manifest inspection, and existing local-fixture Edge tests that run with local/127.0.0.1 resources and data URLs. No packet capture was taken in this audit. A runtime packet capture is recommended if a future public release requires network proof beyond code review.

**Privacy observation on `fetch(url, { credentials: "include" })`:** A malicious page can put arbitrary URLs in image elements and cause the privileged extension worker to request them with credentials. Response bytes are not returned to the page; they are sent only to local inference and are not printed or stored. This is a capability risk worth reviewing before public distribution, but no exfiltration path was found in the audited code.

### 6.2 What is stored locally

`chrome.storage.local` keys identified:

| Key | Contents | Sensitive data present? |
|---|---|---|
| `settings` | Protection switches, sensitivity, category flags, custom keywords, website block/allow lists, custom block message, redirect URL, Shorts platform choices, lock fields, partner email field | Yes: user configuration; local only. Exported only by explicit backup export. |
| `activity` | Numeric counters, latency totals, timestamps, unit label | Numbers/timestamps only. No URLs, text, keywords, images or frames. |
| `stats` | Legacy numeric scanned/blocked counters | Numbers only. |
| `mediaMemory` | Map of flagged media URLs to model/provider/version, scores, verdict, timestamp | **Yes: full media URLs of flagged images/videos**, up to 5,000 entries, valid for 30 days (`background.js` lines 28, 31, 404–448). Not transmitted externally; local extension storage only. |
| `aiMode`, rule counts/status/error | Build/provider mode, rule mode/count, rule error summary | No page data; rule error text is browser/rule text, local only. |
| `remoteBlocklist`, `remoteStatus` | Empty/disabled status | No remote list because updates are disabled. |

**CONFIRMED ISSUE (privacy transparency / retention, medium):** Full URLs of flagged images and videos are persisted in `chrome.storage.local` under `mediaMemory` for up to 30 days (maximum 5,000), to support instant re-blurring. The activity counters and diagnostic export do not include these URLs, and the popup provides “Clear media memory” (`background.js` `forgetMemory`, `popup.js`). However, the user guide’s “All analysis is local; images, video frames, page text and matched text are not uploaded or retained for statistics” can be read as saying no URLs are retained at all. The guide should explicitly disclose flagged-media URL memory and the Clear media memory control. This is not an external transmission finding.

Also, DNR block-page redirects use `blocked.html?u=<matched URL>` (`rules.js` `mainFrameAction`); the query contains the blocked URL in the local extension navigation/history entry. `blocked.js` displays only the hostname. Recommended follow-up: consider a shorter/hashed parameter or document this local URL exposure.

### 6.3 Page text, matched phrases, images and frames

- Page text and title are read in `content.js` only in memory for local keyword matching (`applyVisibleKeywordBlocks`, `enforceUrlKeywords`, `enforceTitleKeywords`). No page text or matched phrase is sent to the worker or stored; activity messages contain only event name and count (`sendActivityEvent`).
- Custom keyword lists are stored locally as settings. No matched text is logged or included in diagnostics.
- Image bytes are fetched/decoded in memory and sent as base64 over local extension messaging to the local offscreen page. Not persisted to disk; `mediaMemory` stores only URL/verdict metadata for flagged media.
- Video frames are captured in memory to JPEG data URLs (`content.js` `captureFrame`) and sent over local extension messaging. Not persisted; cross-origin taint returns null and is counted separately as unavailable capture.
- Activity storage contains numeric counts/timestamps only; diagnostic export includes counts, booleans, states, capability flags and runtime numbers only (`diagnostics.js`). Tests in the validation suite confirm sentinel keywords/domains/messages/URLs do not appear in diagnostics.
- Backup/export/restore is user-initiated local file download/upload. It contains approved settings including lists, keywords and custom message; no image bytes, frames, activity or media memory. Restore is validated and rejects unknown keys.

## 7. AI reliability measurements

### 7.1 Environment and method

- OS: Microsoft Windows 11 Home Single Language, version 10.0.26300, x64.
- CPU: 12th Gen Intel Core i5-12450H, 8 cores / 12 logical processors.
- RAM: 16,176 MB.
- Browser: Microsoft Edge 159.0.4402.55, headless, fresh temporary profile and fresh Edge process per run.
- Package: `dist/pornguard-ai-v031-dev/` copied to a fresh temporary directory per run; unmodified packaged model, ONNX Runtime and code.
- Model: `models/nudenet-320n.onnx`, SHA-256 `c15d8273...0f0f`, WASM execution provider, 1 thread.
- Fixtures: harmless synthetic JPEGs generated by `browser_smoke.synthetic_jpeg()` at sizes 640×480, 320×240, 1280×720, 300×500, 512×512, 1024×768, 200×150, 800×600, rotated across calls.
- Timing: provider latency is `r.ms` inside `model_nudenet.js` around decode + 320×320 preprocess + ONNX WASM run; wall latency is measured around `chrome.runtime.sendMessage({type:"classifyData"})` in the extension probe page.
- No misleading cache effect: fresh process/model per run; no result cache for data URLs; first inference after load reported separately; warm calls rotate fixture sizes. P95 is nearest-rank.
- This is technical reliability only. All fixtures are benign; **accuracy, precision, recall remain NOT MEASURED.**

### 7.2 Repeatable performance evaluation (3 fresh runs × 35 warm attempts)

Raw result: `evidence/v031_audit/ai_performance_evaluation.json`; console log: `evidence/v031_audit/ai_performance_console.log`.

The wrapper printed and verified the packaged model SHA-256 before testing and confirmed it was unchanged after testing. One Edge session ran at a time; all sessions used fresh temporary profiles and the exact packaged folder.

Per-run results:

| Run | Model load (ms) | Cold-to-ready wall (ms) | First inference (ms) | Warm attempts | Failed | Warm average (ms) | Warm median (ms) | Warm P95 (ms) | Warm max (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 429 | 461.6 | 191.7 | 35 | 0 | 110.2 | 111.0 | 133.6 | 143.1 |
| 2 | 391 | 437.0 | 192.8 | 35 | 0 | 126.0 | 126.2 | 162.0 | 173.6 |
| 3 | 409 | 437.4 | 195.1 | 35 | 0 | 117.7 | 119.3 | 126.9 | 129.5 |

Overall result:

| Metric | Result |
|---|---:|
| Model initializations | 3 success, 0 failure |
| Provider/model load time (warmUp, offscreen) | avg 409.7 ms; median 409 ms; min 391 ms; max 429 ms |
| Cold-to-ready wall time (including offscreen start/message) | avg 445.3 ms; median 437.4 ms; min 437.0 ms; max 461.6 ms |
| First inference after load (provider) | avg 193.2 ms; median 192.8 ms; max 195.1 ms |
| Warm valid inference attempts | **105 / 105** in 3 × 35 |
| Warm failed inference attempts | **0** |
| Warm provider latency | avg **118.0 ms**; median **118.9 ms**; P95 **143.1 ms**; max **173.6 ms**; min 88.4 ms |
| Warm wall latency | avg 123.3 ms; median 123.8 ms; P95 151.4 ms; max 178.6 ms |
| Total valid inference attempts including first | **108** |
| Successful inference rate | **100%** (105 valid / (105 valid + 0 failed warm attempts); this is reliability, not accuracy) |
| Output stability | Stable across all 3 runs; 0 errors; outputs all `safe` on benign fixtures |
| Timeouts / queue failures in this measurement | 0 / 0 |

The wrapper verified the packaged model SHA-256 before and after the run; both values were `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`. A second independent repeat (script `browser_real_nudenet_bench.py` against the same package, 3 runs × 35 warm) produced consistent results: warm median 114.5 ms, P95 145.0 ms, max 168.6 ms, 0 warm errors, stable outputs, offscreen JS heap about 5.2 MB, Edge process-tree working set about 1,009–1,017 MB. File: `evidence/v031_audit/ai_benchmark_report_3x35.json`.

### 7.3 Queue, failure recovery, initialization failure and lifecycle

- **Actual packaged-model probe** (`evidence/v031_audit/ai_runtime_probe.json`):
  - Warm-up succeeded in 393 ms.
  - Corrupt image attempt returned `error: ai-failed`, reason `The source image could not be decoded.` It was counted as failed inference, not safe/scanned. The next valid image succeeded (`safe`, 170.3 ms): recovery after failed inference **VERIFIED PASS**.
  - Bounded concurrent sequence of 12 valid requests: **9 valid safe responses, 3 busy responses, 0 other errors, 0 timeouts**, 1,248 ms total wall time. Busy responses were counted separately as failed inference and `queueFailures: 3`; no busy response became a verdict, and no timeout occurred.
  - Protection disable: classification was skipped (`verdict: "safe", skipped: true`) and not counted as scanned. Re-enable: next classification returned a valid local `safe` verdict (134.3 ms). Status returned ready with `wasm`; runtime counters showed 11 completed, 1 failed, 3 queue failures, 0 timeouts; activity showed 11 images scanned, 4 failed attempts (1 corrupt + 3 busy), 0 timeouts. **Protection disable/enable lifecycle VERIFIED PASS.**
- **Existing browser provider-pipeline suite (32 passed / 0 failed):** injected test provider verifies malformed/no-evidence/bad-verdict/bad-score/throw/timeout responses are rejected, queue saturation returns `busy`, pending disposal rejects stale output, offscreen reopens and becomes ready again, failed initialization returns error (never safe), and recovery succeeds after restoring the provider. **VERIFIED PASS** for orchestration paths (uses a test provider, not real model weights).
- **Existing timeout-recovery suite (14 passed / 0 failed):** hung inference returns `inference-timeout` at the production 10-second deadline, stalled-provider refusal is fast, closing offscreen recovers, late result is ignored and cached nothing, and a fresh provider instance is loaded after retirement. **VERIFIED PASS**.
- **Existing lifecycle suite (22 passed / 0 failed):** includes extension reload memory preservation, disable extension removes active targets/rules/AI, re-enable restores rules and AI, and missing model keeps site rules active with red popup warning and accurate explanation. **VERIFIED PASS** for missing/failed model behavior in that harness.

**Accuracy:** **NOT MEASURED**. No positive/labelled dataset was used; all technical results are harmless synthetic images. Performance must not be presented as detection accuracy.

## 8. Shorts/Reels status and live-service limits

Statuses remain exactly as required:

- YouTube Shorts: **PARTIAL**
- Instagram Reels: **PARTIAL**
- Facebook Reels: **PARTIAL**

### Synthetic DOM fixture verification versus live-service verification

- **Synthetic DOM fixtures (proven, 56/56 real-Edge checks):** browser loads harmless local HTTPS pages that imitate relevant DOM shapes and routes. This proves selector/route logic, switch behavior, cleanup, persistence and isolation in Edge under test-controlled markup.
- **Live service verification (not done):** real current DOM, class names, account/region variations, consent/login gates, lazy/virtualized feeds, service A/B markup and future service changes were not tested. No login was bypassed and no account credentials were requested.
- Synthetic pass does not prove current live YouTube/Instagram/Facebook compatibility. All three remain PARTIAL until live observations are recorded.

Platform-specific components and tested behaviors:

- **YouTube:** hosts `youtube.com`; entry selectors `ytd-reel-shelf-renderer`, `ytm-reel-shelf-renderer`, `/shorts/` links, `[aria-label="Shorts"]`; card selectors include `ytd-rich-item-renderer`, `ytd-video-renderer`, etc.; route regex `/^\/shorts(\/|$)/`; player selectors include `ytd-shorts`, `ytd-reel-video-renderer`, `#shorts-container`, `main video`. Tests: shelf, card, nav, dynamic card, ordinary cards preserved, nested link not reprocessed, repeated sweeps, `/shorts/` notice/player hidden, ordinary watch cleanup.
- **Instagram:** host `instagram.com`; `/reel/`, `/reels/` links and Reels aria labels; card selector `article, div[role='listitem']`; route regex `/^\/reels?(\/|$)/`; player selectors include main/article videos. Tests: Reel card, nav, dynamic card, ordinary post/video/nav preserved, marker, `/reels/` player hidden, notice, nav kept.
- **Facebook:** host `facebook.com`; `/reel/`, `/reels/` links and Reel/Reels aria labels; card selector `div[role='article'], article`; route regex `/^\/reels?(\/|watch\/reel)(\/|$)/`; player selectors include main/role-main/article videos. Tests: Reel card, nav, dynamic card, ordinary post/video/nav preserved, marker, `/reel/` player hidden, notice.
- **Common synthetic checks:** changed/unknown structure not hidden or broken; per-platform switch cleans only that platform; isolation; master off keeps saved choices and master on restores; global protection off/on cleanup; settings persist across browser restart.

### Concise safe live-user verification checklist

Use a normal logged-in or logged-out Edge profile, harmless pages only, no login bypass, no credentials shared:

1. Open each platform normally and note current Shorts/Reels shelf, tab, card or nav entry points.
2. Toggle each platform switch off then on; confirm the target entry points hide only when active.
3. Open a normal short-form route; confirm the player is hidden and the notice appears.
4. Navigate away to an ordinary video/post/home page; confirm normal content returns and stale marks/notice disappear.
5. Repeat with the master switch off/on; confirm saved platform choices return.
6. Reload and restart Edge; confirm saved choices persist.
7. Record account/region/date and observed behavior as a live observation. Keep status PARTIAL until enough live evidence exists.

## 9. Model and dependency licensing provenance

### 9.1 Bundled NudeNet model

- File: `models/nudenet-320n.onnx`; size 12,150,158 bytes; SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- Provenance: pinned in `build.py` line 43 to `https://github.com/notAI-tech/NudeNet/releases/download/v3.4-weights/320n.onnx`. Existing project evidence verifies exact hash match to the GitHub release asset `v3.4-weights/320n.onnx`, upstream branch `v3` file `nudenet/320n.onnx`, and PyPI `nudenet 3.4.2` wheel bundled `320n.onnx`.
- ONNX metadata read directly from packaged file: `author: Ultralytics`, `description: Ultralytics best model trained on data.yml`, `version: 8.2.46`, `date: 2024-06-29`, `license: AGPL-3.0 License (https://ultralytics.com/license)`, producer `pytorch 2.3.1`, opset 17, 18 labels including NudeNet body-part classes.
- Upstream NudeNet README says 320n is based on Ultralytics YOLOv8n. Upstream repository `LICENSE` is AGPL-3.0. The PyPI wheel `dist-info/LICENSE` is AGPL-3.0 (per project evidence), while PyPI metadata/classifiers and `setup.py` say MIT. Maintainer comment in issue #177 says YOLOv8 requires AGPL and the PyPI MIT label came from the older RetinaNet model. Open clarification issues #198, #200 and #204 remain without a maintainer resolution as recorded in project evidence (checked to 16 Dec 2026); public web search on 19 Dec 2026 showed issue #198 and #200 open.
- **Model-weight licence coverage:** NOT explicitly clear/confirmed for redistribution. The MIT metadata cannot be assumed to cover `320n.onnx`; repository/wheel/model metadata point to AGPL-3.0 and possible Ultralytics terms. Training-data provenance is not documented publicly.
- **Redistribution permission:** **UNRESOLVED**. Current extension source is AGPL-3.0, consistent with repository metadata, but additional written rights-holder clarification and qualified legal review are needed before any public redistribution of a package containing this model. This local development build is for the owner's personal testing only. Do not submit it to an extension store or publish it.
- **Classification:** NudeNet model-weight licence and redistribution: **UNRESOLVED**.

### 9.2 ONNX Runtime Web

- Exact version: **ONNX Runtime Web 1.31.1** (`build.py` `ORT_VERSION = "1.31.1"`, downloaded from jsDelivr `onnxruntime-web@1.31.1`; package has no separate version text but hashes match the stock 1.31.1 npm files).
- Packaged files and hashes match the manifest and an upstream maintainer reply in microsoft/onnxruntime discussion #34552 (12 Dec 2026) for stock 1.31.1 assets:
  - `ort.wasm.min.mjs` — MIT; bundled 38 modules are Microsoft `onnxruntime-web`/`onnxruntime-common` code.
  - `ort-wasm-simd-threaded.mjs` — generated by Emscripten 4.0.23; needs Emscripten LICENSE in addition to ORT MIT.
  - `ort-wasm-simd-threaded.wasm` — needs ORT ThirdPartyNotices plus musl COPYRIGHT, ONNX 1.22.0 NOTICE, and other dependency/file notices identified in the upstream reply (for example protobuf utf8_range and re2 Lucent notice); Eigen is MPL-2.0 requiring source location.
- Runtime licence: MIT (npm metadata and project source). Dependencies include permissive MIT/BSD/Apache/MPL notices; the `guid-typescript` dependency is not in these WASM files per the upstream reply.
- **CONFIRMED ISSUE (third-party notice completeness):** `THIRD_PARTY_NOTICES.md` states only “ONNX Runtime Web — Source … Licence: MIT — Included as vendor/ort/*”. It does not include the ORT MIT licence text, ORT ThirdPartyNotices, Emscripten license, musl copyright, ONNX NOTICE, or other required binary notices. The ZIP also contains no `LICENSE` file or PSL MPL-2.0 text, and the PSL notice points to `vendor/public_suffix_list/` in the source repository rather than packaging the text. This does not block the owner's local personal test use, but it must be corrected before public distribution. No code change is required to fix the notice pack.

### 9.3 Other third-party material

- Project source code: GNU AGPL-3.0 (`LICENSE` in repository, not inside ZIP).
- Public Suffix List snapshot: MPL-2.0; snapshot commit/hash recorded in `THIRD_PARTY_NOTICES.md`; source repo has `vendor/public_suffix_list/LICENSE`, not packaged.
- Adult domain lists: `rules/adult.json` from StevenBlack/hosts porn-only (MIT project/upstream credits) and oisd nsfw (GPL-3.0); `blocklist.txt` project-written AGPL-3.0. Notices in `THIRD_PARTY_NOTICES.md` mention credits; licensing duties for distribution need the same notice-pack review.
- Model-free build notices: `build.py` `DEV_NOTICES` correctly says the model-free copy contains no NudeNet weights and no ONNX Runtime files; `cmd_dev` removes `models`, `vendor`, `engine.js`, `model_nudenet.js` and sets provider `none`. **VERIFIED PASS** for content accuracy of the model-free notice, except it references “full package notice” license text that is itself incomplete in the ZIP.

## 10. Dashboard and user-guide discrepancies

### Functional dashboard controls (packaged `dashboard.html` / `dashboard.js`)

- **Overview:** live protection status, build/runtime state, site rule mode/counts, keyword count, Shorts status, activity summary, Refresh.
- **Website Blocking:** blocked websites and Trusted Exceptions, exact/subdomain scope, enable/disable, edit/delete, search/filter, bulk import preview/apply, export, conflicts warnings, 200-entry cap.
- **Keyword Blocking:** add, edit, delete, enable/disable keywords; exact phrase/any word; URL/title/visible-text scopes.
- **Shorts & Reels:** master switch plus independent YouTube, Instagram, Facebook switches; saved vs active state; verification labels; master-off keeps choices.
- **AI Protection:** build type, runtime state, warm-up/refresh, six capabilities, runtime metrics (initialization outcome/time, provider, completed/failed, average/max latency, timeouts, queue failures), activity-derived successful scan rate and average scan latency, accuracy NOT MEASURED.
- **Activity & Diagnostics:** eight counters with definitions, unit note (scan attempts), average latency, successful scan rate, reset, refresh, privacy-safe diagnostic preview/download.
- **General Settings:** protection master, adult content, SafeSearch, quotes, reveal suggestive, sensitivity, block style; serialized saves; legacy options link.
- **Legacy options page remains for:** commitment/Long Sentence and timer lock management, custom block message, redirect URL, backup/restore, categories, legacy list/keyword/diagnostic UI, and other older controls. Guide documents this.

### Capabilities and limitations documented

- Shorts/Reels labels PARTIAL; synthetic Edge fixtures pass; live services not verified.
- AI accuracy NOT MEASURED; technical latency/scan-rate definitions are attempts, not unique media and not accuracy.
- Model-free build: site/keyword filtering only; AI unavailable; pictures never marked safe/scanned.
- Video sampling: every 2.5 s, at most 20 frames per video element; cross-origin frames may taint canvas and become unavailable captures, not clean results.
- Trusted Exceptions: bypass website rules, keyword checks and supported media scanning for that host and selected subdomains; DNR allow rule precedence and `siteAllowed()` clear/return behavior match the warning. This is intentional bypass behavior and is documented.
- Activity counters: scan attempts, not unique items; retries/reloads can add counts; failed/unavailable items never count as clean; persistent counters until reset.
- Runtime metrics reset when offscreen page closes after 5 quiet minutes; Activity persists.

### Discrepancies found

1. **CONFIRMED ISSUE (medium, commitment/lock behavior + documentation):** The guide says “If the Long Sentence commitment is active, dashboard controls show a lock notice and do not save changes.” In packaged code, `dashboard.js` `renderSettings()` computes `locked = isLocked(s)`, which only checks `Number(settings.lockUntil) > Date.now()`, and `doSaveGeneral()` only checks `isLocked(current)`. It does not check `longSentence` and never requires the confirmation sentence. General Settings controls are disabled only for the timer lock. Shorts master/platform switches, website add/edit/toggle, and keyword add/edit/delete in the dashboard do not check either timer lock or Long Sentence. Legacy `options.js` uses `allowChange(true)` and asks for the confirmation sentence for protected switches when `longSentence` is true. This is a self-commitment guard inconsistency, not a remote security boundary; it makes the guide claim inaccurate and weakens the commitment feature in the dashboard. Smallest isolated fix (requires approval, not done): apply a shared commitment guard (`isLocked` or `longSentence` confirmation) to protected dashboard writes (protection/adult/SafeSearch/Shorts/categories at minimum) and align the guide wording.
2. **CONFIRMED ISSUE (medium, privacy documentation):** `mediaMemory` stores full flagged media URLs up to 5,000 entries / 30 days; the guide does not describe this local URL retention or explain “Clear media memory” in its privacy section. Activity/diagnostic claims remain true; update documentation and consider retention limits.
3. **CONFIRMED ISSUE (low, legacy options):** `options.js` bulk export uses `entries.join("\n")` on object-based website lists and can export `[object Object]`; dashboard export is correct.
4. **CONFIRMED ISSUE (low, input consistency):** Dashboard keyword add/edit lacks the 120-character/200-entry caps enforced by backup validation.
5. **CONFIRMED ISSUE (low, documentation):** User guide calls `final_dev_build_manifest.json` a “file list and key file checksums”; it has a file count and 14 key-file hashes, not a full 47-file list. The manifest itself is accurate.
6. **CONFIRMED ISSUE (third-party notice completeness):** See Section 9.2; not merely a documentation wording issue for public distribution.

No documentation claims complete live Shorts/Reels support or measured AI accuracy. Model-backed and model-free notices accurately state whether model/ORT files are included.

## 11. Prioritized risks

| Priority | Finding | Classification | Recommendation |
|---|---|---|---|
| P1 — release blocker | NudeNet 320n weight licence/training-data rights unresolved; PyPI MIT conflicts with repo/wheel/model AGPL metadata | **UNRESOLVED** | Keep personal-only; obtain written rights-holder clarification and legal review before any public package/store release |
| P1 — release blocker | Third-party notice pack incomplete for ORT WASM and PSL/AGPL texts; no LICENSE/notice texts in ZIP | **CONFIRMED ISSUE** | Add complete ORT MIT + ThirdPartyNotices, Emscripten 4.0.23 license, musl COPYRIGHT, ONNX NOTICE, dependency notices, project AGPL LICENSE, PSL MPL-2.0 text before public distribution. No source logic change needed. |
| P2 — privacy transparency | Flagged media full URLs retained locally in `mediaMemory` (up to 5,000 / 30 days); `?u=` local block URL query | **CONFIRMED ISSUE** | Disclose clearly in guide/dashboard; point to popup “Clear media memory”; consider shorter retention and URL minimization after approval. No external transmission found. |
| P2 — product behavior | Dashboard bypasses Long Sentence confirmation/timer guard for several controls; guide overstates lock enforcement | **CONFIRMED ISSUE** | Isolated dashboard guard fix + docs alignment after approval. Legacy options still enforces until then. |
| P2 — external request capability | Background `classifyUrl` fetches page media URL with `credentials: "include"` | **CONFIRMED ISSUE (capability risk, no exfiltration found)** | Review whether credentialed fetch is needed or can be restricted; document that only original media hosts are contacted. |
| P3 — legacy UI defect | Legacy options bulk website export can output `[object Object]` after migration | **CONFIRMED ISSUE** | Small mapping fix in `options.js` after approval; dashboard export works |
| P3 — validation consistency | Dashboard keyword add/edit has no 120-char / 200-entry cap | **CONFIRMED ISSUE** | Align dashboard limits with backup validation after approval |
| P3 — least privilege | `blocked.html` exposed to all URLs via web-accessible resources; `<all_urls>` broad | **PARTIAL** | Core host access accepted; review narrowing `blocked.html` exposure before release |
| — | Chrome behavior | **NOT TESTED** | Chrome is not installed; test before claiming Chrome support |
| — | Live YouTube Shorts / Instagram Reels / Facebook Reels | **PARTIAL** | Use safe live checklist; keep PARTIAL until documented live observations |
| — | AI detection accuracy, precision, recall, false positives on real photos | **NOT MEASURED** | Requires licensed, labelled evaluation set; do not report accuracy from benign technical runs |
| — | Packet-level network capture | **PARTIAL** | Code-path inspection and local-fixture tests only; run packet capture for future public release |

No CONFIRMED ISSUE was found in ZIP integrity, baseline immutability, model/runtime hashes, XSS/HTML injection sinks, backup schema enforcement, activity-counter privacy or local-only inference behavior.

## 12. Final recommended acceptance status

- **Baseline and reproducible build integrity: VERIFIED PASS.**
- **Sequential validation (50 checks, runner exit 0): VERIFIED PASS.**
- **Local-only AI runtime and technical reliability: VERIFIED PASS** for the measured environment and fixtures. Accuracy: **NOT MEASURED**.
- **Model-backed V031 development build for personal product acceptance: ACCEPT WITH CONDITIONS.** It is technically coherent, reproducible, local-only and performs reliably in Edge. Before you rely on commitment/lock enforcement, note the dashboard discrepancy; before public distribution, resolve the NudeNet licence and complete the third-party notice pack.
- **Public release / extension store submission: NOT AUTHORIZED / BLOCKED.** NudeNet redistribution is **UNRESOLVED**; third-party notices are incomplete; live Shorts/Reels are PARTIAL; Chrome is NOT TESTED; accuracy is NOT MEASURED.

No source fix was applied. If the Long Sentence dashboard discrepancy is considered blocking for your acceptance, the smallest isolated follow-up is a dashboard-only guard for protected writes plus guide wording; request approval before changing any implementation file.

## Audit deliverables

- `V031_FINAL_ENGINEERING_AUDIT.md` (this file)
- `evidence/v031_audit/final_validation.log` — complete sequential validation output (50 suites, all exit 0)
- `evidence/v031_audit/final_validation.exit.txt` — runner exit code `0`
- `evidence/v031_audit/reports/` — generated browser report JSON files from the final run
- `evidence/v031_audit/screenshots/` — browser screenshots produced during the final run
- `evidence/v031_audit/ai_performance_evaluation.json` — pooled 3 × 35 AI reliability measurement
- `evidence/v031_audit/ai_benchmark_report_3x35.json` — independent second 3 × 35 benchmark
- `evidence/v031_audit/ai_runtime_probe.json` — actual packaged-model failure, queue and enable/disable probe
- Existing `PHASE_2C_2D_2E_USER_GUIDE.md`
- Existing packaged `THIRD_PARTY_NOTICES.md` (`dist/pornguard-ai-v031-dev/THIRD_PARTY_NOTICES.md`)
- Final ZIP SHA-256: `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd`

External sources checked for licensing evidence on 19 December 2026:

- PyPI NudeNet project/3.4.2 metadata: https://pypi.org/project/nudenet and https://pypi.org/pypi/nudenet/3.4.2/json
- NudeNet issues #177, #198, #200: https://github.com/notAI-tech/NudeNet/issues/177, /198, /200
- ONNX Runtime Web 1.31.1 npm/license: https://www.npmjs.com/package/onnxruntime-web/v/1.31.1
- ONNX Runtime redistribution notices discussion #34552 (maintainer reply 12 Dec 2026): https://github.com/microsoft/onnxruntime/discussions/34552
