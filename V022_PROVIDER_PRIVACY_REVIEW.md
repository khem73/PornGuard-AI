# PornGuard AI V022 — Provider Privacy and Security Review

Date: 17 December 2026
Status: RESEARCH REVIEW. No production code changed.

## 1. Verified properties

- Inference runs locally in the offscreen document (WASM). No remote inference. VERIFIED (code: offscreen.js, model_nudenet.js).
- Image data is not sent to PornGuard servers. Model-free build returns unavailable before any fetch. VERIFIED (background.js modelFreeResult).
- Image scores are not sent to analytics. No analytics/telemetry in code. VERIFIED.
- Diagnostics exclude image data and scores. V020 diagnostic privacy tests cover. VERIFIED.
- Errors do not expose image URLs or page contents. Error messages use reason strings only. VERIFIED.
- Model-free builds do not make unnecessary inference requests. VERIFIED (offscreen returns unavailable early).
- External image retrieval accurately documented: background fetches image from original host with credentials; model-free skips fetch. VERIFIED.
- Provider messages validated: offscreen checks msg.target === "offscreen"; type dispatch. VERIFIED.
- Untrusted page content cannot create trusted policy verdicts: verdicts come from model + shared policy; content script only displays. VERIFIED.

## 2. Mocked communication

Mocked provider tests (tools/v022_mock_provider_test.mjs) use harmless synthetic metadata only. No real images. No network.

## 3. Trust boundary

- Content script is untrusted input boundary; it cannot set aiMode to model in production (applyRules controls it).
- __testAiMode override is test-only instrumentation, excluded from production and model-free builds. VERIFIED (V021.1).
- Cached results validated via rememberedVerdict before use.

## 4. Findings

No privacy violations found in the provider boundary. Mock provider does not introduce remote calls, telemetry, or paid APIs. Status: VERIFIED.
