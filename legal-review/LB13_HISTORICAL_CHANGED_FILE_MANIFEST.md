# LB-13 Historical Changed-File Manifest

Date: 2026-12-25
Scope: eight historical commits listed in `FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md`.
Purpose: define the exact candidate review/replacement scope from GitHub commit API file records.
Status: INVENTORY PASS FOR THE EIGHT LISTED COMMITS ONLY — NOT RIGHTS CLEARANCE.

## Historical commits inspected

| Commit | Classification | Files changed |
|---|---|---:|
| `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23` | Substantive Sprint 15 implementation + tests/docs | 15 |
| `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d` | SHA/report documentation update | 1 |
| `76764360d6692665f5b742b5e3a20ef249a61036` | Substantive Sprint 19 AI integration + benchmark | 8 |
| `ad6225a976bc53a4212e66ed57885b3eb0505a87` | Sprint 16 tests/docs + source changes | 10 |
| `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7` | Substantive Sprint 18 AI implementation + tests/docs | 17 |
| `c3f337b622309ff516c0bf6e67e90d2adcd398d7` | Sprint 17 tests/docs | 9 |
| `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85` | SHA/report documentation update | 1 |
| `fd1956bf553bc37dce17b557af4f2e467f7e0583` | SHA/report documentation update | 1 |

Total: 62 file-change records across eight commits, representing 49 unique paths.

## A. Runtime/source files requiring scope review

- `extension/ai_orchestrator.js`
- `extension/background.js`
- `extension/content.css`
- `extension/content.js`
- `extension/model_capabilities.js`
- `extension/model_consensus.js`
- `extension/moderation_policy.js`
- `extension/offscreen.js`
- `extension/policy.js`
- `extension/settings.js`
- `extension/temporal_moderation.js`

Important correction: the historical diff includes `extension/content.css`, in addition to the ten JavaScript modules listed in the earlier rights report. It must not be omitted from the review scope.

## B. Test, build, benchmark, and schema files requiring scope review

- `tools/false_positive_eval_suite.json`
- `tools/model_bakeoff.py`
- `tools/model_benchmark_manifest.schema.json`
- `tools/model_benchmark_test.py`
- `tools/model_capability_test.mjs`
- `tools/model_consensus_test.mjs`
- `tools/model_free_bg_test.mjs`
- `tools/model_orchestrator_test.mjs`
- `tools/model_training_config.schema.json`
- `tools/sprint15_moderation_integration_test.mjs`
- `tools/sprint16_reliability_test.mjs`
- `tools/sprint17_security_test.mjs`
- `tools/sprint18_nudenet_benchmark.json`
- `tools/sprint18_phase_a_regression_test.mjs`
- `tools/sprint19_nudenet_benchmark.json`

These files are not all runtime source, but test/build/benchmark code may contain protectable expression and must be included in the rights review. Do not silently drop them from the replacement or evidence scope.

## C. Documentation and report files changed by the eight commits

- `MODEL_CARD_TEMPLATE.md`
- `SPRINT15_BROWSER_E2E_REPORT.md`
- `SPRINT15_END_TO_END_MODERATION_REPORT.md`
- `SPRINT15_FALSE_POSITIVE_REPORT.md`
- `SPRINT15_KNOWN_LIMITATIONS.md`
- `SPRINT15_MODERATION_ACCEPTANCE_MATRIX.json`
- `SPRINT15_VIDEO_PIPELINE_REPORT.md`
- `SPRINT16_ACCEPTANCE_MATRIX.json`
- `SPRINT16_BROWSER_PARITY_REPORT.md`
- `SPRINT16_DEFECT_AND_ROOT_CAUSE_REPORT.md`
- `SPRINT16_PERFORMANCE_REPORT.md`
- `SPRINT16_RELIABILITY_REPORT.md`
- `SPRINT16_STRESS_TEST_REPORT.md`
- `SPRINT16_VIDEO_PIPELINE_REPORT.md`
- `SPRINT17_AGPL_OWNERSHIP_READINESS.md`
- `SPRINT17_DEPENDENCY_SUPPLY_CHAIN_REPORT.md`
- `SPRINT17_FINAL_ACCEPTANCE_MATRIX.json`
- `SPRINT17_GO_NO_GO_DECISION.md`
- `SPRINT17_PRIVACY_NETWORK_AUDIT.md`
- `SPRINT17_RELEASE_BUILD_REPORT.md`
- `SPRINT17_SECURITY_TEST_REPORT.md`
- `SPRINT17_SECURITY_THREAT_MODEL.md`
- `SPRINT18_HANDOVER.md`

Documentation-only changes are still recorded in provenance. Whether any of these files require replacement, retention with attribution, or separate permission is a reviewer decision; this manifest does not decide that question.

## D. Scope limitations

- This inventory covers only the eight named commits. It is not a repository-wide authorship audit.
- The GitHub API file list establishes paths and change statistics, not who wrote each line, copyright ownership, account control, or permission.
- The manifest does not resolve mixed later edits to the same files.
- No files, contributor references, or history were deleted or rewritten.
- Before replacement, compare the current candidate tree against this manifest and determine which affected files are actually included in the intended distributable. A file absent from the current package may still require historical rights treatment if its code was copied or derived elsewhere.
- A qualified reviewer must determine whether documentation and test assets can remain, must be replaced, or can be retained under a documented permission/licence.
