# Manual blocker disposition — model-free beta scope

Date: 26 December 2026  
Repository: `khem73/PornGuard-AI`  
Branch: `work/model-free-publication-prep-20261226`  
Candidate: v0.15.0 model-free public-beta PR candidate  
Related PR: https://github.com/khem73/PornGuard-AI/pull/12  
Exact tested ZIP: `370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0`  
Evidence run: https://github.com/khem73/PornGuard-AI/actions/runs/51906195063

## Decision boundary

This is a candidate-specific engineering and scope crosswalk. It does not amend or override `FINAL_MASTER_BLOCKER_REGISTER.json`, which tracks the separate AI-enabled 0.16.0 review candidate. It does not authorize merging to a release branch, store submission, publication, or public distribution.

The model-free package has no AI model weights, ONNX Runtime, WASM inference runtime, or media-classification capability. It provides site and user-configured keyword blocking only. The exact ZIP passed package inspection 39/39, required-file checks 83/83, model-free build tests 56/56, and exact-ZIP Chrome and Edge acceptance 25/25 each in run #94.

## Manual disposition by blocker

| Blocker | Model-free candidate disposition | What this means |
|---|---|---|
| LB-01 — model-weight redistribution | NOT APPLICABLE TO THIS ZIP | No model weights are packaged. Existing permission evidence remains scoped to the pinned model and is not needed to distribute this model-free ZIP. |
| LB-02 — training-data rights | DEFERRED AS REQUESTED; NOT CLOSED | No training data or trained model is in this ZIP. The separate AI-model training-data investigation is deliberately excluded from this manual pass. Do not change the AI candidate's `training_data_cleared=false` flag. |
| LB-03 / LB-04 — domain-list source rights | NOT APPLICABLE TO THIS ZIP; HISTORICAL SCOPE UNCHANGED | The model-free build profile does not bundle the default third-party domain lists. This does not clear historical repository snapshots or prior releases. |
| LB-05 / LB-06 — corresponding source and notices | STILL REQUIRES SCOPE REVIEW | The model-free ZIP has its own tested package/source relationship, but this does not establish legal sufficiency of source offers or notices for every historical or repository distribution. |
| LB-07 — model/runtime third-party obligations | NOT APPLICABLE FOR MODEL/ONNX COMPONENTS IN THIS ZIP | The model-free ZIP omits those components. This is not a blanket clearance of every other third-party component. |
| LB-08 to LB-14 — historical tool/contributor provenance | NOT CLOSED | Model-free packaging does not erase historical contributions or establish contributor authority, assignment, account eligibility, or line-level ownership. Existing attribution and Git history must remain intact. |
| LB-15 — bounded similarity audit | NOT TRANSFERRED | The prior closure was scoped to the 0.16.0 candidate and its defined audit. It is not automatically evidence for a different package or all repository history. |
| LB-16 — artwork provenance | CANDIDATE-SPECIFIC EVIDENCE ONLY | The model-free store assets and extension icons must be checked against their actual packaged files and source records. Historical artwork is not cleared by a newer generated asset. |
| LB-17 — store/privacy materials | PARTIAL; NOT APPROVED | Candidate drafts now describe model-free behavior accurately. Final publication still requires a stable hosted privacy URL, verified operator contact details, current store-policy review, and the eligible operator's own declarations. |
| LB-18 — ONNX Runtime pinning | NOT APPLICABLE TO THIS ZIP | ONNX Runtime is not included in the model-free package. The separate AI candidate's pinning evidence remains scoped to that candidate. |
| LB-19 — privacy/operator controls | ENGINEERING EVIDENCE PASS; RELEASE CONDITIONS OPEN | The package and disclosures have been tested, but live-host network observation, verified operator/contact details, retention commitments, and independent privacy/store review remain unresolved. |
| LB-20 — adult operator authorization | OPEN — RELEASE BLOCKER | An appropriately authorized adult must personally accept the operator role and complete any required store/account declarations. A statement relayed in chat is not authenticated operator authorization. |

## Evidence-backed work completed in this pass

1. Reconciled the latest model-free readiness matrix with CI run #94 and the exact ZIP checksum.
2. Confirmed the package's feature boundary: site and keyword blocking; no AI image/video classification.
3. Kept the separate AI-enabled candidate's training-data flag and release authorization unchanged.
4. Separated candidate-specific non-applicability from project-wide legal clearance.
5. Preserved historical contributor attribution and Git history; no attempt was made to erase or reassign authorship.
6. Kept the publication decision fail-closed while operator and privacy/store conditions remain outstanding.

## What would constitute a real closure

- A blocker may be marked not applicable only in this model-free candidate's scope, with the exact package and build evidence cited. Do not globally close it in the AI candidate register.
- Contributor, source-license, and tool-terms blockers need the relevant rights/authority evidence; a manual code inspection cannot create it.
- Privacy/operator and store blockers need the actual operator's verified details and personal review, plus the required external review.
- The model-free package must not be described as AI-powered image/video detection.

## Final scoped result

**Engineering validation: PASS for the exact model-free PR candidate ZIP.**  
**Model-free publication readiness: NOT YET APPROVED.**  
**AI-enabled candidate and training-data rights: unchanged; training-data task deliberately excluded from this pass.**

This document is a scope clarification and evidence map, not a legal opinion, independent audit, store approval, or public-release authorization.


## Latest exact-ZIP and privacy remediation update

CI run #106 passed on source commit `16ef14b01a3e68e6acf52e9f181192b0beeab061`. Exact ZIP SHA-256: `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`; 47 files; package 39/39; negative cases 16/16; background 33/33; signed update 24/24; required files 83/83; model-free build 56/56; Chrome 25/25; Edge 25/25. The downloaded artifact was independently inspected.

Visible-text keyword scanning is now opt-in by default for new rules, with a nearby disclosure warning. The policy and store drafts explain that it may inspect message-like text rendered in signed-in pages if the user enables that scope. This closes a candidate-specific default-UX/privacy-disclosure remediation, not the need for independent privacy review or live-host network observation.

Run: https://github.com/khem73/PornGuard-AI/actions/runs/51910253988.
