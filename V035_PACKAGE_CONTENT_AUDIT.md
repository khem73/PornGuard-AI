# V035 Package Content Audit

ZIP: dist/pornguard-ai-0.14.1-public-beta.zip
SHA-256: f3379fc84eec20495cd44b4d3f1a6a487fbe0012d25b3a3a1b7b1849386c14a8

Included:
- Domain and URL-keyword blocking files
- Settings, dashboard, custom rules
- PSL licence text
- StevenBlack and oisd licence texts
- AGPL project licence

Excluded:
- NudeNet model weights
- ONNX Runtime binaries, MJS, WASM
- engine.js, model_nudenet.js, offscreen pages
- Model-specific provider loading (safe metadata variant retained)

Forbidden extension check: no .onnx, .wasm, .mjs, engine.js, model_nudenet.js,
offscreen.html, offscreen.js, models/, vendor/. PASS.