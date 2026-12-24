# FINAL_PUBLIC_DISTRIBUTION_GO_NO_GO

Date: 24 December 2026  
Assessment source commit for the exact no-AI candidate: `6bb11bb6c18917451fc8500678106668bac8c7ca`  
GitHub Actions run: https://github.com/khem73/PornGuard-AI/actions/runs/51517279367

## TECHNICAL STATUS

PASS for the isolated model-free curated-only review candidate:
- Python build and audit scripts compile.
- Domain/DNR, protection status, settings migration, message security, and site-exit policy regressions pass.
- Exact 54-member ZIP inspected.
- Every ZIP member is checked against the package manifest and source mapping.
- Corresponding-source archive is generated and hashed.
- The compiled domain set is independently reconstructed from the included project-maintained input and compared with the packaged DNR rules.
- The packaged candidate remains marked `REVIEW_CANDIDATE_ONLY`.

This is not a fresh Chrome/Edge browser acceptance run. It is not an AI accuracy evaluation. The candidate contains no AI model and provides site/URL-keyword blocking only.

## CANDIDATE ARTIFACT IDENTITY

- ZIP: `pornguard-ai-0.14.2-public-beta-curated-only.zip`
- SHA-256: `104daff130e38b982e6ab9bffe698e5c432e1584fd82c33e379b5b2704d6ebd1`
- Size: 175,140 bytes
- Members: 54
- Compiled entries: 151, in one declarativeNetRequest rule
- Corresponding-source archive: `pornguard-ai-0.14.2-public-beta-curated-only-corresponding-source.zip`
- Source archive SHA-256: `fa0c3f6564d9de08a4376f4a745e40fc829ae73b45a2c43f59b664bdc08d253f`
- Source archive size: 9,526,024 bytes

The ZIP and source archive were built and inspected in CI. They were not uploaded as downloadable artifacts, published, or submitted to a store.

## LICENSING STATUS

NO-GO for public distribution.

- The new candidate excludes OISD and StevenBlack imported feeds, the NotSoSafety model, and ONNX Runtime. This is candidate-specific exclusion, not a licence clearance for the old model-backed candidate.
- The new candidate uses the project's `extension/blocklist.txt` input. The inspected provenance file records one specific owner-reported addition with a snapshot check, but no per-entry origin records for the remaining entries. The curated list itself is therefore still a rights-evidence gap.
- AGPL corresponding source and modification evidence is built and hash-checked for this candidate. Legal sufficiency and any required source offer remain subject to qualified review.
- The Freebuff eight-commit assessment now records GitHub Terms Section D.6 and AGPL-3.0 notices in all eight commit snapshots as a conditional repository-licence route. Separate-agreement, contributor authority, and third-party-code questions remain open.
- NotSoSafety model training-data rights remain unaudited for the model-backed product.

## OWNERSHIP AND PROVENANCE STATUS

- A file-level Git-history report was generated for the active remediation branch ancestry: 439 commits, 88 AI-marked commits, 8 Freebuff developer-account commits, 1,303 files, and 89 files first present in the reconstructed baseline with unknown original provenance.
- The report records 28 assistant-generated remediation commits (16 explicit annotations and 12 isolated-branch path attributions), touching 8 files. It counts file touches; it does not infer line-level authorship or copyright ownership.
- No source-level third-party similarity review has yet been completed.
- New candidate icons are procedurally generated and their packaged hashes are verified. Historical/store assets are not cleared.
- Freebuff Cloud connection and any separate contractor/CLA agreement remain unverified.

## PRIVACY AND STORE READINESS

NOT READY. The privacy policy and store disclosures still need owner-approved operator/contact and retention commitments and independent review. No policy was published.

## STRICT FLAGS

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`

## PUBLIC DISTRIBUTION

**NO-GO.**

No merge to the release branch, publication, store submission, or release artifact upload was performed. The candidate and source archive are inspection evidence only.

The authoritative per-blocker status is recorded in `FINAL_MASTER_BLOCKER_REGISTER.json` and `TODAY_REMEDIATION_STATUS.md`.
