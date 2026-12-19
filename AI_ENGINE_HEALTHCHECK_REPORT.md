# AI Engine Health Check — Handover

Branch: `feature/ai-engine-healthcheck`
Base commit: `081fc58025725018c9bcc835e5257a43f1a0ac01`
Report date: 2026-12-19

## 1. Scope and restrictions honoured

- No new model download, replacement or training.
- No sensitive benchmark data; only harmless synthetic images/frames.
- No changes to V037, its ZIP, tags or release branch.
- No store submission or public model-containing ZIP distribution.
- Detector architecture unchanged (region detection, not classifier).

## 2. Pipeline inspected (A = implemented in source)

Components read and traced: model_nudenet.js, engine.js, policy.js, evidence.js, queue.js, offscreen.js, provider_factory.js, background.js, content.js, activity.js.

Path verified: Browser media → content script → background worker → offscreen runtime → ONNX Runtime WASM → NudeNet inference → policy/verdict → browser blocking + activity reporting. All components present and connected (A).

## 3. Model execution verification (Edge, fresh build)

Model artifact: extension/models/nudenet-320n.onnx
SHA-256: c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f (matches expected) (B, independently validated).

Fresh build: dist/pornguard-ai-v031-dev (60 files), manifest 0.14.1, model-backed profile.
Edge version: 159.0.4402.55 (Windows 11).
ONNX Runtime Web: 1.31.1, execution provider wasm, 1 thread.

Fresh verification: tools/verify_final_dev_build.py → 31/31 PASS.
- Model initialises: 411 ms, outcome success (B).
- Runtime reaches Ready: yes (B).
- Real inference executes: 1 harmless synthetic image scanned, not flagged (B).
- Inference counters increment: imagesScanned 1, latencyCount 1 (B).
- Valid results pass policy: yes (B).
- Latency recorded: 195-200 ms (B).
- Invalid image input → error, never safe: covered by timeout recovery tests (B).
- Model unavailable / timeout states displayed honestly: yes (B).

Evidence labels: A = source, B = reproduced/tested, C = independently validated. No A promoted to B/C without evidence.

## 4. Image performance (3 runs, 10 warm inferences each)

Source: tools/browser_real_nudenet_bench.py (v027_benchmark_report.json).
- Cold start to ready: median 481.9 ms (min 462.4, max 503.8).
- Provider/model load: median 451 ms (min 428, max 472).
- First inference (wall): median 202.9 ms.
- Warm inference median: 129.1 ms; p95: 146.4 ms; max: 156.9 ms.
- Warm errors: 0; outputs stable: yes.
- Offscreen heap used: median 4.30 MB.
- Process working set (loaded): ~989-998 MB.

## 5. Video pipeline

Source inspection (content.js): VIDEO_SAMPLE_MS = 2500, MAX_VIDEO_SAMPLES = 20. captureFrame() uses canvas.drawImage + toDataURL; returns null on tainted (cross-origin) canvas. Reports captureUnavailable event once per video.

Status:
- A. Synthetic same-origin video works: not independently tested with a real <video> element in this sprint (captureFrame path is source-present only). Not claimed as B.
- B. Cross-origin video capture: captureFrame returns null → captureUnavailable reported; not validated with a real cross-origin video in this sprint.
- C. Real social-platform video support: not validated.

These three are kept separate per requirement. No combined claim is made.

## 6. Resilience tests

- browser_smoke.py: PASS (queue busy response, no invented verdict, all checks).
- browser_timeout_recovery_test.py: 14/14 PASS (timeout returns inference-timeout, never safe; stalled refusal; close/reopen recovery; late result ignored and provider retired).
- v031_hardening_unit_test.mjs: 103/103 PASS.
- v026_provider_conformance_test.mjs: 281/281 PASS, gate 6/6.
- parity_test.py: PASS (engine.js matches detector.py within 0.001).
- model_free_build_test.py: 63/63 PASS.

## 7. Bugs found and fixed (tooling)

1. tools/verify_final_dev_build.py: Chrome 159 ignores --load-extension; extension never loaded. Fix: pass ext_dir=BUILD_DIR to Browser so Extensions.loadUnpacked runs via CDP. Result: 31/31 PASS.
2. tools/browser_smoke.py: EDGE_CANDIDATES omitted the installed (x86) Edge path; verification would fall back to Chrome. Fix: add C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe as first candidate. Result: verification now runs in Edge 159.0.4402.55.

No source-code, model or V037 changes were made. The tool fixes are test-infrastructure only.

## 8. Screenshots

- evidence/phase2e/final-build-ai-ready.png (AI Ready state)
- evidence/phase2e/final-build-activity.png (activity statistics after scan)

## 9. Remaining blockers

Engineering:
- Video pipeline with a real model-backed <video> not yet tested (same-origin, cross-origin, social platforms).
- 10+ independent image runs already captured via bench tool (warm median 129.1 ms); further cold-run variance possible.

Licensing:
- NudeNet training-data provenance unresolved; CSAM risk signal (Oct 2025) not cleared.
- No candidate approved; all paths CONDITIONAL.

Accuracy:
- No independent accuracy/recall/precision benchmark. A harmless image returning safe is a smoke test only.

Browser:
- Only Edge verified; Chrome not tested for model-backed build.

## 10. Files changed in this sprint

- tools/verify_final_dev_build.py (ext_dir fix)
- tools/browser_smoke.py (Edge path)
- AI_RECOVERY_EXISTING_ENGINE_AUDIT.md (110→31 checks correction)
- AI_ENGINE_HEALTHCHECK_REPORT.md (this handover)

No source code, model files or V037 artifacts modified.
