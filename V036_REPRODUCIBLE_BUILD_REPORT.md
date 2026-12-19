# PornGuard AI V036 — Reproducible Build Report

Branch: release/v036-beta-reliability-gate
Base: release/v035-public-beta-package (aab0aa45c0a71a24d9fc0c6d412bc21039cc2dbe)

## Reproducibility method

`build.py` `write_extension_zip()` now normalizes all archive metadata:

- Stable file ordering (sorted by archive path).
- Fixed ZIP timestamp: 1980-01-01 00:00:00 for every member.
- Stable Unix file mode (0644) and create_system=3 for every member.
- Normalized paths (forward slashes, no absolute or `..` entries).
- Consistent compression (ZIP_DEFLATED, level 9).
- No temp, cache, `.part`, or machine-specific files.

## Verification

Two clean builds from the same commit produced byte-identical archives.

- Build 1 SHA-256: `6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee`
- Build 2 SHA-256: `6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee`
- Result: `cmp` reports identical bytes.

## Sidecars

- `dist/pornguard-ai-0.14.1-public-beta.zip.sha256` — checksum sidecar.
- `dist/pornguard-ai-0.14.1-public-beta-build-manifest.json` — build manifest.

## Historical evidence

The V035 artifact hash `f3379fc84eec20495cd44b4d3f1a6a487fbe0012d25b3a3a1b7b1849386c14a8` is preserved as historical evidence in V035 reports. The V036 rebuild normalizes archive metadata, so the V036 artifact has a new hash. The V035 hash is not overwritten or silently replaced; both are recorded.

## Build manifest contents

Source commit SHA, branch, extension version, build profile, build timestamp (UTC), archive SHA-256, archive file count (47), per-member path/size/SHA-256, Python version, Node version, build command, and test result summary.
