# Rights and public-distribution remediation plan — 27 December 2026

Status: evidence-based route plan only. This document is not a legal opinion, licence grant, publisher approval, store certification or release authorization.

## Executive decision

Two project flags must not be treated as one engineering task:

- `training_data_cleared` is a model/data rights conclusion. It cannot be created by a code change, model checksum, Apache-2.0 weight licence, attribution archive or owner declaration.
- `public_distribution_authorized` is an artifact-specific final decision. It requires the relevant rights and privacy gates, a qualified review, and a real eligible adult publisher/operator's decision.

**Current result remains NO-GO for the AI-enabled public candidate.** No flag is changed by this plan.

## 1. Training-data rights — LB-02

### Exact selected artifact

- Model: NotSoSafety Vision Nano v0.10-preview FP32 ONNX.
- Training run: `s1-v5.1-nano`.
- Publisher revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- The publisher's separate written response permits redistribution of this exact model export in a public or paid browser extension under Apache-2.0, with the specified notices. It expressly does **not** grant rights to every underlying training image or guarantee third-party clearance.

### Evidence gaps that block clearance

The project's Nano manifest declares 514,070 training images (248,517 synthetic/rendered and 265,553 real) and 19 data-source names. The reconciliation of the accompanying CREDITS archive found 62,376 image-level records and 15 dataset-level records. In particular:

1. e621 and Danbooru are named in the training-source manifest but are absent from CREDITS image/dataset records.
2. The public provenance description says copyrighted art from e621/Danbooru and fair-use research frames are not redistributed. Non-redistribution of source images is not proof that training copies were licensed or that any applicable exception applies.
3. The synthetic-image count does not identify the generation process, underlying rights, or any source assets used.
4. Some source records describe licences that can vary per item, including possible non-commercial or share-alike terms; dataset-level declarations do not prove the licence of each item used.
5. The exact Nano teacher/student lineage and item-level source inventory for `s1-v5.1-nano` are not supplied in the evidence reviewed.
6. Opt-out/removal handling and the effect of a removal on already-trained checkpoints are not documented sufficiently for independent clearance.

The publisher's explicit disclaimer and the project reconciliation are recorded in:
- `NOTSOSAFETY_TRAINING_DATA_RIGHTS_AUDIT_2026-12-27.md`
- `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md`
- `legal-review/NOTSOSAFETY_PUBLISHER_REDISTRIBUTION_CONFIRMATION.md`

### Newer model does not cure the old data issue

As of 27 December 2026, the publisher's public Nano card advertises v0.11-preview / `s1-v5.2-nano`, with 512,136 images. It still lists e621 and Danbooru among the real sources and says the copyrighted art is not redistributed. It does not publish a per-item rights manifest proving the training rights for those sources. Therefore v0.11 is not a clearance workaround. It is also a different checkpoint and would require a new artifact identity/permission check, complete package rebuild, policy calibration, browser inference tests and evaluation. Do not swap it into the current candidate as a documentation-only fix.

### Valid ways to close LB-02

**Route A — retain NotSoSafety (the only route that preserves the current model without retraining).**

Obtain a written, run-specific publisher dossier for `s1-v5.1-nano` and submit it to an independent copyright/licensing reviewer. The dossier must cover:

- Exact training-run inventory and version for every source, including the teacher model, student distillation and all synthetic/rendered data.
- Whether and how e621/Danbooru material was used, relevant source terms, the publisher's precise legal basis for copying/training, jurisdiction(s), opt-outs and any licences/permissions actually held.
- Item-level or auditable filtering evidence for non-commercial/no-derivatives restrictions and share-alike sources; explain any source whose records are dataset-level only.
- The origin, generation process and rights for the synthetic images.
- A reconciliation of all source counts to the credits archive, including the missing e621/Danbooru records.
- The opt-out/removal process and any model retraining/unlearning/version withdrawal obligations.
- The exact teacher-to-student lineage and confirmation that the dossier applies to the pinned Nano checkpoint, not merely the Small or Large sibling.

Then the reviewer must give a written decision addressing the actual commercial/browser-extension distribution jurisdictions, the rights and restrictions of each source, and whether the model may lawfully be distributed for this use. A statement that the publisher believes its use is fair use, or that it does not redistribute the original pictures, is not a substitute for that review. The publisher cannot grant rights it does not own.

**Route B — replace the checkpoint with a rights-cleared model.**

The publisher or an independent qualified team must produce a new model trained/distilled only from a source corpus for which commercial training and deployment rights are documented, including rights to any teacher outputs and synthetic assets. It must have a complete provenance manifest, source-level licence/permission evidence, opt-out process, exact model hash and licence/notice package. The new model then requires a full technical qualification and independent rights review. This is not achieved by simply changing the model URL or adopting the publisher's newer v0.11 checkpoint.

**Route C — remove the model from a separate public artifact.**

Build a clearly labelled model-free profile with the ONNX weights, model runtime, model-specific notices, model UI and AI claims excluded. For that exact artifact, the NotSoSafety training-data question can be marked `NOT_APPLICABLE — MODEL EXCLUDED`, not `CLEARED`. Keep the project-wide `training_data_cleared=false` for the model-backed project history. The model-free profile still has its own contributor, blocklist, AGPL, privacy, platform and operator gates; it is not automatically authorized.

### Immediate evidence action

The project audit records that the exact-Nano inventory/rights clarification request was sent to `optout@notsocompany.com` on 26 December 2026 and no answer was found by 27 December. The next meaningful publisher response must answer the specific gaps above, not repeat the Apache-2.0 model-weight permission already closed under LB-01.

## 2. Public distribution — LB-20 and dependent blockers

Public distribution cannot be authorized while material rights, ownership, privacy, security, account and store-review conditions remain open. The register currently has 20 blockers; only LB-01 and LB-18 are closed with primary evidence. The other conditions are not made true by owner consent or a CI pass.

### Responsible adult operator

The project records that the owner is a minor and that Freebuff's current Terms, effective 26 December 2026, require users to be at least 18. The minor must not use Freebuff or represent themselves as eligible under those terms. A parent/legal guardian or another genuinely eligible adult must take the responsible publisher/operator role, with their own accurate identity and account, and obtain private qualified review of the historical Freebuff account/contribution situation. Do not borrow an adult's identity, share accounts, misstate age, or treat a parent's informal message as a retroactive assignment or store approval.

The adult operator must actually control and accept responsibility for:
- the selected artifact and its final package hash;
- the publisher/store account and all declarations;
- the operator/controller identity, public support and privacy contact;
- privacy policy, retention and user-request commitments;
- security incident response and user support;
- all release, update, withdrawal and complaint decisions.

Personal identity and account records should be handled privately by the responsible adult and qualified reviewer, never committed to this public repository.

### Non-negotiable dependent gates

Before `public_distribution_authorized` may become true for a specific artifact:

1. **Training/model rights:** LB-02 resolved for the AI artifact, or model excluded and recorded as not applicable for a separate model-free artifact.
2. **Freebuff and contributor ownership:** resolve LB-08–LB-15 and LB-17 with primary terms/account records and written rights confirmation, or have an independent developer who has not reviewed the original implementation perform a documented clean-room replacement of the affected contributions. A clean-room route needs a functional specification, independent source/provenance, separate commit history and review; ordinary edits by someone already familiar with the source do not qualify as clean-room work.
3. **Third-party components and source obligations:** close the applicable StevenBlack/OISD data conditions, AGPL corresponding-source and modification notices, Apache/ONNX combined-work review, and required attribution for the exact selected profile (LB-03–LB-07, LB-16, LB-18 as applicable).
4. **Privacy and security:** provide a stable hosted policy URL, real operator and privacy contact, accurate network/data-flow disclosures, approved retention/deletion commitments, fresh live-host network observations, and independent privacy/security review (LB-19). The existing model-free policy draft is not suitable for the AI build.
5. **Store-specific review:** complete the accurate single-purpose description, permissions rationale, data declarations, screenshots, contact/support, and account eligibility for the exact package. Chrome requires an accurate privacy policy and disclosures of data collection/use/sharing; Edge requires a product-specific privacy policy and prohibits adult/sexually explicit content in the extension and associated data. A protective blocker is not automatically approved; keep binaries, screenshots, listing text and metadata free of adult material and obtain platform clarification where classification is uncertain.
6. **Final authorization:** the qualified reviewer issues written findings, the adult operator reviews the exact package/hash and signs the distribution decision, and only then can release/store submission be separately authorized (LB-20).

### Exact scope of policy evidence

- Chrome Web Store policies: https://developer.chrome.com/docs/webstore/program-policies/policies
- Microsoft Edge Add-ons developer policies: https://learn.microsoft.com/en-us/legal/microsoft-edge/extensions/developer-policies
- Freebuff Terms (effective 26 December 2026): https://freebuff.com/terms-of-service

A policy page is a requirement source, not an approval for this product.

## 3. Recommended route from here

1. Keep the current AI candidate review-only and preserve its hashes and tests.
2. Request the run-specific Nano training-data dossier listed in Route A. If NotSoCompany cannot provide it, do not claim LB-02 closed; proceed with a separate model-free release path or a future clean-data replacement checkpoint.
3. Have the parent/guardian or another eligible adult decide whether they will genuinely act as publisher/operator and coordinate private review of the historical AI-tool account and contribution records.
4. Close the remaining contributor, third-party licence, AGPL, privacy/security and platform gates for one precisely identified package.
5. Recompute the package/source hashes and conduct fresh browser tests on that exact package.
6. Only after written review and adult-operator authorization, update the flags for that exact release candidate and proceed to a separately approved store submission.

## Final status

- `training_data_cleared=false` — correct for the current model-backed project candidate.
- `public_distribution_authorized=false` — correct while the dependent blockers and adult-operator decision remain open.
- No release, store submission, merge, or authorization is created by this plan.


## 4. Implementation log — 27 December 2026

The Route A preparation work has been implemented on the review branch:

- Created `legal-review/NOTSOSAFETY_V010_PUBLISHER_DOSSIER_REQUEST_2026-12-27.md`, a run-specific request covering inventory/counts, e621/Danbooru, synthetic provenance, item-level restrictions, CC BY-SA, teacher/student lineage, legal basis and opt-out/removal handling.
- Created `legal-review/NOTSOSAFETY_V010_INDEPENDENT_COUNSEL_BRIEF_2026-12-27.md`, identifying the exact model hash, current evidence, unresolved questions, primary statute references and required contents/independence of the written opinion.
- Saved a Gmail follow-up draft to `optout@notsocompany.com`. **It has not been sent.** The earlier 26 December request remains the last sent request; no response was found in the reviewed mailbox thread.
- Identified ILS Law College's Centre for Technology, IP and Media / IP Clinic as a possible Pune intake point. Its published page describes consultancy through an IP Clinic and lists telephone numbers, but suitability, fees, conflict clearance, availability and cross-border competence have not been confirmed. No engagement has been made.
- Updated `FINAL_MASTER_BLOCKER_REGISTER.json` to record these preparation steps.

### Evidence and authority boundaries

The publisher's existing response closes only the pinned ONNX model-file redistribution permission. It expressly does not grant rights to underlying images. The new request does not presume the publisher owns those rights. The independent-counsel brief cites official statutory starting points for India, the EU, the UK and the US so the reviewer can analyse each applicable jurisdiction; those references are not a project legal opinion.

### Status after implementation

- `training_data_cleared=false` — unchanged; no exact-run publisher dossier or independent written opinion has been obtained.
- `public_distribution_authorized=false` — unchanged; dependent rights, privacy, operator and release approvals remain outstanding.
- No email sent, legal engagement entered, repository merge performed, or release/store submission authorized.


## 5. Freebuff support response reconciliation — 27 December 2026

A Freebuff Support Bot reply was received on 27 December 2026 (sender `support@mail.freebuff.app`, CC `support@freebuff.com`). The bot identifies Freebuff, Inc. and `support@freebuff.com`; quotes the Terms' output-ownership clause; says the same sentence appears in versions effective 2 September, 12 November and 26 December 2026; and says the registered legal-mail address, archived exact-date copies, repository-connection facts and separate-agreement question remain with the team. It expressly warns that it is automated and may get details wrong.

The current Terms page was checked separately. It is marked last updated 25 November 2026 and effective 26 December 2026. It:
- identifies Freebuff and Codebuff as services operated by Freebuff, Inc.;
- says users own generated output (including code), as between user and company and to the extent permitted by applicable law, whether using free or paid plans;
- says AI output may not be unique and does not override third-party/open-source licence rights;
- grants the company a non-exclusive, worldwide, royalty-free processing licence over submitted Content, with sublicensable terms for Content submitted through models/features collecting data for AI training;
- says a GitHub repository connected to Freebuff Cloud authorizes limited Codebase Evaluation of that repository, while agent traces are excluded.

The current Privacy Policy separately explains that Codebase Evaluation partners must keep connected-repository content confidential and cannot use that content to train models; a repository connection does not permit training on the connected repository. Certain models/features may separately collect Prompt and Project Data (including agent traces) for training. The two data paths must not be conflated.

A public app-store developer listing displays a San Francisco contact address for Freebuff, Inc. This is useful as a public developer contact, but does not establish the registered office or legal-service address requested by the project. The support bot says that registered address remains outstanding.

### Blocker effects

- **LB-08:** improved to conditional. Freebuff, Inc. and Terms contact are identified; registered/legal-mail address and historical records remain open.
- **LB-09:** remains open. Current Terms state a minimum age of 18; any account-specific/historical eligibility issue must be handled privately and not by an account or identity workaround.
- **LB-10:** improved to conditional. The output-ownership clause is affirmative evidence but is limited by applicable law, third-party rights, uniqueness, historical terms and account/assent issues.
- **LB-11:** remains open. The actual repository connection and workspace/account records are unknown.
- **LB-12:** improved supporting evidence. The current Terms preserve open-source licence rights; contributor authority and historical applicability are not established.
- **LB-13:** remains open. The support bot explicitly says whether a separate agreement exists for the commits is still with the team.

Detailed summary: `legal-review/FREEBUFF_SUPPORT_REPLY_AND_TERMS_ASSESSMENT_2026-12-27.md`.

### Safe handling and next records request

The current Terms say users must be at least 18. Do not continue using the service where that eligibility requirement is not met. A parent/guardian should handle any further records correspondence and coordinate a private review of historical account facts. Do not create, borrow, share or use another person's account or identity.

The next company response should supply archived exact-date Terms/Privacy Policy versions, the registered legal-mail address, repository/workspace connection records and dates, model/feature data-use history, and a clear answer on any separate contributor agreement/assignment. Keep personal account and identity records private.

### Updated decision

The response materially improves the Freebuff entity and generated-output evidence, but no full contributor-rights clearance is established. `public_distribution_authorized=false` remains unchanged. NotSoSafety `training_data_cleared=false` is unaffected.


## 6. Freebuff commit-set verification and parent/guardian records route — 27 December 2026

GitHub commit metadata was fetched for eight Freebuff service-identity commits:

- `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23`
- `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d`
- `76764360d6692665f5b742b5e3a20ef249a61036`
- `ad6225a976bc53a4212e66ed57885b3eb0505a87`
- `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7`
- `c3f337b622309ff516c0bf6e67e90d2adcd398d7`
- `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85`
- `fd1956bf553bc37dce17b557af4f2e467f7e0583`

All eight identify Freebuff as Git author and committer. Five messages explicitly label their work as generated with Freebuff and include a Freebuff co-author line. The technical files include AI orchestration, moderation policy, background/offscreen pipeline, capabilities, temporal moderation, settings and tests/reports. The per-commit file map and evidence limits are in `legal-review/FREEBUFF_COMMIT_PROVENANCE_AND_GUARDIAN_RECORDS_REQUEST_2026-12-27.md`.

This confirms Git attribution, but cannot determine which account/workspace produced the commits, whether the repository was connected to Freebuff Cloud, which model/feature sessions were used, or whether content was sent through AI-training features.

The current official Terms and Privacy Policy, effective 26 December 2026, distinguish limited Codebase Evaluation from AI-training models/features. The former is limited to connected repository files and does not permit model training on those repository contents under the current policy; the latter can collect Prompt and Project Data including agent traces, potentially with sharing/licensing to third parties. Historical policy versions and actual session/model metadata are necessary before applying either route to earlier project activity.

The current Terms state that Service users must be at least 18. The Privacy Policy says Service is not intended for under-18s and asks people who believe a minor provided personal information to contact Freebuff so appropriate deletion steps can be taken. Therefore **all further account-specific correspondence and privacy/records handling must be led by a parent/guardian** through a provider-approved process. No further use of Service, repo reconnection, account sharing, or identity substitution is appropriate.

The parent/guardian request should ask for:
- exact archived Terms, Privacy Policy and feature notices for the relevant dates;
- repository connection/workspace records and Codebase Evaluation logs;
- model/feature/session identifiers, data-use notices and AI-training flags;
- whether project content or agent traces were disclosed to model providers or third parties;
- a clear answer about any separate project-specific agreement/assignment/CLA;
- company registered/legal-mail address and correct legal contact;
- the provider's access/copy/deletion procedure for under-18 data, including retention exceptions and whether content was already incorporated into a model or disclosed.

Do not put credentials, IDs, private account records or sensitive personal details in the public repository. A guardian should decide and coordinate any access or deletion request.

### Status

- Git attribution: verified for eight commits.
- Account/session and repository connection: unknown.
- Historical terms and model-feature data-use notices: outstanding.
- Separate agreement: support team response pending.
- Registered legal-mail address: outstanding.
- LB-14 remains conditional, not closed.
- `public_distribution_authorized=false` and `training_data_cleared=false` remain unchanged.


## 7. Contractor work order prepared — 27 December 2026

Created `legal-review/CONTRACTOR_WORK_ORDER_RIGHTS_PROVENANCE_2026-12-27.md` for parent/guardian review and contractor quotations. It defines:
- Workstream A: independent copyright/AI training-data counsel for the exact NotSoSafety Nano v0.10 FP32 artifact and defined distribution jurisdictions.
- Workstream B: independent Git/code provenance, source similarity, third-party licensing, AGPL and SBOM audit covering the eight verified Freebuff service-identity commits.
- Workstream C: parent/guardian-led provider records/privacy liaison, optionally performed by counsel, without further Service use or account access by the minor.

The work order contains exact model/commit hashes, deliverables, written-report acceptance criteria, conflict/qualification requirements, privacy restrictions, clean-room fallback conditions, and a prohibition on unsupported clearance claims.

No contractor has been contacted or engaged, no fees have been approved, and no code changes or release activities are authorized by this document. The parent/guardian must approve any engagement and all costs.

The project flags remain `training_data_cleared=false` and `public_distribution_authorized=false`.
