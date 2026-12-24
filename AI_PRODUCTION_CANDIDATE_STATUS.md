# AI Production Candidate — Readiness and Blocker Status

Date: 24 December 2026  
Branch: `work/privacy-evidence-hardening-20261224`  
Latest tested source commit: `4fd1ed0eb95c812b0c3b3c8c10d2c5d56d8ac232`  
Candidate: PornGuard AI 0.16.0 AI-enabled review candidate  
Status: **TECHNICAL REVIEW CANDIDATE PASSED BUILD, PACKAGE/SOURCE, CHROME AND EDGE GATES; PUBLIC DISTRIBUTION NOT AUTHORIZED**

## 1. Executive status

This is the AI-enabled candidate, not the earlier no-AI candidate. It contains the pinned NotSoSafety v0.10-preview image model, the local ONNX Runtime Web inference path, media/video scanning, and user-configured website/keyword controls.

The latest candidate passed GitHub Actions run #23:
https://github.com/khem73/PornGuard-AI/actions/runs/51535857474

Run #23 includes the new privacy-disclosure/source-contract regression checks and validates the exact rebuilt candidate.

All three workflow jobs passed:
- Linux build, dependency hash checks, exact-package inspection, corresponding-source archive construction, and package/source mapping checks.
- Chrome 159 exact-ZIP browser acceptance: **28/28 passed**.
- Edge 159 exact-ZIP browser acceptance: **28/28 passed**.

The exact ZIP and corresponding-source ZIP passed SHA-256, ZIP CRC, duplicate-path, and package-to-source mapping checks in CI. The current candidate artifacts are retained with workflow run #23.

## 2. Exact artifact identity

| Artifact | Size | Members | SHA-256 |
|---|---:|---:|---|
| AI-enabled candidate ZIP | 24,635,988 bytes | 91 | `8978040399abfb23d5da4aadbff543241528714a95338a3e9926b60828892f30` |
| Corresponding project-source ZIP | 2,903,123 bytes | 97 | `9c22f6215ca9646f785fa46cfa4d10d9aad585433ab7588354596daa26a64c1c` |
| Outer CI artifact ZIP | 27,511,782 bytes | 3 | `99190e6933bd269343b170d52c943c5fd64f11dc0e3063484a48588e079c2103` |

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
| Model initialization | Passed | Passed |
| Synthetic inference checks | Passed | Passed |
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

## 6. Privacy data-flow engineering verification

A static source review is recorded at:
`legal-review/AI_CANDIDATE_PRIVACY_DATA_FLOW_ENGINEERING_REVIEW.md`.

Run #23 adds exact-package checks for the manifest's all-sites/all-frames access, credential-free/no-referrer media fetching, disabled remote update paths, media-verdict storage cap/age, aggregate activity counters, and matching disclosure language. Those source-contract checks passed before Chrome and Edge acceptance.

This is not a complete dynamic network trace or legal approval. The privacy blocker LB-19 remains OPEN pending dynamic request inspection, tested revocation/data-deletion behavior, operator identity/contact and retention commitments, and independent privacy/store review. See the engineering review for the precise limits.

## 7. Technical status still not established

The exact-package Chrome/Edge checks now pass, but the following remain unproven:
- Precision, recall, false-positive rate, false-negative rate, or real-world AI accuracy.
- Coverage and reliability across all websites, frames, videos, Shorts/Reels, and browser lifecycle states.
- Independent source-level third-party similarity/reproduction review.
- Final independent security/privacy and store-policy review of the exact package.

No accuracy claims are made. `ai_accuracy_established=false` remains correct.

## 8. Rights and owner blockers

The project blocker register contains 20 IDs:

### Closed with primary evidence (2)
- **LB-01:** NotSoSafety publisher's written permission to redistribute the exact model export in public and paid browser extensions is recorded. This is model-weight redistribution permission, not training-image clearance.
- **LB-18:** ONNX Runtime version/checksum pinning is recorded.

### Conditional or candidate-specific progress (8)
- **LB-12:** GitHub ToS D.6 may license each Freebuff contribution under the repository's AGPL-3.0 terms. All eight commits are dated 20 December 2026 and the earliest commit's parent already contained AGPL-3.0 root and extension licence notices. Qualified review must verify the account/user's identity and authority, applicability of D.6, absence of a superseding agreement, licence scope, and AGPL distribution compliance. The evidence memo is `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`. If not confirmed, independent clean-room replacement or exclusion remains required.
- **LB-03 / LB-04:** OISD and StevenBlack-derived data are excluded from this candidate. This does not clear historical packages or historical data.
- **LB-05:** Exact corresponding-source archive and package-to-source mapping are generated and verified. Final AGPL/source-offer sufficiency remains subject to qualified review.
- **LB-06:** Candidate-specific modification notice and third-party notices are packaged and tested. Legal sufficiency remains subject to qualified review.
- **LB-07:** Apache-2.0 model/runtime components and notices are identified and retained. Combined-work and applicable third-party obligations still need review.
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
- **LB-19:** A final privacy policy needs accurate operator identity/contact, approved retention commitments, dynamic network/deletion testing, and independent review. Static engineering review and disclosure regression checks are recorded, but do not close LB-19.

### Final distribution gate (1)
- **LB-20:** Owner/operator release authorization remains false. No merge to a release branch, store submission, public release, or publication is authorized by this record.

## 9. Non-negotiable evidence flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `ai_accuracy_established=false`

These flags must not be changed to make the checklist pass. A successful technical build is not legal approval.

## 10. Required external evidence and decisions

The remaining external/owner work cannot be completed by code changes or fabricated repository records:

1. Qualified independent review of training-data provenance and relevant model/third-party rights.
2. **LB-12 / Freebuff closeout:** Freebuff has stopped work and cannot provide a separate signed assignment or permission letter. However, GitHub ToS D.6 may already provide an AGPL-3.0 contributor licence for these commits. Obtain a focused qualified review of `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md` before commissioning a clean-room rewrite. The tested candidate still contains the affected modules and is not thereby cleared. If D.6 is not confirmed, arrange genuinely independent replacement or exclude the disputed code. Separately inspect all owner-held agreements, CLAs, invoices, and account records.
3. Qualified source-similarity, AGPL, and AI-output ownership review.
4. Accurate operator identity, privacy/support contact, and approved retention commitments, followed by independent privacy/security and store-disclosure review.
5. Final owner/operator decision by a legally eligible adult responsible for the publisher/store account, with all required declarations based on actual evidence.

No external email, legal agreement, permission, store submission, public release, or repository permission change is represented as completed here.

## 11. Release decision

**NO-GO for production distribution and store submission at this time.**

The AI-enabled technical review candidate has passed build, exact-package/source, Chrome, and Edge gates. Production distribution still requires closure of the applicable training-data, contributor/contractor, source-similarity, privacy, security, disclosure, and adult operator authorization gates.


## 12. Freebuff contractor closeout — 24 December 2026

Freebuff has stated that it cannot provide a signed assignment or written permission from the actual rights holder. It has also stated that, having inspected the disputed source, it cannot serve as the independent clean-room implementer and will stop work. This is recorded as a contractor workstream closeout, **not** as ownership clearance. The tested candidate source still contains the disputed integration modules; no claim is made that they have been removed. LB-12 remains OPEN. See `FREEBUFF_CONTRACTOR_CLOSEOUT.md` for the verified repository facts and next-step controls.


## 12. GitHub ToS D.6 — potential Freebuff contributor licence route

A primary-term and commit-history review identified a potential route that does not require a separate signed assignment: GitHub's Terms of Service effective 27 April 2026, Section D.6, state that users license content they add to a repository under the repository's stated licence, unless a separate agreement supersedes. All eight Freebuff commits are dated 20 December 2026, and the parent of the earliest audited commit already contained root and extension AGPL-3.0 licence notices. This is a potentially material basis for distribution rights, not a legal conclusion. Qualified review must confirm the GitHub account/user's identity and authority, terms applicability, no superseding agreement, and AGPL compliance. The evidence and exact commit/license references are recorded in `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`. LB-12 is now conditional pending that review; it is not closed.
