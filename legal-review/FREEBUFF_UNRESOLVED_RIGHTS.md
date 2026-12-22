# Freebuff Unresolved Rights List

Date: 22 December 2026
Project: PornGuard AI
Status: Evidence preparation only. Not legal advice. No ownership clearance claimed.

## 1. Summary

Path A is incomplete. The following rights remain unresolved. No rights are cleared. public_distribution_authorized remains false.

## 2. Unresolved rights (status per challenge requirement)

| # | Requirement | Status | Evidence / note |
|---|---|---|---|
| 1 | Legal entity operating Freebuff identified | NOT PROVEN | No corporate records available to Freebuff's agent |
| 2 | Relationship between Freebuff and Codebuff established | NOT PROVEN | Names appear in trailers; no entity link evidence |
| 3 | Authorised person identified with documentary authority | NOT PROVEN | None identified |
| 4 | Repository connected to Freebuff Cloud established | NOT PROVEN | No cloud account records available |
| 5 | Account and repository involved, with connection dates | NOT PROVEN | Only git author string available |
| 6 | Exact applicable Terms of Service version | NOT PROVEN | Text not available |
| 7 | Exact applicable Repository Contribution Terms version | NOT PROVEN | Text not available |
| 8 | Evidence of acceptance of terms | NOT PROVEN | None available |
| 9 | Evidence of repository connection | NOT PROVEN | None available |
| 10 | Whether repository contribution or partner-use terms applied | NOT PROVEN | None available |
| 11 | What the output-ownership clause covers | NOT PROVEN | Clause text not available |
| 12 | Licence to use, copy, modify, sublicense, share contributions | NOT PROVEN | No licence document available |
| 13 | Rights for AI training or evaluation, including partner sharing | NOT PROVEN | No terms available |
| 14 | Distinction between Freebuff-generated output and third-party material | NOT PROVEN | No third-party inventory performed |
| 15 | Rights Freebuff cannot itself grant | NOT IDENTIFIED | Requires legal review |
| 16 | Commit-to-file mapping for eight commits | PROVEN | FREEBUFF_EIGHT_COMMIT_PROVENANCE.csv |
| 17 | Commit subjects and dates | PROVEN | Git objects |
| 18 | Git author/committer identity strings | PROVEN | Git objects (identity not verified beyond string) |
| 19 | Absence of CLAs, contracts, invoices in repository | PROVEN | Repository search |
| 20 | Third-party code, copied material, dependencies, assets in commits | NOT PROVEN | No inventory performed |
| 21 | Whether contributions used material under separate licence restrictions | NOT PROVEN | No inventory performed |
| 22 | Formal written confirmation signed by authorised person | NOT SUPPLIED | Buffy is not authorised to sign |
| 23 | Human review evidence for commits | NOT PROVEN | Recorded as NOT RECORDED in prior audit |
| 24 | Contributor identities beyond git author strings | NOT PROVEN | No CLAs, no invoices, no records |

## 3. Affected functionality (from commit provenance)

The eight commits affect these extension capabilities:

- Context moderation integration (background.js, content.js, moderation_policy.js, policy.js, settings.js, temporal_moderation.js).
- AI orchestrator integration into offscreen runtime (ai_orchestrator.js, background.js, model_capabilities.js, moderation_policy.js, offscreen.js, policy.js).
- Reliability, video pipeline and performance qualification (background.js, offscreen.js).
- AI capability lab, model bake-off and contextual inference engine (ai_orchestrator.js, model_capabilities.js, model_consensus.js, moderation_policy.js, temporal_moderation.js).
- Security, privacy, supply-chain and production readiness documentation and one test file.

## 4. Conclusion

Path A cannot be completed by Freebuff's agent. The items marked NOT PROVEN require documentary evidence from Freebuff/Codebuff that is not available to Buffy. The project owner must either obtain that evidence or proceed with Path B (clean-room replacement). Until then, public_distribution_authorized remains false.