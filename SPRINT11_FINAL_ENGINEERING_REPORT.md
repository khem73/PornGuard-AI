# Sprint 11 Final Engineering Report

Date: 20 December 2026

Branch: `feature/sprint11-real-ai-browser-integration`

Starting SHA: `66b855c9d15e2ed0e58f2c3eee415f6e4b8b4f70`
Final SHA: (see commit)

## NotSoSafety identity

Pinned revision: `6abd93485426533ea38318e8459ed80584123588` (v5.1).
Artifact: `onnx/notsosafety-vision-nano.fp16.onnx`, SHA-256 `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`, size 10,200,625 bytes.
Metadata: `onnx/notsosafety-vision-nano.json` (verified). Labels order verified: vision/sexual/explicit, vision/violence/gore, vision/sexual/suggestive, vision/medium/photo.

## Real ONNX inference

Edge: init 1690 ms, inference 540 ms, scores [0.0198, 0.0011, 0.0096, 0.0058], all finite. Evidence status unknown (policy-not-approved).
Chrome: init 1535 ms, inference 546 ms, same scores.

## Integration

- `extension/model_notsosafety.js`: real ONNX provider, letterbox preprocessing, no invented scores.
- `extension/local_model_loader.js`: local file selection + SHA-256 verify + IndexedDB.
- `extension/provider_factory_experimental.js`: registered `notsosafety-nano-experimental`.
- `extension/ai_config_notsosafety_experimental.js`: experimental config.

## Private preview

`dist/pornguard-ai-0.16.0-private-ai-preview.zip`, SHA-256 `19157016f4143fd1e15d75358ac6e8da91b1e1dff013dc3aa1400f5fe4c70946`.

## Regression

All suites pass (harness 40, contract 48, Sprint 10A 25, decision engine 34, E2E 33, Owen 28/24/16, evidence 44, policy 127, model-free 33).

## Release decision

- Real model execution: PASS (synthetic input).
- Browser integration: PASS (Chrome + Edge).
- Synthetic functional tests: PASS.
- Independent accuracy: NOT RUN.
- Rights/redistribution: BLOCKED.
- Security/privacy: NOT RUN.
- Store readiness: NO-GO.

Candidate remains EXPERIMENTAL_ONLY / QUALIFICATION_BLOCKED. No production promotion. V0.15.0 untouched. No model weights committed.