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
