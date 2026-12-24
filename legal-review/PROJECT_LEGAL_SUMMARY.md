# PornGuard AI — Project Legal Summary

Date: 21 December 2026

This package prepares repository evidence for independent legal review. It is not
legal advice, not legal clearance, and not distribution authorization.

## Project identity

- Repository: `khem73/PornGuard-AI`
- Product: PornGuard AI browser extension (model-free v0.14.1 and model-backed v0.14.2 review candidate)
- Project licence: GNU AGPL-3.0 (repository `LICENSE`)
- Final decision status: NO-GO for public distribution, store submission, or commercial launch.

## Key evidence files

- `LICENSE` — project licence (AGPL-3.0).
- `extension/THIRD_PARTY_NOTICES.md` — third-party inventory notice.
- `NOTSOSAFETY_MODEL_RIGHTS_EVIDENCE.md` — model rights evidence.
- `OISD_STEVENBLACK_DECISION.md` — blocklist source decision.
- `AGPL_SOURCE_AVAILABILITY_CHECKLIST.md` — source availability checklist.
- `CONTRIBUTOR_OWNERSHIP_REGISTER.md` — contributor register.
- `CONTRIBUTOR_OWNERSHIP_AUDIT.md` — contributor audit.
- `MODEL_BACKED_PRODUCTION_QUALIFICATION_REPORT.md` — qualification report.
- `FINAL_GO_NO_GO_DECISION.md` — GO/NO-GO decision.
- `tools/final_release_manifest.json` — release manifest.
- `tools/third_party_inventory.json` — third-party inventory.
- `tools/blocklist_provenance.json` — blocklist build provenance.
- `tools/model_backed_zip_inventory.json` — package inventory.

## Legal flags (unchanged)

- `training_data_cleared`: false — EVIDENCE FOUND (recorded in `model_approval.json`).
- `training_data_review_status`: `not_independently_audited` — EVIDENCE FOUND.
- `public_distribution_authorized`: false — EVIDENCE FOUND.

## Status of each item

- NotSoSafety model: PENDING INDEPENDENT REVIEW (not cleared).
- OISD blocklist (GPL-3.0): BLOCKED (licence review pending; not excluded).
- StevenBlack blocklist: PENDING INDEPENDENT REVIEW (revision now pinned).
- AGPL-3.0 compliance: PENDING INDEPENDENT REVIEW.
- Contractor/contributor ownership: PENDING.
- Public distribution authorization: FALSE.

## Related detailed files

- `legal-review/MODEL_RIGHTS_EVIDENCE.md`
- `legal-review/BLOCKLIST_LICENSING_EVIDENCE.md`
- `legal-review/AGPL_COMPLIANCE_REVIEW.md`
- `legal-review/CONTRIBUTOR_OWNERSHIP_REGISTER.md`
- `legal-review/LEGAL_QUESTIONS_FOR_REVIEWER.md`
- `legal-review/MISSING_EVIDENCE_CHECKLIST.md`
- `legal-review/AI_TOOL_TERMS_AND_CODE_PROVENANCE.md`


---

## Current-candidate reconciliation — 24 December 2026

This addendum supersedes older candidate descriptions and blocklist/privacy status wording above where they conflict.

- Current candidate: PornGuard AI 0.16.0 AI-enabled review candidate; source commit recorded in `FINAL_MASTER_BLOCKER_REGISTER.json`.
- Current candidate excludes the OISD- and StevenBlack-derived domain feeds. LB-03/LB-04 remain conditional because historical packages and derivations are not fully audited; do not describe those feeds as active in the current candidate.
- NotSoSafety publisher permission to redistribute the exact pinned FP32 model artifact is confirmed for the model weights (LB-01). It does not clear the upstream training-image rights (LB-02).
- ONNX Runtime pinning/checksum verification is closed (LB-18).
- The current branch records owner-approved engineering retention/handling commitments in `OWNER_APPROVED_PRIVACY_AND_RETENTION_COMMITMENTS.md`.
- The owner confirmed the actual storage deletion/revocation test had been completed previously. Do not reopen that completed owner-confirmed test solely because redundant run #62 reported 31/32.
- Run #62 dynamic CDP trace observed 0 external HTTP(S) requests across 18 instrumented sessions in a synthetic extension-page/loopback-fixture flow. This is bounded evidence, not an exhaustive real-site network audit.
- LB-19 remains open for private operator identity/contact verification and independent privacy/store disclosure review.
- The latest exact-package CI run #62 has a separate browser acceptance failure in the deletion/revocation check (31/32 on both browsers). The failure output reports that the harness could not confirm the operation. This does not erase the owner's earlier manual-test confirmation, but the latest exact package must not be described as 32/32 passing.
- Distribution remains NO-GO. `public_distribution_authorized=false`, `training_data_cleared=false`, and `ai_accuracy_established=false`.

The authoritative per-blocker status is the current `FINAL_MASTER_BLOCKER_REGISTER.json` on the working branch.
