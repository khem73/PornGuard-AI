# AI Production Candidate — Readiness and Blocker Status

Date: 24 December 2026  
Branch: `work/ai-production-candidate-20261224`  
Candidate: PornGuard AI 0.16.0 AI-enabled review candidate  
Status: **TECHNICAL CANDIDATE BUILT; PUBLIC DISTRIBUTION NOT AUTHORIZED**

## 1. Executive status

The AI-enabled candidate retains the existing NotSoSafety v0.10-preview local image/video inference path and user-configured site and keyword controls. It is not the earlier no-AI candidate.

The candidate was built by GitHub Actions and passed the exact-package inspection workflow (run #7). The artifact was downloaded and independently inspected after CI:

| Artifact | Size | Members | SHA-256 |
|---|---:|---:|---|
| AI-enabled candidate ZIP | 24,635,557 bytes | 91 | `721a464e5f224d752549bc58f8d45c76afad4995c829f549091c83e3da82d562` |
| Corresponding project-source ZIP | 2,873,930 bytes | 95 | `bf4478f8e822dcecd43dc242ff90a06fcc9b2b6a501a270383f778c25abb2314` |
| CI outer artifact ZIP | 27,481,250 bytes | 3 files | GitHub artifact digest: `sha256:8cd2982124518a815848adbc506a1f36fda2fd5383f68cc19510ade4a3a4d55f` |

GitHub Actions run #7: https://github.com/khem73/PornGuard-AI/actions/runs/51526864291

The downloaded inner candidate ZIP had no duplicate paths and passed ZIP CRC validation. The corresponding-source ZIP also had no duplicate paths and passed CRC validation.

## 2. Exact technical contents verified

- Manifest is Manifest V3, version 0.16.0.
- The pinned NotSoSafety v0.10-preview FP32 ONNX file is present:
  - revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
  - SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`
  - size: 19,870,256 bytes.
- Publisher's pinned Apache-2.0 LICENSE and matching NOTICE hashes were checked in the build and exact-package test. The CREDITS archive was retained and hash-checked.
- ONNX Runtime Web 1.31.1 files and recorded hashes were checked.
- The NotSoSafety provider adapter and AI configuration are present; the model-free startup lock is absent.
- Procedurally generated candidate icons have a provenance record, PNG signature checks, dimensions and hashes.
- NudeNet is absent.
- OISD, StevenBlack-derived domain data and the project-curated bundled domain list are absent from this candidate.
- The packaged `blocklist.txt` is empty, `rules/adult.json` is empty, and the adult DNR ruleset is disabled.
- User-configured website and keyword controls are retained.
- Both distribution-status files remain `public_distribution_authorized=false`.

## 3. Product limitation that must be disclosed

This candidate **does include AI image/video inference**, but **does not ship a preloaded adult-domain list**. It is therefore not feature-equivalent to the historical combined blocklist build. Users can add site rules themselves, while AI media analysis remains in the package.

The candidate must not be marketed as providing comprehensive adult-domain blocking or proven comprehensive protection.

## 4. Technical checks still required

The exact ZIP test verifies packaging, artifact identity, notices, AI wiring, and source-archive presence. It does not establish model accuracy.

A separate Windows GitHub Actions job is being added to load this exact ZIP in real Chrome and Edge, initialize the model, run harmless synthetic inference checks, inspect extension UI/engine status, and reject malformed image input. Its reports will be recorded separately. Until that job passes, real-browser validation for this exact 0.16.0 candidate is pending.

The following are also not established by the package test:
- Precision, recall, false-positive rate, false-negative rate, or real-world AI accuracy.
- Coverage and reliability across all websites, video platforms, frames, and browser lifecycle states.
- Independent source-similarity review of third-party or AI-assisted code.
- Final independent security/privacy and store-policy review of the exact package.

## 5. Rights and owner blockers

The project-wide blocker register contains 20 IDs. Current classifications:

### Closed with primary evidence (2)
- **LB-01:** NotSoSafety publisher's written permission to redistribute the exact model export in public and paid browser extensions is recorded. This is model-weight redistribution permission, not training-image clearance.
- **LB-18:** ONNX Runtime version/checksum pinning is recorded.

### Conditional or candidate-specific progress (8)
- **LB-03 / LB-04:** OISD and StevenBlack-derived data are excluded from this candidate. This does not clear historical packages or historical data.
- **LB-05 / LB-06:** This candidate has a corresponding-source archive and modification/notice evidence. Legal sufficiency and the required source offer/publication method remain subject to review.
- **LB-07:** The model and runtime are identified and their notices retained. Combined-work and applicable third-party obligations still require review.
- **LB-12:** GitHub repository-licence evidence is documented for the eight Freebuff-authored commits. Contributor authority and any superseding agreement remain unresolved.
- **LB-14:** File-level provenance evidence exists. Exact line-level origin and ownership are not established by Git metadata.
- **LB-16:** Candidate icons are procedurally generated and hash-verified. Historical artwork is not cleared.

### Still open (9)
- **LB-02:** Training-data provenance and upstream rights have not been independently audited. Publisher permission to redistribute model weights does not grant rights to the underlying images.
- **LB-08:** Freebuff/Codebuff entity continuity needs primary evidence.
- **LB-09:** Historical account eligibility evidence remains a private owner/adult-review matter.
- **LB-10:** Output ownership and applicable law need qualified review.
- **LB-11:** Historical Freebuff Cloud repository connection is not established.
- **LB-13:** Owner-held contractor, CLA, invoice and permission records have not been exhausted; the Freebuff clarification draft has not been sent and no written answer is recorded.
- **LB-15:** Source-level similarity/third-party reproduction review is incomplete.
- **LB-17:** AI disclosure obligations need qualified review against the actual distribution method.
- **LB-19:** A final privacy policy needs accurate operator identity/contact, retention commitments and independent review.

### Final distribution gate (1)
- **LB-20:** Owner/operator release authorization remains false. No release, store submission, merge to a release branch, or public package publication is authorized by this record.

## 6. Non-negotiable evidence flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `ai_accuracy_established=false`

These flags must not be changed to make the checklist pass. A successful build is not legal approval.

## 7. Required outside evidence and decisions

The remaining external/owner work cannot be completed by code changes or fabricated repository records:

1. Qualified independent review of training-data provenance and relevant model/third-party rights.
2. Written resolution of Freebuff contributor identity, authority and any separate agreement; inspect all owner-held agreements, CLAs, invoices and account records.
3. Qualified source-similarity, AGPL and AI-output ownership review.
4. Accurate operator identity, privacy/support contact and approved retention commitments, then independent privacy/security and store-disclosure review.
5. Final owner/operator decision by a legally eligible adult responsible for the publisher/store account, with all required declarations based on actual evidence.

No external email, legal agreement, permission, store submission, public release, or repository permission change is represented as completed here.

## 8. Release decision

**NO-GO for production distribution and store submission at this time.**

The AI-enabled technical candidate is now available for further private review. Production release requires successful exact-package Chrome/Edge acceptance plus closure of the applicable rights, ownership, privacy, security, disclosure and owner-authorization gates above.
