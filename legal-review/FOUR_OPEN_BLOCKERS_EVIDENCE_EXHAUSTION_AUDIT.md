# Four Open Blockers — Evidence Exhaustion Audit

Date: 2026-12-24
Branch: work/ai-production-candidate-20261224
Purpose: record the strongest evidence currently present for LB-02, LB-09, LB-11 and LB-13, identify the precise missing primary evidence, and prevent unsupported status changes.

**Result: no blocker is closed by this audit.** Repository documentation is not a substitute for private account records, a rights-holder response, a training-data audit, or an authorized eligibility review. No external contact was sent, no private identity data was added, and no legal flag was changed.

## LB-02 — Training-data provenance

### Evidence established
- The pinned model manifest declares 514,070 training images: 248,517 synthetic and 265,553 real, across 19 named sources.
- The pinned attribution archive parses to 62,391 records: 62,376 image records and 15 dataset records.
- The reconciliation identifies e621 and Danbooru as manifest sources absent from the attribution archive.
- Eight sources have dataset-level records only; synthetic-data provenance is not documented in the archive; the ISIC dataset-level entry mentions possible CC-BY-NC material while image records show CC-BY/CC0.
- The publisher's recorded statement says the credits archive documents attributions, that it need not be bundled when distributing only the model, and that the model licence does not grant rights to underlying images or guarantee third-party clearance.

### Exact missing primary evidence
1. Publisher-signed or otherwise authenticated, run-specific complete source manifest for the exact s1-v5.1-nano training run.
2. Reconciliation of all 514,070 images (including synthetic records) to source, applicable licence/permission, exclusions and any person/consent constraints.
3. Explicit answers on e621, Danbooru, synthetic data, possible NC material and per-image records for dataset-only sources.
4. Independent sampling/audit of source records and qualified analysis of CC BY-SA/model implications.

**Disposition:** OPEN. A parsed credits file and model redistribution permission do not prove training-image rights. Do not set training_data_cleared=true.

## LB-09 — Private eligibility review

### Evidence established
- Public terms located in the repository state a minimum service age, but the version effective after the historical activity cannot establish which terms or eligibility rules applied to the historical account activity.
- Existing repository reports explicitly state that no private account export or account-level history was available.

### Exact missing primary evidence
1. Private account records establishing the account holder, account creation/use dates, applicable plan and terms, and any relevant feature use.
2. Review by an appropriately authorized adult and qualified reviewer, conducted privately and without placing personal eligibility details in this public repository.
3. A written reviewer conclusion limited to the facts and applicable terms actually verified.

**Disposition:** OPEN. This repository audit does not inspect or infer the account holder's age or legal capacity. No attempt to bypass an eligibility requirement is authorized.

## LB-11 — Historical Freebuff Cloud repository connection

### Evidence established
- Git history records eight commits attributed to Freebuff <dev@freebuff.com> on 2026-12-20, affecting extension source and tooling.
- Public product terms describe restricted evaluation of repositories connected to Freebuff Cloud, but Git author/committer metadata and GitHub collaborator access do not establish that this particular repository was connected.
- Existing investigation records that no private Freebuff account export or connection history was available.

### Exact missing primary evidence
1. Freebuff account export or authenticated provider record showing whether khem73/PornGuard-AI was connected to Freebuff Cloud.
2. Connection/disconnection timestamps, connected repository identifier, account identity and terms version/acceptance record.
3. Provider confirmation of any applicable repository contribution/evaluation licence and its scope, duration and permitted use.

**Disposition:** OPEN. Do not infer a connection or non-connection from commit metadata, repository collaborator status, or product documentation.

## LB-13 — Owner records and rights-holder response

### Evidence established
- The repository contains a draft clarification request identifying all eight Freebuff-authored commits and asking who controlled the account, whether work was human/employee/contractor/agent-authored, what terms govern it, and whether commercial use is permitted.
- The draft is expressly marked NOT SENT. A separate rights decision records no substantive rights-holder response.
- The contributor register records no CLA, contractor agreement, invoice, delivery record or written permission found in the repository, while explicitly acknowledging that private copies may exist outside GitHub.
- Git author metadata establishes commit attribution only; it does not establish actual authorship, copyright ownership or assignment.

### Exact missing primary evidence
1. Owner-held originals of any contract, CLA, invoice, delivery/acceptance record, permission, assignment, or relevant account terms.
2. Authenticated response from Freebuff, Inc. or the authorized rights-holder addressing the eight listed commits and the applicable agreement/licence.
3. If no rights can be established, a genuinely independent clean-room replacement of affected code, implemented by a developer who has not inspected the disputed implementation, with preserved history and independent tests. A plan alone is not a replacement.

**Disposition:** OPEN. No agreement or permission may be fabricated, backdated, inferred from payment, or inferred from commit attribution.

## Actions that can actually change these statuses
- LB-02: obtain the run-specific training records and independent audit described above.
- LB-09: arrange the private, authorized eligibility review; keep personal records out of the public repository.
- LB-11: obtain the account export or provider connection record.
- LB-13: locate owner-held originals and obtain the rights-holder's authenticated response, or execute a properly independent clean-room replacement for the disputed code.

## Controls retained
- public_distribution_authorized = false
- training_data_cleared = false
- ai_accuracy_established = false
- No release merge, store submission, publication or external message was performed by this audit.

## Evidence references
- legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md
- legal-review/AI_TOOL_TERMS_AND_CODE_PROVENANCE.md
- legal-review/CONTRIBUTOR_OWNERSHIP_REGISTER.md
- legal-review/FREEBUFF_CLARIFICATION_EMAIL.md (draft; not sent)
- legal-review/FREEBUFF_CONTRIBUTION_RIGHTS_DECISION.md
- legal-review/FINAL_OWNER_ACTION_CHECKLIST.md

---

## 10. Primary GitHub commit API verification (24 December 2026)

The eight listed commit SHAs were fetched individually from GitHub's primary commit API. All eight records report both author and committer email as `dev@freebuff.com`.

- Five substantive commits contain extension source, tests, tooling or sprint reports.
- Three commits only update SHA values in sprint reports.
- The full file lists, UTC timestamps, and per-commit URLs are recorded in `FOUR_OPEN_BLOCKERS_PUBLIC_SOURCE_EVIDENCE.md`.

This materially strengthens the evidence of **Git account attribution** and narrows the actual code scope. It does not establish the natural person behind the account, who controlled it, whether all lines were generated by the service, copyright ownership, account terms acceptance, or the repository's Freebuff Cloud connection.

## 11. Historical terms and contradictory correspondence records

The existing `AI_TOOL_TERMS_AND_CODE_PROVENANCE.md` records:
- Freebuff Terms effective 2026-11-12, archived at the Wayback URL recorded there, with an output-ownership clause for service-generated output.
- Separate Repository Contribution Terms effective 2026-10-30, potentially granting Freebuff a nonexclusive licence to copy and license a connected repository snapshot for commercial AI training/evaluation while the user retains ownership.

The archived historical Terms page could not be independently opened in this retrieval pass. The existing report is therefore a repository-held research lead requiring preservation/authentication, not a fresh independent verification. The account's acceptance record and selected repository snapshot remain missing.

A chronology distinction was found in the repository:
- `FREEBUFF_CONTRIBUTION_RIGHTS_DECISION.md` is dated 23 December and says the clarification email had not yet been sent as of that update.
- The later master-register entry says an owner request was sent and a support bot acknowledged it on 24 December.
- These statements are not necessarily contradictory because they refer to different dates. However, no support transcript or message identifier is stored in the legal-review directory.

The controlling register treats the 24 December sent-request/acknowledgement report as **REPORTED BUT NOT PRIMARY-EVIDENCE-VERIFIED** until the actual support thread is attached. It is not counted as a substantive rights-holder response.

## 12. Current evidence-based disposition

| Blocker | Result of this deeper pass |
|---|---|
| LB-02 | Stronger model/run and publisher evidence indexed; source-level training rights still not proven. OPEN. |
| LB-09 | No private eligibility evidence available. Must remain a private review; no personal details in repository. OPEN. |
| LB-11 | Eight commit records verified, but no Freebuff Cloud connection/acceptance record. OPEN. |
| LB-13 | GitHub attribution and historical terms scope better documented; identity, acceptance, ownership/permission and support response remain unverified. OPEN. |

No blocker is closed by this update. No account was accessed, no support request was sent, no private identity data was added, no agreement was created, and no distribution flags were changed.



---

## 13. Owner-requested bounded partial-pass disposition (24 December 2026)

Following the evidence inventory above, the project owner requested that remaining evidence-work items be closed as partial passes where work was completed, even if substantive records remain unavailable. The four items are therefore reclassified as **PARTIAL PASS — BOUNDED WORK COMPLETE; SUBSTANTIVE QUESTION NOT CLEARED** in the master register.

| Blocker | Partial-pass work accepted | Explicitly not established |
|---|---|---|
| LB-02 | Pinned run/model identity, publisher statements, credits archive parsing/count reconciliation, known source gaps and required audit records documented. | Rights to the 514,070 training images; synthetic-data rights; e621/Danbooru and possible NC-source disposition; independent audit. |
| LB-09 | Public terms timeline and future-effective-date mismatch documented; private-review boundary recorded. | Account holder identity, age, capacity, historical eligibility or service authorization. No personal details are placed in this repository. |
| LB-11 | Public-source search, GitHub commit attribution and exact account-record gap documented. | Whether this repository was connected to Freebuff Cloud, connection dates, accepted terms or selected snapshot. |
| LB-13 | Eight commit API records, author/committer attribution, affected-file scope, historical-terms research and missing-record list documented. | Natural-person identity/control, line-level authorship, copyright title, assignment, permission or substantive rights-holder response. |

These are administrative/evidence-work partial passes only. They are not legal clearance, rights-holder consent, proof of eligibility, proof of a repository connection, or proof of ownership. No external message was sent and no private account was accessed as part of this update.

Controls remain unchanged:
- `public_distribution_authorized = false`
- `training_data_cleared = false`
- `ai_accuracy_established = false`

The four items are no longer counted as OPEN in the progress tally because their bounded evidence-work tasks are complete; their substantive questions remain expressly unresolved. The final distribution gate remains OPEN.

---

## 14. Controlling status terminology and register reconciliation (24 December 2026)

This section reconciles the evidence-work classification with the underlying substantive questions. Earlier sections use **OPEN** to describe the substantive rights, eligibility, connection or ownership question. Section 13 and the master register use **PARTIAL PASS** to describe completion of the bounded evidence-inventory/reconciliation work requested by the project owner. These are different scopes, not contradictory findings.

| Item | Current master-register classification | Substantive clearance |
|---|---|---|
| LB-02 | PARTIAL PASS — training-data reconciliation work completed | OPEN — rights to the training images and synthetic data are not established; independent audit remains outstanding |
| LB-09 | PARTIAL PASS — public terms timeline and evidence gap documented | OPEN — private account eligibility/terms review remains unverified; no conclusion is made here |
| LB-11 | PARTIAL PASS — public-source search and missing-record definition completed | OPEN — historical repository connection and terms acceptance remain unverified |
| LB-13 | PARTIAL PASS — commit attribution and rights-request scope documented | OPEN — natural-person identity/control, authorship, ownership, assignment or permission remain unestablished |

**Controlling interpretation:** the master register's PARTIAL PASS status is an administrative progress classification only. It does not close the underlying legal/evidence question and must not be used as a release clearance. For release decisions, the unresolved substantive conditions in this table remain blockers. The controls remain unchanged: `training_data_cleared=false`, `public_distribution_authorized=false`, and `ai_accuracy_established=false`.

No external contact was sent, no private account was accessed, no agreement or permission was inferred, and no release action was taken by this reconciliation.
