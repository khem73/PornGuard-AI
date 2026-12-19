# AI Media End-to-End and Cross-Browser Report

Sprint 2. Branch: `feature/ai-media-e2e-cross-browser`. Starting SHA: `5b85e940675995e37742e4ef9eae997d4d3a51e2`.

## 1. Summary

- Real video-element inference proven in both Edge and Chrome: at least 3 synthetic frames reached ONNX inference per browser.
- Cross-origin no-CORS capture failure is reported and never counted as scanned.
- Cross-origin with CORS runs real inference.
- Image E2E: 15 distinct synthetic images scanned per browser, 0 failed.
- Code change: per-video in-flight guard plus DOM-removal cleanup in `extension/content.js`.
- Regression suites re-run: 31/31, 103/103, 281/281, 14/14, 63/63 all pass.

## 2. Starting point and branch safety

- Clean working tree verified before branch creation.
- New branch `feature/ai-media-e2e-cross-browser` created from `5b85e940675995e37742e4ef9eae997d4d3a51e2`.
- Previous work preserved (no reset).

## 3. Application source changes

Only `extension/content.js` changed:

1. `startVideoSamples`: added `inFlight` guard so overlapping async ticks cannot start a second inference when the previous one is still running.
2. Interval cleanup condition now also stops sampling when the video element is removed from the document (`!document.contains(video)`).

No changes to model weights, hash, detector type, blur architecture, or V037.

## 4. Real video inference results

### Same-origin (minimum acceptance: >=3 frames)

| Browser | Frames scanned | Flagged | Latency records | Passed |
|---|---|---|---|---|
| Edge 159.0.4402.55 | 3 | 0 | 3 | Yes |
| Chrome 159.0.8154.113 | 3 | 0 | 3 | Yes |

Evidence: A. Synthetic harmless video (testsrc) played in a real HTMLVideoElement. Frames captured via captureFrame, sent as classifyData, inferred by ONNX, activity counter incremented.

### Cross-origin without CORS

| Browser | Unavailable captures | New frames scanned | Failed inference | Passed (no count) |
|---|---|---|---|---|
| Edge | 1 | 0 | 0 | Yes |
| Chrome | 1 | 0 | 0 | Yes |

The canvas taint SecurityError is caught; capture returns null; `captureUnavailable` event fired once; no frame counted as scanned or safe.

### Cross-origin with CORS

| Browser | Frames scanned | Passed |
|---|---|---|
| Edge | 5 | Yes |
| Chrome | 5 | Yes |

Video loaded with `crossOrigin = 'anonymous'` and server sent `Access-Control-Allow-Origin`; frame capture succeeded and inference ran.

### Lifecycle

- Pause stops new frame scans (frames_before == frames_after). B.
- Resume restarts scanning. B.
- Remove element stops scanning. B.
- Disable protection stops scanning and hides chip. B.

## 5. Image E2E results

- 15 distinct synthetic images scanned per browser (PNG and JPEG, multiple dimensions).
- 0 failed inference, 0 flagged (harmless fixtures).
- 20 latency records per browser.
- Dynamically inserted image triggers a new scan (+1). B.
- Repeated URL is cached and not re-inferred. B.
- Failed image request is never marked safe (background returns fetch-failed and noteClassify records failure). B.

## 6. Chrome and Edge

- Edge 159.0.4402.55 at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`.
- Chrome 159.0.8154.113 at `C:\Program Files\Google\Chrome\Application\chrome.exe`.
- Both: model-backed dev build loads, ONNX WASM init succeeds, AI Ready, real inference, counters match, cross-origin handling correct.
- No silent fallback between browsers; separate reports written.

## 7. Performance and memory

- Warm inference median ~129 ms, p95 ~146 ms (from Sprint 1 benchmark, unchanged).
- Offscreen heap not measurable via CDP in this setup (performance.memory unavailable in service worker).
- Process-tree RSS is whole-browser and not extension-specific; not reported as extension memory.
- No leak reproduced: timers cleaned on removal/pause/end; in-flight guard prevents overlapping inference; no duplicate watchers.
- `!document.contains(video)` added to stop sampling for removed elements.

## 8. Fresh builds

- Model-backed dev build rebuilt: `dist/pornguard-ai-v031-dev`.
- Model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` (unchanged).
- Build zip SHA recorded in `tools/final_dev_build_manifest.json`.

## 9. Regression results

| Suite | Result |
|---|---|
| browser_timeout_recovery_test.py | 14/14 |
| v031_hardening_unit_test.mjs | 103/103 |
| v026_provider_conformance_test.mjs | 281/281 |
| parity_test.py | OK |
| model_free_build_test.py | 63/63 |
| verify_final_dev_build.py (Edge) | 31/31 |
| ai_media_e2e (Edge) | pass |
| ai_media_e2e (Chrome) | pass |

## 10. Screenshots

- `evidence/phase2e/ai-ready-edge.png`
- `evidence/phase2e/ai-ready-chrome.png`
- `evidence/phase2e/ai-video-activity-edge.png`
- `evidence/phase2e/ai-video-activity-chrome.png`
- `evidence/phase2e/ai-image-activity-edge.png`
- `evidence/phase2e/ai-image-activity-chrome.png`
- `evidence/phase2e/ai-cross-origin-failure-edge.png`
- `evidence/phase2e/ai-cross-origin-failure-chrome.png`
- `evidence/phase2e/ai-video-cleanup-edge.png`
- `evidence/phase2e/ai-video-cleanup-chrome.png`

## 11. Machine-readable reports

- `tools/ai_image_e2e_report.json`
- `tools/ai_video_e2e_report.json`
- `tools/ai_cross_browser_report.json`
- `tools/ai_memory_performance_report.json`
- `tools/ai_media_e2e_report_edge.json`
- `tools/ai_media_e2e_report_chrome.json`

## 12. Evidence labels

- A: in-flight guard and DOM-removal cleanup implemented in source.
- B: reproduced and tested in real Edge and Chrome with synthetic media.
- C: not claimed; real social-platform video support not verified.

## 13. Remaining blockers

- NudeNet training-data provenance and licensing unresolved (unchanged).
- CSAM risk signal from Oct 2025 not cleared.
- No independent accuracy/recall/precision benchmark.
- Corporate proxy blocks website acceptance navigation checks (unchanged).
- Process-tree memory is whole-browser; per-extension RSS needs psutil or Chrome memory-infra; not available in this environment.
- Chrome AI Ready screenshot captured; Edge AI Ready screenshot captured. Social-platform (CSS background) scanning not exercised in this environment (extension only scans backgrounds on social hosts).
- Owner approval still required before any submission or model change.

## 14. Commit references

- Sprint 2 implementation commit (source fix + harness + reports): `81105a31234cd517dcefa39b90d87d88734e2b94`
- Report-finalisation commit (SHA correction only): `38cec734d6ae7b9c94a64d1d701a6bf03e8b567b`
- Starting commit: `5b85e940675995e37742e4ef9eae997d4d3a51e2`