# Operational Handover

**Project:** PornGuard AI
**Sprint:** 35
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Architecture

PornGuard AI is a browser extension (Manifest V3) for Chrome and Edge. It blocks adult websites and classifies images using a local AI model.

Components:
- background.js: service worker, DNR rules, message routing, image classification.
- content.js: DOM observer, image detection, blur application, video sampling.
- offscreen.js: hosts ONNX Runtime WASM, runs inference.
- model_notsosafety.js: model loading, preprocessing, inference, evidence validation.
- moderation_policy.js: threshold application, verdict logic.
- ai_orchestrator.js: queue management, provider lifecycle.
- message_validation.js: message type and size validation.

## 2. AI inference flow

1. content.js detects an image element.
2. content.js sends classifyBytes message to background.js.
3. background.js validates and routes to offscreen.js.
4. offscreen.js loads model (if not loaded), preprocesses image, runs ONNX inference.
5. model_notsosafety.js returns verdict (safe/explicit/suggestive/uncertain) with scores.
6. background.js applies policy (moderation_policy.js).
7. content.js receives verdict and applies blur if needed.

## 3. Model loading

- Model file: extension/models/notsosafety-nano.onnx (19.9 MB).
- Loaded via fetch(chrome.runtime.getURL(...)) in offscreen document.
- ONNX Runtime Web (WASM) executes inference.
- Execution provider: wasm. Threads: 1 (single-thread due to no crossOriginIsolated).

## 4. Image processing flow

1. Image element detected in DOM.
2. Image bytes fetched (credentials: omit) or captured from canvas.
3. Bytes sent as base64 in classifyBytes message.
4. Offscreen decodes, resizes to 256x256, normalizes.
5. ONNX inference produces 4 scores.
6. Evidence validated (shape, range, finiteness).
7. Verdict returned.

## 5. Settings and storage

- chrome.storage.local for settings, rules, activity, memory cache.
- Settings: sensitivity (gate/block/strict), enabled domains, blur strength.
- Activity: counts and latency (no image content).

## 6. Error handling

- Missing model: ai-unavailable, never safe (fail-closed).
- Invalid input: error, not safe.
- Queue overflow: busy, no invented verdict.
- Timeout: inference-timeout, provider retired.
- Cross-origin capture: counted as unavailable.

## 7. Build process

No build step. Source tree is the build. Load extension/ as unpacked extension.

## 8. Test execution

- Smoke: python tools/browser_smoke_test.py (Edge) or --browser chrome.
- AI acceptance: python tools/browser_ai_acceptance_test.py.
- Model-free: python tools/browser_model_free_test.py.
- Status: python tools/browser_status_test.py.
- Content: python tools/browser_content_test.py.
- Security audit: python tools/security_audit_check.py.
- Evaluation: python tools/ai_evaluation_check.py.
- Package: python tools/package_extension.py.

## 9. Debugging

- Check offscreen console for model loading errors.
- Check background service worker console for message routing.
- Use dashboard diagnostics for queue and latency stats.
- AI acceptance test captures screenshots in evidence/.

## 10. Known limitations

- Detection accuracy not established (no ground truth).
- Timeout recovery test has pre-existing harness issue.
- Lifecycle test references stale model file.
- Memory/CPU not measured.
- P95/P99 not computed.
- Single-thread WASM (no crossOriginIsolated).
- Model rights not independently cleared.

## 11. How to continue development

1. Clone the repository.
2. Verify model SHA-256.
3. Load extension/ as unpacked in Chrome/Edge.
4. Run smoke tests to verify baseline.
5. Make changes.
6. Run relevant tests.
7. Run security_audit_check.py.
8. Run release_manifest_consistency_test.py.
9. Commit and push.