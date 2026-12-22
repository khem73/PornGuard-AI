# Contributor and Contractor Rights Report

Date: 22 December 2026
Sprint: 37
Status: PENDING. No ownership clearance claimed.

## 1. Git history summary

- Total commits on current branch: 229+ (HEAD 13df8f4 adds Sprint 36; earlier register cited 229 at 44ab97c).
- First commit: 8e3b93315b2acc835de25b8ab791b7709a610150 (2026-12-15), "v0.13.0 reconstructed baseline: extension from release ZIP".
- Latest commit: 13df8f4167fcba010b968114efe3e70ea9270834 (2026-12-22).
- Git authors found: khem73 <[REDACTED — owner email on file]> (217+ commits), Freebuff <dev@freebuff.com> (8 commits).
- AI co-author trailers: 75 unique AI-marked commits (Codebuff, Freebuff, Buffy).

## 2. Contributors

| Identity | Email | Role | Evidence | Status |
|---|---|---|---|---|
| khem73 | [REDACTED — owner email on file] | Repository owner / developer | Git commit author (217+ commits) | Unverified ownership scope |
| Freebuff (dev account) | dev@freebuff.com | Commit author (8 commits, Sprints 15-19) | Git commit author and committer | Unverified identity and ownership scope |
| Codebuff | noreply@codebuff.com | AI coding assistant co-author | Git commit trailer (33 commits) | No ownership claim |
| Freebuff | noreply@freebuff.com | AI coding assistant co-author | Git commit trailer (41 commits) | No ownership claim |
| Buffy | buffy@freebuff.ai | AI coding assistant co-author | Git commit trailer (1 commit) | No ownership claim |

## 3. The eight Freebuff-authored commits (verified)

All eight were authored and committed by `Freebuff <dev@freebuff.com>` on 2026-12-20. Author and committer identity verified via `git log`. The identity behind this account is NOT VERIFIED.

| # | SHA | Date (ISO) | Subject | Changed files (summary) |
|---|---|---|---|---|
| 1 | 0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23 | 2026-12-20 20:54:09 +0530 | Sprint 15: end-to-end context moderation integration | 15 files (extension/* + tools/* + reports) |
| 2 | 73a0ef6cb66d180e7895eba29dc5aa19eede3d1d | 2026-12-20 20:54:27 +0530 | Update final SHA in Sprint 15 report | 1 file |
| 3 | 76764360d6692665f5b742b5e3a20ef249a61036 | 2026-12-20 21:41:13 +0530 | Sprint 19: integrate AI orchestrator into offscreen runtime | 9 files (extension/* + tools/*) |
| 4 | ad6225a976bc53a4212e66ed57885b3eb0505a87 | 2026-12-20 20:57:54 +0530 | Sprint 16: reliability, video pipeline and performance qualification | 10 files |
| 5 | c13a3e740cf89a66f7d5743b3e524c29a3bf93d7 | 2026-12-20 21:32:07 +0530 | Sprint 18: AI capability lab, model bake-off and contextual inference engine | 18 files |
| 6 | c3f337b622309ff516c0bf6e67e90d2adcd398d7 | 2026-12-20 20:59:56 +0530 | Sprint 17: security, privacy, supply-chain and production readiness | 10 files |
| 7 | c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85 | 2026-12-20 21:32:18 +0530 | Update Sprint 18 final SHA | 1 file |
| 8 | fd1956bf553bc37dce17b557af4f2e467f7e0583 | 2026-12-20 20:55:05 +0530 | Final SHA update | 1 file |

Total changed-file entries across the eight commits: 62 (per AI_TOOL_TERMS_AND_CODE_PROVENANCE.md Section 5.8). The affected code areas include extension/background.js, extension/offscreen.js, extension/content.js, extension/moderation_policy.js, extension/policy.js, extension/settings.js, extension/temporal_moderation.js, extension/ai_orchestrator.js, extension/model_capabilities.js, extension/model_consensus.js, and tools/*.

## 4. Agreements located in repository

- No contributor license agreements found. EVIDENCE FOUND (absence).
- No contractor agreements found. EVIDENCE FOUND (absence).
- No invoices or delivery records found. EVIDENCE FOUND (absence).
- No written permissions found. EVIDENCE FOUND (absence).

Absence of evidence is not proof of absence; these may exist outside the repository.

## 5. Missing ownership documentation

- Signed contributor/contractor agreements for any non-owner contributor. ACTION REQUIRED.
- Delivery records or invoices for contractor work. ACTION REQUIRED.
- Written permission for AI-assisted generated code. ACTION REQUIRED.
- Ownership scope confirmation by project owner's parent/guardian (owner described as a minor). ACTION REQUIRED.
- Identity and authorization behind Freebuff <dev@freebuff.com>. ACTION REQUIRED.

## 6. Private documents to request from the owner

- Contractor agreements and invoices.
- Contributor license agreements (if any).
- Written permission or policy for AI-assisted code.
- Asset creation records (icons, logos).
- Parent/guardian ownership confirmation.
- Freebuff account export and usage history.
- Code provenance records for AI-assisted blocks.

## 7. Commit attribution versus authorship and ownership

Commit attribution records who made the commit and which tool co-authored it. It is not the same as actual authorship of the code, and it is not the same as legal copyright ownership. A co-author trailer is a metadata claim by the committing tool. It does not identify which lines were generated, nor who reviewed or accepted them. Neither establishes copyright ownership under applicable law.

The reconstructed baseline commit (8e3b93315b2acc835de25b8ab791b7709a610150) reconstructs a prior state from a release ZIP. It does not prove the identity of the original author of every file in that baseline.

## 8. Clean-room replacement plan (if rights cannot be documented)

If rights for the Freebuff-authored code cannot be documented, a clean-room replacement plan should be prepared. This plan does not rewrite history or disguise origin.

1. Identify the specific files and functions contributed in the eight commits (extension/background.js, extension/offscreen.js, extension/ai_orchestrator.js, extension/model_capabilities.js, extension/model_consensus.js, extension/moderation_policy.js, extension/policy.js, extension/temporal_moderation.js, extension/content.js, extension/settings.js, tools/*).
2. Have a developer who has not seen the Freebuff-authored code rewrite those modules from a written specification derived from the project's own requirements and tests.
3. Preserve the original history and attribution; do not rewrite commits.
4. Re-run the full test suite against the rewritten modules.
5. Record the replacement in a provenance document.

Status: PLAN PREPARED. Not executed. No code changed.

## 9. Clarification request to Freebuff, Inc.

See FREEBUFF_CONTRIBUTION_CLARIFICATION_REQUEST.md. Questions:

1. Who controlled the dev@freebuff.com account?
2. Were these contributions authored by employees, contractors, or an AI coding agent?
3. What agreement or licence governs these specific contributions?
4. Does the project have permission to use, modify, and commercially distribute the contributed code?
5. Is there an existing written assignment or permission that can be provided?

No assumption is made about ownership in either direction. The request is a draft; it must not be sent without owner/guardian authorization.

Legal flags unchanged. No ownership declarations changed.