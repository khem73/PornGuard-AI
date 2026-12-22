# Freebuff Eight-Commit Rights Report

Date: 22 December 2026
Sprint: 39
Status: Evidence preparation only. Not legal advice. No ownership clearance claimed.

## 1. Account and identity

- Author and committer for all eight: `Freebuff <dev@freebuff.com>`.
- Dates: all 2026-12-20.
- Identity behind this account: NOT VERIFIED. No inference is made about who controlled it, whether it is an employee, contractor, or automated agent.
- Whether an AI coding assistant and a company developer account carry identical ownership terms: NOT ASSUMED. They are treated as separate questions.

## 2. Per-commit analysis

### Commit 1 — 0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23

- Date: 2026-12-20 20:54:09 +0530
- Subject: Sprint 15: end-to-end context moderation integration
- Diff stat: 15 files changed, 511 insertions(+), 70 deletions(-)
- Substantive source contributions:
  - extension/background.js, extension/content.js, extension/moderation_policy.js, extension/policy.js, extension/settings.js, extension/temporal_moderation.js (context moderation implementation)
  - extension/content.css
- Test/build contributions:
  - tools/model_free_bg_test.mjs, tools/sprint15_moderation_integration_test.mjs
- Documentation:
  - SPRINT15_BROWSER_E2E_REPORT.md, SPRINT15_END_TO_END_MODERATION_REPORT.md, SPRINT15_FALSE_POSITIVE_REPORT.md, SPRINT15_KNOWN_LIMITATIONS.md, SPRINT15_MODERATION_ACCEPTANCE_MATRIX.json, SPRINT15_VIDEO_PIPELINE_REPORT.md
- Subsequent modifications (later commits touching the same files):
  - extension/background.js: 5; extension/content.js: 3; extension/moderation_policy.js: 3; extension/policy.js: 3; extension/settings.js: 4; extension/temporal_moderation.js: 1; SPRINT15_END_TO_END_MODERATION_REPORT.md: 2
  - Other files: 0
- Human review evidence: NOT RECORDED.

### Commit 2 — 73a0ef6cb66d180e7895eba29dc5aa19eede3d1d

- Date: 2026-12-20 20:54:51 +0530
- Subject: Update final SHA in Sprint 15 report
- Diff stat: 1 file changed, 43 insertions(+), 43 deletions(-)
- Substantive source contributions: none (documentation only).
- Documentation:
  - SPRINT15_END_TO_END_MODERATION_REPORT.md
- Subsequent modifications: 1 (the same report).
- Human review evidence: NOT RECORDED.

### Commit 3 — 76764360d6692665f5b742b5e3a20ef249a61036

- Date: 2026-12-20 21:41:13 +0530
- Subject: Sprint 19: integrate AI orchestrator into offscreen runtime
- Diff stat: 8 files changed, 235 insertions(+), 43 deletions(-)
- Substantive source contributions:
  - extension/ai_orchestrator.js (new), extension/background.js, extension/model_capabilities.js, extension/moderation_policy.js, extension/offscreen.js, extension/policy.js
- Test/build contributions:
  - tools/model_bakeoff.py, tools/sprint19_nudenet_benchmark.json
- Subsequent modifications:
  - extension/background.js: 3; extension/model_capabilities.js: 2; extension/moderation_policy.js: 1; extension/offscreen.js: 3; extension/policy.js: 2; tools/model_bakeoff.py: 1
  - extension/ai_orchestrator.js: 0; tools/sprint19_nudenet_benchmark.json: 0
- Human review evidence: NOT RECORDED.

### Commit 4 — ad6225a976bc53a4212e66ed57885b3eb0505a87

- Date: 2026-12-20 20:57:54 +0530
- Subject: Sprint 16: reliability, video pipeline and performance qualification
- Diff stat: 10 files changed, 135 insertions(+), 2 deletions(-)
- Substantive source contributions:
  - extension/background.js, extension/offscreen.js
- Test/build contributions:
  - tools/sprint16_reliability_test.mjs
- Documentation:
  - SPRINT16_ACCEPTANCE_MATRIX.json, SPRINT16_BROWSER_PARITY_REPORT.md, SPRINT16_DEFECT_AND_ROOT_CAUSE_REPORT.md, SPRINT16_PERFORMANCE_REPORT.md, SPRINT16_RELIABILITY_REPORT.md, SPRINT16_STRESS_TEST_REPORT.md, SPRINT16_VIDEO_PIPELINE_REPORT.md
- Subsequent modifications:
  - extension/background.js: 4; extension/offscreen.js: 4
  - Documentation and test files: 0
- Human review evidence: NOT RECORDED.

### Commit 5 — c13a3e740cf89a66f7d5743b3e524c29a3bf93d7

- Date: 2026-12-20 21:32:07 +0530
- Subject: Sprint 18: AI capability lab, model bake-off and contextual inference engine
- Diff stat: 17 files changed, 1021 insertions(+), 15 deletions(-)
- Substantive source contributions:
  - extension/ai_orchestrator.js, extension/model_capabilities.js, extension/model_consensus.js, extension/moderation_policy.js, extension/temporal_moderation.js
- Test/build contributions:
  - tools/model_bakeoff.py, tools/model_benchmark_manifest.schema.json, tools/model_benchmark_test.py, tools/model_capability_test.mjs, tools/model_consensus_test.mjs, tools/model_orchestrator_test.mjs, tools/model_training_config.schema.json, tools/sprint18_phase_a_regression_test.mjs
- Documentation:
  - MODEL_CARD_TEMPLATE.md, SPRINT18_HANDOVER.md, tools/false_positive_eval_suite.json, tools/sprint18_nudenet_benchmark.json
- Subsequent modifications:
  - extension/ai_orchestrator.js: 1; extension/model_capabilities.js: 3; extension/model_consensus.js: 1; extension/moderation_policy.js: 2; extension/temporal_moderation.js: 0
  - tools/model_bakeoff.py: 2; tools/model_capability_test.mjs: 1; tools/model_consensus_test.mjs: 1; tools/model_orchestrator_test.mjs: 1; SPRINT18_HANDOVER.md: 1
  - Other files: 0
- Human review evidence: NOT RECORDED.

### Commit 6 — c3f337b622309ff516c0bf6e67e90d2adcd398d7

- Date: 2026-12-20 20:59:56 +0530
- Subject: Sprint 17: security, privacy, supply-chain and production readiness
- Diff stat: 9 files changed, 103 insertions(+)
- Substantive source contributions: none (documentation and one test file).
- Test/build contributions:
  - tools/sprint17_security_test.mjs
- Documentation:
  - SPRINT17_AGPL_OWNERSHIP_READINESS.md, SPRINT17_DEPENDENCY_SUPPLY_CHAIN_REPORT.md, SPRINT17_FINAL_ACCEPTANCE_MATRIX.json, SPRINT17_GO_NO_GO_DECISION.md, SPRINT17_PRIVACY_NETWORK_AUDIT.md, SPRINT17_RELEASE_BUILD_REPORT.md, SPRINT17_SECURITY_TEST_REPORT.md, SPRINT17_SECURITY_THREAT_MODEL.md
- Subsequent modifications: 0 for all files.
- Human review evidence: NOT RECORDED.

### Commit 7 — c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85

- Date: 2026-12-20 21:32:18 +0530
- Subject: Update Sprint 18 final SHA
- Diff stat: 1 file changed, 1 insertion(+), 1 deletion(-)
- Substantive source contributions: none (documentation only).
- Documentation:
  - SPRINT18_HANDOVER.md
- Subsequent modifications: 0.
- Human review evidence: NOT RECORDED.

### Commit 8 — fd1956bf553bc37dce17b557af4f2e467f7e0583

- Date: 2026-12-20 20:55:05 +0530
- Subject: Final SHA update
- Diff stat: 1 file changed, 1 insertion(+), 1 deletion(-)
- Substantive source contributions: none (documentation only).
- Documentation:
  - SPRINT15_END_TO_END_MODERATION_REPORT.md
- Subsequent modifications: 0.
- Human review evidence: NOT RECORDED.

## 3. Aggregated contribution profile

| Category | Commits | Files (approx.) |
|---|---|---|
| Substantive extension source (.js) | 1, 3, 4, 5 | background.js, content.js, moderation_policy.js, policy.js, settings.js, temporal_moderation.js, ai_orchestrator.js, model_capabilities.js, model_consensus.js, offscreen.js |
| Test and build scripts | 1, 3, 4, 5, 6 | model_free_bg_test.mjs, sprint15/16/17/18/19 test files, model_bakeoff.py, benchmark files |
| Documentation and reports | all eight | sprint reports, matrices, handovers, model card template |
| SHA-update only | 2, 7, 8 | documentation only |

## 4. Rights status

- No written assignment, licence, or permission document for these eight commits was found in the repository.
- No identity behind dev@freebuff.com is verified.
- No human review or acceptance evidence is recorded.
- The current state of the affected extension source files is a mix of Freebuff-authored and later khem73-authored changes (see subsequent-modification counts above). Line-level separation is not recoverable from Git alone.
- Whether the project has the right to use, modify, and commercially distribute these contributions: UNRESOLVED. See FREEBUFF_CLARIFICATION_EMAIL.md.

## 5. Clean-room relevance

If rights for these contributions cannot be documented, the affected modules (extension/background.js, extension/offscreen.js, extension/ai_orchestrator.js, extension/model_capabilities.js, extension/model_consensus.js, extension/moderation_policy.js, extension/policy.js, extension/temporal_moderation.js, extension/content.js, extension/settings.js, and tools/*) are candidates for clean-room replacement. See OWNERSHIP_REMEDIATION_PLAN.md. No history is rewritten and no attribution is removed in any scenario.

Legal flags unchanged. No ownership declarations changed. Public distribution remains NO-GO.
