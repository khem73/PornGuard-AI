# Sprint 18 — Handover

Starting SHA: c3f337b622309ff516c0bf6e67e90d2adcd398d7
Final SHA: c13a3e740cf89a66f7d5743b3e524c29a3bf93d7

## Code changes
- extension/moderation_policy.js: contradictory category/score -> uncertain.
- extension/temporal_moderation.js: single-frame block removed; min 2 independent frames.
- extension/model_capabilities.js: capability contract + candidate declarations.
- extension/model_consensus.js: fusion without score averaging; disagreement -> uncertain.
- extension/ai_orchestrator.js: multi-stage cascade with timeout and conditional secondary.
- tools/model_bakeoff.py, schema, tests.
- tools/model_capability_test.mjs, model_consensus_test.mjs, model_orchestrator_test.mjs, model_benchmark_test.py, sprint18_phase_a_regression_test.mjs.
- False-positive eval suite, training config schema, model card template.

## Real inference results
- nudenet-320n.onnx (AGPL, private only): cold init ~114.5 ms, warm ~22.2 ms, single image mean ~17.5 ms, batch (4) ~42.9 ms, memory ~91.3 MB, error rate 0, invalid output freq 0, repeatability 0.84. CPUExecutionProvider.

## Mock/synthetic results
- None used as real measurements. Synthetic ordinary-content suite contains metadata only.

## Blockers
- NotSoSafety public redistribution conditional; private dev only.
- SigLIP2/Owen weights not downloaded; no accounts/terms accepted.
- Legal/ownership unresolved.
- Sensitive-content evaluation not performed by contractor.
