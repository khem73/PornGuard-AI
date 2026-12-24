# FREEBUFF HANDOVER AUDIT

## Status
OUTCOME B — RIGHTS NOT ESTABLISHED

## Commit-to-file audit
### 0ff40e1 — Sprint 15 end-to-end context moderation integration
Files: extension/background.js, extension/content.css, extension/content.js, extension/moderation_policy.js, extension/policy.js, extension/settings.js, extension/temporal_moderation.js, tools/model_free_bg_test.mjs, tools/sprint15_moderation_integration_test.mjs, plus reports.

### 73a0ef6 — Sprint 15 report SHA update
Files: SPRINT15_END_TO_END_MODERATION_REPORT.md only.

### 7676436 — Sprint 19 AI orchestrator offscreen integration
Files: extension/ai_orchestrator.js, extension/background.js, extension/model_capabilities.js, extension/moderation_policy.js, extension/offscreen.js, extension/policy.js, tools/model_bakeoff.py, tools/sprint19_nudenet_benchmark.json.

### ad6225a — Sprint 16 reliability and video pipeline
Files: extension/background.js, extension/offscreen.js, tools/sprint16_reliability_test.mjs, plus reports.

### c13a3e7 — Sprint 18 AI capability lab and consensus
Files: extension/ai_orchestrator.js, extension/model_capabilities.js, extension/model_consensus.js, extension/moderation_policy.js, extension/temporal_moderation.js, tools/model_bakeoff.py, tools/model_capability_test.mjs, tools/model_consensus_test.mjs, tools/model_orchestrator_test.mjs, tools/sprint18_phase_a_regression_test.mjs, plus reports.

### c3f337b — Sprint 17 security and readiness
Files: reports only, no extension source changes.

### c46f0ef — Sprint 18 SHA update
Files: SPRINT18_HANDOVER.md only.

### fd1956b — Sprint 15 SHA update
Files: SPRINT15_END_TO_END_MODERATION_REPORT.md only.

## Affected integration files
extension/ai_orchestrator.js
extension/background.js (AI-related portions)
extension/model_capabilities.js
extension/moderation_policy.js
extension/offscreen.js (AI-related portions)
extension/policy.js (AI-related portions)
extension/model_consensus.js
extension/temporal_moderation.js
extension/content.js (AI-related portions)
extension/settings.js (AI-related portions)
extension/content.css (AI-related portions)

## Public interfaces and dependencies
- NotSoSafety provider integration.
- ONNX Runtime Web inference.
- AI orchestration exports.
- Evidence validation.
- Moderation policy.
- Model capability checks.
- Image and video scanning integration.
- Consent and privacy safeguards.
- Browser lifecycle and failure-recovery behavior.

## Test requirements
- onboarding: 6/6
- consent_integrity: 7/7
- consent_lifecycle: 10/10
- domain_engine: 18/18
- message_validation: 7/7
- Chrome image 9/9, video 13/13, diagnostics 67/67
- Edge image 9/9, video 13/13, diagnostics 67/67
- SBOM PURL 7/7
- Model hash: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675

## Transition plan
1. Preserve all repository history.
2. Do not merge disputed code into release candidate.
3. Prepare behavioral specification from public interfaces and tests only.
4. Use an independent developer who has not inspected disputed code.
5. Reimplement modules without copying or adapting disputed code.
6. Run full regression and exact-package Chrome/Edge AI acceptance tests.
7. Verify model hash and SBOM.
8. Update blocker register and GO/NO-GO report.

## Remaining limitations
- No signed ownership assignment found.
- No written permission for distribution found.
- Git authorship alone does not establish ownership.
- Clean-room replacement not yet implemented.