# Browser Runtime Test Report

**Project:** PornGuard AI
**Sprint:** 30
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Test environment

- OS: Windows 10/11 (win32), x86-64
- Google Chrome: 159.0.8154.113
- Microsoft Edge: 159.0.4402.72
- Extension version: 0.14.2
- Manifest version: 3
- Test harness: tools/browser_smoke.py (CDP-based, headless), tools/browser_ai_acceptance_test.py, tools/browser_model_free_test.py

## 2. Chrome smoke test

- Report file: tools/browser_smoke_chrome_report.json
- Result: 17/17 checks passed (exit code 0)
- Extension ID: ehaaginphgibamnonddpielemhmegiom
- Worker started: yes
- Dynamic rules in redirect mode: yes
- Listed domains match: yes (all expected)
- Control domains clear: yes (0 matched)
- Safe search rule matches: yes
- Blocked page shows: yes
- Control page opens: yes
- Ruleset off removes big matches: yes
- Curated list still blocks: yes
- Ruleset on restores matches: yes
- Queue answers busy: yes
- Queue never invents a verdict: yes (verdicts > 0)
- Selftest passed: yes
- Missing model is not safe: yes
- Rules work without model: yes

AI selftest timings (Chrome):
- Cold run (load + decode + resize + inference): 179.6 ms
- Ten warm runs: median 198.55 ms, max 216.9 ms, min not recorded
- Wide picture: 223 ms
- Tall picture: not recorded in this run
- Junk bytes: threw (correct, no safe answer)
- Engine status: ready, 4 labels, 1 thread, queue 0

## 3. Edge smoke test

- Report file: tools/browser_smoke_edge_report.json
- Result: 17/17 checks passed (exit code 0)
- Extension ID: edhmdcojhbolhdogcoeifmkjbeomehkj
- Worker started: yes
- Dynamic rules in redirect mode: yes
- Listed domains match: yes
- Control domains clear: yes
- Safe search rule matches: yes
- Blocked page shows: yes
- Control page opens: yes
- Ruleset off removes big matches: yes
- Curated list still blocks: yes
- Ruleset on restores matches: yes
- Queue answers busy: yes
- Queue never invents a verdict: yes
- Selftest passed: yes
- Missing model is not safe: yes
- Rules work without model: yes

AI selftest timings (Edge):
- Cold run: 97.3 ms
- Ten warm runs: median 100.25 ms, max 107.7 ms, min 93.5 ms
- Wide picture: 100.4 ms
- Tall picture: 90.9 ms
- Junk bytes: threw (correct)
- Engine status: ready, 4 labels, 1 thread, queue 0

## 4. AI acceptance test (Edge)

- Report file: tools/browser_ai_acceptance_report.json
- Result: 99 passed, 1 failed (exit code 0)
- Engine runtime:
  - Execution provider: wasm
  - Initialization: success, 359 ms
  - Inference completed: 3
  - Inference failed: 1
  - Average inference: 182 ms
  - Max inference: 285 ms
  - Timeouts: 0
  - Queue failures: 0
- Activity (before reset): images scanned 2, flagged 0; video frames scanned 1, flagged 0; failed inference 1; unavailable captures 1; not scanned 0
- Latency: count 3, total 553 ms, max 289 ms, last 142 ms

Failed check: "all capabilities available when model ready and rules work"
- Cause: video poster scanning and video frame sampling show as Unavailable in the capabilities table even though the model is ready.
- Root cause: ai_status.js derives video capabilities from engine.videoCapabilities, which the offscreen engine does not report. This is a conservative design (not overclaiming) but conflicts with the acceptance test expectation and with the diagnostics report, which shows them as true.
- This is a reporting inconsistency, not a missing feature. Video scanning is implemented in content.js (scanPoster, startVideoSamples).

## 5. Model-free regression test (Edge)

- Report: console output (20 passed, 0 failed)
- Checks: rules load in redirect mode, curated adult domain blocked, keyword URL blocked, control domain not blocked, no offscreen AI page created, disabled popup says protection off, enabled again says AI unavailable, DNR allow rules correct, keyword rule case-insensitive and not percent-decoded
- Result: 20/20 passed

## 6. Other validators

- release_manifest_consistency_test.py: PASS
- licensing_package_test.py: PASS (22/22)
- package_content_test.py: FAIL (hardened zip and model-free extension dir missing in this environment; build artifacts not present, not a code regression)

## 7. Browser-specific differences

- Chrome cold start (179.6 ms) is slower than Edge (97.3 ms) in this environment.
- Chrome warm median (198.55 ms) is higher than Edge (100.25 ms).
- Both browsers: execution provider wasm, 1 thread, queue max 8, no timeouts.
- Both browsers: offscreen document creation, message passing, and model loading work identically.
- No browser-specific failures observed.

## 8. Security and privacy observations

- Inference stays local (WASM, no network calls for model data).
- host-resolver-rules maps all DNS to 127.0.0.1 in tests; no external image uploads.
- No sensitive image data in logs (diagnostics redacts url, imageUrl, pageText, pixels, frame, title, hostname, path, host).
- Message passing validated: offscreen only accepts messages from chrome-extension:// senders.
- Failures are not treated as safe (no safe verdict on error/timeout/invalid evidence).
- Temporary image data handled via bytes64/bytes message; no persistent image storage observed.

## 9. Limitations

- Node.js not available; .mjs unit tests (content_test.mjs, ai_status tests, etc.) were not run in this environment.
- Memory consumption and CPU utilization not measured with browser profiling tools.
- Extension suspension/recovery not directly exercised.
- Hardened and model-free build zips not present (package_content_test partial failure).