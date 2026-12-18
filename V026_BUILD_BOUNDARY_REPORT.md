# V026 Build and Release Boundary Report

Tools:
- `python tools/v026_build_boundary_test.py` - **35 passed, 0 failed**
- `python tools/model_free_build_test.py` - pass (existing model-free build tests)
- `python tools/build_required_files_test.py` - pass (existing required-file tests)

## Verified

- `build.py` `REQUIRED_IN_PACKAGE` includes `provider_factory.js`, `evidence.js`,
  `queue.js`, `policy.js`, `engine.js`, `model_nudenet.js`, `offscreen.js`.
- Negative build tests: copying `extension/` and removing `evidence.js`,
  `queue.js`, `provider_factory.js` or `model_nudenet.js` makes
  `build.py check` exit 1 and report `missing file: <name>`.
- Research adapters and test providers stay under `tools/`:
  `extension/` contains no `v025-test-provider`, `v026-edge-test-provider`,
  synthetic adapter factory names, `owen-xs`, `notsosafety-vision-nano` or
  `synthetic-grid-v1`.
- `offscreen.js` has no `loaders` option passed and no test-provider override;
  it calls `createRuntimeProvider({ config: AI_CONFIG })` only.
- `provider_factory.js` approves only `nudenet-320n` and has one static local
  module import; no dynamic path variable.
- `ai_config.js` still selects only NudeNet.
- No new manifest permissions; manifest permission set unchanged
  (`storage`, `declarativeNetRequest`, `alarms`, `offscreen`); no host
  permission expansion.
- Only `extension/models/nudenet-320n.onnx` weight file is present; no new
  weights downloaded.
- Model-free development build excludes `models`, `vendor`, `engine.js`,
  `model_nudenet.js`, `offscreen.js`, `offscreen.html`, and keeps
  `provider_factory.js` only for approved metadata (no model load at import, no
  test hooks). Model-free build tests pass; AI status remains unavailable.
- No public release ZIP was built or published; frozen v0.14.1 model and ZIP
  hashes unchanged (verified by model-free build tests and final hash check).
