# AGPL Corresponding Source Plan

Date: 22 December 2026
Sprint: 40
Status: PLAN PREPARED. Not executed. No archive uploaded or published. No distribution authorized.

## 1. Purpose

This plan defines a reproducible procedure to make the corresponding source available for the PornGuard AI browser extension, as required by AGPL-3.0, without publishing or uploading anything in this sprint.

## 2. Exact source identity

- Repository: khem73/PornGuard-AI (local clone).
- Branch: work/sprint32-product-remediation-20261222.
- Source revision addressed: 32121bc63db5191de4e6c086e5986ca85c845246 (remote HEAD at Phase 2 start).
- Evidence branch: same.
- Source archive: prepared in Phase 2 (not published). See section 11.

## 3. Source archive contents (planned)

The corresponding source archive should include:

1. All source files at the exact source commit (extension/, tools/, manifests/, legal-review/).
2. Root LICENSE (AGPL-3.0) and extension/LICENSE.
3. extension/THIRD_PARTY_NOTICES.md.
4. All third-party licence texts in extension/third_party_licenses/.
5. Model licence materials (extension/third_party_licenses/notsosafety/).
6. Blocklist provenance (tools/blocklist_provenance.json; alternative build provenance).
7. SBOM files (tools/sbom_public.json, sbom_model_backed.json, sbom_development.json).
8. Third-party inventory (tools/third_party_inventory.json).
9. Build scripts (build.py, tools/make_big_list.py, tools/build_blocklist_stevenblack_only.py, tools/acquire_notsosafety_model.py).
10. Dependency manifests (requirements.txt, package files if any).

## 4. Corresponding package hashes

Phase 2 candidate (current):

- Model-backed candidate: dist/pornguard-ai-0.14.2-model-backed.zip — SHA-256 e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492, 26.2 MB, 90 files.
- Model SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 (unchanged).
- Previous verified package (for comparison): pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip — SHA-256 5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0, 89 files.

Historical (Sprint 40, superseded):

- Model-free package: dist/pornguard-ai-0.14.1-public-beta.zip — SHA-256 0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c, 5,352,569 bytes, 72 files.
- Model-backed package: dist/pornguard-ai-0.14.2-model-backed.zip — SHA-256 23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7, 27,424,869 bytes, 88 files.

## 5. Reproduction instructions (planned)

1. Check out the exact source commit.
2. Verify the source tree matches the archive (file-by-file diff).
3. Run the build scripts to regenerate the package.
4. Compare the regenerated package hash to the recorded hash.
5. Verify all third-party licence texts and notices are included.
6. Verify the SBOM matches the actual package contents.
7. Have the plan reviewed by a qualified independent reviewer before any distribution.

## 6. Source correspondence verification

- The source tree at the release commit is the candidate corresponding source.
- Whether it corresponds exactly to the packaged release (including all modified files and required notices) must be verified against the actual ZIP. ACTION REQUIRED.
- The reconstructed baseline commit (8e3b933) reconstructs a prior state from a release ZIP and does not prove original authorship. NOT VERIFIED.

## 7. Modification notices

- Status: PRESENT (Phase 2, 2026-12-23). `extension/MODIFICATIONS.md` created and included in the candidate ZIP (90 files).
- Covers: modified/generated files, transformations, build scripts, dates, source revision, corresponding source access.
- Legal sufficiency of form/content still requires independent legal review.

## 8. Distribution method

- Distribution method: browser extension (Chrome/Edge), Manifest V3, declarativeNetRequest.
- AGPL-3.0 network-use (Section 13) and corresponding-source obligations must be reviewed against this distribution method. INDEPENDENT LEGAL REVIEW REQUIRED.

## 9. Restrictions applied

- No archive created or uploaded. VERIFIED.
- No source published. VERIFIED.
- No package published. VERIFIED.
- Legal flags unchanged. VERIFIED.

Legal flags unchanged. No distribution authorized.

---

## 10. Closure-phase update (23 December 2026)

Exact package-to-source map generated for `pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip` in `LEGAL_CLOSURE_PACKAGE_COMPLIANCE.json`:

- 89 ZIP members; 86 match repository source bytes at starting remote HEAD `ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23`.
- 1 model member (`models/notsosafety-nano.onnx`) matches official pinned Hugging Face FP32 artifact (`28618498...`).
- 2 generated status members (`DISTRIBUTION_STATUS.json`, `MODEL_DISTRIBUTION_STATUS.json`) come from `build.py`.
- 0 source mismatches.

Plan remains prepared, not executed. Required at distribution: publish corresponding source archive or written offer; include `MODIFICATIONS.md` for generated/transformed files; retain all licence/notice files; make source available under AGPLv3 §6/§13. This is a compliant engineering solution; publication is not authorized now.

LB-05 final status: **CONDITIONAL**.
---

## 11. Phase 2 package compliance update (23 December 2026)

- Source revision addressed: 32121bc63db5191de4e6c086e5986ca85c845246.
- Candidate ZIP: dist/pornguard-ai-0.14.2-model-backed.zip, SHA-256 e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492, 90 files.
- Model SHA-256 unchanged: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
- Corresponding source archive prepared (not published):
  dist/pornguard-ai-0.14.2-model-backed-corresponding-source.zip, SHA-256 828c973c72c1d43c6ef88490f86fdc0c91990943a6865580ddf0a7d23ec9f493, 1215 files, 27,482,440 bytes.
- MODIFICATIONS.md present in candidate ZIP.
- LB-05, LB-06 final status: CONDITIONAL (prepared; not published/offered).
- No public release or store submission. public_distribution_authorized=false.
