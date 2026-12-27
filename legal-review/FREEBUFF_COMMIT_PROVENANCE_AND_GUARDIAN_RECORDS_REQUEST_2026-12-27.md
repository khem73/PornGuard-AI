# Freebuff commit provenance and guardian-led records request

**Prepared:** 27 December 2026  
**Repository:** `khem73/PornGuard-AI`  
**Purpose:** identify the exact AI-assisted commit set and specify the factual records needed from Freebuff.  
**Status:** evidence preparation only. No account access, provider data export, legal opinion, assignment, or clearance is claimed.

## 1. Verified Git commit attribution

The following eight commits were fetched from the GitHub repository. GitHub's commit metadata identifies **Freebuff** as both author and committer on each commit. Five commit messages also include the text “Generated with Freebuff” and a `Co-Authored-By: Freebuff <noreply@freebuff.com>` line.

| Short SHA | Full SHA | Commit title | Files of relevance |
|---|---|---|---|
| `0ff40e1` | `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23` | Sprint 15: end-to-end context moderation integration | `extension/background.js`, `content.css`, `content.js`, `moderation_policy.js`, `policy.js`, `settings.js`, `temporal_moderation.js`, related tests/reports |
| `73a0ef6` | `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d` | Update final SHA in Sprint 15 report | `SPRINT15_END_TO_END_MODERATION_REPORT.md` |
| `7676436` | `76764360d6692665f5b742b5e3a20ef249a61036` | Sprint 19: integrate AI orchestrator into offscreen runtime | `extension/ai_orchestrator.js`, `background.js`, `model_capabilities.js`, `moderation_policy.js`, `offscreen.js`, `policy.js`, benchmark files |
| `ad6225a` | `ad6225a976bc53a4212e66ed57885b3eb0505a87` | Sprint 16: reliability, video pipeline and performance qualification | `extension/background.js`, `offscreen.js`, reliability tests and reports |
| `c13a3e7` | `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7` | Sprint 18: AI capability lab, model bake-off and contextual inference engine | `extension/ai_orchestrator.js`, `model_capabilities.js`, `model_consensus.js`, `moderation_policy.js`, `temporal_moderation.js`, training/benchmark/test files |
| `c3f337b` | `c3f337b622309ff516c0bf6e67e90d2adcd398d7` | Sprint 17: security, privacy, supply-chain and production readiness | Security, privacy, AGPL, dependency and release-readiness reports/tests |
| `c46f0ef` | `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85` | Update Sprint 18 final SHA | `SPRINT18_HANDOVER.md` |
| `fd1956b` | `fd1956bf553bc37dce17b557af4f2e467f7e0583` | Final SHA update | `SPRINT15_END_TO_END_MODERATION_REPORT.md` |

Commit references:
- https://github.com/khem73/PornGuard-AI/commit/0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23
- https://github.com/khem73/PornGuard-AI/commit/73a0ef6cb66d180e7895eba29dc5aa19eede3d1d
- https://github.com/khem73/PornGuard-AI/commit/76764360d6692665f5b742b5e3a20ef249a61036
- https://github.com/khem73/PornGuard-AI/commit/ad6225a976bc53a4212e66ed57885b3eb0505a87
- https://github.com/khem73/PornGuard-AI/commit/c13a3e740cf89a66f7d5743b3e524c29a3bf93d7
- https://github.com/khem73/PornGuard-AI/commit/c3f337b622309ff516c0bf6e67e90d2adcd398d7
- https://github.com/khem73/PornGuard-AI/commit/c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85
- https://github.com/khem73/PornGuard-AI/commit/fd1956bf553bc37dce17b557af4f2e467f7e0583

## 2. What Git evidence proves—and does not prove

It proves that the Git objects attribute these commits to the Freebuff service identity and, for five commits, that the commit message labels the work as generated/co-authored with Freebuff.

It does **not** independently prove:
- which Freebuff account, workspace or person initiated the generation;
- whether the commit came from Freebuff Cloud, a connected GitHub repository, a local client, or a manually applied patch;
- which prompts, files, model providers or feature settings were involved;
- whether any Prompt and Project Data was routed through a feature that collected data for AI training;
- whether there was a separate agreement, assignment, CLA or other project-specific contract;
- that every line in the commit is protectable output authored by the service or that all third-party components are clear.

Freebuff must match these commit IDs and relevant project paths to its own account, workspace and service records.

## 3. Distinguish the two data paths

The current Terms/Privacy Policy (effective 26 December 2026) describe two distinct paths:

1. **Limited Codebase Evaluation:** a connected GitHub repository may be reviewed for technical/commercial value. The current Privacy Policy says the connected repository's code/files are restricted to that evaluation, evaluation partners cannot train models on it, and agent traces are not eligible for this evaluation.
2. **AI-training models/features:** some models/features collect Prompt and Project Data, including agent traces, for training; the policy says such submitted data may be used by Freebuff and model providers and may be shared, licensed or sold for AI training/research/commercial purposes.

The Terms/Privacy Policy also state that disconnecting GitHub, removing repository access, or deleting a project does not by itself delete data already collected; the Privacy Policy describes access/deletion requests and exceptions for retained training/de-identified/third-party-shared data.

The provider must confirm which path applied to each relevant session and commit. Do not assume that a connected-repository statement answers the separate model-feature question. Do not assume that a model-training feature was used without evidence.

Official current policies:
- Terms: https://freebuff.com/terms-of-service
- Privacy Policy: https://freebuff.com/privacy-policy

These are the current public versions, effective 26 December 2026. They do not prove the exact versions or feature notices accepted at earlier dates.

## 4. Required provider records

A parent/guardian should coordinate the request directly with Freebuff from an adult-controlled contact method, following the provider's verification process. This is a request about historical records and appropriate privacy handling, not a request to restore or continue access to the Service.

Ask Freebuff to provide, for the eight commit SHAs above:

1. **Terms and notice history**
   - Archived Terms, Privacy Policy, and any additional feature/model terms in force on each relevant date.
   - Account-specific version/acceptance events, with timestamps and the relevant notice shown before each feature/session.
   - Confirm whether any earlier terms differed on output ownership, repository evaluation, AI-training, sublicensing, or retention.

2. **Account/workspace and repository connection facts**
   - Whether `khem73/PornGuard-AI` was connected to Freebuff Cloud or any workspace.
   - Connection/disconnection timestamps, workspace/project identifiers, connection method and permission scope.
   - Which repository paths/commits were made available for Codebase Evaluation and whether any evaluation occurred.
   - Whether raw source, derived evaluations or other results were retained, and what categories of human/partner access were permitted.

3. **Session and model-feature history**
   - Session/trace identifiers and timestamps corresponding to the eight commits, with the relevant project path and commit SHA where available.
   - Product, feature, model and provider identifiers used for each session.
   - Whether each model/feature was designated as collecting data for AI training at that time; the precise notice and user's recorded selection/acceptance, if any.
   - Whether prompts, agent traces, file excerpts or project context from those sessions were sent to model providers, used for training/evaluation, or disclosed to third parties.
   - The names/categories of recipients, transfer dates, and any opt-out or retention controls that applied.
   - Prefer metadata and a minimal redacted record first; do not disclose unrelated content or secrets.

4. **Rights and contributor records**
   - Whether any separate agreement, contributor agreement, copyright assignment, CLA, work-for-hire arrangement or other written contract exists concerning these eight commits or the project.
   - If one exists, provide its version, parties, effective date, scope and a copy through a secure channel.
   - If none exists, ask an authorized company representative (not only an automated bot) to confirm that no such record was found after a reasonable records search.
   - Confirm whether Freebuff asserts any rights in these specific outputs beyond the rights stated in the applicable Terms.

5. **Company and legal contact**
   - Full legal name and the registered/legal-mail address or registered agent address for Freebuff, Inc.
   - Appropriate legal/privacy contact for formal records requests.
   - Clarify whether any predecessor, affiliate or other entity operated the service during the relevant historic period.

6. **Minor-data and privacy process**
   - Current Privacy Policy says the Service is not intended for under-18s and asks people who believe a minor provided personal information to contact Freebuff so appropriate steps can be taken to delete it.
   - Explain the parent/guardian-authorized process for handling a historical account/data request.
   - Explain what information is needed to verify authority; do not require passwords, API tokens or credentials by email.
   - Explain available access/copy/correction/restriction/deletion steps, any records that cannot be deleted, the legal basis/retention period for each exception, and whether data was already de-identified, incorporated into a model or disclosed to third parties.
   - A parent/guardian should decide how to balance any records request with the provider's under-18 privacy process.

## 5. Privacy and handling limits

- No account credentials, access tokens, API keys, government-ID images, birth dates or private identifiers should be added to this public repository or an ordinary email.
- Do not use another person's account or identity to access the Service.
- Do not attempt to reconnect the repository or enter the Service to obtain the records.
- The request should be made by a parent/guardian using a provider-approved verification process. Keep the conversation limited to records/privacy handling; do not seek further use of the Service.
- Because the current policy says some data may remain after deletion, the provider should explain the precise treatment rather than promising that a generic account deletion clears all training or third-party copies.

## 6. Current evidence disposition

- Git attribution for the eight commits: verified from GitHub metadata.
- Output-ownership clause: positive contractual evidence reported by the support bot and present in current Terms, subject to applicable law and historical version/assent.
- Actual Cloud repository connection: unknown.
- AI-training-feature use for relevant sessions: unknown.
- Exact historical notices/Terms: not produced.
- Separate project-specific agreement: support says still under review.
- Registered legal-mail address: not produced.
- Parent/guardian-led account/privacy review: not yet completed.

Keep the relevant Freebuff blockers conditional/open. This file is not a rights assignment or a legal opinion. Do not change `public_distribution_authorized` on the strength of Git attribution alone.
