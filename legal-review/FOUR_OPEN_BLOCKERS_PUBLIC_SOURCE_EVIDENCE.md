# Public Primary-Source Evidence Addendum — Four Open Blockers

Date retrieved: 2026-12-24
Branch: work/ai-production-candidate-20261224
Purpose: add independently retrievable public-source evidence to the existing blocker audit. This is an evidence index, not a legal opinion and not a claim that any blocker is closed.

## Source A — NotSoCompany Nano model card

URL: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
Retrieved: 2026-12-24
Observed content: the currently surfaced repository landing page identifies the Nano model card as v0.9-preview and describes its training run as s1-v3-nano-convnext, with Apache-2.0 declared for weights/ONNX/loader. This landing-page content is **not** the exact pinned v0.10-preview s1-v5.1-nano artifact in the PornGuard candidate.
Evidence limitation: do not use the current landing-page text as proof of the exact pinned model's training provenance. Preserve the exact immutable revision and publisher discussion already recorded in MODEL_RIGHTS_EVIDENCE.md; retrieve the pinned revision-specific model card and exact publisher answer for a conclusive cross-check.

## Source B — NotSoCompany Small v0.10 model card (cross-check only)

URL: https://huggingface.co/NotSoCompany/notsosafety-vision-small
Retrieved: 2026-12-24
Observed content: the Small v0.10-preview card declares training run s1-v5.1-small and 514,070 images, split into 248,517 synthetic/rendered and 265,553 real, and lists e621, Danbooru and other sources. It says copyrighted art is not redistributed and that per-image CC BY / CC BY-SA / CC0 attributions are in CREDITS.
Evidence limitation: this is the **Small** model, not the Nano model shipped in PornGuard. It corroborates that the publisher publicly describes the same broad dataset counts/source families for a sibling model, but it is not a substitute for Nano's exact run manifest, per-image provenance or permissions. Do not merge Small evidence into Nano's rights conclusion.

## Source C — Freebuff Terms of Service (current published version)

URL: https://freebuff.com/terms-of-service
Retrieved: 2026-12-24
Page states: last updated 2026-11-25; effective 2026-12-26. Since this evidence collection date is 2026-12-24, the page's stated effective date is still in the future.
Relevant provisions:
- Section "Content": connecting a GitHub repository to Freebuff Cloud authorizes Codebase Evaluation only of code/files/content in that connected repository; agent traces are excluded.
- Same section: the user retains submitted Content rights; as between user and company and to the extent permitted by applicable law, the user owns generated output.
- Same section: content submitted through a model/feature that collects data for AI training is subject to a separate sublicensable licence; the limited Codebase Evaluation partners may not use connected-repository content for AI training.
- "Accounts": the page states a minimum service age of 18.
Evidence limitation: this is the current published version, not evidence that it governed the eight Freebuff-attributed commits dated 2026-12-20. It cannot be applied retroactively without the prior version, account acceptance history and qualified review. No account identity or eligibility conclusion is made here.

## Source D — Freebuff Privacy Policy (current published version)

URL: https://freebuff.com/privacy-policy
Retrieved: 2026-12-24
Page states: last updated 2026-11-25; effective 2026-12-26.
Relevant provisions:
- Section "Limited Codebase Evaluation": connected GitHub repositories may be evaluated by automated analysis, human review and limited evaluation partners; partners must keep information confidential and may not use it for another purpose, share it more broadly or train AI models on it.
- Section "AI Training": certain models/features collect Prompt and Project Data for training; this is distinct from the limited Codebase Evaluation permission.
- Section "Retention": disconnecting GitHub or deleting a project does not by itself delete data already collected.
Evidence limitation: this current policy is not effective until 2026-12-26 and does not prove whether this particular repository was connected, when it was connected, which historical terms were accepted, or which model/features were used.

## Source E — Freebuff official public repository

URL: https://github.com/CodebuffAI/freebuff
Retrieved: 2026-12-24
Observed content: public project README describes Freebuff's product and its data-use distinctions, including restricted evaluation of connected Cloud repositories and separate AI-training data uses.
Evidence limitation: product documentation is not a user-specific account connection log, accepted-terms receipt, or rights-holder confirmation.

## Updated blocker implications

### LB-02 — Training data
Public-source evidence confirms that the publisher's public materials describe broad training-data counts and sources, and distinguish model redistribution licensing from underlying data attribution. However, the publicly surfaced Nano landing page currently presents v0.9-preview, while the project pins v0.10-preview s1-v5.1-nano. The Small v0.10 card is sibling-model evidence only. **LB-02 remains OPEN** pending exact Nano revision/run records, complete source-level rights evidence and independent review.

### LB-09 — Private eligibility review
The currently published Freebuff Terms page states an 18+ minimum but is effective 2026-12-26, after the commits under review and after this addendum's retrieval date. This does not establish historical applicability or any account holder's personal eligibility. **LB-09 remains OPEN** for a private, authorized review. No personal eligibility details belong in this public repository.

### LB-11 — Historical Freebuff Cloud connection
The current Terms and Privacy Policy explain what a Cloud repository connection authorizes under the new policy: limited Codebase Evaluation, not AI training by evaluation partners. But the policies are future-effective relative to this addendum, and no public source can prove that PornGuard AI was connected. **LB-11 remains OPEN** pending owner-held account export or provider confirmation and historical terms/acceptance records.

### LB-13 — Freebuff-authored commits and owner records
The current Terms contain an output-ownership clause, but the page is future-effective relative to the eight commits dated 2026-12-20. It is not proof of historical account terms, actual authorship, ownership, assignment, or commercial permission for those commits. **LB-13 remains OPEN** pending owner-held documents and authenticated rights-holder response, or independently implemented and verified clean-room replacement where appropriate.

## Evidence handling
- URLs above are public primary/product sources as identified; no account login, private account data, or private identity information was accessed.
- No email, support ticket, or external communication was sent.
- No terms were accepted and no eligibility check was attempted.
- No private account exports or contracts were fabricated.
- No legal flags or blocker statuses were changed.
- Retain the original snapshots/URLs and date retrieved; if the provider changes the pages, preserve an archived copy and verify the effective dates before relying on them.

## 6. GitHub primary commit records — eight Freebuff-attributed commits

Retrieved directly from GitHub's commit API on 2026-12-24. The API records both author and committer email as `dev@freebuff.com` for all eight commits. This is stronger evidence of the Git attribution than a local author string alone; it still does not identify the natural person operating the account or prove copyright ownership.

| Commit | GitHub author/committer email | UTC date | Files | Change summary |
|---|---|---|---:|---|
| [0ff40e1](https://github.com/khem73/PornGuard-AI/commit/0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23) | dev@freebuff.com | 2026-12-20 15:24:09 | 15 | Extension source, CSS, tests and Sprint 15 reports |
| [73a0ef6](https://github.com/khem73/PornGuard-AI/commit/73a0ef6cb66d180e7895eba29dc5aa19eede3d1d) | dev@freebuff.com | 2026-12-20 15:24:51 | 1 | Sprint 15 report SHA update only |
| [ad6225a](https://github.com/khem73/PornGuard-AI/commit/ad6225a976bc53a4212e66ed57885b3eb0505a87) | dev@freebuff.com | 2026-12-20 15:27:54 | 10 | Extension background/offscreen source, reliability test and Sprint 16 reports |
| [c3f337b](https://github.com/khem73/PornGuard-AI/commit/c3f337b622309ff516c0bf6e67e90d2adcd398d7) | dev@freebuff.com | 2026-12-20 15:29:56 | 9 | Sprint 17 security/privacy/supply-chain reports and test |
| [fd1956b](https://github.com/khem73/PornGuard-AI/commit/fd1956bf553bc37dce17b557af4f2e467f7e0583) | dev@freebuff.com | 2026-12-20 15:25:05 | 1 | Sprint 15 report SHA update only |
| [c13a3e7](https://github.com/khem73/PornGuard-AI/commit/c13a3e740cf89a66f7d5743b3e524c29a3bf93d7) | dev@freebuff.com | 2026-12-20 16:02:07 | 17 | AI orchestrator, capability/consensus modules, model benchmark and tests |
| [c46f0ef](https://github.com/khem73/PornGuard-AI/commit/c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85) | dev@freebuff.com | 2026-12-20 16:02:18 | 1 | Sprint 18 report SHA update only |
| [7676436](https://github.com/khem73/PornGuard-AI/commit/76764360d6692665f5b742b5e3a20ef249a61036) | dev@freebuff.com | 2026-12-20 16:11:13 | 8 | AI orchestrator/offscreen integration, background/policy modules and benchmark files |

The five substantive commits carry commit-message markers `Generated with Freebuff` and/or `Co-Authored-By: Freebuff <noreply@freebuff.com>`; the three SHA-update commits are report-only. This establishes tool/account attribution metadata and the scope of changed paths, not line-by-line authorship, human review, account control, assignment or legal title.

Primary API pattern: `https://api.github.com/repos/khem73/PornGuard-AI/commits/{full_sha}`. Browser-readable commit pages are linked in the table.

## 7. Historical Freebuff terms and Repository Contribution Terms — scope refinement

The repository's existing terms investigation records an archived Freebuff Terms version last updated 2026-10-13 and effective 2026-11-12, with archived URL:
https://web.archive.org/web/20261114061123/https://freebuff.com/terms-of-service

That investigation records the historical Content clause as saying the user owns output generated through the Service, including generated code, to the extent permitted by applicable law. It also records separate Repository Contribution Terms effective 2026-10-30: **if** a user connected a GitHub repository to Freebuff Cloud, the user granted Freebuff a nonexclusive licence to copy, prepare and license the contribution to partners for commercial AI training/evaluation, while the user retained ownership. The acceptance record was supposed to preserve the exact terms and repository snapshot.

Important limitation: the archived historical page could not be independently opened by the web retrieval tool in this pass. The historical clause and separate contribution terms are therefore recorded as **existing repository-research findings requiring source snapshot preservation**, not freshly re-authenticated in this addendum. The account-specific acceptance record and exact selected repository snapshot remain missing. The public current Terms page is not a substitute: it says effective 2026-12-26, after the historical commits and after this retrieval date.

This refinement means:
- A Freebuff Cloud connection, if proven, may establish a nonexclusive licence granted to Freebuff for the accepted repository snapshot; it does **not** by itself establish that Freebuff took ownership from the user.
- It still does not establish who controlled the account, whether the account holder was eligible to use the service, whether the eight commits were output created through that service, or whether the account holder had authority to submit the entire repository.
- The historical output-ownership clause may be relevant to generated code, but its application depends on the actual account, applicable terms, and enforceability. It is not a substitute for account records or qualified review.

## 8. Updated blocker-specific conclusion

### LB-02
The exact model weights are pinned and publisher permission for redistributing those weights is recorded. However, the publisher's model/data materials distinguish weight redistribution from underlying training-image rights. The exact Nano v0.10 run's complete source-level permissions and independent audit remain absent. **OPEN.**

### LB-09
The current Freebuff Terms state an 18+ service minimum and are effective 2026-12-26. The historical account/terms/eligibility record is not in the repository. This is a private eligibility matter; no identity or age data should be put in a public repository, and no eligibility workaround is appropriate. **OPEN.**

### LB-11
GitHub commit metadata confirms the eight commits were authored and committed under dev@freebuff.com, but that is not a Freebuff Cloud connection log. The historical Repository Contribution Terms apply only if the repository was connected and accepted under those terms. No account export, connection timestamp, accepted-terms receipt, or selected-snapshot record is present. **OPEN.**

### LB-13
GitHub primary commit records establish the exact account attribution and changed-file scope. The historical terms research provides a potentially relevant output-ownership clause and a separate conditional repository-contribution licence. However, no primary account acceptance record, natural-person identity/control evidence, contract/CLA/invoice, or authenticated rights-holder response is in the repository. The public current terms are future-effective relative to the commits. **OPEN.** The repository's previous statement that a Freebuff support request was sent and acknowledged is not corroborated by a support transcript currently stored in the legal-review directory; treat it as unverified until the actual thread is attached.

## 9. Evidence inventory and next primary records

| Blocker | Strongest evidence now indexed | Missing record that actually changes the status |
|---|---|---|
| LB-02 | Pinned model revision/hash; publisher's written weight-redistribution permission; manifest/CREDITS reconciliation | Exact Nano training-run source manifest, per-image/synthetic rights records, publisher clarification, independent audit and legal analysis |
| LB-09 | Public current Terms with stated effective date; repository's historical use window | Private account history and a private, authorized adult/qualified reviewer conclusion; no public identity details |
| LB-11 | Eight GitHub commit API records; historical Repository Contribution Terms research | Freebuff account export/provider record showing connected repo ID, dates, accepted terms and exact snapshot |
| LB-13 | Eight GitHub commit API records; historical output-ownership clause research; contributor register | Account identity/control and acceptance records; actual owner-held agreements/permissions; authenticated rights-holder response or valid independent clean-room replacement |

No emails were sent by this evidence-gathering pass. No private account records were accessed or added. No flags were changed.



## 10. Additional official external-source review (24 December 2026)

This section records public primary-source policy text reviewed during a further evidence pass. It is evidence of the published policy wording, not an account-specific acceptance record or legal opinion.

### GitHub Terms — possible inbound=outbound basis for LB-12

Official GitHub Terms of Service, effective 27 April 2026:
https://docs.github.com/en/site-policy/github-terms/github-terms-of-service

Section D.3 says the user owns their Content and is responsible for ensuring rights to post content they did not create. Section D.6 says that when Content is added to a repository containing a licence notice, the contributor licenses that Content under the same terms and agrees they have the right to license it; a separate agreement (including a CLA) supersedes that route. This wording is consistent with a potential same-repository AGPL licence route for the eight 2026-12-20 commit snapshots, provided the repository's AGPL notice was present at the relevant time and the contributor had authority to grant that licence.

The repository evidence already records root and extension AGPL-3.0 notices in all eight snapshots and in the parent of the earliest affected commit. This materially strengthens the evidence basis for LB-12. It does not establish the human identity/control behind dev@freebuff.com, whether another agreement superseded D.6, the exact scope of the contribution, or whether all AGPL distribution conditions are met. Therefore LB-12 remains conditional pending qualified review of D.6 applicability and the exact commit/licence history; no ownership assignment is inferred.

### AGPL corresponding-source obligations — LB-05/LB-06/LB-07

The SPDX-hosted full AGPL-3.0 text, Section 6, describes the permitted routes for conveying object-code forms, including providing corresponding source, a qualifying written offer, or equivalent access to source from the same designated place. Section 1 defines Corresponding Source to include source needed to generate, install, run and modify the object code, including scripts controlling those activities.
https://spdx.org/licenses/AGPL-3.0-or-later

This confirms the governing text to use for the technical checklist, but it does not decide which route applies to this browser-extension package, whether the current archive contains every required source/build input, or whether the actual public distribution arrangement is compliant. The exact archive/hash and package mapping remain engineering evidence; publication/offer and qualified sufficiency review remain outstanding. LB-05 and LB-06 therefore remain conditional. LB-07 remains conditional because presence/hash verification of component notices does not resolve combined-work interpretation.

### Store privacy and disclosure requirements — LB-17/LB-19

Official Chrome Web Store disclosure requirements require transparent disclosure of collection, use and sharing of user data and, where user data is handled, prominent pre-install disclosure and affirmative informed consent:
https://developer.chrome.com/docs/webstore/program-policies/disclosure-requirements

The official Chrome Web Store program policies additionally require an accurate, up-to-date privacy policy, disclosure of parties with whom data is shared, and use limited to the extension's disclosed single purpose:
https://developer.chrome.com/docs/webstore/program-policies/policies

Official Microsoft Edge Add-ons developer policies require clear disclosure of user-data handling, a comprehensive privacy policy, explicit prior consent where applicable, and secure transmission:
https://learn.microsoft.com/legal/microsoft-edge/extensions/developer-policies

These sources support the existing checklist for LB-17 and LB-19. They do not validate the candidate's actual final public privacy URL, operator/contact details, live-host behavior, retention promises, or store-submission declarations. The existing exact-package browser tests remain engineering evidence only. LB-17 and LB-19 remain conditional pending the candidate-specific facts and review already listed in the controlling register.

### Corporate registry source — LB-08

Delaware Division of Corporations states that its entity search can return entity name, file number, formation date, registered agent and address:
https://icis.corp.delaware.gov/ecorp/EntitySearch/NameSearch.aspx

No verified registry extract establishing that Codebuff, Inc. and Freebuff, Inc. are the same legal entity was obtained in this pass. Product lineage and a third-party company profile are not substitutes for registry filings. LB-08 remains conditional.

### Status and scope

No status was changed by this external-source pass. No private account records were accessed, no provider or rights-holder message was sent, no legal opinion was obtained, and no public distribution was authorized. The cited official sources strengthen the evidence record for LB-05/06/07/08/12/17/19 but do not, by themselves, satisfy the missing account-specific, operational, or qualified-review conditions.

---

## 11. Fresh official NotSoSafety v0.10 publisher evidence (24 December 2026)

The current official Nano model card is now surfaced as **v0.10-preview**, training run **s1-v5.1-nano**, and declares 514,070 images (248,517 synthetic/rendered and 265,553 real). It lists the real-source dataset names and states that copyrighted e621/Danbooru art and fair-use research frames are not redistributed. This supersedes the earlier observation that the only publicly surfaced Nano card was v0.9-preview.

The official labels-only dataset page reports 514k rows and a per-record schema with SHA-256, source, subset, source ID, source URL, licence, author, synthetic flag, generator, label origin, teacher, prompt version, dataset version and source run. This suggests that a complete provenance inventory may exist outside the model's packaged CREDITS archive. The public viewer's visible sample records are not a substitute for obtaining and validating the complete immutable revision.

The publisher's synthetic-data release metadata separately reports 366,375 total rows and 244,713 rows included in the s1-v5.1 training split, compared with the Nano card's 248,517 synthetic-image count. The 3,804-record difference is unexplained. The generator table references Apache-2.0, CreativeML OpenRAIL++-M and undeclared SDXL fine-tune notices. The gated synthetic dataset content was not accessed or downloaded; only its public metadata card was reviewed.

Sources:
- Nano v0.10-preview model card: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- Labels-only metadata dataset: https://huggingface.co/datasets/NotSoCompany/notsosafety-dataset-vision-images-labels
- Publisher's synthetic dataset public metadata card: publisher's gated synthetic-data dataset card (metadata only; no content accessed or downloaded).

### Impact on blocker disposition

This materially improves the public evidence inventory for LB-02 and provides a concrete route for requesting the exact run's source-level records. It does **not** establish that each upstream licence was valid for the publisher's use, that the 3,804-record discrepancy is resolved, that every synthetic generator was properly licensed, or that the model weights are free of share-alike or other downstream obligations. LB-02 remains a partial evidence-work pass; training-data clearance remains false. No publisher message was sent and no legal flag was changed.
