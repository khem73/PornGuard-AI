# Freebuff support reply and Terms assessment

**Prepared:** 27 December 2026  
**Scope:** Historical Freebuff-generated/edited contributions in PornGuard AI; current and reported prior Freebuff terms.  
**Status:** Evidence reconciliation only. This is not legal advice, a copyright opinion, an assignment, or final clearance.

## 1. Primary correspondence located

The project mailbox contains the following message in the existing Freebuff support thread:

- Received: 27 December 2026
- Sender: Freebuff Support Bot (`support@mail.freebuff.app`)
- CC: `support@freebuff.com`
- The bot expressly warns that it is automated and may get details wrong.

The reply states:

1. The company behind Freebuff is **Freebuff, Inc.**
2. The Terms questions contact is **support@freebuff.com**.
3. The Terms' Content section says that, to the extent permitted by applicable law, the user owns output created using the Service, including generated code, text and assets, on free or paid plans; Company does not claim ownership of that output.
4. It says the Terms do not limit the user's use to non-commercial use, AI output may not be unique, and open-source licence rights are not limited, so third-party components retain their own licences.
5. It says the current version took effect on 26 December 2026; the versions effective 12 November 2026 and 2 September 2026 contain the same ownership sentence.
6. It says these remain with the team and unanswered: registered legal-mail address, archived copies applicable to the exact dates, whether the repository was connected to Freebuff Cloud, and whether a separate agreement exists for the commits.

This is a useful written support response, but because it is from an automated bot with an explicit accuracy disclaimer, it should be preserved as supporting evidence—not treated as a formal legal opinion or a complete company certification.

## 2. Current official Terms — independently checked

The public Terms page identifies Freebuff and Codebuff as services operated by Freebuff, Inc. It is marked last updated 25 November 2026 and effective 26 December 2026:

https://freebuff.com/terms-of-service

Relevant clauses:

- **Company identity and contact:** Freebuff, Inc.; questions about the Terms may be sent to `support@freebuff.com`.
- **Output ownership:** As between the user and Company, and to the extent permitted by applicable law, the user owns output created using Service, including generated code, text and assets, for free or paid plans; Company does not claim ownership. Output may not be unique.
- **Content submitted by the user:** User retains rights in submitted Content, while granting Company a non-exclusive, worldwide, royalty-free processing licence for purposes described in the Terms and Privacy Policy.
- **AI-training features:** For Content submitted through a model or feature that collects data for AI training, the licence is sublicensable and the Terms describe sharing, licensing or sale to third parties as set out in the Privacy Policy.
- **Connected GitHub repositories:** Connecting a repository to Freebuff Cloud authorizes limited Codebase Evaluation of the connected repository's code/files/content; agent traces are excluded. The Terms preserve rights granted under applicable open-source licences.
- **Age eligibility:** The current Terms state that a user must be at least 18 to use the Service.

The current clauses are not proof that the repository was connected, which model/feature was used, what content was submitted through AI-training features, or which earlier version applied on each historical contribution date. Do not extrapolate the current wording backwards without the exact archived Terms and account records.

## 3. Current Privacy Policy — independently checked

The public Privacy Policy is also last updated 25 November 2026 and effective 26 December 2026:

https://freebuff.com/privacy-policy

Its current text states:

- Limited Codebase Evaluation may be performed on a GitHub repository connected to Freebuff Cloud, including automated analysis, human review and limited evaluation partners.
- Those evaluation partners must keep information confidential, may not use it for other purposes or share it more broadly, and may not train AI models on it.
- Connecting a repository does not permit Freebuff or its evaluation partners to train AI models on the connected repository.
- Separately, some models/features collect Prompt and Project Data, including agent traces, for AI training; the policy says Freebuff and model providers may use that data to train/evaluate/improve models and may share, license or sell it for AI training, research and other commercial purposes.

This distinction is critical: repository-connection Codebase Evaluation is not the same as submitting code or prompts through an AI-training model/feature. The actual feature/model and account records must be identified. The current Privacy Policy is not proof of the policy in force on earlier dates.

## 4. Public company contact listing — limited significance

The Google Play developer listing identifies the developer as Freebuff, Inc. and displays:

- 425 Divisadero St Ste 300, San Francisco, CA 94117-2242, United States
- A support email and telephone number.

Listing: https://play.google.com/store/apps/details?id=com.freebuff.app

This is a publicly displayed developer/contact address. It is **not independently verified as the registered office, registered agent address, or address designated for legal service**. The support bot has separately said the registered legal-mail address remains outstanding.

## 5. Mapping to the project blocker register

### LB-08 — legal entity / company identity

**Evidence improved:** The official current Terms and the support reply identify Freebuff, Inc. as the company operating Freebuff and Codebuff; the Terms provide `support@freebuff.com`.

**Still open:** A registered legal-mail/registered-office address and primary corporate record have not been supplied in the support reply. Historical continuity for every service/commit date and the exact Codebuff-to-Freebuff entity relationship still need documentary confirmation.

**Disposition:** Conditional partial evidence; not fully closed.

### LB-09 — account eligibility

**Evidence improved:** The current official Terms expressly state an 18+ use requirement.

**Still open:** The account-specific historical eligibility and the exact Terms accepted on each relevant date have not been provided. This should be handled privately by a parent/guardian and qualified reviewer. Do not publish personal identity or eligibility records in the repository, and do not continue using the Service where its age requirement is not met.

**Disposition:** Open; eligibility requirement identified, account-specific review not completed.

### LB-10 — rights in generated/edited output

**Evidence improved:** The support reply reports the same output-ownership sentence in the versions effective 2 September 2026, 12 November 2026 and 26 December 2026. The current official Terms expressly say users own outputs (including generated code) as between user and Company and to the extent permitted by applicable law, without a free-versus-paid distinction. The Terms say they do not limit applicable open-source licence rights.

**Limitations:** The exact archived versions for the account's actual use dates remain outstanding. The clause is subject to applicable law; it does not prove that every line in a mixed AI-assisted commit is output, that the output is unique, that third-party material is cleared, or that the historical account holder could validly accept the applicable contract. The Terms also give Company a processing licence over submitted Content, with additional sublicensing language for AI-training features. A lawyer must assess the historical capacity/assent question and the effect of the actual service use.

**Disposition:** Conditional evidence advance; not closed.

### LB-11 — repository connection / Codebase Evaluation

**Evidence improved:** Current Terms and Privacy Policy define the scope if a GitHub repository was connected to Freebuff Cloud: limited Codebase Evaluation of connected repository content, not AI training on that connected repository; agent traces are excluded.

**Still open:** Freebuff has not confirmed whether this particular repository was connected, which account/workspace did so, what content was included, or which dates and records apply. The policy for AI-training models/features is a separate route and must not be conflated with Codebase Evaluation.

**Disposition:** Open; account/workspace evidence required.

### LB-12 — licence preservation / contributor rights

**Evidence improved:** Current Terms say they do not limit rights granted under applicable open-source licences. The project's previous commit-snapshot audit found AGPL-3.0 notices at root and extension level in the eight identified Freebuff service-identity commit snapshots.

**Still open:** This clause does not itself prove contributor authority, line-level authorship, exact licence applicability to every historical contribution, or rule out a separate agreement. The earlier conditional repository-licence route remains subject to qualified review.

**Disposition:** Conditional; additional supportive terms evidence, no final legal closure.

### LB-13 — separate agreement / contributor contract

**Evidence improved:** The automated support response expressly identifies the question as still open with the team.

**Still open:** Whether any separate agreement, assignment, contributor agreement, or other contract exists for the commits. No confirmation of absence has been received.

**Disposition:** Open — rights-holder response required.

## 6. Practical evidence requests still needed

A parent/guardian or other appropriate adult should handle any further correspondence and the private eligibility/legal review. The next written request to Freebuff should ask the company to:

1. Supply the exact archived Terms and Privacy Policy versions effective on each relevant service-use/commit date, or confirm which documents cannot be produced.
2. Provide the registered legal-mail address or direct the request to the appropriate registered/legal contact.
3. Confirm whether the project repository was connected to Freebuff Cloud, identifying connection dates, account/workspace ID and scope of the records; provide the applicable privacy/data-access process.
4. Identify the models/features used for relevant sessions and whether any were marked as collecting Prompt and Project Data for AI training.
5. Confirm whether any separate contributor agreement, assignment or contract exists for the identified commits; state clearly if records show none.
6. Identify the retention/deletion process and any records that remain following disconnection or deletion. The current Terms warn that disconnecting GitHub or deleting a project does not by itself delete data already collected.

Do not send personal identity information or private account records in a public repository. The company should be asked to preserve relevant account/workspace records while an adult reviewer handles the matter.

## 7. Decision

The support reply advances the project on company identity and contractual output-ownership wording. It does **not** clear all Freebuff contributor/ownership blockers.

The following remain unresolved:

- exact archived versions for all relevant dates;
- account and service eligibility;
- actual repository connection and workspace records;
- model/feature-specific data-use history;
- any separate agreement for the service-identity commits;
- legal assessment of enforceability, ownership, third-party components and applicable open-source licences.

No blanket ownership assignment or contributor release is inferred. Keep the project release flags unchanged.
