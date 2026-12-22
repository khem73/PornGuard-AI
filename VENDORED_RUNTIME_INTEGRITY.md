# Vendored Runtime Integrity

**Project:** PornGuard AI
**Sprint:** 36
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Vendored files

| File | Size |
|---|---|
| extension/vendor/ort/ort-wasm-simd-threaded.mjs | not measured |
| extension/vendor/ort/ort-wasm-simd-threaded.wasm | not measured |
| extension/vendor/ort/ort.wasm.min.mjs | not measured |

## 2. Version and provenance

- ONNX Runtime Web version: not recorded (no lockfile or version file).
- Source: upstream ONNX Runtime Web (MIT license).
- Modification status: not documented.

## 3. SHA-256 checksums

Not recorded. No checksums exist for vendored files.

## 4. Gaps

- No version pin.
- No checksums.
- No provenance documentation.
- No automated verification in packaging process.

## 5. Recommendations

- Record exact version and source URL.
- Add SHA-256 checksums for all three files.
- Add verification to package_extension.py.
- Document modification status.

## 6. Acceptance

NOT MET. Vendored runtime integrity is not fully documented. Remains P2.