# FREEBUFF_CLEAN_ROOM_REPLACEMENT_SPEC

## Outcome
OUTCOME B — RIGHTS NOT ESTABLISHED

Freebuff-authored commits identified:
0ff40e1, 73a0ef6, 7676436, ad6225a, c13a3e7, c3f337b, c46f0ef, fd1956b

No signed ownership assignment or written permission has been located in the repository.
Git authorship alone does not establish copyright ownership.

## Disputed modules
- extension/ai_orchestrator.js
- extension/background.js (AI-related portions)
- extension/model_capabilities.js
- extension/moderation_policy.js
- extension/offscreen.js (AI-related portions)
- extension/policy.js (AI-related portions)
- extension/model_consensus.js
- extension/temporal_moderation.js
- extension/content.js (AI-related portions)
- extension/settings.js (AI-related portions)
- extension/content.css (AI-related portions)

## Clean-room replacement plan
1. Write behavioral specification from public interfaces and tests only.
2. Use a developer who has not inspected disputed code.
3. Reimplement modules without copying or adapting disputed code.
4. Preserve NotSoSafety provider, ONNX Runtime, AI orchestration, evidence validation, moderation policy, capability checks, image/video scanning, consent and privacy safeguards, browser lifecycle and recovery.
5. Run full regression suite and exact-package Chrome/Edge AI acceptance tests.
6. Preserve Git history and attribution.

## Validation
- Unit tests: onboarding, consent, domain engine, message validation.
- Browser tests: image 9/9, video 13/13, diagnostics 67/67 in Chrome and Edge.
- Model hash verification.
- No use of disputed source as implementation reference.