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


## 13. 27 December 2026 — exact-package acceptance and scope-disclosure update

GitHub Actions run #178:
https://github.com/khem73/PornGuard-AI/actions/runs/52066490098

Exact model-backed package SHA-256:
`e8fb7308f95ad53479ebbbc93681ff91612dd84fe9bedd579eca6ba6b4152646`

| Check | Chrome 159.0.8154.59 | Edge 159.0.4402.55 |
|---|---:|---:|
| Exact-package checks | 31/31 PASS | 31/31 PASS |
| Privacy disclosure accepted through onboarding UI | PASS | PASS |
| Dynamic rules reported by extension | 4 | 4 |
| Dynamic rules confirmed by browser DNR API | 4 | 4 |
| Adult ruleset file packaged | Empty (0 rules) | Empty (0 rules) |
| Bundled domain-list size | 0 | 0 |
| Pinned model initialized | PASS (377 ms) | PASS (350 ms) |
| Synthetic image inferences | 4 complete, 0 failed | 4 complete, 0 failed |
| Synthetic video frames | 2 complete, 0 failed | 2 complete, 0 failed |
| ONNX Runtime execution provider | WASM | WASM |

The browser reports confirm that privacy consent was accepted, four dynamic network rules were installed, and the packaged static ruleset identifier was enabled. The static ruleset file and packaged blocklist are intentionally empty in this candidate, so this is **not evidence of a bundled adult-domain database or comprehensive site coverage**. The candidate's supported scope is local AI media checks plus user-configured website and keyword rules.

A product-copy defect was corrected in the candidate builder: dashboard, options, and onboarding text now explicitly disclose the absent bundled domain list and no longer claim that known adult websites are automatically blocked. Exact-package tests now enforce those disclosures.

These tests use harmless synthetic fixtures. They do not establish real-world classification accuracy, false-positive/false-negative rates, comprehensive website coverage, or store readiness.

Release flags remain unchanged:
- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`

Run #178 is technical acceptance evidence only; public distribution remains NO-GO.


## 14. 27 December 2026 — retention-disclosure correction and exact-package revalidation

GitHub Actions run #182:
https://github.com/khem73/PornGuard-AI/actions/runs/52105774812

Tested source commit:
`e3edce9670917c57142274bd93d90084d19405b2`

This run validates the corrected privacy retention wording and its regression assertions, plus the background-worker comment correction. It rebuilt the same model-backed 0.16.0 review-candidate profile and tested the exact resulting ZIP in Chrome and Edge.

| Artifact | Size | SHA-256 |
|---|---:|---|
| AI-enabled review candidate ZIP | 24,627,086 bytes (87 files) | `8182fba1b84e159872b91f4c2aea089b1a3fb3cc092b352137fbb6d9e38f42d5` |
| Corresponding-source ZIP | 2,894,757 bytes (93 files) | `fe14be9b907e3b0a0567beef9f9f7a613974fff797453e5ec974f001fd09fcda` |
| Outer GitHub Actions artifact | 27,494,745 bytes | `cdb4195d59e205c46fba5cdffe7c54bea61629962b7051320b13c78150a1648d` |

The package manifest maps all 87 packaged paths. The downloaded package and corresponding-source ZIP both passed ZIP CRC checks. An independent local comparison found 85 byte-identical project-source mappings and two separately licensed third-party binary mappings (the pinned model and ONNX Runtime WASM); no missing package member or source-hash mismatch was found.

| Exact-package browser check | Chrome 159.0.8154.59 | Edge 159.0.4402.55 |
|---|---:|---:|
| Checks passed | 31/31 | 31/31 |
| Checks failed | 0 | 0 |
| Console errors | 0 | 0 |
| Pinned model loaded | Pass | Pass |
| Synthetic image inferences | 4 completed, 0 failed | 4 completed, 0 failed |
| Synthetic video frame inferences | Pass | Pass |
| Privacy disclosure accepted through onboarding | Pass | Pass |
| Dynamic rules confirmed by browser API | 4 | 4 |

The privacy notice now states the implementation accurately: the cache is limited to 5,000 flagged-media records; a verdict is no longer reused after 30 days; expired entries are pruned on the next cache load/access when a save occurs. It explicitly does **not** promise deletion at the exact 30-day instant. The regression test checks those statements against the source's expiry/cleanup wiring and the manual clear handler.

The build asserts that `training_data_cleared=false` and `public_distribution_authorized=false`; the browser reports also identify the build as `REVIEW_CANDIDATE_ONLY`. The bundled domain list remains empty. Four dynamic rules do not establish comprehensive adult-domain coverage. Fixtures are harmless synthetic inputs and do not establish real-world detection accuracy.

**Disposition:** exact-package build, source-map, Chrome and Edge review gates PASS for this commit. This remains a private technical review candidate only. Training-data rights, source/contributor provenance, qualified privacy/legal review, store declarations and final operator authorization remain separate and unresolved. No release, store submission or distribution authorization is granted by run #182.


## 15. 27 December 2026 — source-level privacy corrections and media-fetch regression test

GitHub Actions run #189:
https://github.com/khem73/PornGuard-AI/actions/runs/52108948094

Tested source commit:
`45e5739c4e61d001870ee265c05dbb133ac564b9`

This run validates the dashboard privacy/model/retention copy in the actual extension source and executes a live, same-host media-fetch privacy test in Chrome and Edge. The dashboard fixes are no longer build-only substitutions.

| Artifact | Size | SHA-256 |
|---|---:|---|
| AI-enabled review candidate ZIP | 24,627,240 bytes (87 files) | `5af5a1fe5c3cee3089305f1be7618656d1def049b0c2eb060130a83dd87b02fb` |
| Corresponding-source ZIP | 2,895,158 bytes (93 files) | `be2bf125465c94dd56694bebf900f07f63b9817cd6c0f7eba7f80f679e42ff87` |
| Outer GitHub Actions artifact | 27,495,357 bytes | `5bea15c04b0a8163404a92ec3ee73afd334af96daefed424f8540bc6e906da23` |

The exact package and source ZIPs passed CRC checks. The manifest maps all 87 package members: 85 are byte-identical to their corresponding project-source archive entries; two are separately licensed third-party binaries (the pinned NotSoSafety ONNX model and ONNX Runtime WASM). No missing source mapping or byte mismatch was found. The exact model hash remains `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.

| Exact-package browser check | Chrome 159.0.8154.59 | Edge 159.0.4402.55 |
|---|---:|---:|
| Checks passed | 33/33 | 33/33 |
| Checks failed | 0 | 0 |
| Console errors | 0 | 0 |
| Privacy consent through onboarding | Pass | Pass |
| Pinned model / WASM runtime | Pass | Pass |
| Synthetic image inferences | 4 completed, 0 failed | 4 completed, 0 failed |
| Synthetic video-frame inferences | 2 completed | 2 completed |
| Dynamic rules confirmed by browser API | 4 | 4 |
| Expired media-cache cleanup test | Pass | Pass |
| Media fetch cookie/referrer test | Pass | Pass |

### Privacy regression details

- The cache test seeded a 31-day-old record in the isolated CI profile before consent. After the actual onboarding consent flow and first cache load, the record was absent from persistent extension storage (zero remaining entries).
- The media-fetch test set a cookie on a local fixture page and confirmed that the page could read it. The extension then fetched and classified a synthetic image from that same host. The request was observed by the server and contained neither a `Cookie` nor a `Referer` header.
- Dashboard copy now names the actual NotSoSafety Nano model, describes credential omission/no-referrer media fetching and original-host request metadata, and accurately explains expiry-on-next-cache-load/access rather than promising deletion at the exact 30-day instant.

### Scope and authorization

The package still contains no bundled adult-domain data: `blocklist.txt` is empty and `rules/adult.json` has zero rules. The four dynamic rules are not a default adult-domain list. The verified product scope remains supported local AI media checks plus user-configured website and keyword rules.

Both package status files report `REVIEW_CANDIDATE_ONLY`. Release flags remain unchanged:
- `training_data_cleared=false`
- `public_distribution_authorized=false`
- `ai_accuracy_established=false`

The test fixtures are harmless synthetic content. These results establish package integration and the tested network/retention behavior; they do not establish real-world classification accuracy, comprehensive website coverage, training-data rights, independent legal/privacy approval, store compliance or production distribution authorization.

**Disposition:** run #189 passes the exact-package build/source inspection and Chrome/Edge browser acceptance gates for source commit `45e5739c4e61d001870ee265c05dbb133ac564b9`. This is a technically verified private review candidate, not an authorized public release. PR #9 remains open and unmerged.
