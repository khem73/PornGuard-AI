# PornGuard AI V036 — Public Beta Artifact Audit

ZIP: `dist/pornguard-ai-0.14.1-public-beta.zip`
SHA-256: `6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee`
Files: 47
Test: `tools/public_beta_artifact_test.py` — 27/27 PASS.

## Archive integrity

- ZIP opens successfully.
- All members pass CRC verification.
- No duplicate member paths.
- No absolute paths, `..` traversal, backslashes, or unsafe paths.
- No symbolic links.
- No encrypted entries.
- No case-insensitive path collisions.
- No temp, cache, or `.part` files.

## Required contents

All 47 required model-free files present (manifest, background, content, popup, options, dashboard, blocked, onboarding, settings, rules, domain/keyword data, PSL data, ai_config, notices, icons, LICENSE).

## Forbidden contents

None found. No NudeNet weights, ONNX Runtime, `.onnx/.wasm/.mjs/.bin/.pt/.pth/.weights/.ckpt/.safetensors/.tflite/.pb`, no `models/` or `vendor/` directories, no `engine.js`, `model_nudenet.js`, offscreen pages, or unapproved AI assets.

## Manifest

- No `offscreen` permission.
- No WebAssembly CSP (`wasm-unsafe-eval` absent).
- CSP: `script-src 'self'; object-src 'self'`.
- Name: "PornGuard AI - Model-Free Public Beta".
- Version: 0.14.1.
- Permissions: storage, declarativeNetRequest, alarms (no expansion).
- Description states AI image and video detection are not included.

## Module integrity

- All static relative imports resolve.
- All HTML script references resolve.
- Model-free provider config present (`provider: "none"`, `MODEL_FREE = true`).
- `provider_factory.js` does not import `model_nudenet` or `engine`.
- No `offscreen.html` in archive.
