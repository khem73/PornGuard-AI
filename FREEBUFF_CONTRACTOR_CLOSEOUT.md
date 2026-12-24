# Freebuff contractor closeout — LB-12

**Date:** 24 December 2026  
**Repository:** `khem73/PornGuard-AI`  
**Branch:** `work/freebuff-exit-closeout-20261224`  
**Status:** Contractor workstream stopped; ownership blocker remains OPEN.

## 1. Contractor's final position

Freebuff's final response states:

- It has no signed ownership assignment or written permission from the actual rights holder and cannot create one.
- It has inspected the disputed implementation and therefore cannot truthfully claim to be an independent clean-room developer.
- It will stop work.
- It says the disputed modules should remain excluded until a genuinely independent developer completes a clean-room replacement.

This is a refusal/inability to complete either assigned outcome. It is **not** ownership clearance, a replacement implementation, or proof that the candidate package has excluded the disputed modules.

## 2. Repository facts independently checked

The handover audit identifies eight Freebuff-authored commits and eleven affected integration files.

The tested AI candidate source commit is `4fd1ed0eb95c812b0c3b3c8c10d2c5d56d8ac232`. Its Git tree contains all eleven disputed paths:

- `extension/ai_orchestrator.js`
- `extension/background.js`
- `extension/model_capabilities.js`
- `extension/moderation_policy.js`
- `extension/offscreen.js`
- `extension/policy.js`
- `extension/model_consensus.js`
- `extension/temporal_moderation.js`
- `extension/content.js`
- `extension/settings.js`
- `extension/content.css`

The candidate builder copies the extension directory into the corresponding-source archive. The ZIP writer recursively collects extension files, excluding only hidden files, source maps, partial files, `node_modules`, and `__pycache__`. The disputed JavaScript/CSS files do not match those exclusions.

Therefore, the existing 0.16.0 AI review candidate must **not** be described as having the disputed modules excluded or as a clean-room replacement. The candidate's prior Chrome/Edge test results remain technical evidence only; they do not resolve ownership.

## 3. Decision

- Accept the handover document as an inventory/transition record only.
- Stop assigning Freebuff further work on the disputed AI integration.
- Do not ask Freebuff to certify itself as an independent clean-room implementer.
- Do not merge disputed contributions into a public release branch or publish the current candidate.
- Preserve all commit history, handover records, candidate artifacts, and hashes.
- Keep LB-12 **OPEN — INDEPENDENT CLEAN-ROOM REPLACEMENT REQUIRED**.

This record makes no finding of fraud, intentional misconduct, breach, or legal ownership. Any payment, formal termination, access removal, or other contractual consequence must be handled by the responsible contract owner under the actual agreement.

## 4. Required next route

1. **First obtain a focused qualified review of GitHub ToS D.6.** The eight Freebuff commits are dated 20 December 2026, after the current Terms' 27 April 2026 effective date; the parent of the earliest affected commit already contains root and extension AGPL-3.0 licence files. D.6 may provide the contributor licence without a separate signed assignment. See `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`.
2. The reviewer must verify the relevant GitHub account/user identity and authority, D.6 applicability, absence of a superseding contractor/CLA/platform agreement, the scope of the licence, and compliance with AGPL-3.0 distribution and source conditions.
3. If D.6 is confirmed, document the exact permission basis and satisfy all required AGPL notices/corresponding-source conditions. This may resolve the Freebuff code-distribution issue without clean-room replacement.
4. If D.6 is not confirmed, obtain sufficient rights evidence from the actual rights holder or commission a genuinely independent clean-room developer/team. That team must not receive or inspect the disputed source, commit diffs, or implementation-derived handover materials.
5. For any clean-room path, provide only independently authored product requirements, observable user-facing behavior, and independently defined acceptance criteria. Keep disputed source quarantined from the independent team.
6. Require the independent team to document its environment, source origins, dependencies, and implementation process; run the full regression suite and exact-package Chrome/Edge acceptance; and obtain independent review before changing LB-12.
7. Do not treat a verbal promise, Git authorship, or this memo alone as a final legal conclusion.

## 5. Release flags

No release flag is changed by this closeout:

- `public_distribution_authorized=false`
- `training_data_cleared=false`
- `ai_accuracy_established=false`

This branch contains documentation updates only. It does not remove disputed modules, rebuild the candidate, merge into a release branch, submit to a store, or authorize public distribution.


## 6. Potential GitHub ToS D.6 licence basis

A subsequent review identified GitHub ToS Section D.6 as a possible licence route for the Freebuff contributions. The terms effective 27 April 2026 provide that content added to a repository containing a licence notice is licensed under the same terms unless a separate agreement supersedes. All eight audited Freebuff commits were added on 20 December 2026, and the parent of the first affected commit already contains root and extension AGPL-3.0 notices. This is a potential licence basis subject to qualified review, not an ownership assignment or a clearance by itself. It may allow resolution of LB-12 without clean-room replacement if account identity/authority, applicability, absence of superseding agreement, and AGPL compliance are confirmed. See `legal-review/FREEBUFF_GITHUB_TOS_D6_LICENSE_EVIDENCE.md`.
