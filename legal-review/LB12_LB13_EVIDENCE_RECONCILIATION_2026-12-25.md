# LB-12 / LB-13 Evidence Reconciliation

Date: 25 December 2026
Repository: khem73/PornGuard-AI
Branch: remediation/lb13-provenance-and-replacement-20261225

Status: HISTORICAL INVENTORY RECONCILED; CONTRIBUTOR RIGHTS NOT CLEARED; PUBLIC DISTRIBUTION NOT AUTHORIZED.

## Purpose and evidentiary standard

This report consolidates repository records and relevant project-conversation history. It distinguishes:
- REPOSITORY-VERIFIED: supported by Git metadata or a tracked project artifact.
- OWNER-REPORTED: stated in project conversations, but not independently authenticated.
- NOT ESTABLISHED: evidence is absent or insufficient.
- LEGAL DETERMINATION REQUIRED: requires the actual rights holder or a qualified reviewer.

Conversation history is contemporaneous project context, not an independent witness statement, account log, contract, rights assignment, or legal opinion. The assistant's participation in planning and drafting does not establish ownership or verify the user's account history.

## 1. Historical contributor inventory

The repository's dated audit artifacts identify eight commits with author and committer `Freebuff <dev@freebuff.com>`, all dated 20 December 2026. The full SHAs and commit-by-commit summaries are recorded in `legal-review/FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md`.

The eight commits contain 62 changed-file entries:
- Four commits include substantive extension source changes.
- Three are documentation/SHA-update-only commits.
- One is documentation and test work, without substantive extension source changes.
- Source scope includes `background.js`, `content.js`, `moderation_policy.js`, `policy.js`, `settings.js`, `temporal_moderation.js`, `ai_orchestrator.js`, `model_capabilities.js`, `model_consensus.js`, and `offscreen.js`.
- Test/build and documentation paths are enumerated in the eight-commit report.
- Later commits modified several affected source files. The report records per-file subsequent-touch counts. Git metadata does not identify the exact surviving lines attributable to each contributor.

The identity and authorization of the account behind `dev@freebuff.com` are NOT ESTABLISHED. The Git author field is evidence of commit attribution, not proof of the human or legal entity controlling the account.

## 2. AI-tool markers and project history

The repository's `ai_marked_commits.json`, `AI_GENERATED_CODE_PROVENANCE_REGISTER.json`, and `AI_TOOL_TERMS_FINAL_REPORT.md` record AI tool acknowledgement markers. The counts vary by snapshot:
- 75 unique AI-marked commits in the 229-commit / 22 December snapshot.
- A later closure-phase reconciliation records 84 unique AI-marked commits at its stated 23 December starting HEAD of 372 commits.
These are snapshot-specific counts and must not be combined or represented as a single current-HEAD count.

Markers identify tool acknowledgements in commit metadata. They do not map individual lines to a tool, prove human review, or establish copyright ownership. ChatGPT assistance is owner-reported in project records; the inspected Git commit subjects contain no ChatGPT/OpenAI marker.

## 3. Tool terms and related evidence already collected

`legal-review/AI_TOOL_TERMS_AND_CODE_PROVENANCE.md` and `AI_TOOL_TERMS_FINAL_REPORT.md` record the investigated public terms and product history for Freebuff/Codebuff and ChatGPT. The repository reports:
- The Freebuff/Codebuff product lineage is supported by public company/product sources, but continuity of the underlying legal entity has not been confirmed by a primary registry record.
- The relevant Freebuff output clause is qualified by applicable law; its effect on this project is not a legal ownership determination.
- Whether the project repository was connected to Freebuff Cloud, and the scope of any resulting contribution licence, are not established by repository evidence.
- The account identity and authority behind the eight developer-account commits remain unverified.
- Third-party-code similarity concerns and AI-output disclosure obligations remain open.
- Private account records, acceptance logs, and complete tool-use dates are not in the repository.

No contract, licence, assignment, invoice, contributor agreement, or written permission covering the eight commits was found in the repository. The audit explicitly notes that relevant documents may exist outside the repository; their absence from GitHub is not proof that none exist.

## 4. Conversation-history evidence

Earlier project conversations show that:
- The owner repeatedly requested that Freebuff/Codebuff contributions be removed from the current product and that the ownership issue be resolved.
- The owner reported that family members had reviewed project/release matters. Those reports are not authenticated rights-holder permissions or independent technical/legal review records.
- The owner and assistant discussed preserving the Git history while replacing disputed current-product implementation.
- The assistant explained that it had already inspected the disputed implementation and therefore could not act as an isolated clean-room replacement developer.
- The owner requested waiver of a separate independent technical-verification step. The tracked workplan records this as a process waiver only, not a completed review, rights transfer, or PASS.

These conversation records establish the requests and statements made during project work. They do not establish who controlled a third-party account, what terms were accepted, whether the repository was connected to a cloud service, or whether any third party granted rights.

## 5. What is now closed versus still open

### Closed as an evidence-inventory task
- The eight Freebuff developer-account commits are enumerated by full SHA in the existing rights report.
- The 62 changed-file entries and known affected source/test/documentation scope are documented.
- Commit-level AI markers are registered with snapshot-specific counts.
- Known subsequent modifications and the absence of line-level provenance are documented.
- Repository searches for agreements and permissions are recorded as searches of repository contents only.
- Conversation-history claims are separated from repository-verified facts.

### Not closed: rights and authorization
- LB-12: identity and authorization of the `dev@freebuff.com` account and rights in its contributions remain unresolved.
- LB-13: no authenticated permission/assignment or qualifying independent replacement evidence has been supplied.
- Cloud repository connection and terms acceptance remain unverified.
- Tool account eligibility and applicable-term questions remain subject to private, appropriate review.
- AI-output third-party similarity and applicable legal effect remain unresolved.

## 6. Valid closure evidence

A rights-based closure requires authenticated documentation from the actual rights holder covering the identified contributions and the intended use, modification, and distribution.

A replacement-based closure requires a genuine independent process. The replacement developer must not have accessed the disputed implementation or source-derived notes; the behaviour-only specification must be screened before handoff; provenance, tests, similarity review, and qualified legal/IP review must be retained. Because the assistant has inspected the disputed implementation, its work cannot be labelled a clean-room replacement.

A conversation statement, family review report, code deletion, rewritten commit history, passing CI run, or owner-requested waiver is not a substitute for either closure route.

## 7. Distribution decision

This evidence reconciliation does not authorize public distribution or store submission. The master blocker register continues to show other independent open/conditional issues, including training-data rights, blocklist licensing, AGPL obligations, and privacy/disclosure review. The final distribution gate must remain false until those gates are separately satisfied.

## 8. Source records

- `legal-review/FREEBUFF_EIGHT_COMMIT_RIGHTS_REPORT.md`
- `legal-review/CONTRIBUTOR_COMMIT_AUDIT.md`
- `legal-review/CONTRIBUTOR_OWNERSHIP_REGISTER.md`
- `legal-review/ai_marked_commits.json`
- `legal-review/AI_GENERATED_CODE_PROVENANCE_REGISTER.json`
- `legal-review/AI_TOOL_TERMS_AND_CODE_PROVENANCE.md`
- `legal-review/AI_TOOL_TERMS_FINAL_REPORT.md`
- `legal-review/MISSING_EVIDENCE_CHECKLIST.md`
- `legal-review/LEGAL_QUESTIONS_FOR_REVIEWER.md`
- `legal-review/LB13_REMEDIATION_WORKPLAN.md`
- `legal-review/MASTER_LEGAL_BLOCKER_REGISTER.json`

Final finding: historical evidence inventory reconciled; ownership/permission question remains OPEN. No legal clearance or public-distribution authorization is claimed.
