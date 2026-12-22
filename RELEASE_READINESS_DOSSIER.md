# Release Readiness Dossier

**Project:** PornGuard AI
**Sprint:** 35
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Project overview

PornGuard AI is a browser extension (Manifest V3) for Chrome and Edge. It blocks adult websites via DNR rules and classifies images using a local AI model (notsosafety-nano v0.10-preview, Apache-2.0).

## 2. Architecture

See OPERATIONAL_HANDOVER.md Section 1.

## 3. Model inventory

- Model: notsosafety-nano v0.10-preview.
- File: extension/models/notsosafety-nano.onnx (19,870,256 bytes).
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
- Labels: 4.
- Input: 256x256x3. Output: 1x4.
- Runtime: ONNX Runtime Web (WASM).

## 4. AI integration status

- Model loading: verified (smoke selftest).
- Inference: verified (smoke selftest).
- Image inspection: verified (content test 16/16).
- Classification: verified (smoke selftest verdicts).
- Error recovery: verified (fail-closed, timeout).
- Video inspection: implemented, partially verified (AI acceptance).
- Detection accuracy: NOT ESTABLISHED (no ground truth).

## 5. Browser compatibility

- Chrome 159.0.8154.113: smoke 17/17 pass.
- Edge 159.0.4402.72: smoke 17/17, AI acceptance 100/100, model-free 20/20, status 18/18, content 16/16, hardening 25/25.

## 6. Performance measurements

- Cold start: Chrome 179.6 ms, Edge 97.3 ms.
- Warm median: Chrome 198.55 ms, Edge 100.25 ms.
- Warm max: Chrome 216.9 ms, Edge 107.7 ms.
- AI init: 359 ms (Edge).
- Inference avg: 182 ms, max 285 ms (Edge).
- Timeouts: 0. Queue failures: 0.

## 7. Detection evaluation limitations

- No labelled evaluation dataset.
- Accuracy not established.
- Thresholds are provider defaults, not tuned.
- Violence threshold defined but unused.
- Synthetic fixtures only (software correctness, not real-world accuracy).

## 8. Security assessment

- CSP: script-src 'self' 'wasm-unsafe-eval'; object-src 'self'.
- Permissions: storage, declarativeNetRequest, alarms, offscreen.
- Host: <all_urls> (broad but necessary).
- Message validation: centralized, size-limited (20 MB).
- No telemetry or analytics.
- One external fetch (image classification, credentials: omit).
- No critical vulnerabilities found in code review.

## 9. Privacy assessment

- Processing is local (WASM in offscreen document).
- No image data persisted or logged.
- Diagnostics redact sensitive fields.
- No external data transmission except image fetch for classification.

## 10. Dependency inventory

- No npm dependencies.
- ONNX Runtime Web (vendored, 3 files).
- Public suffix list (LICENSE only).
- Model: notsosafety-nano v0.10-preview, Apache-2.0.

## 11. Reproducible-build evidence

- No build step. Source tree is the build.
- Model checksummed (SHA-256).
- Vendored files not checksummed (gap).
- Package created locally (dist/, gitignored).

## 12. Test results

See FINAL_ENGINEERING_EVIDENCE_REGISTER.md.

## 13. Open engineering issues

See ENGINEERING_BACKLOG.md.

## 14. External review requirements

- Independent security audit.
- Privacy policy review.
- Legal/rights clearance for model.
- Labelled evaluation dataset (requires legal review).

## 15. Technical vs legal readiness

Technical readiness: CONDITIONAL TECHNICAL GO (see final decision).
Legal readiness: NO-GO. training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.