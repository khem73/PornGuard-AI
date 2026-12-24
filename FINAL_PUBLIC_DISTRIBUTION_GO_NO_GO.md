# Final Public Distribution GO / NO-GO — 24 December 2026

## Decision

**NO-GO for production distribution and store submission.**

The AI-enabled technical candidate passed its build, exact-package/source, Chrome, and Edge validation. Public distribution is still not authorized because multiple rights, ownership, privacy, and operator-approval items require real evidence and qualified review.

## Exact AI-enabled candidate

- Candidate: `pornguard-ai-0.16.0-ai-review-candidate.zip`
- SHA-256: `8978040399abfb23d5da4aadbff543241528714a95338a3e9926b60828892f30`
- Size: 24,635,988 bytes
- Members: 91
- Corresponding source: `pornguard-ai-0.16.0-ai-review-candidate-corresponding-source.zip`
- Source SHA-256: `9c22f6215ca9646f785fa46cfa4d10d9aad585433ab7588354596daa26a64c1c`
- Source size: 2,903,123 bytes
- Source archive members: 97
- Outer CI artifact SHA-256: `99190e6933bd269343b170d52c943c5fd64f11dc0e3063484a48588e079c2103`

GitHub Actions run #23:
https://github.com/khem73/PornGuard-AI/actions/runs/51535857474

## Technical acceptance

All run #23 jobs passed:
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
- LB-12 is CONDITIONAL — GitHub ToS D.6 may license contributions under the repository's AGPL-3.0 terms. All eight Freebuff commits are dated 20 December 2026, and the parent of the earliest commit contained root and extension AGPL-3.0 licence notices. Qualified review must confirm account/user identity and authority, D.6 applicability, absence of a superseding agreement, scope, and AGPL compliance. See `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`. Until review confirms this basis, the tested candidate is not cleared; its source contains all 11 disputed integration files.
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
2. Obtain a focused qualified review of the potential GitHub ToS D.6 contributor licence for LB-12. If confirmed, document the AGPL-3.0 permission scope, check for any superseding agreement, and satisfy all AGPL conditions. If not confirmed, obtain rights evidence from the actual rights holder or commission a genuinely independent clean-room replacement. Freebuff has stopped work and cannot perform that replacement. Separately inspect owner-held contractor/CLA/invoice records.
3. Complete source-level similarity/reproduction review and qualified AGPL/output-ownership analysis.
4. Supply accurate operator identity/contact and retention commitments; complete independent privacy/security/store-disclosure review.
5. Have the legally responsible adult operator make and document the final release decision and all store/publisher declarations.

No external permission, contract, email, privacy approval, store submission, merge, publication, or public release is represented as complete. This report does not authorize publication.

## Privacy engineering evidence

The current candidate has a static data-flow engineering review and exact-package privacy source-contract checks. GitHub Actions run #23 passed build, source/package, Chrome (28/28), and Edge (28/28) checks:
https://github.com/khem73/PornGuard-AI/actions/runs/51535857474

Review record: `legal-review/AI_CANDIDATE_PRIVACY_DATA_FLOW_ENGINEERING_REVIEW.md`.

This does not close LB-19. A dynamic network trace, tested storage deletion/revocation behavior, operator identity/contact, owner-approved retention commitments, and independent privacy/store review remain required.


## Freebuff contractor closeout — 24 December 2026

Freebuff's final response confirms that rights evidence is unavailable to it and that it cannot perform the clean-room replacement because it has inspected the disputed code. The contractor says it will stop work. This does not close LB-12. The tested AI candidate remains unsuitable to describe as a clean-room build: its source contains the disputed modules and its packaging process includes extension files. No code removal or release authorization is represented by this record.

## GitHub ToS D.6 evidence route for LB-12

A repository and commit-history check found that all eight Freebuff contributions were made on 20 December 2026, after GitHub's Terms of Service effective 27 April 2026. The parent of the first affected commit already included root and extension AGPL-3.0 licence files. GitHub ToS Section D.6 may therefore provide a contributor licence under the repository's AGPL-3.0 terms, unless a separate agreement supersedes or the account/user lacked the represented authority. This may avoid a clean-room replacement, but only if a qualified reviewer confirms the legal basis and required AGPL compliance. See `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`. This finding does not authorize distribution or alter the NO-GO decision.
