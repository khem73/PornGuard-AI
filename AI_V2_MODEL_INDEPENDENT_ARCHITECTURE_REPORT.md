# AI V2 Model-Independent Architecture Report

Date: 20 December 2026
Status: **ARCHITECTURE REVIEW — NO CODE CHANGES**

## Separation of concerns (as implemented)

| Layer | File(s) | Model-specific? |
|---|---|---|
| Browser media handling | `content.js`, `background.js`, `offscreen.js` | No |
| Image acquisition / preprocessing | `model_nudenet.js`, `engine.js` (NudeNet); `model_owen_xs.js`, `engine_owen_xs.js` (Owen) | Yes (per provider) |
| Provider selection | `provider_factory.js` (production), `provider_factory_experimental.js` (experimental) | Allowlist only |
| Model-specific inference | provider modules (`model_*.js`) | Yes |
| Output normalization | `engine.js` (`evidenceFromLabels`), `engine_owen_xs.js` (`evidenceFromProbabilities`) | Yes (per provider) |
| Shared evidence validation | `evidence.js` (`validateEvidence`, `makeEvidence`) | No |
| Policy evaluation | `policy.js` (`verdictFromScores`, `verdictFromEvidence`) | No |
| Blocking and presentation | `content.js`, `rules.js`, `dashboard.js` | No |

## Compatibility demonstrations

1. **NudeNet provider operates through its existing integration.** CONFIRMED: production `provider_factory.js` allowlists only `nudenet-320n`; `ai_config.js` defaults to it; `model_nudenet.js` implements the contract; tests `v026_provider_factory_test.mjs` 50/50 pass.

2. **Owen XS experimental provider satisfies the experimental adapter contract.** CONFIRMED (mocked): `provider_factory_experimental.js` registers Owen; adapter test 20/20; integration test 54/54; capabilities `image-bytes` / `classification` / regions false / wholeImage true.

3. **Provider metadata cannot be selected by a webpage or arbitrary message.** CONFIRMED: `provider_factory.js` selects provider from `AI_CONFIG` only; no message handler chooses provider id or module path; `loaders` injection exists only as a test seam.

4. **Unsupported providers fail safely.** CONFIRMED: `createProvider` throws `unsupported-provider` for unregistered ids; `validateProviderDescriptor` rejects malformed providers; evidence validation rejects unknown providers.

5. **Model-free fallback remains operational.** CONFIRMED: `AI_CONFIG.provider === "none"` triggers `MODEL_FREE_REASON` ("model-not-bundled"); model-free dev build reports `model-free`; `model_free_bg_test.mjs` / `model_free_build_test.py` exist.

6. **An unavailable model never produces a safe verdict.** CONFIRMED: `verdictFromEvidence` returns error for error/unknown/unsupported status; `validateFreshResult` rejects inconsistent results; corrupt image returns error, never safe (exact-ZIP dashboard test).

## Abstraction assessment

No new abstraction layers were added. The existing provider factory + evidence schema + shared policy already provide the needed separation. The experimental factory duplicates the production pattern without modifying it, which is the minimal change that keeps isolation.

## Risks

- The experimental factory dynamically imports `model_owen_xs.js`, which requires `chrome` and ONNX runtime; it cannot run in unit tests without a browser. Tested via mocked injection only.
- Evidence schema is shared; a classifier cannot represent regions. This is by design (capabilities differ). No schema change made. A separate schema change proposal is deferred until evaluation.