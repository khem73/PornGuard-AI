# Reproducible Build Report

**Project:** PornGuard AI
**Sprint:** 34
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Build process

No build step required. The extension is loaded directly from the extension/ directory.
- No compilation, bundling, or transpilation.
- No package manager (npm, yarn, pip).
- Dependencies are vendored (ONNX Runtime Web, public suffix list).

## 2. Reproduction steps

1. Clone the repository at the target commit.
2. Verify model SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
3. Load extension/ as an unpacked extension in Chrome or Edge.
4. Run smoke tests: python tools/browser_smoke_test.py (Edge) or with --browser chrome.

## 3. Determinism

- No build artifacts generated. The source tree IS the build.
- Model file is binary and checksummed.
- Vendored JS/WASM files are not checksummed (gap).
- No timestamps or version strings injected at build time.

## 4. Nondeterministic behavior

- None identified in the build process itself.
- Browser extension loading may cache files; clearing cache changes behavior.
- ONNX Runtime WASM may select different execution providers per machine.