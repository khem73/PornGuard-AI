# AI Production Candidate — Readiness and Blocker Status

Date: 24 December 2026  
Branch: `work/ai-production-candidate-20261224`  
Latest verified source commit: `3f7ed2d15d2e17e563b24e0a8946e64e2a14a4af`  
Candidate: PornGuard AI 0.16.0 AI-enabled review candidate  
Status: **TECHNICAL REVIEW CANDIDATE PASSED BUILD, PACKAGE/SOURCE, CHROME AND EDGE GATES; PUBLIC DISTRIBUTION NOT AUTHORIZED**

## 1. Executive status

This is the AI-enabled candidate, not the earlier no-AI candidate. It contains the pinned NotSoSafety v0.10-preview image model, the local ONNX Runtime Web inference path, media/video scanning, and user-configured website/keyword controls.

The candidate passed GitHub Actions run #18:
https://github.com/khem73/PornGuard-AI/actions/runs/51529282059

All three workflow jobs passed:
- Linux build, dependency hash checks, exact-package inspection, corresponding-source archive construction, and package/source mapping checks.
- Chrome 159 exact-ZIP browser acceptance: **28/28 passed**.
- Edge 159 exact-ZIP browser acceptance: **28/28 passed**.

The exact ZIP and corresponding-source ZIP were downloaded and independently checked for SHA-256, ZIP CRC integrity, and duplicate paths.

## 2. Exact artifact identity

| Artifact | Size | Members | SHA-256 |
|---|---:|---:|---|
| AI-enabled candidate ZIP | 24,635,564 bytes | 91 | `041491ee15f6524560020cc7a884e10a92d6f46bf13902070038202b33682da7` |
| Corresponding project-source ZIP | 2,901,533 bytes | 97 | `e4738f1986fe78e7d41384ef48669364de0aa439710331ef4e5dbece5e4abc6e` |
| Outer CI artifact ZIP | 27,509,776 bytes | 3 | `2b6dc384f69a9a36c2b001a1ee94ff33a65dcdae6add6fdd677a734043991cb8` |

The CI artifact contains the candidate ZIP, corresponding-source ZIP, and package manifest. The exact package/source manifest maps every package member to byte-identical source content except the separately licensed NotSoSafety ONNX weights and ONNX Runtime WASM binary, whose exact hashes/sizes and upstream licence evidence are recorded.

## 3. Exact model and runtime verification

- Model: NotSoSafety Vision Nano v0.10-preview, FP32 ONNX.
- Immutable model revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- Model size: 19,870,256 bytes.
- Publisher's written commercial redistribution permission for this exact model export is recorded as confirmed (LB-01). This permission does not clear the underlying training images.
- The pinned Apache-2.0 LICENSE and matching NOTICE were hash-checked. The CREDITS archive was retained and hash-checked.
- ONNX Runtime Web 1.31.1, runtime JavaScript loader files, WebAssembly binary, and associated third-party notices were retained and hash-checked.
- Procedurally generated candidate icons and their provenance/hashes are included.
- NudeNet is absent.

## 4. Browser acceptance evidence

Both browsers loaded the exact same package SHA-256:
`041491ee15f6524560020cc7a884e10a92d6f46bf13902070038202b33682da7`.

| Check | Chrome 159 | Edge 159 |
|---|---:|---:|
| Total exact-package checks | 28 | 28 |
| Passed | 28 | 28 |
| Failed | 0 | 0 |
| Privacy disclosure read and accepted through onboarding UI | Pass | Pass |
| Consent state reported by engine status | `true` | `true` |
| Pinned model reported | Pass | Pass |
| ONNX Runtime execution provider | WASM | WASM |
| Model initialization | 421 ms | 326 ms |
| Successful synthetic inference calls | 2 | 2 |
| Inference failures | 0 | 0 |
| Malformed-input behavior | Rejected, not treated as safe | Rejected, not treated as safe |

The browser acceptance fixtures are harmless synthetic images. These tests establish that the packaged model loads and runs through the browser extension pipeline; they **do not establish classification accuracy** on real-world content.

## 5. Product limitation that must be disclosed

This candidate includes AI image/video inference, but ships **no preloaded adult-domain list**:
- OISD-derived domain data is absent.
- StevenBlack-derived domain data is absent.
- The project-curated bundled adult-domain list is also absent.
- `blocklist.txt` is empty; `rules/adult.json` contains zero rules; the adult DNR ruleset is disabled.
- User-configured website and keyword controls remain.

This candidate is therefore not feature-equivalent to the historical combined blocklist build. It must not be advertised as having comprehensive adult-domain blocking or proven comprehensive protection.

## 6. Technical status still not established

The exact-package Chrome/Edge checks now pass, but the following remain unproven:
- Precision, recall, false-positive rate, false-negative rate, or real-world AI accuracy.
- Coverage and reliability across all websites, frames, videos, Shorts/Reels, and browser lifecycle states.
- Independent source-level third-party similarity/reproduction review.
- Final independent security/privacy and store-policy review of the exact package.

No accuracy claims are made. `ai_accuracy_established=false` remains correct.

## 7. Rights and owner blockers

The project blocker register contains 20 IDs:

### Closed with primary evidence (2)
- **LB-01:** NotSoSafety publisher's written permission to redistribute the exact model export in public and paid browser extensions is recorded. This is model-weight redistribution permission, not training-image clearance.
- **LB-18:** ONNX Runtime version/checksum pinning is recorded.

### Conditional or candidate-specific progress (8)
- **LB-03 / LB-04:** OISD and StevenBlack-derived data are excluded from this candidate. This does not clear historical packages or historical data.
- **LB-05:** Exact corresponding-source archive and package-to-source mapping are generated and verified. Final AGPL/source-offer sufficiency remains subject to qualified review.
- **LB-06:** Candidate-specific modification notice and third-party notices are packaged and tested. Legal sufficiency remains subject to qualified review.
- **LB-07:** Apache-2.0 model/runtime components and notices are identified and retained. Combined-work and applicable third-party obligations still need review.
- **LB-12:** GitHub repository-licence evidence is documented for the eight Freebuff-authored commits. Contributor authority and any superseding agreement remain unresolved.
- **LB-14:** File-level provenance evidence exists. Exact line-level origin and ownership are not established by Git metadata.
- **LB-16:** Candidate icons are procedurally generated and hash-verified. Historical artwork is not cleared.

### Still open (9)
- **LB-02:** Training-data provenance and upstream rights have not been independently audited. Publisher permission to redistribute model weights does not grant rights to underlying images.
- **LB-08:** Freebuff/Codebuff entity continuity needs primary evidence.
- **LB-09:** Historical account eligibility evidence remains a private owner/adult-review matter.
- **LB-10:** Output ownership and applicable law need qualified review.
- **LB-11:** Historical Freebuff Cloud repository connection is not established.
- **LB-13:** Owner-held contractor, CLA, invoice and permission records have not been exhausted; the Freebuff clarification draft has not been sent and no written answer is recorded.
- **LB-15:** Source-level similarity/third-party reproduction review is incomplete.
- **LB-17:** AI disclosure obligations need qualified review against the actual distribution method.
- **LB-19:** A final privacy policy needs accurate operator identity/contact, retention commitments, and independent review.

### Final distribution gate (1)
- **LB-20:** Owner/operator release authorization remains false. No merge to a release branch, store submission, public release, or publication is authorized by this record.

## 8. Non-negotiable evidence flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `ai_accuracy_established=false`

These flags must not be changed to make the checklist pass. A successful technical build is not legal approval.

## 9. Required external evidence and decisions

The remaining external/owner work cannot be completed by code changes or fabricated repository records:

1. Qualified independent review of training-data provenance and relevant model/third-party rights.
2. Written resolution of Freebuff contributor identity, authority, and any separate agreement; inspect all owner-held agreements, CLAs, invoices, and account records.
3. Qualified source-similarity, AGPL, and AI-output ownership review.
4. Accurate operator identity, privacy/support contact, and approved retention commitments, followed by independent privacy/security and store-disclosure review.
5. Final owner/operator decision by a legally eligible adult responsible for the publisher/store account, with all required declarations based on actual evidence.

No external email, legal agreement, permission, store submission, public release, or repository permission change is represented as completed here.

## 10. Release decision

**NO-GO for production distribution and store submission at this time.**

The AI-enabled technical review candidate has passed build, exact-package/source, Chrome, and Edge gates. Production distribution still requires closure of the applicable training-data, contributor/contractor, source-similarity, privacy, security, disclosure, and adult operator authorization gates.

## 11. Superseding exact-package validation — workflow 51633774053

The validation recorded in sections 1–4 above refers to the earlier workflow run #18 and its earlier ZIP. It is historical evidence, not the latest candidate result.

The later candidate at source commit `8c8db890a237ad320b9765c8f6f5781839863950` was validated by GitHub Actions run #51633774053:
https://github.com/khem73/PornGuard-AI/actions/runs/51633774053

All three jobs passed:
- `build-and-inspect-ai-candidate`: PASS.
- `browser-acceptance (chrome)`: PASS, **31/31**.
- `browser-acceptance (edge)`: PASS, **31/31**.

Both browser reports identify the exact candidate ZIP SHA-256 as:
`82c2b81267c08478b907b5e202d2d3a5687752b117bf341d9a0be2bdbff41f01`.

The reports verify model packaging and hash/size, browser model initialization and inference execution, consent onboarding, controlled media request behavior without Cookie or Referer, local-data deletion, consent revocation persisting across a real browser-process restart, malformed-input handling, and the expected dashboard/control surfaces. These checks establish tested technical behavior only. Synthetic inference and successful model execution do not establish real-world precision, recall, false-positive/false-negative rates, or representative detection accuracy.

The browser reports still set `DISTRIBUTION_STATUS.status=REVIEW_CANDIDATE_ONLY` and `public_distribution_authorized=false`. Those values are intentional and must remain unchanged until all required external evidence and approvals actually exist.

**Current technical result:** latest build and exact-package Chrome/Edge acceptance PASS.  
**Current public-production result:** HOLD. Training-data rights, contributor/contractor ownership, project-wide licensing review, representative AI accuracy validation, privacy/operator disclosures, and responsible publisher authorization are not cleared by this workflow.


## 12. Latest NotSoSafety candidate qualification — 26 December 2026

The latest AI-enabled candidate workflow on this branch is run #119 (GitHub Actions run ID `51706656291`):
https://github.com/khem73/PornGuard-AI/actions/runs/51706656291

- Tested source commit: `9309ceb61b3337b4cc9340a41b39b69c0d53c08f`.
- Build and exact-package inspection: PASS.
- Security/message-boundary regressions: 15/15 PASS.
- Manifest regressions: 8/8 PASS.
- Privacy-disclosure configuration regressions: 7/7 PASS.
- Exact candidate ZIP SHA-256: `82c2b81267c08478b907b5e202d2d3a5687752b117bf341d9a0be2bdbff41f01`.
- Chrome exact-ZIP acceptance: 31/31 PASS.
- Edge exact-ZIP acceptance: 31/31 PASS.
- Both browser jobs downloaded and tested the same candidate artifact digest; the build kept `public_distribution_authorized=false`.

The current candidate branch head when this addendum was prepared was `d07f8e94b98edb3693c6cd50bd2eb386ab25ea07`, three commits after the tested source commit. A GitHub compare confirmed those three intervening commits modify only `legal-review/AI_TOOL_TERMS_FINAL_REPORT.md`, `legal-review/DATA_FLOW_AND_RETENTION_REPORT.md`, and `legal-review/LB02_EVIDENCE_RECONCILIATION_COMPLETION_2026-12-25.md`; no extension runtime, provider, model, build, or test files changed. The exact package has not been rebuilt from the newer documentation-only head, so the tested artifact identity remains the ZIP above.

### Blocker-count interpretation

The controlling 20-item register classifies 5 items as closed with evidence, 14 as partial passes with substantive conditions still outstanding, and LB-20 as the final distribution gate still open. Thus all 20 items have a recorded status, but this is **not 20/20 fully cleared blockers**. The register explicitly retains 14 substantive release conditions. In particular, the training-data evidence reconciliation is not training-data rights clearance.

### Qualification boundary

The browser tests establish package integrity, runtime loading/inference execution, consent/privacy controls, restart behavior, and tested UI contracts. They use synthetic test inputs and do not establish real-world classification accuracy, false-positive/false-negative rates, or representative detection performance. The publisher's commercial redistribution permission applies to the exact model weights and does not independently clear underlying training images or the complete PornGuard AI project.

**Status remains: TECHNICAL REVIEW CANDIDATE — NOT AUTHORIZED FOR PUBLIC PRODUCTION DISTRIBUTION.** Keep `public_distribution_authorized=false`, `training_data_cleared=false`, and `ai_accuracy_established=false` until actual evidence and required reviews support changing them.

## 13. Artifact digest reconciliation and current branch audit — 26 December 2026

A fresh inspection of workflow run #119 (ID `51706656291`) and all three job logs confirms the following distinct hashes:

- Candidate extension ZIP SHA-256, reported by the candidate builder and exact-package inspector: `82c2b81267c08478b907b5e202d2d3a5687752b117bf341d9a0be2bdbff41f01`.
- GitHub Actions uploaded artifact-container digest, containing the candidate ZIP and companion files: `dc1e9edeabfe120ae359b8f0edcb02fbc8163433f601d6e5b56660668bf11b57`.
- Chrome and Edge each downloaded the same Actions artifact-container digest and each browser test reported 31 passed checks. The browser-report files are separate outputs and naturally have their own different upload digests.

The three jobs and every substantive step in run #119 completed successfully. The build log confirms 15/15 message-boundary checks, 8/8 manifest checks, 7/7 privacy-disclosure checks, exact-package inspection PASS, and both authorization flags false. The browser logs independently confirm 31 passed checks in Chrome and 31 in Edge.

The current candidate branch head is now `44752f51f6e165ecef162114a5dd2349662b9c2e`. A compare against the tested source `9309ceb61b3337b4cc9340a41b39b69c0d53c08f` shows five intervening commits affecting only:
- `AI_PRODUCTION_CANDIDATE_STATUS.md`
- `FINAL_MASTER_BLOCKER_REGISTER.json`
- `legal-review/AI_TOOL_TERMS_FINAL_REPORT.md`
- `legal-review/DATA_FLOW_AND_RETENTION_REPORT.md`
- `legal-review/LB02_EVIDENCE_RECONCILIATION_COMPLETION_2026-12-25.md`

No extension runtime, provider, model, build script, or test harness files changed in those five commits. Therefore run #119 remains valid evidence for the unchanged runtime candidate, but it is not a fresh workflow run on the current documentation/register head.

**Final technical finding:** exact NotSoSafety candidate build and exact-ZIP Chrome/Edge acceptance are PASS on tested source `9309ceb61b3337b4cc9340a41b39b69c0d53c08f`. Current branch runtime is unchanged since that test. The candidate remains a review-only artifact. These tests do not measure representative real-world accuracy and do not authorize public distribution.
