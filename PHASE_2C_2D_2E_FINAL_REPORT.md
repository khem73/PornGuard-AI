# PornGuard AI — Phases 2C, 2D, 2E Final Report

Date: 19 December 2026
Branch: `feature/user-dashboard-and-user-rules`
Baseline before this work: `3136f4f16c9da5e186e7242e8c5acb483de368cf`

## 1. Summary and status

| Area | Status | Notes |
|---|---|---|
| Phase 2C independent Shorts/Reels controls | PASS (implementation and synthetic Edge fixtures) | YouTube PARTIAL, Instagram PARTIAL, Facebook PARTIAL; live service structures not tested |
| Phase 2C browser acceptance | PASS | 56/56 checks in real Edge over local HTTPS fixtures |
| Phase 2D local AI Protection dashboard | PASS | 100/100 checks in real Edge (model-free and model-backed) |
| Phase 2D unit diagnostics/status/activity | PASS | 73/73 checks |
| Phase 2E full regression | PASS* | all unit tests and real-Edge suites pass; see runner note below |
| Final local development build (model-backed) | PASS | 31/31 build/install checks; real Edge loaded the actual `dist/pornguard-ai-v031-dev` folder |
| Final build ZIP SHA-256 | PASS | `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd` |
| Microsoft Edge | PASS | Edge 159.0.4402.55 used for all browser tests |
| Google Chrome | NOT TESTED | Chrome is not installed on this machine |
| Public store release | NOT DONE / BLOCKED | Not requested; NudeNet licensing unresolved |
| V030 source/release | UNCHANGED | Branch `v030-final-product-acceptance` at `fff48b1f150af2448918786a7c60b6b13894555c`; V030 ZIP hash unchanged |

\* See Section 3 for the validation-runner rerun result and a single transient website-timing check observed when two Edge suites ran at the same time.

## 2. Commit structure

| Phase | Commit | Subject |
|---|---|---|
| Phase 2C implementation | `cc7d9d6` | Implement Phase 2C independent Shorts and Reels platform controls |
| Phase 2C browser acceptance | `e81df60` | Add Phase 2C real-Edge Shorts/Reels acceptance tests |
| Phase 2D implementation | `208d67a` | Implement Phase 2D AI Protection dashboard and activity tracking |
| Phase 2D diagnostics and tests | `e70a3bd` | Add Phase 2D diagnostics and real-Edge AI acceptance tests |
| Phase 2E integration and validation | this commit (see `git rev-parse HEAD`) | Phase 2E integration, validation, final build and documentation |

Baseline was not rewritten; V030 branch and frozen release are untouched.

## 3. Tests run and outcomes

### 3.1 Unit and regression tests (Bun)

All normal regressions passed:

- `tools/custom_keywords_test.mjs` — 17 passed, 0 failed
- `tools/backup_custom_keywords_test.mjs` — 11 passed, 0 failed
- `tools/rules_test.mjs` — 83 passed, 0 failed
- `tools/content_test.mjs` — 136 passed, 0 failed
- `tools/domains_keywords_test.mjs` — 149 passed, 0 failed
- `tools/status_test.mjs` — 70 passed, 0 failed
- `tools/keyword_consistency_test.mjs` — 17 passed, 0 failed
- `tools/diagnostics_build_type_test.mjs` — 4 passed, 0 failed
- `tools/v020_backup_restore.mjs` — 22 passed, 0 failed
- `tools/v020_diagnostic_privacy.mjs` — 14 passed, 0 failed
- `tools/shorts_settings_test.mjs` — 24 passed, 0 failed
- `tools/activity_ai_status_test.mjs` — 73 passed, 0 failed (new Phase 2D tests)
- `tools/model_free_bg_test.mjs` — 33 passed, 0 failed
- `tools/policy_test.mjs` — 127 passed, 0 failed (stale assertion for a stored explicit verdict below the current low threshold was corrected to expect `invalid-record` / rescan, matching the documented policy; production policy was not changed)
- `tools/memory_test.mjs` — 8 checks passed, Phase 1 OK (with `GUARDIAN_TEST_STORE` set to a temp file)
- `tools/v022_mock_provider_test.mjs` — 33 passed, 0 failed
- `tools/v024_evidence_test.mjs` — 6 passed, 0 failed
- `tools/v024_golden_parity_test.mjs` — 6 passed, 0 failed
- `tools/v025_cache_test.mjs` — 9 passed, 0 failed
- `tools/v025_evidence_schema_test.mjs` — 44 passed, 0 failed
- `tools/v025_golden_parity_test.mjs` — 39 passed, 0 failed
- `tools/v025_multi_model_adapter_test.mjs` — 53 passed, 0 failed
- `tools/v025_pipeline_test.mjs` — 29 passed, 0 failed
- `tools/v025_provider_conformance_test.mjs` — 43 passed, 0 failed
- `tools/v025_security_test.mjs` — 28 passed, 0 failed
- `tools/v026_adapter_gate_test.mjs` — 9 passed, 0 failed
- `tools/v026_cache_provider_change_test.mjs` — 37 passed, 0 failed
- `tools/v026_provider_conformance_test.mjs` — 281 passed, 0 failed
- `tools/v026_provider_factory_test.mjs` — 50 passed, 0 failed
- `tools/v026_provider_lifecycle_test.mjs` — 37 passed, 0 failed
- `tools/v026_security_test.mjs` — 32 passed, 0 failed
- `tools/v027_privacy_test.mjs` — 27 passed, 0 failed
- `tools/v027_timeout_recovery_test.mjs` — 42 passed, 0 failed
- `tools/v028_page_text_test.mjs` — 41 passed, 0 failed

Harness maintenance required by the new modules: copied-file lists in `model_free_bg_test.mjs` and `v025_pipeline_harness.mjs` now include `activity.js`, `ai_status.js` and `shorts_settings.js`; `browser_content_test.py` background-hook strings now include the `mediaKind` argument. No assertions were weakened.

### 3.2 Python non-browser tests

- `python tools/model_free_build_test.py` — 63 PASS, 0 FAIL (`RESULT: PASS`)
- `python tools/build_required_files_test.py` — 63 PASS, 0 FAIL (`RESULT: PASS`), after adding `shorts_settings.js`, `activity.js` and `ai_status.js` to required-file checks
- `python tools/v026_build_boundary_test.py` — 35 passed, 0 failed
- `python tools/model_research/tests.py` — `RESULT: PASS`
- `python build.py check` — exit 0, `OK: the package looks ready to zip`

### 3.3 Real Microsoft Edge acceptance suites

Commands were run from `guardian/` with Python 3.12 and Edge 159.0.4402.55.

| Command | Result |
|---|---|
| `python tools/browser_website_acceptance_test.py --out tools/browser_website_acceptance_report.json` | 141 passed, 0 failed (multiple runs; one transient timing failure was seen only while another Edge suite ran concurrently, then 141/0 on isolated rerun) |
| `python tools/browser_keyword_acceptance_test.py --out tools/browser_keyword_acceptance_report.json` | 22 passed, 0 failed |
| `python tools/browser_shorts_acceptance_test.py --out tools/browser_shorts_acceptance_report.json` | 56 passed, 0 failed |
| `python tools/browser_ai_acceptance_test.py --out tools/browser_ai_acceptance_report.json` | 100 passed, 0 failed |
| `python tools/verify_final_dev_build.py` | 31 passed, 0 failed |
| `python tools/browser_content_test.py` | 16 passed, 0 failed |
| `python tools/browser_model_free_test.py` | 20 passed, 0 failed |
| `python tools/browser_status_test.py` | 18 passed, 0 failed |
| `python tools/browser_fallback_test.py` | 9 passed, 0 failed |
| `python tools/browser_lifecycle_test.py` | 22 passed, 0 failed |
| `python tools/browser_page_text_test.py` | 14 passed, 0 failed |
| `python tools/browser_timeout_recovery_test.py` | 14 passed, 0 failed |
| `python tools/browser_provider_pipeline_test.py` | 32 passed, 0 failed |
| `python tools/browser_real_nudenet_pipeline_test.py` | 30 passed, 0 failed |
| `python tools/browser_perf_test.py --runs 1` | exit 0, `all_runs_ok: true` |
| `python tools/browser_smoke.py` | exit 0, `OK: every browser check passed` |

Runner integration: `tools/run_validation.py` now includes the new Phase 2C/2D unit and Edge suites. A combined runner pass observed one transient website timing failure while a separate final-build Edge verification ran at the same time; the website suite passed 141/0 on the isolated rerun, and all other runner checks passed. Every suite listed above passes individually on the final code.

## 4. Phase 2C — Shorts and Reels

Implemented:

- New pure metadata module `extension/shorts_settings.js` with platform ids, host labels, defaults and verification status (all three `"partial"`).
- `shorts` existing key is the master switch; `shortsPlatforms` stores each platform choice separately. Master off disables all three but keeps saved choices; master on restores them.
- `extension/content.js` has separate hostname matching and detection config for YouTube, Instagram and Facebook, platform-specific entry/card/navigation/player selectors, route patterns, dynamic DOM handling, SPA route cleanup, duplicate-mark avoidance and per-platform try/catch isolation.
- Settings load/storage merge preserves `shortsPlatforms`; backup validation accepts known platform ids with boolean values and rejects unknown/non-boolean entries; missing values default to on.
- Dashboard Shorts & Reels section shows all three platforms, saved choice, active state, master semantics and verification text.

### Per-platform acceptance

| Platform | Synthetic real-Edge fixtures | Live service structure | Overall status |
|---|---|---|---|
| YouTube Shorts | 18 checks passed (shelf, card with `/shorts/` link, navigation, dynamic card, ordinary videos preserved, nested link not reprocessed, repeated sweeps, SPA `/shorts/` route notice/cleanup, ordinary watch route) | Not tested (login/dynamic live structure restrictions) | PARTIAL |
| Instagram Reels | 12 checks passed (Reel card, navigation, dynamic card, ordinary post/video/navigation preserved, marker, `/reels/` player hidden, route notice and navigation kept) | Not tested | PARTIAL |
| Facebook Reels | 12 checks passed (Reel card, navigation, dynamic card, ordinary post/video/navigation preserved, marker, `/reel/` player hidden, route notice) | Not tested | PARTIAL |

Additional Shorts checks: changed/unknown structure is not hidden or broken; per-platform switch off cleans only that platform; other platforms remain isolated; master off/on semantics; global protection off/on cleanup; browser restart persistence; all three platforms remain PARTIAL/NOT TESTED rather than advertised as fully verified.

Real browser evidence: `evidence/phase2c/shorts-dashboard.png`, `evidence/phase2c/shorts-dashboard-master.png`, report `tools/browser_shorts_acceptance_report.json`.

## 5. Phase 2D — AI Protection dashboard

### 5.1 Model and inference unchanged

- Existing NudeNet 320n model file is unchanged (SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`).
- Thresholds, evidence schema, provider factory and inference path were not modified.
- Only runtime measurement counters and status reporting were added around the existing inference calls.

### 5.2 Build type and runtime state

Build type (`model-backed` / `model-free`) is separate from runtime state (`Initializing`, `Ready`, `Partially available`, `Unavailable`, `Disabled`). The runtime state comes from live engine status, rule state and build config. Model files in a package are not treated as proof of working inference.

Capabilities are displayed separately: website filtering, URL keyword blocking, page-title/visible-text matching, image scanning, video poster scanning and video frame sampling.

### 5.3 Activity statistics

All counters are defined as **scan attempts, not unique media items**. The seven required counters are implemented plus model-unavailable attempts:

- successfully scanned images;
- flagged images;
- successfully captured and scanned video frames;
- flagged video frames;
- failed inference attempts;
- unavailable captures;
- items not scanned;
- model-unavailable attempts (separate from failed inference).

Failed scans, unavailable captures, not-scanned items and model-unavailable attempts are never counted as scanned or clean. Content-side events count each media element/video once per page load; shared URLs are requested once per page load; valid cached results are not re-counted as new scans.

Activity persists in `chrome.storage.local` under `activity`, survives browser restart, and is cleared by Reset activity (which also resets legacy `stats`). Stored activity contains counters and timestamps only.

### 5.4 Privacy

- All detection remains local.
- Activity storage contains no URLs, page text, frames, images or matched text.
- Diagnostic export contains counts, states, build type, capability flags, Shorts booleans, runtime metrics and error categories only. Sentinel tests confirm custom domains, keywords, custom message, redirect URL, raw rule error and raw init error are absent.
- Reset activity and diagnostic preview/download are available in the dashboard.

### 5.5 AI runtime and performance measurements (real Edge)

From `tools/browser_ai_acceptance_report.json` (real model-backed Edge run, 19 Dec 2026):

- Build type: `model-backed`; runtime state: `Ready`; execution provider: `wasm`.
- Model initialization: success in **359 ms** (final build verification: **386 ms**; earlier run 446–522 ms).
- Runtime metrics during that run: completed inferences **3**, failed inference **1**, average inference latency **182 ms**, maximum **285 ms**, timeouts **0**, queue failures **0**.
- Activity before reset in that run: images scanned **2**, flagged **0**; video frames scanned **1**, flagged **0**; failed inference **1**; unavailable captures **1**; not scanned **0**; average valid-verdict latency **184 ms** (553 ms / 3), max **289 ms**; successful scan rate **75%** (3 valid / (3 valid + 1 failure); a rate, not accuracy).
- Final build real-Edge verification (`tools/final_dev_build_verification.json`): model init success **386 ms**; one harmless local image scanned, not flagged; runtime inference average/max **282 ms**; activity latency **285 ms**.
- Failed corrupt image in the acceptance fixture was counted as failed inference and not added to successfully scanned images; cross-origin video capture was counted as unavailable capture and did not add scanned frames.
- Accuracy: **NOT MEASURED**. No precision, recall or accuracy percentage is reported or invented.

### 5.6 Dashboard integration (seven sections)

1. **Overview** — live protection text, build/runtime state, site rule mode and counts, keyword count, Shorts status, activity summary, Refresh.
2. **Website Blocking** — Phase 2B controls preserved (block/allow lists, scope, search/filter, bulk import preview/apply, export, conflict warnings).
3. **Keyword Blocking** — add/edit/delete/toggle, exact/any-word modes, URL/title/visible-text scopes.
4. **Shorts & Reels** — master + three platform switches, saved/active state, verification labels.
5. **AI Protection** — build type, runtime state, capabilities, warm-up/refresh, runtime performance table, accuracy NOT MEASURED.
6. **Activity & Diagnostics** — counters with definitions, unit note, average latency, successful scan rate, reset, privacy-safe diagnostic preview/download.
7. **General Settings** — protection master, adult content, SafeSearch, quotes, reveal suggestive, sensitivity, block style; serialized saves; lock notice; legacy settings link.

General Settings switches were verified against the live engine in real Edge: protection off cleared network rules and stopped site blocking, protection on restored redirect rules; adult-content off stopped adult-site blocking, on restored it; every other switch/select persisted to settings and requested rule refresh. Legacy options remain on `options.html`.

## 6. Final local development build

Build validation:

- `python build.py check` — exit 0, `OK: the package looks ready to zip`, version `0.14.1`, package size 35.7 MB, model size 11.6 MB.

Build artifacts (local development only; no store release):

- Folder: `dist/pornguard-ai-v031-dev/` — 47 files, 37,436,625 bytes
- ZIP: `dist/pornguard-ai-v031-dev.zip` — 17,117,048 bytes
- Exact ZIP SHA-256: `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd`
- Checksum file: `dist/pornguard-ai-v031-dev.sha256.txt`
- Manifest/checksums: `tools/final_dev_build_manifest.json`
- Verification report: `tools/final_dev_build_verification.json` (31/31 passed)

Bundled files verified present and hashed:

- `models/nudenet-320n.onnx` — 12,150,158 bytes, SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- `vendor/ort/ort.wasm.min.mjs` — SHA-256 `c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234`
- `vendor/ort/ort-wasm-simd-threaded.mjs` — SHA-256 `30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3`
- `vendor/ort/ort-wasm-simd-threaded.wasm` — SHA-256 `4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d`
- Manifest name `PornGuard AI - Content Blocker`, version `0.14.1`, permissions unchanged.

Real Edge install verification used the actual built folder (not a test copy): extension loaded with production manifest name, network rules loaded (`redirect`), dashboard showed all seven sections, model-backed build reached `Ready` with `wasm` provider and successful initialization, all six capabilities available, and a harmless local image was scanned and counted with no flag.

Evidence: `evidence/phase2e/final-build-ai-ready.png`, `evidence/phase2e/final-build-activity.png`.

Model-free build validation remains passing (`python build.py dev`, `tools/model_free_build_test.py` 63/0, `tools/browser_model_free_test.py` 20/0). `build.py dev` now writes model-free-specific third-party notices instead of claiming the model files are included.

## 7. V030 unchanged

- `v030-final-product-acceptance` branch HEAD: `fff48b1f150af2448918786a7c60b6b13894555c` (verified with `git rev-parse`).
- `dist/pornguard-ai-v030.zip` SHA-256: `6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda` (unchanged).
- `v0.14.1` annotated tag: `cfe914774cfd17101e5109cf197cbb86f7da92d6` (unchanged).
- Historical ZIPs and frozen checks in `model_free_build_test.py` pass.
- No V032 or unrelated product features were added; manifest version remains `0.14.1`.

## 8. Known limitations

- **Shorts/Reels live services**: all three platforms are PARTIAL. Only harmless synthetic fixtures in real Edge were tested. Live DOM structures, logged-in feeds and service-side changes were not verified, and login was not bypassed.
- **Chrome**: NOT TESTED because Chrome is not installed. Only Microsoft Edge was run.
- **NudeNet licensing**: unresolved (repository/model metadata point to AGPL-3.0; PyPI metadata says MIT). Public redistribution of the model-backed package and any store submission remain blocked pending written clarification and legal review.
- **Development build only**: `dist/pornguard-ai-v031-dev*` is a local development artifact and must not be published.
- **Accuracy**: NOT MEASURED; no licensed labelled evaluation set exists in this project.
- **Runtime metrics scope**: offscreen performance counters reset when the offscreen page closes after idle; Activity counters persist until reset.
- **Activity semantics**: counts are scan attempts, not unique media; reloads and retries can add counts.
- **Video capture**: cross-origin video frames may be unavailable and are counted separately; poster scanning and frame sampling are separately reported capabilities.
- **Legacy settings**: lock/commitment, custom message, redirect URL, import/backup and some categories remain on the legacy settings page until their replacements pass acceptance.
- **General Settings locking**: dashboard controls respect the Long Sentence lock notice and refuse changes while locked; lock management stays in legacy settings.

## 9. Updated dashboard feature inventory

| Section | Controls / features | Engine connection verified |
|---|---|---|
| Overview | Protection state, AI build/runtime, site rules, keyword count, Shorts status, activity summary, Refresh | Reads live settings, engineStatus, ruleStatus, storage |
| Website Blocking | Blocked websites, Trusted Exceptions, exact/subdomain scope, search/filter, bulk preview/apply, export, conflict handling | Phase 2B real-Edge suite 141/0 |
| Keyword Blocking | Add/edit/delete/toggle keywords, exact/any-word, URL/title/visible-text scopes | Keyword suite 22/0, unit 17/0 |
| Shorts & Reels | Master switch, YouTube/Instagram/Facebook switches, saved/active status, PARTIAL labels | Real-Edge synthetic fixtures 56/0; live PARTIAL |
| AI Protection | Build type, runtime state, six capabilities, warm-up, refresh, runtime performance metrics, accuracy NOT MEASURED | Real-Edge model-free + model-backed 100/0 |
| Activity & Diagnostics | Eight counters + definitions, unit note, latency average, successful scan rate, reset, privacy-safe diagnostic preview/download | Real-Edge 100/0; unit 73/0 |
| General Settings | Protection, adult content, SafeSearch, quotes, reveal suggestive, sensitivity, block style, lock notice, legacy link | Real-Edge switch/engine checks in 100/0 |

## 10. Release restrictions confirmation

- No store submission or public release was made.
- Public redistribution of the NudeNet model-backed package remains blocked pending licence clarification.
- No V032 or unrelated features were added.
