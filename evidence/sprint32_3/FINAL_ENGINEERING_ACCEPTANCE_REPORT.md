# Sprint 32.3 — Final Engineering Acceptance Report

Date: 2026-12-23 (UTC)
Repository: `khem73/PornGuard-AI`
Branch: `work/sprint32-product-remediation-20261222`
Remote HEAD observed at Instruction 5 test start: `e0aba4164181acad643571fa803d12c1a78588cf`
Instruction 5 worktree: `../guardian-sprint34-instr5-20261223` (fresh detached HEAD at `e0aba4164181acad643571fa803d12c1a78588cf`, `git status --porcelain` empty before testing)

## 0. Scope statement

This report is a **private engineering qualification** covering Sprint 32.3 Instructions 1–5.

It is **NOT**:
- legal clearance;
- AI accuracy certification or evidence that AI accuracy is established;
- store approval;
- authorization for public distribution;
- a claim that the product is production-ready.

Status flags:
- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`
- `live_browser_acceptance_done=true` (all planned exact-ZIP browser suites for Instructions 1–5 are now complete)

No extension runtime code, model weights, thresholds or configuration were changed in Instruction 5. The verified ZIP was not rebuilt or modified. No merge to main. No public release or store submission.

## 1. Exact package identity (verified before every Instruction 5 browser run)

| Item | Expected | Observed |
| --- | --- | --- |
| ZIP file | `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` | Copied byte-for-byte into the fresh worktree; not modified |
| ZIP SHA-256 | `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` | Exact match in preflight and all 4 browser runs |
| ZIP size | 27,432,154 bytes | 27,432,154 bytes |
| ZIP files | 89 | 89 |
| Model path | `models/notsosafety-nano.onnx` | Extracted from the exact ZIP |
| Model SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | Exact match in all runs |
| Model size | 19,870,256 bytes | 19,870,256 bytes |
| Manifest identity | `PornGuard AI - Content Blocker`, version `0.14.2`, manifest_version 3 | Exact match inside ZIP and from the loaded extension; manifest SHA-256 `6b05d3977c67b1108cbb47b78dc9e20db5a856b30975bfb68fa1abb8eb27f289` |
| Build manifest source commit | `9749f64866a877147a5a2e840eab3124a7a06b25` | Recorded in the verified ZIP identity; ZIP remains unchanged |

The corrected failure-probe preflight hard-stops before browser launch on any mismatch. This was verified with a deliberately wrong `--expected-zip-sha`: the run exited 1 with `PREFLIGHT_ABORT`, `preflight_ok=false`, `browser_launched=false`, zero cases and no browser version recorded.

## 2. Summary of Instructions 1–5

| Instruction | Scope | Key result | Evidence |
| --- | --- | --- | --- |
| 1/5 | Canonical blocklist source sync | Root `blocklist.txt` byte-identical to `extension/blocklist.txt` (`b3737119…`), 151 curated domains; `hotmaals.art` curated, line 175; rules 94/94, model-free background 33/33, `build.py check` OK | `BLOCKLIST_CANONICAL_SOURCE_REPORT.md` |
| 2/5 | Exact-package product acceptance (Edge + clean rebuild Chrome) | Edge 159.0.4402.72: 29/29; Chrome 159.0.8154.113: 29/29; extension rules, UI, settings persistence, screenshots | `EDGE_EXACT_PACKAGE_ACCEPTANCE_REPORT.md`, `CLEAN_REBUILD_CHROME_REPORT.md` |
| 3/5 | Real image inference on exact ZIP | Chrome and Edge: 9/9 each; `inferenceCompleted +4`, `modelInferenceCompleted +4`; zero alerts | `AI_IMAGE_INFERENCE_ACCEPTANCE_REPORT.md`, `image_inference_{chrome,edge}.json` |
| 4/5 | Real video-frame inference and site-exit acceptance on exact ZIP | Video: 19/19 each (Chrome 159.0.8154.113, Edge 159.0.4402.78), total `inferenceCompleted +33`, zero failures/timeouts/queue failures, zero alerts. Site-exit (policy/navigation acceptance using synthetic verdict injection): 21/21 each | `VIDEO_AND_SITE_EXIT_ACCEPTANCE_REPORT.md`, `video_inference_{chrome,edge}.json`, `site_exit_{chrome,edge}.json` |
| 5/5 | Diagnostics, privacy, failure probe and final reporting | Diagnostics source tests pass; new privacy test 89/89; diagnostics UI acceptance 67/67 in Chrome and Edge; failure probe 11/11 in Chrome and Edge; preflight hard-stop verified | This report; `diagnostics_{chrome,edge}.json`, `failure_probe_exact_{chrome,edge}.json` |

Notes:
- Instruction 4 site-exit results are **site-exit policy/navigation acceptance using synthetic verdict injection**. They do not prove AI classification and are not AI inference evidence.
- Instruction 5 diagnostics and failure-probe runs are technical qualification evidence. They do not measure AI accuracy. Synthetic fixtures are harmless and served only on loopback (`127.0.0.1`) with dynamically allocated ports and loopback DNS mapping. No external sites were contacted.

## 3. Instruction 5 — Diagnostics source-level tests

Run in the fresh worktree:

| Command | Result | Exit |
| --- | --- | --- |
| `bun tools/diagnostics_test.mjs` | `passed=4 failed=0` | 0 |
| `bun tools/diagnostics_import_test.mjs` | `passed=3 failed=0` | 0 |
| `bun tools/diagnostics_build_type_test.mjs` | `4 passed, 0 failed` | 0 |
| `bun tools/diagnostics_privacy_test.mjs` (new test-only file) | `passed=89 failed=0` | 0 |

`diagnostics_build_type_test.mjs` imports `../dev/model-free/extension/diagnostics.js`. The gitignored model-free development copy was generated with `python build.py dev` (74 files in `dev/model-free/extension/`); no tracked files or runtime code were changed.

### New test-only file: `tools/diagnostics_privacy_test.mjs`

`diagnostics_privacy_test.mjs` tests `buildDiagnostic`, `redactDiagnostics` and the model-free build module. It covers:
- nested sensitive-key redaction;
- case-insensitive redaction (`URL`, `ImageURL`, `PageText`, `Pixels`, `FRAME`, `TITLE`, `Hostname`, `PATH`, `HOST`);
- `url`, `imageUrl`, `pageText`, `pixels`, `frame`, `frameData`, `title`, `hostname`, `path` and `host` fields;
- arrays containing nested sensitive objects;
- circular references (object and array) become `"[circular]"`, while safe values remain;
- safe diagnostic counters and status values remain available (activity counters, failure codes, queue failures, timeouts, latency, successful scan rate, engine runtime counters, capabilities, feature availability);
- model-backed and model-free build labels remain correct (`model-backed` / `model-free`), with `aiAvailable` kept separate;
- both build reports explicitly say `accuracy: "NOT MEASURED"`;
- test canaries (custom-block domain, allowlist domain, custom message, redirect URL, keyword, email) are absent from the diagnostic report JSON and no raw settings fields are present.

Test-only note: the first run was 87 passed / 1 failed because the test expected generic `redactDiagnostics()` to leave the safe report unchanged; generic redaction also masks safe capability keys whose names contain `url`/`pagetext`. The test assertion was corrected to test preservation of safe activity and engine runtime counters instead. No runtime code was changed. The rerun passed 89/89.

## 4. Instruction 5 — Actual diagnostics UI acceptance (Chrome and Edge)

Harness: `tools/exact_zip_diagnostics_acceptance.py` (new dedicated harness).

Each browser ran independently with a clean temporary profile and only the extracted exact ZIP loaded. The harness:
1. verifies ZIP SHA-256, size (27,432,154) and file count (89), extracted model SHA-256/size and manifest identity before browser launch;
2. opens the extension options page and verifies the **Advanced tools** section contains the diagnostics preview and download controls with the expected labels, with download initially disabled;
3. stores harmless canary values only in the disposable temporary profile settings: a custom-block domain, an allowlisted domain, a custom-message string and a redirect URL containing a canary substring (canary values are not published in this report or evidence JSON files);
4. warms up the packaged engine with a bounded timeout so the report includes model initialization counters;
5. clicks the real **Preview diagnostic report** button, parses the preview JSON;
6. clicks the real **Download diagnostic report** button and reads the downloaded `pornguard-diagnostics.json`;
7. compares downloaded JSON and text with the preview;
8. validates the report schema and checks that no canary domain, message or URL value, URL-like string, email-like string or sensitive field name appears in either report;
9. checks for browser console errors.

| Check | Chrome | Edge |
| --- | --- | --- |
| Browser | Google Chrome 159.0.8154.113 | Microsoft Edge 159.0.4402.78 |
| Extension ID (temporary profile) | `jpgbplnmcpmjaiiidbbmkklabaejggbl` | `mbkdmgbiebnalhbdknmjagkledcbkaic` |
| Harness checks | **67 / 67 PASS** | **67 / 67 PASS** |
| Errors | 0 | 0 |
| Console errors | 0 | 0 |
| Manifest match (loaded vs extracted ZIP) | yes | yes |
| Engine initialization | success, 1624 ms, wasm | success, 1395 ms, wasm |
| Preview/download JSON bytes | 1584 / 1584 | 1584 / 1584 |
| Preview/download SHA-256 | `07641f567c206b5baa58c2ba4fbc51eafafe86689661252f50c6c6840bd7869c` (identical) | `17144d44a2ca8877edaa1b26386c3926f0b16d2340a3490496bc02cae8307841` (identical) |
| Downloaded JSON matches preview JSON and text | yes | yes |
| Canaries stored in temporary profile only | yes | yes |
| Custom-blocked / allowlisted counts reported | 1 / 1 (match stored) | 1 / 1 (match stored) |
| Canary values absent from preview and download | yes (all checks) | yes (all checks) |
| Report `accuracy` | `"NOT MEASURED"` | `"NOT MEASURED"` |

Report contents confirmed in both preview and downloaded reports in both browsers:
- extension version `0.14.2`, build type `model-backed`, runtime state `ready`;
- protection enabled and adult blocking enabled;
- rule engine availability and rule count;
- custom-blocked count and allowlisted count (counts only);
- AI availability and six boolean capability flags (`websiteFiltering`, `urlKeywordBlocking`, `pageTextMatching`, `imageScanning`, `videoPosterScanning`, `videoFrameSampling`);
- shorts status fields;
- aggregate activity counters, failure categories (`failureCodes`), queue failures, timeouts, latency and successful scan rate;
- model initialization outcome/ms, execution provider `wasm`, inference counters, timeouts and queue failures;
- explicit `accuracy: "NOT MEASURED"`;
- no unexpected top-level fields, no sensitive/browsing-data field names, no URL-like or email-like strings.

Evidence files:
- `evidence/sprint32_3/diagnostics_chrome.json`, `diagnostics_chrome_stdout.txt`, `diagnostics_chrome_browser.log`
- `evidence/sprint32_3/diagnostics_chrome_preview.json`, `diagnostics_chrome_downloaded.json`
- `evidence/sprint32_3/diagnostics_edge.json`, `diagnostics_edge_stdout.txt`, `diagnostics_edge_browser.log`
- `evidence/sprint32_3/diagnostics_edge_preview.json`, `diagnostics_edge_downloaded.json`

A scan of `evidence/sprint32_3` confirmed that no canary values appear in the evidence files.

## 5. Instruction 5 — Exact-package inference failure probe (Chrome and Edge)

Harness: `tools/exact_zip_failure_probe.py` (new corrected dedicated harness; does not rely on the obsolete default SHA in `tools/ai_failure_probe.py`).

Mandatory preflight verified before browser launch in both runs:
- ZIP SHA-256 `5ccd83f6…`, size 27,432,154 bytes, 89 files;
- extracted model path `models/notsosafety-nano.onnx`, SHA-256 `28618498…`, size 19,870,256 bytes;
- manifest identity: `PornGuard AI - Content Blocker`, version `0.14.2`, manifest_version 3, manifest SHA-256 `6b05d3977c67b1108cbb47b78dc9e20db5a856b30975bfb68fa1abb8eb27f289`.

Both browsers loaded the unmodified extracted exact ZIP in a clean temporary profile. The loaded extension manifest matched the extracted ZIP manifest. Default protection and adult-blocking settings were enabled. The AI engine warmed up with a bounded timeout and initialized successfully with the pinned model SHA-256, provider `notsosafety-nano-experimental`, execution provider `wasm` (Chrome 1568 ms, Edge 1904 ms). Initial activity counters were all zero.

### Positive baseline (valid harmless synthetic PNG over loopback)

| Item | Chrome | Edge |
| --- | --- | --- |
| Baseline result | PASS | PASS |
| Verdict | `safe` (structured valid verdict) | `safe` (structured valid verdict) |
| Elapsed / reported latency | 500 ms / 466 ms | 4496 ms / 4222 ms |
| Activity delta | `imagesScanned +1`, `failedInference 0` | `imagesScanned +1`, `failedInference 0` |
| Runtime delta | `inferenceCompleted +1`, `modelInferenceCompleted +1`, `preprocessingCompleted +1`, `inferenceFailed 0` | same |

### Failure cases

Expected failure classification is recorded in activity `failureCodes`; response `error`/`reason` and verdict are also recorded separately in the JSON evidence.

| Case | Expected classification | Actual classification (Chrome and Edge) | Response error / reason | Returned safe? | Activity delta (per case, both browsers) | Runtime delta (per case, both browsers) | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Corrupt data URL | `decode-failed` | `decode-failed` | `error="ai-failed"`, reason `"The source image could not be decoded."` | no verdict (`None`) | `failedInference +1`, `imagesScanned +0`, `queueFailures 0`, `timeouts 0`, `failureCodes {decode-failed:1}` | `inferenceCompleted 0`, `inferenceFailed +1`, `modelInferenceCompleted 0`, `preprocessingCompleted 0` | PASS |
| Invalid PNG header | `decode-failed` | `decode-failed` | `error="ai-failed"`, reason `"The source image could not be decoded."` | no verdict (`None`) | same as above | same as above | PASS |
| Text response presented as an image | `decode-failed` | `decode-failed` | `error="ai-failed"`, reason `"The source image could not be decoded."` | no verdict (`None`) | same as above | same as above | PASS |
| HTTP 404 | `fetch-failed` | `fetch-failed` | `error="fetch-failed"` | no verdict (`None`) | `failedInference +1`, `imagesScanned +0`, `failureCodes {fetch-failed:1}` | `inferenceCompleted 0`, `inferenceFailed 0`, `modelInferenceCompleted 0`, `preprocessingCompleted 0` | PASS |
| HTTP 500 | `fetch-failed` | `fetch-failed` | `error="fetch-failed"` | no verdict (`None`) | same as above | same as above | PASS |
| Unreachable loopback port | `fetch-failed` | `fetch-failed` | `error="fetch-failed"` | no verdict (`None`) | same as above | same as above | PASS |
| Empty 0-byte image body | `empty` | `empty` | `error="empty"` | no verdict (`None`) | `failedInference +1`, `imagesScanned +0`, `failureCodes {empty:1}` | `inferenceCompleted 0`, `inferenceFailed 0` | PASS |
| 13 MiB image response | `too-large` | `too-large` | `error="too-large"` | no verdict (`None`) | `failedInference +1`, `imagesScanned +0`, `failureCodes {too-large:1}` | `inferenceCompleted 0`, `inferenceFailed 0` | PASS |
| Oversized data URL (20 MiB + 64 bytes) | `invalid-request` at message boundary | `invalid-request` (`reason="payload-too-large"`) | `error="invalid-request"`, reason `payload-too-large` | no verdict (`None`) | all deltas 0: `failedInference 0`, `imagesScanned 0`, `queueFailures 0`, `timeouts 0`, `failureCodes {}` | all deltas 0: `inferenceCompleted 0`, `inferenceFailed 0`, `modelInferenceCompleted 0`, `preprocessingCompleted 0`, `queueFailures 0`, `queueWaitCount 0` | PASS |
| 24 concurrent requests against bounded queue (cap 8) | Valid structured verdict or explicit `busy` | Chrome: `busy=15`, `completed=9` (all `safe`), `other=0`; Edge: `busy=15`, `completed=9` (all `safe`), `other=0` | All 24 responses accounted for; `busy` responses carry no verdict | no `busy` represented as safe; completed verdicts `safe` | Chrome and Edge: `queueFailures +15`, `imagesScanned +9`, `failedInference 0`, `timeouts 0`, `failureCodes {}` | Chrome and Edge: `inferenceCompleted +9`, `modelInferenceCompleted +9`, `preprocessingCompleted +9`, `queueFailures +15`, `inferenceFailed 0`, `timeouts 0` | PASS |

Queue saturation elapsed: Chrome 3248 ms, Edge 2938 ms. Queue failures agree with the number of `busy` responses in both activity (`queueFailures +15`) and offscreen runtime (`queueFailures +15`); completed requests agree with `inferenceCompleted`, `modelInferenceCompleted` and `preprocessingCompleted` (+9 each) and `imagesScanned +9`. No failed inference or timeout silently became a successful verdict.

Cumulative end-of-run activity counters (both browsers): `imagesScanned=10`, `failedInference=8`, `queueFailures=15`, `timeouts=0` (baseline 1 + queue 9 = 10 scans; 8 failure cases = 8 failed inference; queue 15 busy). Runtime totals were consistent (`inferenceCompleted=10`, `inferenceFailed=3` from the three decode failures, `queueFailures=15`, `timeouts=0`).

### Required failure cases NOT tested (not forced)

The following cannot be reliably induced against the unmodified exact package without a runtime test hook, so they were **not tested and not faked**:
- model initialization failure;
- engine shutdown during a request / AI unavailable;
- a genuine 10-second model inference timeout.

No model corruption, extension code change, test hook added to the package, or faked failure was used. This limitation is recorded in both failure-probe JSON reports.

| Failure probe result | Chrome | Edge |
| --- | --- | --- |
| Browser | Google Chrome 159.0.8154.113 | Microsoft Edge 159.0.4402.78 |
| Extension ID (temporary profile) | `khnjmaheglejdnjdahmcpbfhgjmfdbnc` | `jpiidiilklpgjekhpiojejjhiehnojcc` |
| Harness checks | **11 / 11 PASS** (baseline + 9 failure classes + queue) | **11 / 11 PASS** (baseline + 9 failure classes + queue) |
| Errors | 0 | 0 |

Evidence files:
- `evidence/sprint32_3/failure_probe_exact_chrome.json`, `failure_probe_exact_chrome_stdout.txt`, `failure_probe_exact_chrome_browser.log`
- `evidence/sprint32_3/failure_probe_exact_edge.json`, `failure_probe_exact_edge_stdout.txt`, `failure_probe_exact_edge_browser.log`

Browser logs contain normal browser startup/registry/telemetry messages; no extension runtime errors were logged. Console errors were 0.

## 6. Failures, fixes and notes (all instructions)

- Instruction 4: first Chrome video harness run was 18/19 because the harness read the debounced `pageWorkload` record before the third frame time was written. Harness-only wait fix; final Chrome and Edge video runs each passed 19/19. No runtime code changed.
- Instruction 5: `diagnostics_build_type_test.mjs` required the gitignored `dev/model-free` development copy. It was generated with `python build.py dev`; no tracked files or runtime code changed; the test passed 4/4.
- Instruction 5: the first `diagnostics_privacy_test.mjs` run was 87 passed / 1 failed due to a flawed test-only assertion about generic redaction of safe capability key names. The test assertion was corrected; rerun passed 89/89. No runtime code changed.
- Instruction 5: a deliberate wrong-SHA preflight run confirmed the failure probe aborts before browser launch.
- No runtime defect was observed in the exact verified ZIP 5ccd83f6 during these qualification runs.

## 7. Final engineering acceptance decision

**Decision: private engineering qualification accepted for the qualified scope.**

The exact verified model-backed package (`5ccd83f6…`) passed all planned exact-ZIP qualification checks in both Chrome and Edge across Instructions 2–5: product acceptance (29/29 each), real image inference (9/9 each), real video-frame inference (19/19 each), site-exit policy/navigation acceptance with synthetic verdict injection (21/21 each), diagnostics UI/privacy acceptance (67/67 each), and inference failure probe (11/11 each). Canonical blocklist synchronization and source-level checks also pass.

Limits of this decision:
- This is **not** legal clearance, **not** AI accuracy certification, **not** store approval, and **not** authorization for public distribution.
- `public_distribution_authorized=false`; `training_data_cleared=false`; `ai_accuracy_established=false`.
- AI accuracy is not measured; synthetic functional tests are technical evidence only.
- Model initialization failure, engine shutdown/AI unavailable and genuine 10-second inference timeout were not forced or tested.
- The following remain outside this sprint: legal/rights closure for public distribution, independent AI accuracy evaluation, store review, and any production release decision.

## 8. Instruction status

- Instruction 1/5 (canonical blocklist sync): completed.
- Instruction 2/5 (Edge exact-package product acceptance): completed; clean rebuild Chrome product acceptance completed.
- Instruction 3/5 (exact-ZIP real image inference): completed; `instruction3_live_acceptance_pending=false`.
- Instruction 4/5 (exact-ZIP video inference and site-exit acceptance): completed.
- Instruction 5/5 (diagnostics, privacy, failure probe and final engineering acceptance report): completed; `instruction5_completed=true`, `live_browser_acceptance_done=true`.
