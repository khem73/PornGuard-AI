# Final Legal Evidence Index

Date: 22 December 2026
Sprint: 41
Status: Evidence index only. Not legal advice. No legal clearance claimed.

## 1. Purpose

This index lists every legal and privacy evidence artifact produced in Sprints 35-40 and its current status. It is the single entry point for the independent reviewer.

## 2. Sprint 35 and 36 technical evidence

| Artifact | Path | Status |
|---|---|---|
| Release candidate manifest | LOCAL_RELEASE_CANDIDATE_MANIFEST.json | VERIFIED (legal flags unchanged) |
| Model approval | model_approval.json | VERIFIED (flags unchanged) |
| Extension manifest | extension/manifest.json (v0.14.2, MV3) | VERIFIED |
| Privacy policy draft (earlier) | legal-review/PRIVACY_POLICY_DRAFT.md | VERIFIED (exists) |
| Network egress inventory (Sprint 34) | release-evidence (Sprint 34) | VERIFIED (referenced) |
| Timeout recovery harness | tools/timeout_recovery_harness.py | 4/14 pass (P1) |
| Lifecycle memory persistence | extension/background.js | remembered: 0 (P1) |

## 3. Sprint 37 evidence

| Artifact | Path | Status |
|---|---|---|
| Legal evidence baseline | legal-review/LEGAL_EVIDENCE_BASELINE.md | VERIFIED |
| Model rights final report | legal-review/MODEL_RIGHTS_FINAL_REPORT.md | VERIFIED |
| Contributor/contractor rights report | legal-review/CONTRIBUTOR_AND_CONTRACTOR_RIGHTS_REPORT.md | VERIFIED |
| AI tool terms final report | legal-review/AI_TOOL_TERMS_FINAL_REPORT.md | VERIFIED |
| AI-generated asset register | legal-review/AI_GENERATED_ASSET_REGISTER.md | VERIFIED |
| Blocklist licensing final report | legal-review/BLOCKLIST_LICENSING_FINAL_REPORT.md | VERIFIED |
| AGPL distribution compliance report | legal-review/AGPL_DISTRIBUTION_COMPLIANCE_REPORT.md | VERIFIED |
| Privacy docs | legal-review/PRIVACY_POLICY_DRAFT.md | VERIFIED |
| Reviewer decision matrix (earlier) | legal-review/REVIEWER_DECISION_MATRIX.md | VERIFIED |
| Owner action checklist (earlier) | legal-review/OWNER_ACTION_CHECKLIST.md | VERIFIED |
| Blocker register | legal-review/LEGAL_BLOCKER_REGISTER.json | VERIFIED (20 blockers, 6 P0) |
| Publisher clarification draft | legal-review/PUBLISHER_CLARIFICATION_EMAIL.md | Draft only, not sent |
| Freebuff clarification draft | legal-review/FREEBUFF_CLARIFICATION_EMAIL.md | Draft only, not sent |
| Alternative blocklist build (Sprint 37) | tools/alt_build_stevenblack_only/* | VERIFIED |
| Release manifest consistency test | tools/release_manifest_consistency_test.py | 13/13 pass |

## 4. Sprint 38 evidence

| Artifact | Path | Status |
|---|---|---|
| Model artifact verification | legal-review/MODEL_ARTIFACT_VERIFICATION.md | VERIFIED |
| Model redistribution rights report | legal-review/MODEL_REDISTRIBUTION_RIGHTS_REPORT.md | VERIFIED (closure phase: model permission confirmed; training data unresolved) |
| Model attribution compliance matrix | legal-review/MODEL_ATTRIBUTION_COMPLIANCE_MATRIX.md | VERIFIED |
| Training-data provenance reconciliation | legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md | VERIFIED (e621/Danbooru absent from CREDITS) |
| Publisher clarification email (14 questions) | legal-review/PUBLISHER_CLARIFICATION_EMAIL.md | Draft only, not sent |
| Model rights contingency plan | legal-review/MODEL_RIGHTS_CONTINGENCY_PLAN.md | VERIFIED |
| Machine-readable model rights status | legal-review/MACHINE_READABLE_MODEL_RIGHTS_STATUS.json | VERIFIED (closure phase: PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED; training data UNRESOLVED) |

## 5. Sprint 39 evidence

| Artifact | Path | Status |
|---|---|---|
| Contributor commit audit | legal-review/CONTRIBUTOR_COMMIT_AUDIT.md | VERIFIED (241 commits) |
| Freebuff eight-commit rights report | legal-review/FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md | VERIFIED |
| Freebuff clarification email (8 SHAs) | legal-review/FREEBUFF_CLARIFICATION_EMAIL.md | Draft only, not sent |
| AI-generated code provenance register | legal-review/AI_GENERATED_CODE_PROVENANCE_REGISTER.json | VERIFIED (75 commits) |
| ChatGPT output rights report | legal-review/CHATGPT_OUTPUT_RIGHTS_REPORT.md | VERIFIED |
| AI-generated asset register (JSON) | legal-review/AI_GENERATED_ASSET_REGISTER.json | VERIFIED (8 assets) |
| Reconstructed baseline provenance report | legal-review/RECONSTRUCTED_BASELINE_PROVENANCE_REPORT.md | VERIFIED |
| Ownership remediation plan | legal-review/OWNERSHIP_REMEDIATION_PLAN.md | VERIFIED |
| Updated contributor ownership register | legal-review/CONTRIBUTOR_OWNERSHIP_REGISTER.md | VERIFIED |

## 6. Sprint 40 evidence

| Artifact | Path | Status |
|---|---|---|
| Blocklist source and licence audit | legal-review/BLOCKLIST_SOURCE_AND_LICENCE_AUDIT.md | VERIFIED |
| OISD distribution review | legal-review/OISD_DISTRIBUTION_REVIEW.md | VERIFIED |
| StevenBlack attribution verification | legal-review/STEVENBLACK_ATTRIBUTION_VERIFICATION.md | VERIFIED |
| Alternative blocklist build report | legal-review/ALTERNATIVE_BLOCKLIST_BUILD_REPORT.md | VERIFIED |
| AGPL corresponding source plan | legal-review/AGPL_CORRESPONDING_SOURCE_PLAN.md | VERIFIED |
| Third-party component compliance matrix | legal-review/THIRD_PARTY_COMPONENT_COMPLIANCE_MATRIX.md | VERIFIED |
| Package profile licence inventory | legal-review/PACKAGE_PROFILE_LICENCE_INVENTORY.json | VERIFIED (JSON valid) |
| Reproducible source availability report | legal-review/REPRODUCIBLE_SOURCE_AVAILABILITY_REPORT.md | VERIFIED |
| SBOM and provenance reconciliation | legal-review/SBOM_PROVENANCE_RECONCILIATION.md | VERIFIED |
| Updated third-party notices | extension/THIRD_PARTY_NOTICES.md | VERIFIED |

## 7. Core technical artifacts

| Artifact | Path | Key values |
|---|---|---|
| Model artifact | extension/models/notsosafety-nano.onnx | SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675, 19,870,256 bytes, rev 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 |
| Model licence materials | extension/third_party_licenses/notsosafety/{LICENSE,NOTICE,CREDITS.jsonl.gz} | VERIFIED (presence) |
| ONNX Runtime Web | extension/vendor/ort/* | v1.31.1, MIT, checksum pinned and matched exact ZIP (LB-18 RESOLVED) |
| Blocklist combined | extension/rules/adult.json | SHA-256 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17, 539,312 domains, 540 rules |
| Blocklist alternative | tools/alt_build_stevenblack_only/adult.json | SHA-256 fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0, 76,702 domains, 77 rules |
| StevenBlack snapshot | third_party_data/stevenblack_hosts_porn-only.txt | SHA-256 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7 |
| OISD snapshot | third_party_data/oisd_nsfw_domainswild.txt | SHA-256 c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793 |
| Blocklist provenance (combined) | tools/blocklist_provenance.json | VERIFIED |
| Blocklist provenance (alternative) | tools/alt_build_stevenblack_only/blocklist_provenance.json | VERIFIED |
| Third-party inventory | tools/third_party_inventory.json | VERIFIED |
| SBOM public | tools/sbom_public.json | SHA-256 d454bb31253031fca1f0da96c2348304e7fe412aca7ffaba68aea8edd3038d39 |
| SBOM model-backed | tools/sbom_model_backed.json | SHA-256 d934d7abd5d5c9ed9d9d5593af86385c7ae2ef6905337dfeb4b19283c1b83eb7 |
| SBOM development | tools/sbom_development.json | SHA-256 fd4180b68676f6017f32176099f5af0d3a8b5739676f0d5013eb335f664630fa |
| Final release manifest | tools/final_release_manifest.json | VERIFIED |
| Model-free package | dist/pornguard-ai-0.14.1-public-beta.zip | SHA-256 0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c, 5,352,569 bytes, 72 files |
| Model-backed package | dist/pornguard-ai-0.14.2-model-backed.zip | SHA-256 23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7, 27,424,869 bytes, 88 files (historical; exact reviewed ZIP is VERIFIED-5ccd83f6 below) |
| Exact model-backed package | dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip | SHA-256 5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0, 27,432,154 bytes, 89 files |

## 8. Outdated conclusions not carried forward

- Sprint 37 provisional model rights conclusions are superseded by Sprint 38 unresolved findings.
- Any earlier claim that the model is cleared is not carried forward. Closure phase confirms model commercial redistribution permission (LB-01) for the exact artifact; training-data rights remain UNRESOLVED (LB-02) and public distribution remains NO-GO.
- The alternative blocklist build is not treated as a legal clearance.
- No earlier conclusion implying public distribution readiness is carried forward.

## 9. Legal flags (unchanged)

- training_data_cleared = false
- training_data_review_status = not_independently_audited
- public_distribution_authorized = false

No distribution authorized.

---

## 10. Closure-phase evidence (23 December 2026)

- `LEGAL_BLOCKER_CLOSURE_REPORT.md` — main closure report, evidence register, blocker matrix, remaining public-distribution blockers.
- `legal-review/NOTSOSAFETY_PUBLISHER_REDISTRIBUTION_CONFIRMATION.md` — publisher confirmation verified; status `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`.
- `legal-review/LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json` — 89-file exact ZIP hash/compliance inventory.
- `legal-review/LEGAL_CLOSURE_PACKAGE_FILE_TABLE.md` — human-readable file-by-file table.
- `tools/legal_closure_package_audit.py` — reproducible evidence-only audit script.
- Updated model rights evidence: `MODEL_RIGHTS_EVIDENCE.md`, `MODEL_RIGHTS_FINAL_EVIDENCE_REPORT.md`, `MODEL_REDISTRIBUTION_RIGHTS_REPORT.md`, `MODEL_RIGHTS_CLOSURE_REPORT.md`, `MACHINE_READABLE_MODEL_RIGHTS_STATUS.json`.
- Updated training-data provenance: `TRAINING_DATA_PROVENANCE_RECONCILIATION.md`.
- Updated third-party inventory: `THIRD_PARTY_COMPONENT_COMPLIANCE_MATRIX.md`, `PACKAGE_PROFILE_LICENCE_INVENTORY.json`, root `THIRD_PARTY_LICENSE_INVENTORY.md`.
- Updated contributor/AI-tool register: `CONTRIBUTOR_OWNERSHIP_REGISTER.md`, `AI_TOOL_TERMS_FINAL_REPORT.md`, `FREEBUFF_CONTRIBUTION_RIGHTS_DECISION.md`, `CHATGPT_OUTPUT_RIGHTS_REPORT.md`, `AI_TOOL_OWNERSHIP_CLOSURE_REPORT.md`.
- Updated blocklist/AGPL records: `STEVENBLACK_*`, `BLOCKLIST_SOURCE_AND_LICENCE_AUDIT.md`, `OISD_DISTRIBUTION_REVIEW.md`, `AGPL_*`.
- Final blocker registers: `MASTER_LEGAL_BLOCKER_REGISTER.json`, `LEGAL_BLOCKER_REGISTER.json`, `FINAL_LEGAL_CLEARANCE_MATRIX.json`.

Legal flags unchanged.

## 8. Four-open-blocker evidence update (24 December 2026)

| Artifact | Path | Status |
|---|---|---|
| Evidence exhaustion audit | legal-review/FOUR_OPEN_BLOCKERS_EVIDENCE_EXHAUSTION_AUDIT.md | Verified repository evidence inventory; four blockers remain open |
| Public-source evidence addendum | legal-review/FOUR_OPEN_BLOCKERS_PUBLIC_SOURCE_EVIDENCE.md | Public primary-source URLs, retrieval date, effective-date checks, model-version mismatch and scope limitations recorded |
| Updated controlling blocker register | FINAL_MASTER_BLOCKER_REGISTER.json | LB-02, LB-09, LB-11 and LB-13 descriptions reconciled to new public evidence; statuses remain OPEN |

Public sources recorded:
- NotSoCompany Nano model card: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- NotSoCompany Small v0.10 model card (sibling-model cross-check only): https://huggingface.co/NotSoCompany/notsosafety-vision-small
- Freebuff Terms (published page states effective 2026-12-26): https://freebuff.com/terms-of-service
- Freebuff Privacy Policy (published page states effective 2026-12-26): https://freebuff.com/privacy-policy
- Freebuff public repository: https://github.com/CodebuffAI/freebuff

Evidence limitations: current Freebuff terms/privacy are future-effective relative to retrieval date and the historical 2026-12-20 commits; they cannot establish historical acceptance or an account-specific repository connection. The surfaced Nano landing page is v0.9-preview, while the candidate pins v0.10-preview; the Small v0.10 page is not Nano evidence. The reported Freebuff support acknowledgement in the controlling register is not backed by a support transcript currently present in the legal-review directory and is treated as an uncorroborated lead pending the primary record.

No private account records, contracts, provider responses, or eligibility findings were invented or added. No external messages were sent. Legal flags remain unchanged; public distribution remains NO-GO.

## 9. Deeper four-blocker investigation (24 December 2026)

| Artifact | Path | Status |
|---|---|---|
| Public-source evidence and eight-commit API audit | legal-review/FOUR_OPEN_BLOCKERS_PUBLIC_SOURCE_EVIDENCE.md | Added individual GitHub commit API metadata for all eight Freebuff-attributed SHAs; historical terms scope and limitations recorded |
| Updated evidence exhaustion audit | legal-review/FOUR_OPEN_BLOCKERS_EVIDENCE_EXHAUSTION_AUDIT.md | Added primary GitHub attribution verification and clarified chronology of 23-Dec draft versus 24-Dec reported support contact |
| Updated controlling register | FINAL_MASTER_BLOCKER_REGISTER.json | LB-13 description reconciled to GitHub API metadata and support-thread evidence gap |

New primary repository evidence:
- Eight individual GitHub commit API records: each records author and committer email as dev@freebuff.com.
- Five commits include substantive source/test/tool/report changes; three are SHA-update-only report changes.
- The public Freebuff Terms and Privacy Policy pages retrieved on 2026-12-24 state an effective date of 2026-12-26, so they are not evidence of historical acceptance during the 2026-12-20 commits.
- Existing repository terms research records historical output ownership and separate conditional Repository Contribution Terms; account acceptance and selected repository snapshot remain absent.

No blocker was closed. No external email was sent by this pass. No private account records were accessed or added. Public distribution remains NO-GO.

