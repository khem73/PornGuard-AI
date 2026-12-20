# Sprint 7 Owen Provider Conformance Report

Date: 20 December 2026

Branch: `feature/ai-v2-owen-correctness-sprint7`

## 1. Test file

`tools/owen_xs_provider_conformance_test.mjs` — 24 checks, all PASS.

## 2. Design

A controlled dependency-injection seam was introduced in `extension/model_owen_xs.js` (`createProvider(options)`). The test injects a mocked ONNX Runtime session and controlled browser dependencies (OffscreenCanvas, createImageBitmap, fetch, chrome, performance). It imports and exercises the actual experimental provider: `model_owen_xs.js`, `createProvider()`, `load()`, `classify()`, `dispose()`, and the experimental factory. No standalone mock lifecycle replaces the provider.

## 3. Scenario results

| # | Scenario | Result |
|---|---|---|
| 1 | Valid experimental configuration | PASS |
| 2 | Invalid provider ID | PASS |
| 3 | Invalid model ID | PASS |
| 4 | Invalid model version | PASS |
| 5 | Evidence-schema mismatch | PASS |
| 6 | Provider creation | PASS |
| 7 | Concurrent initialization | PASS |
| 8 | Initialization failure | PASS |
| 9 | Exact model URL selection | PASS |
| 10 | Expected input name (`image`) | PASS |
| 11 | Input tensor shape and data type (`[1,3,224,224]`, float32) | PASS |
| 12 | Output tensor name and shape (`[1,3]`) | PASS |
| 13 | Controlled classifier output | PASS |
| 14 | Class-probability preservation | PASS |
| 15 | Evidence validation | PASS |
| 16 | Unknown/out-of-scope result handling | PASS |
| 17 | Malformed output | PASS |
| 18 | Invalid probabilities | PASS |
| 19 | Inference failure | PASS |
| 20 | Disposal and reinitialization | PASS |
| (extra) Wrong input name rejected | PASS |
| (extra) Wrong output shape rejected | PASS |

## 4. Additional suites

- `tools/owen_xs_adapter_test.mjs`: 28/28 PASS.
- `tools/owen_xs_provider_integration_test.mjs`: 46/46 PASS.
- `tools/owen_xs_preprocessing_parity_test.mjs`: 16/16 PASS.

## 5. Claim boundary

Mocked ONNX inference is not real ONNX execution and not model accuracy. Real inference, accuracy and legal clearance remain separate gates. No accuracy figures are claimed.