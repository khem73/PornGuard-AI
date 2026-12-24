# Final Public Distribution GO / NO-GO — 24 December 2026

## Decision

**NO-GO for production distribution and store submission.**

The AI-enabled technical candidate passed its build, exact-package/source, Chrome, and Edge validation. Public distribution is still not authorized because multiple rights, ownership, privacy, and operator-approval items require real evidence and qualified review.

## Exact AI-enabled candidate

- Candidate: `pornguard-ai-0.16.0-ai-review-candidate.zip`
- SHA-256: `041491ee15f6524560020cc7a884e10a92d6f46bf13902070038202b33682da7`
- Size: 24,635,564 bytes
- Members: 91
- Corresponding source: `pornguard-ai-0.16.0-ai-review-candidate-corresponding-source.zip`
- Source SHA-256: `e4738f1986fe78e7d41384ef48669364de0aa439710331ef4e5dbece5e4abc6e`
- Source size: 2,901,533 bytes
- Source archive members: 97
- Outer CI artifact SHA-256: `2b6dc384f69a9a36c2b001a1ee94ff33a65dcdae6add6fdd677a734043991cb8`

GitHub Actions run #18:
https://github.com/khem73/PornGuard-AI/actions/runs/51529282059

## Technical acceptance

All run #18 jobs passed:
- Build/dependency/model hashes/exact ZIP inspection/corresponding-source mapping: PASS.
- Chrome 159 exact ZIP: 28/28 PASS.
- Edge 159 exact ZIP: 28/28 PASS.

Both browser runs accepted the privacy disclosure through the actual onboarding interface, reported consent true, initialized the pinned NotSoSafety model through ONNX Runtime WebAssembly, completed two harmless synthetic inference calls, and handled malformed input without treating it as safe.

These checks establish package loading and technical inference on the tested synthetic fixtures. They do not establish model accuracy or broad real-world coverage.

## Product scope limitation

This candidate retains AI image/video inference and user-configured site/keyword rules, but ships no preloaded adult-domain list. OISD, StevenBlack-derived, and project-curated bundled adult-domain data are excluded. The empty default DNR ruleset remains disabled. This candidate is not functionally identical to the historical combined domain-list build and must not be marketed as comprehensive adult-domain blocking.

## Rights and release gates

- LB-01 model-weight redistribution permission: CLOSED with publisher evidence.
- LB-18 ONNX Runtime version/checksum pinning: CLOSED with technical evidence.
- LB-03/LB-04 imported domain feeds: excluded from this candidate; historical rights remain open.
- LB-05/LB-06 source and modification notices: exact candidate/source package is verified; legal sufficiency and any required source-offer method remain subject to qualified review.
- LB-07 model/runtime notices are verified; combined-work obligations need qualified review.
- LB-12 GitHub same-repository licence evidence is conditional on contributor authority and absence of a superseding agreement.
- LB-14 file-level provenance exists; line-level authorship/ownership is not established.
- LB-16 new candidate icons are procedural; historical assets remain uncleared.
- LB-02, LB-08, LB-09, LB-10, LB-11, LB-13, LB-15, LB-17, and LB-19 remain OPEN.

The full authoritative register is `FINAL_MASTER_BLOCKER_REGISTER.json`. The AI-specific engineering report is `AI_PRODUCTION_CANDIDATE_STATUS.md`.

## Strict flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `ai_accuracy_established=false`

## What must happen before production

1. Independent qualified review of training-data provenance and relevant model/third-party rights.
2. Resolve Freebuff identity, contributor authority, any overriding agreement, and owner-held contractor/CLA/invoice records.
3. Complete source-level similarity/reproduction review and qualified AGPL/output-ownership analysis.
4. Supply accurate operator identity/contact and retention commitments; complete independent privacy/security/store-disclosure review.
5. Have the legally responsible adult operator make and document the final release decision and all store/publisher declarations.

No external permission, contract, email, privacy approval, store submission, merge, publication, or public release is represented as complete. This report does not authorize publication.
