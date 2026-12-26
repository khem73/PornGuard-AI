# PornGuard AI v0.15.0 Model-Free Public Beta — release readiness matrix

Date: 26 December 2026

| Area | Status | Evidence | Remaining condition |
|---|---|---|---|
| Public-profile build | PASS | CI run #94 built and validated the exact revised PR candidate ZIP with 47 files. | None for the tested source commit. |
| Model/runtime exclusion | PASS | Package inspection 39/39; no model weights, ONNX Runtime, WASM runtime or offscreen permission. | Do not market this package as AI image/video detection. |
| ZIP integrity and manifest | PASS | ZIP inspection 39/39, manifest and member hashes match, CRC checks pass. | Rebuild and revalidate any changed package. |
| Negative artifact tests | PASS | 16/16 invalid-package cases rejected. | None for tested cases. |
| Model-free background behavior | PASS | 33/33 tests. | Interactive browser testing remains separate. |
| Signed-update behavior | PASS | 24/24 tests; remote updates remain disabled in this candidate. | Do not claim remote updates are active. |
| Required-file validation | PASS | Public-profile required-file tests 83/83. | None for tested profile. |
| Model-free development-copy tests | PASS | 56/56 tests. | Not a substitute for browser acceptance of the exact ZIP. |
| Exact ZIP checksum | PASS | SHA-256 370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0. | Any package change requires a new checksum. |
| Chrome exact-ZIP acceptance | PASS | CI run #94 loaded the exact revised ZIP in stable Chrome; 25/25 checks passed. ZIP SHA-256 370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0. | Independent human accessibility review remains recommended. |
| Edge exact-ZIP acceptance | PASS | CI run #94 loaded the exact revised ZIP in stable Edge; 25/25 checks passed. ZIP SHA-256 370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0. | Human hands-on accessibility/usability sign-off remains. |
| AI image/video accuracy | NOT APPLICABLE TO THIS PACKAGE | No AI model or media inference is included. | A future AI-enabled package needs separate representative accuracy evaluation. |
| Keyword UX source review | PASS WITH FIXES | Dashboard source reviewed for keyword add/edit/delete, scopes, match mode, limits, and model-free messaging. Misleading AI model/picture claims and model-specific controls were corrected in this PR. | Automated exact-ZIP interaction acceptance is complete (25/25 each browser, run #94); independent human accessibility review remains recommended. |
| Privacy documentation | PARTIALLY READY | Privacy policy and store drafts now describe URL processing, optional title/visible-text keyword rules, local storage, unavailable media classification and normal browser requests. | Host final policy and complete independent/privacy/store review. |
| Operator identity and contact | OPEN | Verified operator name, postal address and dedicated privacy-request contact are not in the publication record. | Eligible release operator must supply accurate details. |
| Store declarations | OPEN | Draft permission and data-use materials exist. | Eligible release operator must personally complete the live Partner Center declarations. |
| Contributor/source provenance | PARTIAL | Historical Freebuff attribution and commit history are retained. | Review applicable contributor permissions and third-party source conditions for the exact distribution scope. |
| Training-data rights | NOT INCLUDED IN THIS ZIP | The model-free package contains no model weights or training data. | Keep rights review open for any future AI-enabled package; await the relevant rights-holder response. |
| Public distribution authorization | NO-GO | Engineering CI is green, but operator, store and remaining provenance conditions are not complete. | Do not submit or publish until those conditions are met. |

## Decision

**Engineering validation: PASS for the exact v0.15.0 PR candidate ZIP. Public distribution: NOT AUTHORIZED.**

CI success includes automated exact-ZIP browser acceptance, but does not establish legal clearance, store approval or real-world AI accuracy. The code-level keyword UX review is complete and its model-free messaging defects were corrected. A human hands-on interaction/accessibility review remains; no one should treat static source inspection as a live usability test.


**Latest dashboard revision:** the model-free dashboard copy/control fixes are included in PR head `3ba11d06e2539bd5fbda4432c2a9d45f989cdebb`. Fresh public-beta CI run #94 completed successfully, including exact-ZIP Chrome and Edge acceptance (25/25 each), 39 package checks, 83 required-file checks and 56 model-free build checks. Candidate ZIP SHA-256: `370654f2566b8d80549d587b61705d26c62bfee16f546dfe6f76b8084a9ab4a0`. Run: https://github.com/khem73/PornGuard-AI/actions/runs/51906195063.


## Manual blocker crosswalk — 26 December 2026

A separate candidate-specific manual disposition is recorded in [MODEL_FREE_BLOCKER_DISPOSITION_2026-12-26.md](MODEL_FREE_BLOCKER_DISPOSITION_2026-12-26.md). It distinguishes model/data/runtime items that are not present in this ZIP from repository-wide or operator obligations that remain open. It deliberately does not amend the AI-enabled candidate's master blocker register and does not treat the training-data task as closed.

**Scoped outcome remains unchanged:** model-free engineering validation PASS; public distribution NOT AUTHORIZED pending verified operator/contact details, the operator's own store declarations, and remaining provenance/privacy review.


## Latest privacy-scope revision and exact-package CI — 26 December 2026

The dashboard now leaves the optional visible-text keyword scope unchecked for newly created rules and displays an adjacent warning that enabled scanning may include message-like text rendered in signed-in page areas. Privacy disclosures, Edge data-use/permission drafts and store listing drafts were updated to match. Existing saved keyword rules are not silently rewritten.

CI run #106 passed on source commit `16ef14b01a3e68e6acf52e9f181192b0beeab061`: exact ZIP SHA-256 `5781331ce7d507c8fd276e6e229e8420ece64400e160cc1c12275751fea52297`, 47 files, package checks 39/39, negative cases 16/16, background 33/33, signed-update 24/24, required files 83/83, model-free build 56/56, Chrome exact-ZIP 25/25, Edge exact-ZIP 25/25. Run: https://github.com/khem73/PornGuard-AI/actions/runs/51910253988.

Downloaded-artifact inspection confirmed the package contains no model/runtime/offscreen files, its manifest has no offscreen permission, and the new visible-text scope is unchecked by default with its warning present. This is an engineering pass only. Privacy hosting, operator declarations, human accessibility, rights review and store certification remain open.


The exact-ZIP artifact validator now includes explicit regression checks that the visible-text scope is unchecked by default and that its signed-in-page warning is present in the packaged dashboard. The check is in `tools/public_beta_artifact_test.py`; the next CI run will validate this assertion against the rebuilt ZIP.


## 2026-12-26 final handoff preparation update

- Added `release/FINAL_RELEASE_HANDOFF_RUNBOOK_2026-12-26.md` to preserve the final sequence after NotSoCompany evidence arrives. That separate evidence task remains unchanged.
- Added dashboard accessible names for ten static controls, a named navigation landmark, and dialog semantics for the confirmation overlay.
- Added exact-ZIP regression assertions in `tools/public_beta_artifact_test.py` for those attributes.
- Source inspection confirms the dashboard changes are present. This is not a human accessibility review.
- Latest visible successful CI is run #109 on `149e8563800ef053e59de75bd168b93b25453394`; no run for the updated branch head was visible. New accessibility assertions are NOT CI-passed.
- Public distribution remains unauthorized pending all external publisher, rights, privacy, review, live-host, accessibility and store gates.
