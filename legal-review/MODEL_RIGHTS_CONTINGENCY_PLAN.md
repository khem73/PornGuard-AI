# Model Rights Contingency Plan — NotSoSafety Nano v0.10-preview

Date: 22 December 2026
Sprint: 38
Status: PLAN PREPARED. Not executed. No code or package changed. No distribution authorized.

## 1. Purpose

This plan describes the technical and packaging consequences of each possible outcome of the model-rights investigation. It does not replace the current model in this sprint. It preserves the existing model and its evidence. It keeps any model-backed package private until rights are resolved.

## 2. Current state (preserved)

- Model: notsosafety-nano v0.10-preview, revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5.
- Artifact: extension/models/notsosafety-nano.onnx (SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675, 19,870,256 bytes).
- Licence materials: extension/third_party_licenses/notsosafety/{LICENSE,NOTICE,CREDITS.jsonl.gz}, hash-verified.
- Staged package: dist/staging/model-backed/ (private, not published).
- Legal flags: training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.
- Alternative blocklist build (StevenBlack only) already exists as an engineering mitigation for a separate (blocklist) rights question. See BLOCKLIST_LICENSING_FINAL_REPORT.md Section 4.

No change to any of the above is made by this plan.

## 3. Scenario A — Redistribution confirmed (publisher confirms, no additional conditions)

Trigger: written publisher response confirming (a) redistribution in binary form, (b) commercial use, (c) advertising-supported use, (d) no additional conditions beyond Apache-2.0, plus independent legal review confirming attribution completeness and no blocking training-data restrictions.

Technical actions (future sprint, not this one):

1. Re-verify the artifact hash and size against the pinned revision before any build.
2. Confirm the staged package (dist/staging/model-backed/) reproduces LICENSE, NOTICE, and CREDITS.jsonl.gz verbatim.
3. Inspect the final ZIP for the three licence materials and the model binary.
4. Add modification notices if any third-party-derived material was modified (none is, for the model).
5. Re-run the release manifest consistency test (tools/release_manifest_consistency_test.py).
6. Re-run extension build and packaging tests.
7. Update the machine-readable status (MACHINE_READABLE_MODEL_RIGHTS_STATUS.json) to reflect confirmed redistribution, only after the above.
8. Update legal flags only with documented authorization (training_data_cleared may be reconsidered only after an independent training-data audit).

What does NOT change: the model binary, the revision, the licence materials, the Git history, the AGPL-3.0 project licence.

## 4. Scenario B — Additional conditions imposed by the publisher

Trigger: publisher responds with conditions beyond Apache-2.0 (for example, attribution in a specific form, a separate terms document, a non-commercial restriction, a notice requirement, or a request to remove certain training-data attributions).

Technical actions (future sprint):

1. Record the publisher's conditions verbatim with source and date (do not paraphrase into permission).
2. Do not accept or agree to conditions on the owner's behalf. Present them to the owner and qualified reviewer.
3. Assess whether the conditions can be met technically (for example, additional notice files, specific display strings, restricted dataset subsets).
4. If conditions require removing or retraining on a subset of the data, that is a new engineering and legal workstream; do not attempt it in this sprint.
5. If conditions are incompatible with the project's distribution model (for example, non-commercial only while the project is advertising-supported), the model-backed package remains private and the model-free package remains the distribution candidate.
6. Update the contingency plan and the machine-readable status to reflect the new conditions.

What does NOT change: the model binary, the revision, the existing licence materials, the Git history. No package is published under unreviewed conditions.

## 5. Scenario C — Publisher does not respond

Trigger: no substantive response within a reasonable period (period to be set by the owner and reviewer; not set here).

Technical actions:

1. Keep the model-backed package private. Do not publish.
2. Continue to treat redistribution as unresolved. Do not infer permission from silence.
3. Evaluate the model-free distribution path (already present as dist/staging/public/) as the candidate for any future public distribution, subject to its own rights review.
4. Retain all model evidence and the draft clarification request for any future contact.
5. The alternative blocklist build (StevenBlack only) remains available as an engineering mitigation for the separate blocklist rights question.
6. Reassess whether to send a follow-up request (requires owner authorization).

What does NOT change: the model binary, the revision, the licence materials, the Git history, the legal flags.

## 6. Scenario D — Exact artifact cannot be cleared

Trigger: publisher declines, rights are found to be insufficient, training-data restrictions are blocking, or independent review concludes redistribution is not permitted.

Technical actions:

1. Keep the model-backed package private. Do not publish.
2. Preserve the model and all evidence (do not delete; deletion would destroy the audit trail).
3. Prepare (do not execute) a clean-room replacement or alternative-model workstream:
   a. Identify the model's role in the extension (image classification, labels, thresholds, post-processing).
   b. Define a written specification derived from the project's own requirements and tests, without copying the model's weights or derived data.
   c. Evaluate alternative models under the same rights gate (see AI_RECOVERY_ALTERNATIVE_MODEL_MATRIX.md and V016_MODEL_CANDIDATE_RESEARCH.md for prior candidate research).
   d. Any replacement must pass the same artifact-verification, licence, attribution, and training-data gates before use.
4. The model-free distribution path (dist/staging/public/) remains the candidate for public distribution, subject to its own rights review.
5. Update the machine-readable status to reflect that the artifact is not cleared.
6. Update legal flags only with documented authorization.

What does NOT change: the model binary, the revision, the licence materials, the Git history. Evidence is preserved, not destroyed.

## 7. Common to all scenarios

- The model binary and its licence materials are not modified or removed in any scenario.
- Git history and attribution are not rewritten in any scenario.
- Legal flags (training_data_cleared, training_data_review_status, public_distribution_authorized) are not changed by this plan; they change only with documented authorization.
- No model-backed package is published in any scenario until rights are resolved and independent review is complete.
- The machine-readable status (MACHINE_READABLE_MODEL_RIGHTS_STATUS.json) is updated to reflect the outcome only after the outcome is established by evidence.

## 8. Decision points for the owner

| Decision | Owner action required |
|---|---|
| Authorize sending the publisher clarification email | Yes (see PUBLISHER_CLARIFICATION_EMAIL.md) |
| Authorize engaging an independent legal reviewer | Yes (see INDEPENDENT_REVIEWER_DECISION_MATRIX.md) |
| Approve any change to legal flags | Yes, with documented evidence |
| Approve publishing any package | Yes, after all blockers close |
| Approve starting a model replacement workstream | Yes, only if Scenario D is established |

## 9. Conclusion

The model rights position is unresolved. This plan prepares for all four outcomes without executing any of them. The model and its evidence are preserved. The model-backed package remains private. Legal flags unchanged.

Legal flags unchanged: training_data_cleared=false, training_data_review_status=not_independently_audited, public_distribution_authorized=false.
