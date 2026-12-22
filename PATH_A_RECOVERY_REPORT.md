# PATH A — EXISTING BUILD RECOVERY AND RELEASE QUALIFICATION REPORT

Date: 2026-12-22
Source revision: 3ff878f5c806c21c712159d773aca556968f8025 (Sprint 43); review branch HEAD 7ac970d (Path A fix)
Branch pushed: origin/review/path-a-recovery (no merge to master)

## 1. Repository recovery

Commit chain verified (parent links):
- Sprint 40 5f20bb0e8efff91f88d4fc975bf157ffcd66c48e (parent 83e68a5, Sprint 39)
- Sprint 41 eaaab05fdf6a17fdf1a9c4a8a519fcf2aa23053a (parent 5f20bb0, Sprint 40)
- Sprint 42 a682979e129b46d3e23e82990b23d3ebc9418b8d (parent eaaab05, Sprint 41)
- Sprint 43 3ff878f5c806c21c712159d773aca556968f8025 (parent a682979, Sprint 42)

Remote origin/fix/sprint29-final-ai-release-candidate was at 13df8f4 (Sprint 36); local was 7 commits ahead, now pushed to review/path-a-recovery. Working tree had 7 modified evidence PNGs and 1 untracked smoke report; stashed, verified clean, pushed, restored.

Legal flags unchanged: training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.

## 2. Exact build recovery

ZIP hashes verified:
- dist/pornguard-ai-0.14.1-public-beta.zip: 0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c (5,352,569 bytes, 72 files) - matches reported.
- dist/pornguard-ai-0.14.2-model-backed.zip: 23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7 (27,424,869 bytes, 88 files) - matches reported.

SHA-256 sidecar files (.sha256) match. release_manifest_consistency_test.py: OK (13/13).

Reproducible build: python tools/package_extension.py packages extension/ into dist/pornGuard-ai-<version>.zip using ZIP_DEFLATED. Build manifest records source_commit (currently 15c58cb, stale vs current HEAD 3ff878f - gap noted).

## 3. Engineering gap closure

### Chrome/Edge model-backed acceptance
- Chrome: 27/27 pass (package_zip_browser_test.py, model-backed zip).
- Edge: 27/27 pass.

### Memory-test harness
- Fixed invalid-sender harness (sender now chrome-extension URL) and updated provider/model/version to notsosafety-nano-experimental / notsosafety-nano / v0.10-preview, photo_score, moderationProfile.
- All phases pass: phase 1 (8/8), phase 2 (8/8), phase 3 (8/8), phase 4 (13/13), phase 5 (4/4).

### Model checksum negative tests
- Code path verified by inspection: model_notsosafety.js compares SHA-256 and size, throws model-sha-mismatch / model-size-mismatch. Positive path exercised by browser smoke (27/27). Runtime tamper test not run (would require modifying packaged model).

### ONNX Runtime pinning
- Bundled ONNX Runtime Web 1.31.1 (vendor/ort). Hashes not yet pinned in code (P2 gap). SBOM records pkg:npm/onnxruntime-web@1.31.1.

### CPU/memory/latency
- browser_perf_test.py requires v0.13.0 baseline zip (not present) - not run. Perf numbers not measured this pass.

### Video acceptance
- Not re-run this pass; sprint6 video reports exist in tools/. Behavior: video frames classified via classifyBytes with mediaKind video_frame; unsupported paths documented in prior reports.

### Blocklist provenance
- Combined adult.json SHA 6d8a1e24... (540 rules) verified.
- StevenBlack snapshot SHA 87111b33... verified.
- OISD snapshot SHA c2feab31... verified.
- Model SHA 28618498... size 19870256 verified.

## 4. Remaining blockers

- Repro build manifest source_commit stale (15c58cb vs 3ff878f).
- ONNX Runtime checksums not pinned in code (P2).
- Perf/memory/latency numbers not measured (baseline missing).
- Video acceptance not re-executed this pass.
- Legal flags unchanged; public distribution NO-GO (20 blockers, 6 P0).
