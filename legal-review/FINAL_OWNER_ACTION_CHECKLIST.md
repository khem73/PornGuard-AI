# Updated Owner and External-Evidence Action Checklist

Date: 24 December 2026
Branch: work/privacy-evidence-hardening-20261224
Status: Engineering evidence updated; no public distribution authorized.

This checklist supersedes stale action wording in the earlier Sprint 41 checklist. It does not ask the owner to publish private identity or eligibility information in GitHub.

## Completed or updated evidence

- [x] Exact candidate package/source and Chrome/Edge acceptance recorded in the blocker register (candidate-specific evidence only).
- [x] NotSoSafety publisher's written permission for redistribution of the exact pinned model artifact recorded (LB-01). This is not training-image clearance.
- [x] ONNX Runtime version/checksum pinning recorded (LB-18).
- [x] Owner-approved privacy retention/handling commitments recorded in OWNER_APPROVED_PRIVACY_AND_RETENTION_COMMITMENTS.md.
- [x] Storage deletion/revocation test accepted as complete based on the owner's confirmation; do not repeat it solely due to redundant harness run #62.
- [x] Bounded dynamic CDP trace recorded: 18 instrumented synthetic extension/loopback sessions, zero external HTTP(S) requests observed. Not a real-site or exhaustive network audit.
- [x] OISD- and StevenBlack-derived feeds are excluded from the current AI review candidate; historical package/derivation rights remain unaudited.

## Remaining private owner evidence

- [ ] Privately determine whether any contractor agreements, CLAs, invoices, delivery records, or written permissions exist outside the repository. If none exist, record only a truthful, dated owner declaration; do not fabricate or backdate documents.
- [ ] Provide any actual Freebuff Cloud connection evidence, if it exists; repository collaborator access and commit metadata are not proof of that connection (LB-11).
- [ ] Provide actual icon/logo creation records or confirm what records exist; hashes alone do not prove origin or third-party clearance (LB-16 historical assets remain in scope).
- [ ] Preserve and supply relevant account/tool records to an eligible adult operator and qualified reviewer privately; do not publish personal identity or eligibility records in the repository.

## Remaining rights-holder / independent evidence

- [ ] Obtain independent evidence or qualified review of NotSoSafety training-data and underlying-image rights (LB-02).
- [ ] Obtain primary evidence of Freebuff/Codebuff entity continuity and identity where relevant (LB-08).
- [ ] Obtain qualified review of applicable account eligibility, output ownership/local-law effect, and AI disclosure obligations (LB-09, LB-10, LB-17).
- [ ] Complete source-level third-party similarity/reproduction review for AI-assisted code (LB-15); no clean-room or originality claim is made.
- [ ] Obtain qualified review of AGPL corresponding-source/source-offer sufficiency, modification notices, and Apache/AGPL combined-work obligations (LB-05, LB-06, LB-07).
- [ ] Obtain qualified review of historical blocklist rights and derivations (LB-03, LB-04).
- [ ] Complete independent privacy/store disclosure review; verify real operator identity/contact privately before any public policy or listing (LB-19).
- [ ] Keep distribution authorization false until every required gate has primary evidence and the responsible eligible adult operator has made the documented decision (LB-20).

## Non-negotiable release flags

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`

No store submission, public release, release-branch merge, or public distribution is authorized by this checklist.
