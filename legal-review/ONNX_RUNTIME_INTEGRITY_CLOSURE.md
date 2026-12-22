# ONNX Runtime Web — Technical Integrity Closure

Date: 22 December 2026
Status: RESOLVED for build-time version/hash/size pinning; per-release re-verification remains mandatory.

## 1. Verified source controls

In build.py:
- ORT_VERSION is pinned to 1.31.1.
- ORT_BASE includes the exact package version in the CDN path.
- ORT_EXPECTED contains a SHA-256 and expected byte size for each of the three bundled assets.
- The shared download() function accepts expected_sha256 and expected_size.
- A cached file is reused only when both its current size and SHA-256 equal the pinned values.
- A newly downloaded file is accepted only after the actual size and SHA-256 match; otherwise the build raises an error and does not replace the destination with the bad temporary file.
- The build path passes the per-asset expected hash and size for every ORT_FILES entry.

## 2. Exact expected assets

| Asset | SHA-256 | Size (bytes) |
|---|---|---:|
| vendor/ort/ort.wasm.min.mjs | c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234 | 53,725 |
| vendor/ort/ort-wasm-simd-threaded.mjs | 30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3 | 24,738 |
| vendor/ort/ort-wasm-simd-threaded.wasm | 4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d | 14,848,852 |

These values match tools/onnx_runtime_integrity.json.

## 3. Scope and limitations

This closes the specific blocker that the runtime was not version-pinned or checksum-verified at build time.

It does NOT claim:
- that the browser extension verifies these files at runtime;
- that Emscripten and musl transitive component identities have been fully established;
- that the SBOM and every final distribution profile have been independently regenerated from a clean checkout;
- that ONNX Runtime licensing or every third-party notice has received independent legal review.

The exact final ZIP must still be rehashed against the source and integrity record for each release candidate.

## 4. Register status

LB-18 is marked RESOLVED_TECHNICAL in MASTER_LEGAL_BLOCKER_REGISTER.json. The public distribution decision remains NO-GO because other rights, ownership, privacy, security and technical blockers remain open.
