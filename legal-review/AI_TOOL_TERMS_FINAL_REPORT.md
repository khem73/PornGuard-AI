# AI Tool Terms Final Report

Date: 22 December 2026
Sprint: 37
Status: Evidence preparation only. Not legal advice.

## 1. Tools investigated

1. Freebuff mobile app (coding assistant).
2. Codebuff (same company, renamed; appears in GitHub commit messages).
3. ChatGPT (OpenAI).

Full investigation: legal-review/AI_TOOL_TERMS_AND_CODE_PROVENANCE.md (48 KB). This report is the consolidated final summary.

## 2. Freebuff and Codebuff identity

- Freebuff and Codebuff are the same company and codebase, renamed: Manicode (July 2024) -> Codebuff (November 2024) -> Freebuff (February/March 2026). EVIDENCE FOUND (official sources).
- Legal operator named in current Terms: Freebuff, Inc. (Delaware). Codebuff-era Terms named Codebuff, Inc.
- Whether Freebuff, Inc. is the same Delaware entity as Codebuff, Inc. / Manicode Inc. 5231734 is NOT VERIFIED at registry level (budget 0). Strongly supported but not registry-confirmed.

## 3. Applicable Freebuff Terms during usage

- GitHub commit markers: 2026-12-15 through 2026-12-21.
- Applicable version: last updated 2026-10-13, effective 2026-11-12 (archived). Current version (effective 2026-12-26) had not yet taken effect.
- Output ownership clause present in the applicable version: "you own the output you create using Service, including generated code, text, and assets" — to the extent permitted by applicable law. Freebuff, Inc. does not claim ownership.
- Freebuff receives a non-exclusive, worldwide, royalty-free license to host, reproduce, transmit, modify, and otherwise process Content, including for advertising, limited Codebase Evaluation, and AI-training uses described in the Privacy Policy. Sublicensable for Content submitted through a model or feature labelled for AI training.
- AI output disclaimer: output may be false, insecure, incomplete, or infringing. User indemnifies Freebuff, Inc. for third-party claims caused by Content that violates another person's rights.
- Age requirement: user must be at least 18. Repository documents describe the owner as a minor. UNRESOLVED ELIGIBILITY ISSUE. REQUIRES INDEPENDENT LEGAL REVIEW.
- Repository Contribution Terms: if the repository was connected to Freebuff Cloud, Freebuff may have a nonexclusive license to copy, prepare, and license the contribution to partners for commercial AI training and evaluation, with the user retaining ownership. Whether the repository was connected is NOT VERIFIED.

## 4. ChatGPT terms

- Applicable version: individual Terms of Use effective 2026-01-01 (previous 2024-12-11). Usage Policies effective 2026-11-20.
- Geography: India is not EEA/Switzerland/UK, so global Terms apply. No India-specific addendum found (NOT VERIFIED). Effective minimum age may be 18 under DPDP Act 2023 (REQUIRES INDEPENDENT LEGAL REVIEW).
- Output ownership: user owns the Output; OpenAI assigns all its right, title, and interest, if any, to the extent permitted by applicable law. Non-exclusive; other users may receive similar output.
- Codex carve-out: Output "may be subject to third party licenses, including open source licenses."
- Restrictions: no selling/distributing the Service itself; no programmatic extraction; no representing Output as human-generated; no using Output to develop competing models; no high-stakes decisions about persons.
- Usage Policies: no harming others; no likenesses without consent; no training competing models; no intermediary platform without approval.
- Sharing and Publication Policy: attribution and AI disclosure required for social media, livestreaming, demonstrations, and API co-authored works.

## 5. AI-assisted work register (summary)

- 75 of 229 commits (about 33%) carry at least one AI co-author trailer or "Generated with" marker.
- Date range: 2026-12-15 through 2026-12-21.
- 70 of the 75 were authored by khem73; 5 by Freebuff <dev@freebuff.com>.
- Marker counts: Co-Authored-By: Codebuff (33), Freebuff (41), Buffy (1); "Generated with Codebuff" (33), "Generated with Freebuff" (33).
- 8 commits authored and committed by Freebuff <dev@freebuff.com> (Sprints 15-19).
- No commit subject mentions ChatGPT/OpenAI/Copilot/Claude/GPT. ChatGPT assistance is owner-reported only; not in Git metadata.
- No per-file or per-block origin tracking exists. Exact origin of each generated code block is not recorded.

## 6. Timeline of AI tool usage

| Period | Activity | Terms in force |
|---|---|---|
| 2026-12-15 | First commit (reconstructed baseline) | Freebuff 2026-11-12; ChatGPT 2026-01-01 |
| 2026-12-15 to 2026-12-21 | AI-marked commits (75) | Freebuff 2026-11-12; ChatGPT 2026-01-01 |
| 2026-12-20 | 8 commits by Freebuff <dev@freebuff.com> (Sprints 15-19) | Freebuff 2026-11-12 |
| 2026-12-22 | Sprint 36 commit | Freebuff 2026-11-12 (current version effective 2026-12-26 not yet) |

## 7. Distinctions

- Ordinary use of a coding assistant: user retains output (to extent permitted by law).
- AI-generated output: ownership depends on applicable law; terms assign "if any" rights.
- Work authored under a company developer account (Freebuff <dev@freebuff.com>): identity and authorization NOT VERIFIED; separate clarification required.
- Repository contributions made available through a cloud programme: Repository Contribution Terms may apply if the repository was connected to Freebuff Cloud. NOT VERIFIED.

These activities do not necessarily have identical ownership terms.

## 8. Historical 18+ eligibility issue

The Freebuff Terms require users to be at least 18. Repository documents describe the project owner as a minor. This is an unresolved eligibility issue. It must be presented confidentially to the appropriate parent/guardian and qualified reviewer. No legal conclusion is made here. Account age must not be misrepresented, records must not be forged, and agreements must not be backdated.

## 9. Open questions

See LEGAL_QUESTIONS_FOR_REVIEWER.md (questions 18-27) and AI_TOOL_TERMS_AND_CODE_PROVENANCE.md Section 9. Key questions:

1. Does the owner meet the Freebuff minimum age of 18?
2. Does the output-ownership clause confer usable rights where local law does not recognise copyright in AI-generated material?
3. Was the repository connected to Freebuff Cloud?
4. Does any AI-generated code reproduce third-party copyrighted or open-source code (Codex warning)?
5. Do ChatGPT image terms permit commercial use of generated logos and icons?
6. Are there attribution or AI-disclosure obligations under the Sharing and Publication Policy?
7. Is Freebuff, Inc. the same legal entity as Codebuff, Inc. / Manicode Inc.?
8. What is the legal status of the 8 commits authored by Freebuff <dev@freebuff.com>?

No legal clearance claimed. Legal flags unchanged.

---

## Closure-phase update (23 December 2026)

Reconciled at starting remote HEAD `ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23`: 372 commits; 2 author identities (khem73 364, Freebuff dev 8); 84 unique AI-marked commits (Union; 79 khem73, 5 Freebuff dev); marker counts: Codebuff co-author 33, Freebuff co-author 50, Buffy 1, Generated with Codebuff 33, Generated with Freebuff 42; 0 merge commits; no ChatGPT/OpenAI/Copilot/Claude/GPT commit subjects.

Freebuff/Codebuff: official terms archived in AI_TOOL_TERMS_AND_CODE_PROVENANCE.md (applicable version 2026-10-13/effective 2026-11-12 during marked commit period); output clause says user owns output "to the extent permitted by applicable law"; 18+ age requirement; owner described as minor; entity continuity not registry-verified; repository Cloud connection unverified; `dev@freebuff.com` identity unverified; clarification draft not sent.

ChatGPT: individual Terms effective 2026-01-01; output assigned to user "if any" to extent permitted by law; Codex warning that output may be subject to third-party licences; owner-reported only, no Git markers or account records.

Tool usage versus ownership: commit trailers/markers establish tool acknowledgement only; they do not establish line-level authorship, human review, or copyright ownership. Copyright ownership conclusions are UNRESOLVED. LB-08 through LB-11, LB-14, LB-15, LB-17 remain **UNRESOLVED**.

## Current-terms recheck (28 December 2026)

The official Freebuff Terms page was re-opened on 28 December 2026:
https://freebuff.com/terms-of-service

The live page identifies itself as last updated 25 November 2026 and effective 26 December 2026. Its current text states:
- Section “Accounts”: a user must be at least 18 to use the Service.
- Section “Content”: the user retains rights in submitted Content; as between the user and Company, and to the extent permitted by applicable law, the user owns output created using the Service.
- The Company receives a non-exclusive, worldwide, royalty-free licence to process submitted Content for the stated service purposes; separate sublicensing language applies to content submitted through models/features that collect data for AI training.
- Connecting a GitHub repository to Freebuff Cloud authorizes the limited Codebase Evaluation described in the Terms; the page distinguishes that from agent traces.

**Temporal limitation:** this version became effective on 26 December 2026. It must not be treated as the governing version for the project's Freebuff-attributed commits dated 15–21 December 2026. The repository's earlier-version record identifies a version effective 12 November 2026, but the historical primary text and its precise account-specific acceptance remain to be independently verified. The current page is evidence of the current terms only.

No Freebuff account was accessed, no identity or eligibility check was attempted, and no account-specific fact is inferred. This recheck does not establish authorship, assignment, ownership of third-party material, or the absence of a separate agreement. LB-08 through LB-14 remain subject to their existing open/conditional classifications; no rights or distribution flag is changed.

Accessed: 28 December 2026.
