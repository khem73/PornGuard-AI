# Sprint 32.3 Instruction 4/5 — Exact-ZIP Video and Site-Exit Acceptance

Date: 2026-12-23 (UTC)
Branch: `work/sprint32-product-remediation-20261222`
Remote HEAD observed at test start: `ee59a587f05083f656142ea82e0a848d4942f055`
Test worktree: `../guardian-sprint33-instr4-20261223` (fresh detached HEAD at `ee59a587f05083f656142ea82e0a848d4942f055`, status clean before testing)
Status flags kept unchanged: `public_distribution_authorized=false`, `training_data_cleared=false`, `ai_accuracy_established=false`. No runtime code, model, thresholds or configuration were changed. The verified ZIP was not rebuilt or modified. No merge to main. No public release or store submission.

## 1. Exact package identity

| Item | Expected | Observed |
| --- | --- | --- |
| ZIP file | `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` | Copied byte-for-byte into the fresh worktree; not modified |
| ZIP SHA-256 | `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` | `5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0` in all 4 browser runs |
| ZIP size | 27,432,154 bytes | 27,432,154 bytes in all runs |
| ZIP file count | 89 | 89 in both video runs |
| Model file | `models/notsosafety-nano.onnx` | Extracted from the exact ZIP |
| Model SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` in both video runs |
| Model size | 19,870,256 bytes | 19,870,256 bytes in both video runs |

The video harness extracted and loaded the unmodified ZIP into a clean temporary profile. The site-exit harness created its own temporary test copy of the extracted ZIP with a test-only verdict hook (see section 4). The actual ZIP and repository runtime files were not changed.

## 2. Browser versions and test profiles

- Chrome: `Google Chrome 159.0.8154.113`
  - Video extension id: `goefjebmiffffdcnjhgedbddckegphoa`
  - Site-exit extension id: `inhkagdoakoinckdomonbeglipmblfml`
- Microsoft Edge: `Microsoft Edge 159.0.4402.78`
  - Video extension id: `depomaoampjldekljficpiodoghmomba`
  - Site-exit extension id: `fjeacnefpclmnppdkikiejlkikmhjdpp`

Every run used a fresh temporary browser profile under the OS temp directory. No existing browser profile was reused. Profiles were removed after each run. All test hosts and media were served only on loopback (`127.0.0.1`) with dynamically allocated ports. DNS was mapped to loopback (`--host-resolver-rules=MAP * 127.0.0.1`). No external sites were contacted. Site-exit navigation tests used only local `.test` hostnames resolved to loopback; no real adult site was visited.

## 3. Video-frame inference acceptance (real model inference)

Harness: `tools/exact_zip_video_acceptance.py`

This is a dedicated harness. The old `exact_zip_video_test.py`, `ai_media_e2e_test.py` and `ai_sprint3_video_stress.py` were inspected but not run.

### Synthetic fixture

- File name: `abstract_colour_test_pattern.webm`
- Properties: 320 x 240, 8 fps, 80 frames, 10.0 s, VP8 (libvpx) in WebM, yuv420p, no audio, 72,944 bytes
- Content: abstract colour gradient with moving rectangle, ellipse and diagonal band. No people, no sexual imagery, no text, no third-party media. Generated locally with Pillow frames piped as rawvideo to ffmpeg/libvpx (ffmpeg 9.1-full_build).
- SHA-256 per run:
  - Chrome run: `4a66cb51b96779c6547a89959c26751d9b4d76d373b2fdea56f9716687a19e1b`
  - Edge run: `a3d0ef2007327be79e58004e873766354d6ff59025c472fc965981d249bcb8da`
  - Both files are 72,944 bytes with identical frame content. The WebM container embeds a creation timestamp, so the encoded bytes differ between runs.

### Result summary

| Check | Chrome | Edge |
| --- | --- | --- |
| Harness checks | **19 / 19 PASS** | **19 / 19 PASS** |
| Errors | 0 | 0 |
| Alerts (non-safe verdicts / redirects / queue failures) | 0 | 0 |
| Model initialization | success, 1740 ms | success, 2123 ms |
| Execution provider | wasm | wasm |
| Same-origin playing + decoded frames | true (`readyState=4`, `currentTime=0.6987`, `totalVideoFrames=10`) | true (`readyState=4`, `currentTime=0.8049`, `totalVideoFrames=11`) |
| Same-origin scanned frames (activity delta) | `videoFramesScanned +4` | `videoFramesScanned +4` |
| Same-origin `videoFramesFlagged` delta | 0 | 0 |
| Same-origin inference counters | `inferenceCompleted +4`, `modelInferenceCompleted +4`, `preprocessingCompleted +4` | `inferenceCompleted +4`, `modelInferenceCompleted +4`, `preprocessingCompleted +4` |
| Same-origin independently sampled frame gaps | 2015 ms, 1103 ms | 1379 ms, 1112 ms |
| Same-origin latency | avg 597.75 ms, max 1240 ms (runtime avg after 587 ms) | avg 525 ms, max 1040 ms (runtime avg after 521 ms) |
| Same-origin failures / timeouts / queue failures / unavailable captures | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Pause quiet window (3.5 s) | `videoFramesScanned +0`, `inferenceCompleted +0`, pausedTicks +2 | `videoFramesScanned +0`, `inferenceCompleted +0`, pausedTicks +2 |
| Resume | sampling resumed: `videoFramesScanned +2`, `inferenceCompleted +2`, ~1404 ms | sampling resumed: `videoFramesScanned +2`, `inferenceCompleted +2`, ~2621 ms |
| Removal quiet window (3.5 s) | `+0 / +0`, workload record marked `removed=true`, video element gone | `+0 / +0`, workload record marked `removed=true`, video element gone |
| Cross-origin no CORS | video played; `unavailableCaptures +1`, `videoFramesScanned +0`, `inferenceCompleted +0`, `modelInferenceCompleted +0`, unusableCaptures=2 | video played; `unavailableCaptures +1`, `videoFramesScanned +0`, `inferenceCompleted +0`, `modelInferenceCompleted +0`, unusableCaptures=2 |
| Cross-origin with CORS + `crossOrigin="anonymous"` | `videoFramesScanned +2`, `inferenceCompleted +2`, `modelInferenceCompleted +2`, unavailableCaptures +0 | `videoFramesScanned +3`, `inferenceCompleted +3`, `modelInferenceCompleted +3`, unavailableCaptures +0 |
| Multi-video: all 3 videos sampled | 3 tracked, initial `framesCompleted=[1,1,2]`, scenario scanned +24, inference +24 | 3 tracked, initial `framesCompleted=[2,2,2]`, scenario scanned +24, inference +24 |
| Multi-video: pause v1 | paused record sent +0 (pausedTicks +3); other two sent +4 and +4 | paused record sent +0 (pausedTicks +3); other two sent +3 and +2 |
| Multi-video: remove v2 | removed record sent +0 (`removed=true`); remaining playing video sent +4 | removed record sent +0 (`removed=true`); remaining playing video sent +5 |
| Multi-video failures / timeouts / queue failures / unavailable captures | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Total runtime inference counters across run | `inferenceCompleted +33`, `modelInferenceCompleted +33`, `preprocessingCompleted +33`; failures/timeouts/queueFailures 0 | `inferenceCompleted +33`, `modelInferenceCompleted +33`, `preprocessingCompleted +33`; failures/timeouts/queueFailures 0 |

Per-scenario counter deltas are measured from fresh activity snapshots (activity reset before each scenario) and cumulative offscreen runtime counters. The same-origin and CORS paths produced actual model inference (`inferenceCompleted` and `modelInferenceCompleted` both increased by the number of completed frame classifications). The no-CORS path never incremented successful inference counters and was recorded as an unavailable capture.

Verdicts: all synthetic abstract frames produced safe / unmarked results (`videoFramesFlagged` delta 0 in both browsers). No verdicts were forced. The model's verdicts are recorded as-is.

Hypothesis limit: this proves technical execution of packaged video-frame inference on harmless synthetic video. It is not an AI accuracy benchmark and does not establish AI accuracy.

### Video evidence files

- `evidence/sprint32_3/video_inference_chrome.json` (19/19 pass)
- `evidence/sprint32_3/video_inference_edge.json` (19/19 pass)
- `evidence/sprint32_3/video_inference_chrome_stdout.txt`, `video_inference_chrome_browser.log`
- `evidence/sprint32_3/video_inference_edge_stdout.txt`, `video_inference_edge_browser.log`
- Screenshots:
  - `evidence/sprint32_3/screenshots/video_same_origin_chrome.png`, `..._edge.png`
  - `evidence/sprint32_3/screenshots/video_cross_origin_no_cors_chrome.png`, `..._edge.png`
  - `evidence/sprint32_3/screenshots/video_cross_origin_cors_chrome.png`, `..._edge.png`
  - `evidence/sprint32_3/screenshots/video_multi_before_chrome.png`, `..._edge.png`
  - `evidence/sprint32_3/screenshots/video_multi_after_chrome.png`, `..._edge.png`

Browser logs contain only browser startup/registry/telemetry messages (Chrome external registry loader messages, Edge mojo/task-manager/identity messages). No extension runtime errors were logged.

## 4. Automatic site-exit acceptance (policy/navigation test with synthetic verdict injection)

**Important label: these results are site-exit policy and navigation acceptance using synthetic verdict injection. They do not prove that the AI classified any content correctly and are not AI inference evidence.**

Harness: `tools/site_exit_acceptance_test.py` (existing harness, run unchanged with explicit `--expected-zip-sha` to override its obsolete default). The harness extracts a temporary test copy of the exact ZIP and appends a test-only verdict hook to the temporary copy of `content.js`, plus a test-only delay in the temporary copy of `background.js` for the navigation-race test. The actual ZIP and repository extension files were not modified. The test sends synthetic verdicts via the hook; it does not run AI inference.

| Check | Chrome | Edge |
| --- | --- | --- |
| Suite result | **21 / 21 PASS** | **21 / 21 PASS** |
| Errors | 0 | 0 |
| ZIP SHA verified | yes (`5ccd83f6…`) | yes (`5ccd83f6…`) |

All 21 checks passed in both browsers:

1. ZIP SHA-256 matches expected — PASS (both)
2. Extension loaded — PASS
3. Extension page opened — PASS
4. Mode `off`: explicit verdict does not redirect — PASS
5. `explicit_only`: suggestive verdict does not redirect — PASS
6. `explicit_only`: explicit verdict redirects to AI block page — PASS
7. Block page explains the AI redirect — PASS (`AI Protection Triggered`, "PornGuard AI detected content matching your protection settings and left the website.", "Close this tab")
8. Block page shows explicit category — PASS (`Detected category: Explicit content.`)
9. AI block page close action closes the block-page tab — PASS
10. `explicit_and_suggestive`: suggestive verdict redirects — PASS
11. Block page shows suggestive category — PASS (`Detected category: Suggestive content.`)
12. No redirect on safe — PASS
13. No redirect on uncertain — PASS
14. No redirect on inference failure — PASS
15. No redirect on invalid verdict — PASS
16. No redirect on model unavailable — PASS
17. Allowlisted site is protected from automatic exit — PASS
18. `blockAdult` off: no automatic exit — PASS
19. Nested frame positive redirects the originating top-level tab — PASS
20. Repeated detections redirect once and do not loop — PASS (one block-page tab)
21. Navigation race never redirects a tab that moved to another origin — PASS

All navigation used local `.test` hostnames resolved to loopback. No real adult websites were contacted.

Site-exit evidence files:

- `evidence/sprint32_3/site_exit_chrome.json`, `site_exit_chrome_stdout.txt`
- `evidence/sprint32_3/site_exit_edge.json`, `site_exit_edge_stdout.txt`

## 5. Source-level regression checks

Run in the fresh worktree at `ee59a587f05083f656142ea82e0a848d4942f055` without modifying runtime code:

| Command | Output | Exit code |
| --- | --- | --- |
| `bun tools/site_exit_policy_test.mjs` | `passed=12 failed=0` | 0 |
| `bun tools/ai_site_exit_and_video_sampling_source_test.mjs` | `passed=19 failed=0` | 0 |

## 6. Failures, fixes and notes

- First Chrome video harness run was 18/19. The only failed check was "at least 3 independently sampled frames scanned": `videoFramesScannedDelta=3` and inference counters matched, but the harness read `pageWorkload` before the content script's 400 ms debounced write included the third `frameTimes` entry. The fix was harness-only: wait 0.9 s for the debounced workload write before reading it (and 0.8 s after resume). No runtime code was changed. Chrome and Edge were then rerun and each passed 19/19; the evidence files are from the final 19/19 runs.
- No inference failures, timeouts, queue failures or unavailable-capture misclassifications were observed.
- No non-safe verdicts or site-exit redirects were triggered by the synthetic video frames in the video tests (alerts: 0 in both browsers).
- Browser logs contain only normal browser startup/registry/telemetry messages; no extension errors.

## 7. Scope and remaining work

- No changes to extension runtime code.
- No model or model-weight replacement, no threshold or configuration changes, no retraining.
- No rebuild or modification of the verified ZIP.
- No merge to main, no public release, no store submission.
- `public_distribution_authorized=false`, `training_data_cleared=false`.
- `ai_accuracy_established=false`; synthetic tests are technical execution evidence only.
- `live_browser_acceptance_done` remains `false` until the remaining diagnostics and failure-probe work is complete. Diagnostics and failure-probe tests were not started, as instructed.

## 8. Instruction status

- Instruction 3 (exact-ZIP real image inference in Chrome and Edge): completed; `instruction3_live_acceptance_pending=false`.
- Instruction 4 (exact-ZIP video inference and site-exit acceptance in Chrome and Edge): completed in both browsers with 19/19 video checks and 21/21 site-exit checks per browser, and passing source-level checks.
- Remaining: diagnostics and failure-probe suites, and final acceptance decision update.
