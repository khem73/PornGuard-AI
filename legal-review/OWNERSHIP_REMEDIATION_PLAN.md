# Ownership Remediation Plan

Date: 22 December 2026
Sprint: 39
Status: PLAN PREPARED. Not executed. No code changed. No history rewritten.

## 1. Purpose

This plan describes remediation options for contributions whose rights remain unresolved. It does not delete historical contributions or rewrite attribution. It prepares options for the owner and qualified reviewer.

## 2. Unresolved contributions identified

| Item | Area | Status | Remediation options |
|---|---|---|---|
| Eight Freebuff-authored commits (dev@freebuff.com) | extension/*, tools/* | Rights UNRESOLVED | Obtain documented permission; obtain assignment; independent review; clean-room replacement; exclude from build |
| 75 AI-marked commits (Codebuff/Freebuff/Buffy trailers) | extension/*, tools/*, reports | Rights UNRESOLVED (tool terms) | Match tool terms to commit dates; obtain permission where needed; clean-room replacement for disputed modules |
| ChatGPT-assisted code (owner-reported, unverified) | Unknown files | Rights UNRESOLVED | Obtain account records; review Codex warning; clean-room replacement if needed |
| Reconstructed baseline (8e3b933) | All baseline files | Provenance UNKNOWN | Identify and review unmodified baseline files; clean-room replacement for the whole extension if needed |
| Visual assets (8 icons/logos) | extension/icons/*, assets/* | Provenance OWNER-REPORTED, UNVERIFIED | Obtain creation records; replace assets with independently created or licensed ones; remove unverified assets |

## 3. Remediation options (in priority order)

### Option 1 — Obtain documented permission (preferred)

- Send the clarification requests (FREEBUFF_CLARIFICATION_EMAIL.md, PUBLISHER_CLARIFICATION_EMAIL.md) with owner authorization.
- Request written assignment or licence from Freebuff, Inc. for the eight commits.
- Request written confirmation of ChatGPT usage and account records from the owner.
- Record responses verbatim with source and date.
- Update the machine-readable registers and legal flags only with documented evidence.

### Option 2 — Obtain an appropriate rights assignment

- If permission is granted, obtain a written assignment or licence covering modification and commercial distribution.
- Store the document privately (not in the repository unless the owner approves publication).
- Record the document's existence and scope in the ownership register.

### Option 3 — Independently review the historical contribution

- Have a qualified reviewer assess whether the tool terms (Freebuff/Codebuff/ChatGPT) confer usable rights for the AI-assisted portions.
- Match applicable terms versions to commit dates.
- Record the review outcome per module.

### Option 4 — Clean-room replacement (where rights cannot be documented)

Affected modules (candidates only; no replacement performed):

- extension/background.js
- extension/offscreen.js
- extension/content.js
- extension/moderation_policy.js
- extension/policy.js
- extension/settings.js
- extension/temporal_moderation.js
- extension/ai_orchestrator.js
- extension/model_capabilities.js
- extension/model_consensus.js
- tools/* (test and build scripts authored in the eight commits)

Clean-room process:

1. Identify the specific functions contributed in the disputed commits (from FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md).
2. Have a developer who has not seen the disputed source code rewrite those modules from a written specification derived from the project's own requirements and tests.
3. The replacement must not reproduce disputed source code, variable names, or structure.
4. Preserve the original history and attribution; do not rewrite commits.
5. Re-run the full test suite against the rewritten modules.
6. Record the replacement in a provenance document.
7. Keep the original commits in history (they remain as evidence).

### Option 5 — Exclude the affected contribution from a future distribution build

- Build a distribution variant that omits the disputed modules, if technically feasible.
- This is a last resort and may break functionality.
- Record which modules were excluded and why.

## 4. Asset remediation

For the eight visual assets (icons and logos):

- Obtain creation records (prompts, tool, dates) from the owner.
- If records cannot be obtained, replace the assets with independently created or licensed artwork.
- Verify replacement assets do not resemble third-party trademarks or likenesses.
- Record the replacement in the asset register.

## 5. What this plan does not do

- It does not delete or modify any commit.
- It does not rewrite Git history.
- It does not remove attribution.
- It does not change the root licence.
- It does not change legal approval flags.
- It does not publish any package.

## 6. Owner actions required

- [ ] Authorize sending FREEBUFF_CLARIFICATION_EMAIL.md.
- [ ] Authorize sending PUBLISHER_CLARIFICATION_EMAIL.md (Sprint 38).
- [ ] Provide Freebuff account export and usage history.
- [ ] Provide ChatGPT account export and usage history (plan, dates, training opt-out, image generation).
- [ ] Provide asset creation records.
- [ ] Confirm owner age and legal capacity (confidentially, with parent/guardian and qualified reviewer).
- [ ] Authorize engaging an independent legal reviewer.
- [ ] Decide whether to start a clean-room replacement workstream if rights cannot be documented.

## 7. Conclusion

No remediation is executed by this plan. The options are prepared for owner and reviewer decision. Legal flags unchanged. Public distribution remains NO-GO.
