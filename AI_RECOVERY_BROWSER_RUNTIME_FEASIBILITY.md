# AI Recovery — Browser Runtime Feasibility

Date: 2026-12-19

## Architecture

Entirely local: ONNX Runtime Web in an offscreen document. No server inference, no image upload.

- WASM provider: always-available baseline, single thread (no cross-origin isolation required).
- WebGPU provider: progressive enhancement where adapter available and operator coverage permits.
- Model and runtime files bundled in the extension package (not downloaded).
- Model loaded via `chrome.runtime.getURL()`.

## Key constraints

1. **Threading**: WASM multi-threading requires `crossOriginIsolated`. Extension contexts are not guaranteed isolated. Default to 1 thread; enable multi-thread only if `crossOriginIsolated === true`.
2. **Memory**: 4 GB WASM limit. Small models (3-22 MB) are fine. Avoid models >100 MB.
3. **Operator coverage**: WASM supports all ONNX operators; WebGPU supports a subset. Verify before relying on WebGPU.
4. **Model packaging**: declare model + WASM files in `web_accessible_resources` if loaded from content scripts. Use bundled files (no CDN) for store compliance.
5. **MV3 service workers**: cannot run WASM or use dynamic import. Use an offscreen document (already implemented).
6. **GPU memory**: release GPU tensors explicitly to avoid leaks across repeated inference.

## Privacy and diagnostics

- No image leaves the device.
- Fetching an image from its original host may send cookies (existing behaviour, documented).
- Diagnostics: local, privacy-safe, no browsing data.
- Model version and SHA-256 must be recorded and verified at load.

## Reproducibility

- Clear model version and checksum in ai_config.js.
- Reproducible packaging in build.py (model-backed profile).
- Controlled initialization with explicit unavailable state.

## Recommendation

Feasible. WASM baseline + WebGPU enhancement. Reuse existing offscreen document and queue architecture.