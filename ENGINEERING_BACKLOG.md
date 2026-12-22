# Engineering Backlog

**Project:** PornGuard AI
**Sprint:** 35
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## P0 — Critical blockers

### P0-1: No labelled evaluation dataset
- Description: Detection accuracy cannot be measured without ground-truth labels.
- Technical impact: Cannot claim any detection quality.
- Affected files: N/A (data, not code).
- Reproduction: Sprint 32 reports.
- Recommended solution: Acquire a legally cleared, labelled dataset via separate legal/rights review.
- Dependencies: Legal review.
- Acceptance criteria: Labelled dataset with documented provenance and consent.

### P0-2: Model rights not cleared
- Description: notsosafety-nano v0.10-preview is third-party; independent rights clearance not established.
- Technical impact: Cannot distribute without legal risk.
- Affected files: extension/models/notsosafety-nano.onnx, model_provenance.json.
- Recommended solution: Complete legal/rights review.
- Dependencies: Legal workstream.
- Acceptance criteria: Written clearance from rights holder.

## P1 — High priority

### P1-1: Timeout recovery test harness broken (still open)
**Sprint 36 status:** Unresolved. Dynamic provider injection fails. 4/14 pass.
- Description: Dynamic import injection fails; 4/14 pass.
- Technical impact: Timeout recovery not verified.
- Affected files: tools/browser_timeout_recovery_test.py.
- Recommended solution: Fix test provider injection mechanism.
- Acceptance criteria: 14/14 pass.

### P1-2: Lifecycle test stale model reference
- Description: References nudenet-320n.onnx which does not exist.
- Technical impact: Lifecycle test cannot run.
- Affected files: tools/browser_lifecycle_test.py.
- Recommended solution: Update to notsosafety-nano.onnx.
- Acceptance criteria: Test runs and passes.

### P1-3: No runtime model checksum verification
- Description: Model file is not checksummed at load time.
- Technical impact: Tampered model could run undetected.
- Affected files: extension/model_notsosafety.js.
- Recommended solution: Add SHA-256 check before loading.
- Acceptance criteria: Load fails if checksum mismatches.

## P2 — Medium priority

### P2-1: Vendored ONNX Runtime not version-pinned
- Description: No lockfile or checksum for ort files.
- Technical impact: Reproducibility gap.
- Affected files: extension/vendor/ort/.
- Recommended solution: Add checksums and version file.
- Acceptance criteria: Checksums verified in build.

### P2-2: Memory/CPU not measured
- Description: No memory or CPU measurements exist.
- Technical impact: Resource consumption unknown.
- Affected files: N/A.
- Recommended solution: Add measurement to perf test.
- Acceptance criteria: Memory and CPU reported.

### P2-3: Chrome AI acceptance not run
- Description: AI acceptance harness is Edge-only.
- Technical impact: Chrome inference not fully tested.
- Affected files: tools/browser_ai_acceptance_test.py.
- Recommended solution: Add Chrome support.
- Acceptance criteria: 100/100 pass on Chrome.

## P3 — Low priority

### P3-1: Public suffix list completeness
- Description: Only LICENSE file present; list may be incomplete.
- Technical impact: Domain classification accuracy.
- Affected files: extension/vendor/public_suffix_list/.
- Recommended solution: Verify and complete the list.
- Acceptance criteria: Full list present and checksummed.

## Future enhancements

- Multi-thread WASM (requires crossOriginIsolated).
- Bounding box detection (not implemented).
- Multi-model consensus (not implemented).