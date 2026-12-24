# Final GO/NO-GO Decision — PornGuard AI (24 December 2026)

## Decision

**NO-GO for public production distribution and store submission.**

The AI-enabled 0.16.0 review candidate has passed the exact-package/source checks and exact-ZIP Chrome/Edge acceptance. The remaining NO-GO items are not build failures: they concern training-data provenance, contractor/contributor authority, AI/source ownership, third-party review, privacy/operator commitments, and release authorization.

## Exact AI-enabled candidate

- Artifact: `pornguard-ai-0.16.0-ai-review-candidate.zip`
- SHA-256: `8978040399abfb23d5da4aadbff543241528714a95338a3e9926b60828892f30`
- Size: 24,635,988 bytes
- Files: 91
- Corresponding source: `pornguard-ai-0.16.0-ai-review-candidate-corresponding-source.zip`
- Source SHA-256: `9c22f6215ca9646f785fa46cfa4d10d9aad585433ab7588354596daa26a64c1c`
- Source archive size: 2,903,123 bytes
- Source files: 97
- GitHub Actions run #23: https://github.com/khem73/PornGuard-AI/actions/runs/51535857474

## Technical acceptance

- Linux build/dependency acquisition/exact package verification/source-map verification: PASS.
- Chrome 159, exact candidate ZIP: 28/28 PASS.
- Edge 159, exact candidate ZIP: 28/28 PASS.
- Both browsers accepted the explicit privacy disclosure through the onboarding UI, reported consent granted, initialized the pinned NotSoSafety model through ONNX Runtime WebAssembly, completed harmless synthetic-image inference checks, and rejected malformed input without treating it as safe.
- The exact candidate ZIP and corresponding-source archive passed ZIP CRC and duplicate-path checks in CI.

## Product scope limitation

The candidate retains AI image/video inference and user-configured site/keyword rules, but ships **no preloaded adult-domain list**. OISD, StevenBlack-derived, and project-curated bundled adult-domain data are absent; the adult static ruleset is empty and disabled. This build is not functionally equivalent to the historical combined domain-list package. It must not be advertised as comprehensive adult-domain blocking.

## Rights and owner decisions

- LB-01: NotSoSafety publisher's written model-weight redistribution permission — CLOSED with primary evidence. This does not grant rights to underlying training images.
- LB-18: ONNX Runtime version/checksum pinning — CLOSED with primary technical evidence.
- LB-03/LB-04: imported domain feeds excluded from this candidate; historical packages/data remain uncleared.
- LB-05/LB-06: source correspondence and modification notices verified for this candidate; qualified AGPL/source-offer review remains.
- LB-07: model/runtime notices verified; combined-work obligations remain for review.
- LB-12: CONDITIONAL — GitHub ToS D.6 may grant an AGPL-3.0 licence for the Freebuff contributions added on 20 December 2026 to a repository whose parent commit already contained AGPL-3.0 licence notices. A qualified reviewer must verify the account/user's identity and authority, D.6 applicability, no superseding agreement, scope, and AGPL compliance. See `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`. The tested candidate still contains all 11 affected integration files; it is not a clean-room replacement.
- LB-14/LB-16: file-level provenance and new procedural icons are evidenced; line-level origin and historical artwork remain open.
- Still open: LB-02, LB-08, LB-09, LB-10, LB-11, LB-13, LB-15, LB-17, LB-19, LB-20.

The complete 20-item register is in `FINAL_MASTER_BLOCKER_REGISTER.json`; the AI-specific engineering record is in `AI_PRODUCTION_CANDIDATE_STATUS.md`.

## Strict flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `ai_accuracy_established=false`

## Required before production

1. Qualified independent review of training-data provenance and applicable model/third-party rights.
2. Obtain a focused qualified review of the potential GitHub ToS D.6 licence for LB-12. If valid, document the AGPL-3.0 permission and satisfy its distribution/source conditions. If not valid, obtain adequate rights evidence from the actual rights holder or commission a genuinely independent clean-room replacement. Freebuff has stopped work and cannot perform that replacement. Review all owner-held contractor, CLA, invoice, and permission records separately.
3. Qualified source-similarity, AGPL, AI-output ownership, and combined-work review.
4. Accurate operator identity and support/privacy contact, approved retention commitments, and independent privacy/security/store-disclosure review.
5. Final authorization by a legally responsible adult operator/publisher, with all store declarations grounded in the actual evidence.

No release tag, merge to a release branch, store submission, public package publication, external rights-holder email, or repository-permission change has been performed. No rights or approvals have been fabricated.

## Privacy engineering evidence

The current candidate has a static data-flow engineering review and exact-package privacy source-contract checks. GitHub Actions run #23 passed build, source/package, Chrome (28/28), and Edge (28/28) checks:
https://github.com/khem73/PornGuard-AI/actions/runs/51535857474

Review record: `legal-review/AI_CANDIDATE_PRIVACY_DATA_FLOW_ENGINEERING_REVIEW.md`.

This does not close LB-19. A dynamic network trace, tested storage deletion/revocation behavior, operator identity/contact, owner-approved retention commitments, and independent privacy/store review remain required.


## Freebuff contractor closeout — 24 December 2026

Freebuff's final response says it cannot establish distribution rights and cannot act as a clean-room implementer after inspecting the disputed source. It says it will stop work. The tested candidate source still contains the disputed integration files; its build process packages the extension tree. No removal, rights clearance, or replacement has occurred. LB-12 remains OPEN.

## GitHub ToS D.6 contributor licence route

The eight audited Freebuff commits are dated 20 December 2026. GitHub's current Terms of Service are effective 27 April 2026 and Section D.6 says contributions added to a repository with a licence notice are licensed under the same terms, unless a separate agreement supersedes. The parent of the earliest affected commit already contained root and extension AGPL-3.0 licence files. This is a credible potential distribution-licence route but requires qualified review of account identity/authority, terms applicability, any superseding agreement, scope, and AGPL compliance. It is not an ownership assignment and does not by itself close LB-12.
