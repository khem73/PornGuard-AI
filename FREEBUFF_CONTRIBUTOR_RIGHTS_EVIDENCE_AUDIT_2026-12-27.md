# Freebuff contributor-rights evidence audit

Date: 2026-12-27  
Scope: Freebuff/Codebuff-generated or edited material identified in the PornGuard AI repository.  
Status: evidence review only; not a legal opinion or ownership determination.

## 1. Primary written correspondence already received

On 2026-12-24, Freebuff Support Bot replied to the project's written request and stated:

- Freebuff is provided by **Freebuff, Inc.**
- Use of Freebuff, including code it generates or edits, is governed by the Terms of Service version in force on the relevant date, identified by its Effective date.
- The questions about the exact historical terms, rights in generated code and exceptions, legal-contact address, and whether the repository was connected to Freebuff Cloud had been forwarded to the team for a written answer.

The response did **not** itself answer those forwarded questions and did not confirm a contributor assignment, copyright transfer, repository connection, or the historical terms applicable to the commits.

A follow-up was sent to the support contact on 2026-12-24. The mailbox review through 2026-12-27 found no subsequent substantive response from Freebuff Support or the legal team.

## 2. Current public terms checked 2026-12-27

The public Terms of Service page states:

- Last updated: 2026-11-25.
- Effective: 2026-12-26.
- The provider is Freebuff, Inc.
- As between the user and Company, and to the extent permitted by applicable law, the user owns output created using the service, including generated code, text and assets.
- The user retains rights in submitted Content; the terms also describe a limited licence to Company for service operation and other uses described in the Privacy Policy.
- The user is responsible for Content and represents that they have the rights needed to submit it.
- AI output may not be unique and other users may receive similar output.
- The terms state that users must be at least 18 years old.

These current terms are useful evidence about the service's stated current position. They do **not** establish which terms governed historical repository work created before 2026-12-26, and they do not establish whether any separate contributor agreement or assignment exists. Do not apply the current ownership clause retroactively without the historical terms or written clarification from Freebuff.

## 3. Current public privacy policy checked 2026-12-27

The public Privacy Policy is also effective 2026-12-26. It says:

- Some models and features collect Prompt and Project Data, including agent traces, for AI training and related development; the policy describes potential sharing, licensing or sale of such data to third parties for those purposes.
- Connecting a GitHub repository to Freebuff Cloud authorizes limited Codebase Evaluation of the connected repository. The policy says this limited evaluation is not permission to train AI models on that repository.
- Disconnecting GitHub, removing repository access, or deleting a project does not by itself delete data already collected.
- Certain retained records, derived evaluations and AI-training data may remain subject to the policy's stated exceptions.

This policy does not establish whether PornGuard AI's repository was ever connected to Freebuff Cloud, which model/features were used, or what historical policy applied during the relevant work.

## 4. What is established and what remains open

| Question | Evidence-based status |
| --- | --- |
| Provider identity | Freebuff Support identified Freebuff, Inc. |
| Current output-ownership statement | Public current Terms say users own their generated output as between the user and Company, subject to applicable law and third-party rights. |
| Historical Terms applicable to the relevant commits | **Unresolved**; exact dated version/archive not supplied. |
| Scope and exceptions for historical generated/edited code | **Unresolved** until historical terms and relevant feature/model terms are confirmed. |
| Whether this repository was connected to Freebuff Cloud | **Unresolved**; no account/workspace record received. |
| Whether any separate contributor agreement, assignment or transfer exists | **Unresolved**; no written confirmation received. |
| Whether each Freebuff-attributed change can be mapped to a specific output/session and governing terms | **Unresolved**. |

## 5. Evidence needed to close the historical ownership question

Request from Freebuff, in writing:

1. The exact Terms of Service and any feature/model-specific terms effective on each date the relevant commits were generated or edited.
2. The applicable output-ownership clause and any exceptions for generated code, third-party model output, open-source components or connected repositories.
3. Account/workspace records showing whether this GitHub repository was connected to Freebuff Cloud, and the dates and scope of any connection.
4. Confirmation whether a contributor agreement, assignment, copyright transfer or other contract exists for the Freebuff-attributed repository changes; if none exists, an explicit statement to that effect.
5. The official legal/privacy contact and the process for obtaining the relevant account and workspace records.

If Freebuff cannot provide the historical evidence, the project must not treat the current Terms as retroactive proof. A documented clean-room replacement of affected code, with independent provenance and review, is an alternative engineering remediation but does not itself answer the historical ownership question.

## Decision

- Freebuff provider identity: **supported by written support response**.
- Current generated-output ownership clause: **verified as a public current-terms statement, effective 2026-12-26 only**.
- Historical contributor ownership / assignment: **unresolved**.
- Freebuff Cloud repository connection and data handling for this project: **unresolved**.
- `contractor_ownership_status` remains pending.
- `public_distribution_authorized` remains false.

## Primary references

- Freebuff Terms of Service: https://freebuff.com/terms-of-service
- Freebuff Privacy Policy: https://freebuff.com/privacy-policy
- Freebuff support correspondence: project mailbox thread dated 2026-12-24.
