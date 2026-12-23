# Phase 2 Package Compliance Report

Date: 23 December 2026
Status: Evidence preparation only. Not legal advice. No public distribution authorized.

## 1. Starting and final remote HEAD

- Starting remote HEAD (Phase 2 start): `32121bc63db5191de4e6c086e5986ca85c845246`
  on branch `work/sprint32-product-remediation-20261222`.
- Worktree: `guardian-phase2-compliance-20261223` (detached at starting HEAD).
- Final remote HEAD: this commit (SHA recorded at push time; see delivery message). A commit cannot contain its own SHA.

## 2. Changed-file list

Modified (tracked):
- `build.py` — added `MODIFICATIONS.md` to `REQUIRED_MODEL_BACKED`.
- `extension/THIRD_PARTY_NOTICES.md` — added six-input StevenBlack attribution table.
- `legal-review/AGPL_CORRESPONDING_SOURCE_PLAN.md` — reconciled source identity, package hashes, modification-notice status, Phase 2 update.
- `legal-review/FINAL_DISTRIBUTION_GATE.md` — added Phase 2 package compliance update.
- `legal-review/FINAL_LEGAL_CLEARANCE_MATRIX.json` — updated Blocklists/AGPL/Model packaging rows.
- `legal-review/FINAL_LEGAL_REVIEW_DECISION_MATRIX.json` — updated LB-04/LB-05/LB-06 notes.
- `legal-review/MASTER_LEGAL_BLOCKER_REGISTER.json` — updated LB-04/LB-05/LB-06 remediation and evidence.

Added (untracked):
- `extension/MODIFICATIONS.md` — AGPL modification notice included in candidate ZIP.
- `tools/make_corresponding_source.py` — reproducible corresponding-source archive builder.
- `PHASE2_PACKAGE_COMPLIANCE_REPORT.md` — this report.

Generated (gitignored, not committed):
- `dist/pornguard-ai-0.14.2-model-backed.zip` and `.sha256` and build manifest.
- `dist/pornguard-ai-0.14.2-model-backed.VERIFIED-e1d44b1c...zip`.
- `dist/pornguard-ai-0.14.2-model-backed-corresponding-source.zip`.
- `dist/staging/model-backed/...`.
- `extension/models/notsosafety-nano.onnx` (copied, gitignored; SHA-256 verified).

No extension runtime logic, model, threshold or classification behavior changed.

## 3. New ZIP hash and size

- File: `dist/pornguard-ai-0.14.2-model-backed.zip`
- SHA-256: `e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492`
- Size: 27,435,336 bytes (26.2 MB)
- Members: 90 files (previous verified package had 89; +1 `MODIFICATIONS.md`)
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` (unchanged)

## 4. Model identity verification

- Model: NotSoSafety Nano v0.10-preview FP32.
- Artifact: `onnx/notsosafety-vision-nano.fp32.onnx`.
- Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- Size: 19,870,256 bytes.
- Licence: Apache-2.0.
- Publisher confirmation: `PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED`
  (official Hugging Face discussion comment #6b2a6eb37fbb459844516feb, Dan Soul).
- New ZIP model member hash matches exactly. No model modification.
- `training_data_cleared` remains false.

## 5. Six-input attribution verification

Pinned upstream revision: `8f043bbc6051809afd4507ccf145aa1e04a56695`
(StevenBlack/hosts, alternates/porn-only). Each row verified against the upstream
`extensions/porn/<source>/update.json` (and `extensions/porn/bigdargon/update.json`).
Upstream `license.txt` SHA-256 `8fea4b3d...` is byte-identical to packaged
`third_party_licenses/StevenBlack-hosts-license.txt`.

| # | Creator / contributor | Source name | Exact source URL (raw hosts) | Licence |
|---|---|---|---|---|
| 1 | BigDargon (bigdargon) | BigDargon's adult domain blocking hosts file | https://raw.githubusercontent.com/bigdargon/hostsVN/master/extensions/adult/hosts-VN | MIT |
| 2 | brijrajparmar27 | brijrajparmar27 - pornography | https://raw.githubusercontent.com/brijrajparmar27/host-sources/master/Porn/hosts | CC BY 4.0 |
| 3 | Clefspeare13 | pornhosts -- a consolidated anti porn hosts file | https://raw.githubusercontent.com/StevenBlack/hosts/master/extensions/porn/clefspeare13/hosts | MIT |
| 4 | Sinfonietta | Sinfonietta's porn blocking hosts file | https://raw.githubusercontent.com/Sinfonietta/hostfiles/master/pornography-hosts | MIT |
| 5 | Sinfonietta | Sinfonietta's snuff-site blocking hosts file | https://raw.githubusercontent.com/Sinfonietta/hostfiles/master/snuff-hosts | MIT |
| 6 | tiuxo | Tiuxo hostlist - pornography | https://raw.githubusercontent.com/tiuxo/hosts/master/porn | CC BY 4.0 |

Counts: 4 MIT + 2 CC BY 4.0 (matches upstream readme table and six update.json records).
Packaged in `extension/THIRD_PARTY_NOTICES.md` section 2.6.1.
Residual: upstream metadata does not independently prove each publisher's authority
for every entry (LB-04 remains CONDITIONAL).

## 6. Modification-notice verification

- File: `extension/MODIFICATIONS.md` (new).
- Included in candidate ZIP: yes (90 files; `MODIFICATIONS.md` present).
- Content: modified/generated files, transformations, build scripts, dates,
  source revision, corresponding-source access instructions.
- Build check (`python build.py check --profile model-backed`) passed and now
  requires `MODIFICATIONS.md` via `REQUIRED_MODEL_BACKED`.

## 7. Corresponding-source archive hash

- File: `dist/pornguard-ai-0.14.2-model-backed-corresponding-source.zip`
- SHA-256: `828c973c72c1d43c6ef88490f86fdc0c91990943a6865580ddf0a7d23ec9f493`
- Size: 27,482,440 bytes
- Members: 1,215 files
- Contents: full source tree at revision 32121bc..., build scripts, dependency
  manifests, licence/notice files, blocklist provenance, generated-file mapping.
- Status: prepared, not published or uploaded.

## 8. Exact-package acceptance results

- `python build.py check --profile model-backed`: OK.
- `python build.py zip --profile model-backed`: OK (90 files).
- Model SHA-256 in new ZIP matches exactly.
- Runtime source files byte-identical to previous verified package
  (`pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip`) except
  `THIRD_PARTY_NOTICES.md` (attribution added) and the new `MODIFICATIONS.md`.
  No runtime logic, model or threshold changes.
- All third-party licence materials present in ZIP (13 licence/notice files).
- Source correspondence reproducible (build script + manifests included).
- No unexpected files or model changes.
- Browser installation/product-acceptance/AI-inference verification in Chrome and
  Edge was not re-run in this environment. Because no runtime file changed, the
  full browser acceptance suite is not triggered by this change; however,
  installation and inference should be re-verified against the new ZIP hash
  before any further step.

## 9. Updated blocker matrix

- LB-01: PUBLISHER_COMMERCIAL_REDISTRIBUTION_PERMISSION_CONFIRMED (unchanged).
- LB-18: RESOLVED (unchanged).
- LB-04: CONDITIONAL (packaged six-input attribution added; upstream authority residual).
- LB-05: CONDITIONAL (corresponding source archive prepared, not published).
- LB-06: CONDITIONAL (MODIFICATIONS.md present in candidate ZIP).
- LB-02: UNRESOLVED.
- LB-03, LB-07, LB-16: CONDITIONAL (unchanged).
- LB-08, LB-09, LB-10, LB-11, LB-12, LB-13, LB-14, LB-15, LB-17, LB-19, LB-20: UNRESOLVED.
- Counts: 1 publisher-confirmed, 1 resolved, 6 conditional, 12 unresolved.
- `public_distribution_authorized=false`, `training_data_cleared=false`,
  `ai_accuracy_established=false`.

## 10. Every remaining unresolved issue

- LB-02: training-data provenance not audited (training_data_cleared=false).
- LB-03: OISD GPL-3.0 compatibility unresolved.
- LB-07: combined-work obligations (Apache-2.0 model + AGPL project) unreviewed.
- LB-08: Freebuff/Codebuff legal entity continuity not verified.
- LB-09: Freebuff minimum-age compliance unresolved.
- LB-10: Freebuff output-ownership clause applicability to local law.
- LB-11: repository connection to Freebuff Cloud unverified.
- LB-12: 8 Freebuff-authored commits identity and authorization unverified.
- LB-13: contractor/CLA/invoice records missing.
- LB-14: no per-file/per-block AI origin tracking.
- LB-15: Codex third-party code reproduction risk unreviewed.
- LB-16: asset provenance (icons/logos) unverified (CONDITIONAL).
- LB-17: AI disclosure obligations unreviewed.
- LB-19: privacy policy and store declarations not published/reviewed.
- LB-20: public distribution not authorized.
- Additional residual: upstream publisher authority for StevenBlack six inputs (LB-04);
  AGPL corresponding-source offer not yet published (LB-05);
  modification-notice legal sufficiency pending review (LB-06).
- No public release, store submission, or paid services performed.

End of Phase 2. Stop here; await further authorized instruction.