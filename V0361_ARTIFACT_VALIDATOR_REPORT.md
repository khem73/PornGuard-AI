# PornGuard AI V036.1 — Artifact Validator Report

ZIP: dist/pornguard-ai-0.14.1-public-beta.zip
SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## Hardening changes

- Missing build-manifest sidecar is now a hard failure (was a NOTE).
- Manifest verification: source commit, branch, build profile, extension version,
  file count (archive_file_count), exact member path set, per-member size and SHA-256.
- Manifest description assertions now explicitly check AI image detection unavailable,
  AI video analysis unavailable, and no claim of model-free AI inference active.
- Safe extraction: archive metadata inspected first; unsafe paths abort extraction;
  resolved destinations verified inside the temp directory; temp files cleaned in all paths.
- Negative tests: tools/public_beta_artifact_test_cases.py (16 cases, all PASS).

## Positive result

tools/public_beta_artifact_test.py: 39 PASS, 0 FAIL.

## Negative results

All 15 invalid cases rejected; the genuine ZIP passed (positive case).
