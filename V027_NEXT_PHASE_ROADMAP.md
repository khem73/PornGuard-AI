# V027 Next Phase Roadmap

Status: V027 complete at a clean tested checkpoint. No push, no public ZIP, no
store submission, no model weights downloaded.

## Completed in V027

1. Baseline validation and checkpoint check (branch
   `v027-real-provider-validation`).
2. Real NudeNet inference through the unchanged production factory, offscreen
   runtime, bundled ONNX Runtime WASM and bundled weights in Edge
   (`V027_REAL_NUDENET_EDGE_PIPELINE_REPORT.md`).
3. Five-run Edge benchmark with model load, inference latency, process memory
   and JS heap (`V027_REAL_NUDENET_EDGE_BENCHMARK.md`).
4. Bounded 10 s inference deadline, stale/late result drop, stalled-provider
   refusal and retirement recovery (`V027_INFERENCE_TIMEOUT_AND_RECOVERY.md`).
5. Runtime allowlist rename and approval separation
   (`V027_PROVIDER_APPROVAL_SEPARATION.md`).
6. Stricter technical and licensing release gates
   (`V027_PROVIDER_RELEASE_GATES.md`).
7. Current primary-source rights status for all four candidates
   (`V027_CURRENT_MODEL_RIGHTS_STATUS.md`).
8. Timeout privacy recheck (`V027_PROVIDER_TIMEOUT_PRIVACY_REVIEW.md`).
9. Engineering readiness and validation results
   (`V027_FINAL_ENGINEERING_READINESS.md`, `V027_VALIDATION_RESULTS.md`).

## Priority order for next phase

1. **Rights resolution for NudeNet (owner/legal):** seek written clarification
   on the exact `320n.onnx` weights, ONNX export, training provenance and
   advertising-supported distribution. Prepare package notices/licence texts
   only in a separately authorized release change; do not modify frozen
   v0.14.1.
2. **Distribution-route decision:** keep public release blocked until legal
   review resolves AGPL/Ultralytics/PyPI-MIT questions and package notice
   obligations.
3. **Optional runtime hardening only if authorized:** investigate whether a
   worker-based runtime can provide true cancellation or isolate a blocking
   WASM call, with CSP/permission/performance review. This is a design task, not
   a promise; do not add multiple model instances or new permissions casually.
4. **Alternative models:** do not integrate Owen XS, NotSoSafety Nano or
   NotSoSafety Small while their rights gates are blocked. If research
   continues, keep it synthetic/tools-only and do not download weights or train
   models.
5. **Future provider registration:** use `V027_PROVIDER_RELEASE_GATES.md` for
   any candidate. Real browser test must run the real provider and weights, not
   a synthetic substitute. Record Part A and Part B separately.
6. **Validation hygiene:** keep new tests in `tools/run_validation.py`, keep
   generated browser reports out of version control, keep frozen hashes
   checked, and stop at a clean tested checkpoint.

## Blocked until separately authorized

- Public release ZIP, store submission, remote push, remote updates.
- Telemetry, analytics, ads infrastructure, paid services.
- Any production threshold, preprocessing or NudeNet score-mapping change.
- Integrating any alternative model or downloading new weights.
- Modifying frozen v0.14.1.
