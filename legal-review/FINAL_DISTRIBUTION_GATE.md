# Final Distribution Gate — 24 December 2026

**Status: NO-GO for public distribution and store submission.**

The AI-enabled 0.16.0 technical candidate has passed its exact-package/source, Chrome, and Edge gates. Legal, ownership, privacy, and operator authorization remain open. A successful technical candidate is not by itself a distribution approval.

## Exact candidate evidence

- Candidate source commit: `cbd417a0c53f16a91765ada36d02f89680c78684` on `work/ai-production-candidate-20261224`.
- Candidate ZIP SHA-256: `d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e` (22,068,408 bytes; 76 files).
- Corresponding source ZIP SHA-256: `6089fd56a6593e80aeeb8fa9a085788a0364b3ff10cd058c9394ac97d35ae821` (433,122 bytes; 84 files).
- Build artifact manifest confirms package/source hashes and package-to-source mapping; workflow run 107: https://github.com/khem73/PornGuard-AI/actions/runs/51602353963
- Chrome 159.0.8154.59 exact package: **31/31 PASS** (workflow 107).
- Edge 159.0.4402.55 exact package: **31/31 PASS** (workflow 107).
- Both browser reports explicitly pass the real browser-process restart check: consent revocation and disabled protection survive restart.
- Build, package inspection, security regressions, source mapping, and browser acceptance: **PASS**.
- Candidate remains `REVIEW_CANDIDATE_ONLY`; `public_distribution_authorized=false`.


## Required conditions

| Condition | Current status |
|---|---|
| Exact candidate build and package integrity | PASS |
| Exact package/source member mapping | PASS |
| Chrome and Edge exact-ZIP acceptance | PASS |
| Model redistribution permission | CLOSED with publisher evidence (LB-01) |
| ONNX Runtime version/checksum pinning | CLOSED with technical evidence (LB-18) |
| Training-data provenance and upstream rights | OPEN — independent review not done (LB-02) |
| Historical/imported blocklist rights | Candidate-specific exclusions; historical rights remain open (LB-03/LB-04) |
| AGPL corresponding source and modification/source offer | Candidate artifact verified; qualified legal review/offer method pending (LB-05/LB-06) |
| Model/runtime combined-work obligations | Qualified review pending (LB-07) |
| Freebuff contributor authority / overriding agreements | OPEN (LB-12/LB-13) |
| AI tool/output ownership and entity/account evidence | OPEN (LB-08/LB-09/LB-10/LB-11/LB-14/LB-15/LB-17) |
| Privacy policy, operator identity/contact, retention, store declarations | OPEN (LB-19) |
| Final distribution authorization | FALSE (LB-20) |

## Product scope limitation

The AI-enabled candidate includes local image/video inference and user-configured site/keyword controls but no bundled adult-domain list. It must not be represented as providing comprehensive domain blocking. AI accuracy remains unmeasured.

## Strict flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `ai_accuracy_established=false`

## Release restriction

No public release, store submission, deployment, tag, or release-branch merge is authorized by this record. Legal flags may change only after actual evidence, qualified review, and the responsible adult publisher/operator's documented decision. This file does not create or imply rights, permissions, or approvals.
