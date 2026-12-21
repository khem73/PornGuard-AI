# Dependency and Supply Chain Report

**Project:** PornGuard AI
**Sprint:** 34
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Direct dependencies

No package.json or npm dependencies. The extension uses:
- ONNX Runtime Web (vendored in extension/vendor/ort/): ort-wasm-simd-threaded.mjs, ort-wasm-simd-threaded.wasm, ort.wasm.min.mjs.
- Public suffix list (vendored in extension/vendor/public_suffix_list/): LICENSE file only (the list itself may be missing or minimal).

## 2. Model artifact

- Model: notsosafety-nano v0.10-preview.
- File: extension/models/notsosafety-nano.onnx (19,870,256 bytes).
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
- License: Apache-2.0 (per model_provenance.json).
- Provider: NotSoCompany/notsosafety-vision-nano.
- Independent rights clearance: NOT established (separate legal workstream).

## 3. Vulnerability advisories

- No npm audit possible (no package.json).
- ONNX Runtime Web version: not recorded in a lockfile. Vendored files should be version-pinned and checksummed.
- Public suffix list: only LICENSE file present; the actual list may be incomplete.

## 4. License metadata

- Extension code: see project license files.
- ONNX Runtime: MIT license (per upstream).
- Model: Apache-2.0 (per model_provenance.json).
- Public suffix list: MPL 2.0 (per upstream).

## 5. Unresolved risks

- No lockfile or version pin for vendored ONNX Runtime files.
- Model rights not independently cleared.
- Public suffix list completeness not verified.
- No automated dependency vulnerability scanning in CI.