# AI Tool Terms and Code Provenance Investigation

## Scope and method

This file records a zero-cost investigation of the AI tools used in this project and the terms that apply to their output. It covers three tools:

1. Freebuff mobile app.
2. Codebuff (appears in GitHub commit messages).
3. ChatGPT.

Sources used: official Freebuff and Codebuff terms and blog posts, official OpenAI terms, the public GitHub repository and its Git history, and the project owner's statements as recorded in repository documents. No private account records were available. No licences were purchased. No rights holders were contacted. No legal approval flags were changed. No runtime code or package contents were changed.

Budget: 0 (zero) currency units.

Labels used throughout:

- EVIDENCE FOUND — supported by a document, source or repository record.
- OWNER-REPORTED — stated by the project owner, not independently verified.
- NOT VERIFIED — not established by available evidence.
- REQUIRES INDEPENDENT LEGAL REVIEW — needs a qualified lawyer.

## 1. Identity and relationship of Freebuff and Codebuff

### 1.1 Relationship (EVIDENCE FOUND)

Freebuff and Codebuff are not two separate services. They are the same company and the same codebase, renamed. The lineage is Manicode (July 2024) to Codebuff (November 2024) to Freebuff (February/March 2026).

Evidence:

- James Grugett, on the official Y Combinator company page: "Freebuff started as Codebuff (or Manicode) at a July 4th hackathon in 2024." (https://www.ycombinator.com/companies/freebuff)
- Official launch post: "Freebuff is the free, ad-supported coding agent from the team behind Codebuff, built on the same agent framework. Codebuff, the paid product, shut down on December 1, 2026." (https://freebuff.com/blog/freebuff-launch)
- GitHub README: "Built by the team behind Codebuff… Freebuff is built on Codebuff, the open multi-agent framework that powers its orchestration, tools, and SDK." (https://github.com/CodebuffAI/freebuff)
- GitHub organization `CodebuffAI` has display name "Freebuff" and website freebuff.com. (https://github.com/CodebuffAI)
- Official company blog: "In March 2026, Grugett relaunched the product as a free, advertising-supported coding agent while operating solo." (https://freebuff.com/blog/freebuff-series-a)
- Y Combinator lists one company under both names: https://www.ycombinator.com/companies/freebuff and https://www.ycombinator.com/companies/codebuff (both show Fall 2024 batch).

Note on separate identities: Codebuff, Freebuff, and Buffy are reported to share product lineage and a common operator. Product lineage is not the same as legal identity. Whether the operating entities are legally interchangeable, or whether separate entities exist, is NOT VERIFIED at registry level (see Section 1.2). The three names are preserved as separate identities in this report and in the contributor register.

### 1.2 Legal operator (EVIDENCE FOUND)

- Legal entity named in current Terms: Freebuff, Inc.
- Contact for legal, privacy and copyright matters: support@freebuff.com.
- Governing law: Delaware. Exclusive venue: state and federal courts in San Francisco County, California.
- Terms state they govern "Freebuff and Codebuff, including the websites, apps, and other services operated by Freebuff, Inc." (https://freebuff.com/terms-of-service)
- Codebuff-era Terms named "Codebuff, Inc." (https://codebuff.com/terms-of-service, last updated 2024-10-09, archived at https://web.archive.org/web/20241107212801/https://www.codebuff.com/terms-of-service).
- Codebuff documentation states: "This company-wide summary applies to Codebuff and Freebuff products." (https://www.codebuff.com/docs/advanced/privacy)
- MIT AI Agent Index records legal name "Codebuff, Inc.", corporation, "Incorporation: Delaware, USA (Manicode Inc. 5231734)" (https://aiagentindex.mit.edu/2024/codebuff).

NOT VERIFIED: whether "Freebuff, Inc." is the same Delaware file as "Manicode Inc. 5231734" / "Codebuff, Inc." via a name amendment, or a new entity. Delaware's entity search is behind an interactive form. The conclusion that it is the same entity renamed is strongly supported by the shared Terms, the LICENSE copyright change from "Manicode, Inc." to "Freebuff, Inc." in June 2026, the identical founder and CEO, and the MIT index, but it is not registry-confirmed.

### 1.3 Founders (EVIDENCE FOUND)

- James Grugett — founder and CEO. Previously founded Manifold Markets. (https://www.ycombinator.com/founders/james-grugett; https://freebuff.com/blog/freebuff-series-a)
- Dawson Chen — COO (added after the 2026 relaunch). (https://www.ycombinator.com/founders/dawson-chen)
- Josh Park — CTO. (https://www.standardcap.com/portfolio/freebuff)
- Sam Park — CPO. (https://www.standardcap.com/portfolio/freebuff)
- Brandon Chen — original cofounder, departed. (https://www.ycombinator.com/founders/brandon-chen; https://freebuff.com/blog/freebuff-series-a)
- Victor Cheng — VP Engineering. (https://freebuff.com/blog/freebuff-series-a)

### 1.4 Product history (EVIDENCE FOUND)

| Date | Event | Source |
|---|---|---|
| 2024-07-04 | Project begins at a hackathon as Manicode. | https://www.ycombinator.com/companies/freebuff |
| 2024-07-09 | GitHub repository created. | https://github.com/CodebuffAI/freebuff |
| Fall 2024 | Y Combinator batch F24. | https://www.ycombinator.com/companies/freebuff |
| 2024-11-07 | Launch HN: Codebuff (YC F24); renamed from Manicode that week due to a trademark conflict. | https://news.ycombinator.com/item?id=42078536 |
| 2024-11-12 | Official rename post: "Manicode is no more. Meet Codebuff!" | http://news.codebuff.com/p/manicode-is-no-more-meet-codebuff |
| 2024-10-09 | Codebuff, Inc. Terms of Service last updated. | https://codebuff.com/terms-of-service |
| 2025-08-06 | First @codebuff/sdk published on npm (0.0.1). | https://www.npmjs.com/package/@codebuff/sdk |
| 2025-08-29 | Apache-2.0 LICENSE and NOTICE added to the repository. | https://github.com/CodebuffAI/freebuff |
| 2026-02-12 | Official launch post: "Introducing Freebuff: the free coding agent." | https://freebuff.com/blog/freebuff-launch |
| 2026-03 | Relaunch as free, advertising-supported coding agent. | https://freebuff.com/blog/freebuff-series-a |
| 2026-06-19 | LICENSE copyright changes from "Manicode, Inc." to "Freebuff, Inc." | https://aiwiki.ai/wiki/freebuff (third-party; not independently verified) |
| 2026-12-01, 08:00 UTC | Codebuff paid product shuts down. Purchases closed; subscriptions ended; existing credits kept working. | https://github.com/CodebuffAI/freebuff (constant codebuff-sunset.ts); https://www.npmjs.com/package/codebuff (README) |
| 2026-12-15 | Series A announced: $13.3M led by Standard Capital, with Y Combinator and Vercel; total raised $15M. | https://freebuff.com/blog/freebuff-series-a |

NOT VERIFIED: the exact date the "Freebuff" name was adopted (February launch post versus March relaunch post). No official post dedicated to the Codebuff-to-Freebuff rename was found, unlike the November 2024 Manicode-to-Codebuff rename.

### 1.5 App store listings (EVIDENCE FOUND)

- iOS: "Freebuff: AI Code & Chat", bundle id 6808416358, seller Freebuff, Inc., copyright 2026 Freebuff, Inc. (https://apps.apple.com/us/app/freebuff-ai-code-chat/id6808416358)
- Android: "Freebuff: Free AI Chat & Code", package com.freebuff.app, developer "Freebuff". (https://play.google.com/store/apps/details?id=com.freebuff.app)
- Official links hub: https://freebuff.com/mobile

No separate mobile-app EULA was found for either store. The App Store listing links only to the Privacy Policy; Apple's standard Licensed Application EULA is assumed to apply. Google Play shows no separate EULA link.

## 2. Freebuff official terms

### 2.1 Applicable version during use (EVIDENCE FOUND)

GitHub commit markers in this repository are dated 2026-12-15 through 2026-12-21. These markers establish the dates of attributed commits. They do not necessarily establish the account's first-use date or the complete usage history. The account may have been used before the first attributed commit or between commits without a marker. The actual first-use date is NOT VERIFIED.

The Freebuff Terms of Service version in force during the attributed commit period was:

- Last updated: 2026-10-13.
- Effective: 2026-11-12.
- Archived copy: https://web.archive.org/web/20261114061123/https://freebuff.com/terms-of-service

The current version (last updated 2026-11-25, effective 2026-12-26) had not yet taken effect during usage. The current version is cited below only where it differs.

A third-party review cites a policy "last updated October 18, 2026, effective November 12, 2026," which may indicate an unarchived revision between 2026-10-13 and 2026-10-18. NOT VERIFIED.

### 2.2 Output ownership (EVIDENCE FOUND)

From the Content section of the applicable version:

"You retain your rights in Content you submit. As between you and Company, and to the extent permitted by applicable law, you own the output you create using Service, including generated code, text, and assets, whether you use a free or paid plan. Company does not claim ownership of that output. AI output may not be unique, and other users may receive similar output."

Key points:

- The user, not Freebuff, Inc., is stated to own the output, including generated code, text, and assets.
- The grant is "to the extent permitted by applicable law." Whether AI-generated material is copyrightable at all is a matter of local law; the terms do not guarantee copyright.
- Freebuff, Inc. does not claim ownership of that output.
- Output is not unique; other users may receive similar output. No exclusivity is granted.
- The user represents that they have the rights needed to submit Content and to permit processing.

### 2.3 License granted to Freebuff (EVIDENCE FOUND)

The user grants Freebuff, Inc. a non-exclusive, worldwide, royalty-free license to host, reproduce, transmit, modify, and otherwise process Content, only as reasonably necessary to:

- Provide, maintain, develop, evaluate, improve, secure, and support Service.
- Comply with law and enforce the Terms.
- Make the advertising, limited Codebase Evaluation, or AI-training and related development uses described in the Privacy Policy.

Additional points:

- This license permits use of service providers.
- For Content submitted through a model or feature labelled for AI training, the license is also sublicensable: Freebuff, Inc. may share, license, or sell that Content to third parties as described in the Privacy Policy.
- Restricted evaluation partners may process, solely for limited Codebase Evaluation, only code, files, and other content in a GitHub repository connected to Freebuff Cloud. They may not process that information for advertising, AI training, or any other general Service purpose.
- After Content is deleted, the license continues only for backups; legal, security, and compliance needs; derived advertising interests; derived Codebase Evaluation results that do not contain raw source code or agent traces; deidentified or aggregated analytics and evaluations; data retained under a clearly disclosed AI-training use; and Content others retain through a sharing or publishing feature.
- Neither Freebuff, Inc. nor its Codebase Evaluation partners retain raw source code or agent traces solely for Codebase Evaluation after a completed account-deletion request or a verified privacy request to delete that data. Disconnecting GitHub, removing repository access, or selecting "Delete project" do not by themselves delete data already collected.

### 2.4 AI output disclaimer (EVIDENCE FOUND)

From the "AI Output and Actions" section:

- AI output may be false, insecure, incomplete, or infringing, and may introduce vulnerabilities.
- AI agents act autonomously and may take actions not requested or expected, including executing commands, deleting or corrupting data, interacting with external systems, and accessing files, credentials, environment variables, or other data available to them, including outside the project, and including that data in requests to model providers.
- Malicious repository content or prompt injection may affect output or actions.
- The user is responsible for the environment where agents run and the access given to them. The user must keep backups, test and review output, and maintain human supervision.
- Output is not legal, medical, financial, or other professional advice.

### 2.5 Prohibited uses and age (UNRESOLVED ELIGIBILITY ISSUE)

- The Freebuff Terms require the user to be at least 18 to use Service and require the user to represent that they are at least 18 and able to agree to the Terms.
- The repository's own documents describe the project owner as a minor. This creates an unresolved eligibility issue. Whether the owner met the age requirement at the time of use is NOT VERIFIED.
- This issue requires review by an appropriate adult (parent or guardian) and a qualified legal reviewer. No legal conclusion about contract validity is made here. (REQUIRES INDEPENDENT LEGAL REVIEW)
- Prohibited uses include: violating any law or another person's rights, including intellectual property rights; exploiting or harming minors; scraping or copying material from Service through automated means without written consent; reverse engineering; accessing non-public information belonging to Company or its providers.
- The user may not resell, rent, proxy, relay, or otherwise provide access to Service or to the free access it offers.
- Free access is for individual, human-directed use through normal interfaces. A human must initiate each session and remain actively present.
- The user must verify only with their own genuine identity. Providing false or forged identity documents is a breach resulting in permanent suspension.

### 2.6 Intellectual property and feedback (EVIDENCE FOUND)

- Ownership of Service, Content, and output is described under Content.
- The user may not use Freebuff's names, logos, or other trademarks without prior written permission.
- Feedback sent to support@freebuff.com grants Freebuff, Inc. a non-exclusive, worldwide, perpetual, irrevocable, royalty-free, and sublicensable license to use, modify, publish, and commercialize Feedback without restriction or compensation.

### 2.7 Indemnification, warranty and liability (EVIDENCE FOUND)

- The user indemnifies Freebuff, Inc. for third-party claims caused by: Content that violates law or another person's rights; unlawful or unauthorized misuse of Service; or material breach of the Terms.
- Service is provided "as is" and "as available," at the user's sole risk. No warranties, including non-infringement, are given.
- Total aggregate liability is limited to the greater of $100 or the amount paid during the 12 months before the event.
- Governing law: Delaware. Exclusive venue: state and federal courts in San Francisco County, California.

### 2.8 Repository Contribution Terms (EVIDENCE FOUND)

If the user connected a GitHub repository to Freebuff Cloud, the Repository Contribution Terms (effective 2026-10-30) may apply:

- The user confirms they own or are authorized to contribute the selected repository, its submitted source, reachable Git history, and included issues and pull requests.
- The user gives Freebuff a nonexclusive license to copy, prepare, and license the contribution to partners for commercial AI training and evaluation. The user keeps ownership.
- A contribution does not guarantee selection or a sale.
- If included in a first completed paid license, Freebuff determines and settles a one-time reward manually, of up to 2,000 hours of usage. No fixed percentage or currency conversion. Later licenses do not create additional rewards.
- Freebuff may retain and offer the contribution for up to one year after acceptance. The user may withdraw before then to stop new licensing and request removal of Freebuff's stored contribution copies. Existing partner licenses and limited consent/payment audit records survive withdrawal; previously licensed data cannot be recalled from partners.
- The acceptance record preserves the displayed terms and exact repository snapshot.

Whether the user connected this repository to Freebuff Cloud, and on what date, is not recorded in the repository. NOT VERIFIED.

### 2.9 Historical Freebuff terms (EVIDENCE FOUND)

| Version | Last updated | Effective | Archive |
|---|---|---|---|
| Current | 2026-11-25 | 2026-12-26 | https://freebuff.com/terms-of-service |
| Prior (applicable during use) | 2026-10-13 | 2026-11-12 | https://web.archive.org/web/20261114061123/https://freebuff.com/terms-of-service |
| Earlier | 2026-09-02 | 2026-09-02 | https://freebuff.ai/terms-of-service |
| Earlier | 2026-07-22 | 2026-07-22 | https://web.archive.org/web/20260722152236/https://freebuff.com/terms-of-service |

The output-ownership clause ("you own the output you create using Service, including generated code, text, and assets") is present in the 2026-11-12 version. NOT VERIFIED whether it existed in the 2026-09-02 or 2026-07-22 versions; those archived pages were not read in full.

Privacy Policy versions: https://web.archive.org/web/20260926012810/https://freebuff.com/privacy-policy (2026-09-24, effective 2026-09-02), https://web.archive.org/web/20261014152339/https://freebuff.com/privacy-policy (2026-10-13, effective 2026-11-12), https://web.archive.org/web/20261203214003/https://freebuff.com/privacy-policy (2026-11-25, effective 2026-12-26).

## 3. Codebuff official terms

### 3.1 Identity (EVIDENCE FOUND)

Codebuff is the earlier name of the same product and company. See Section 1. The legal operator of the Codebuff-era service was Codebuff, Inc., which is the same entity now operating as Freebuff, Inc. (NOT VERIFIED at registry level; see Section 1.2).

### 3.2 Codebuff-era Terms of Service (EVIDENCE FOUND)

- Codebuff, Inc. Terms of Service, last updated 2024-10-09. (https://codebuff.com/terms-of-service; archived at https://web.archive.org/web/20241107212801/https://www.codebuff.com/terms-of-service)
- Codebuff, Inc. Privacy Policy, effective 2024-10-09. (https://codebuff.com/privacy-policy)

The live codebuff.com Terms URL now returns the Freebuff text. The Codebuff-era documents are superseded.

A full text comparison between the 2024-10-09 Codebuff Terms and the 2026 Freebuff Terms was not performed. Whether the output-ownership clause existed in the 2024 Codebuff Terms is NOT VERIFIED.

### 3.3 Codebuff product status (EVIDENCE FOUND)

- Codebuff paid product shut down on 2026-12-01 at 08:00 UTC. Purchases closed; subscriptions ended; existing credits kept working. (https://github.com/CodebuffAI/freebuff, constant codebuff-sunset.ts; https://www.npmjs.com/package/codebuff)
- The GitHub repository CodebuffAI/codebuff redirects to CodebuffAI/freebuff. (https://github.com/CodebuffAI/codebuff)
- The npm package "codebuff" at version 1.0.689 is a shutdown notice. (https://www.npmjs.com/package/codebuff)

## 4. ChatGPT official terms

### 4.1 Applicable version and geography (EVIDENCE FOUND)

Usage of ChatGPT in this project occurred between 2026-12-15 and 2026-12-21, based on GitHub commit markers. These markers establish the dates of attributed commits, not necessarily the account's first-use date or complete usage history.

India is not in the European Economic Area, Switzerland, or the United Kingdom. Therefore the global (rest-of-world) Terms of Use apply to an Indian user, not the Europe Terms of Use. No India-specific addendum was found in the Terms of Use or Privacy Policy (NOT VERIFIED whether one exists).

Age requirement (EVIDENCE FOUND, from OpenAI Terms of Use, "Registration and access", "Minimum age"): "You must be at least 13 years old or the minimum age required in your country to consent to use the Services. If you are under 18 you must have your parent or legal guardian's permission to use the Services."

For an Indian user, the effective minimum age may be higher than 13, because the minimum age required in the country to consent to use the Services may be 18 under the Digital Personal Data Protection Act, 2023 (which requires parental consent for processing a child's personal data). Whether this raises the effective minimum age to 18 for ChatGPT use in India is a legal question. (REQUIRES INDEPENDENT LEGAL REVIEW.)

The OpenAI individual Terms of Use in force during that period were:

- Terms of Use (individuals, global default): effective 2026-01-01; previous version 2024-12-11.
- URL: https://openai.com/policies/terms-of-use/
- Contracting party: OpenAI OpCo, LLC (Delaware).

The Europe Terms of Use (EEA/Switzerland/UK) (https://openai.com/policies/eu-terms-of-use/) applies to users in those regions and may differ. The user's region is NOT VERIFIED.

The OpenAI Services Agreement (https://openai.com/policies/services-agreement/) applies to API, ChatGPT Enterprise, ChatGPT Business, and ChatGPT for Clinicians users. It does not apply to individual consumer accounts.

### 4.2 Output ownership (EVIDENCE FOUND)

From the "Content" section of the Terms of Use:

"As between you and OpenAI, and to the extent permitted by applicable law, you (a) retain your ownership rights in Input and (b) own the Output. We hereby assign to you all our right, title, and interest, if any, in and to Output."

Key points:

- The user owns the Output, including generated code, text, and images.
- The assignment is "to the extent permitted by applicable law" and "if any." OpenAI assigns only rights it actually holds. No warranty of non-infringement is given. Services are provided "AS IS." All use of Output is at the user's sole risk.
- Output is not unique. Other users may receive similar output. The assignment does not extend to other users' output or any Third Party Output.
- The user is responsible for Content and warrants they have all rights and licenses needed for their Input.

### 4.3 Licensing of input and OpenAI's rights (EVIDENCE FOUND)

- "Our use of content": OpenAI may use Content "to provide, maintain, develop, and improve our Services, comply with applicable law, enforce our terms and policies, and keep our Services safe."
- Consumers can opt out of training via the help article linked in the Terms of Use.
- OpenAI retains all rights in the Services themselves. The user may use OpenAI's name and logo only per the Brand Guidelines.
- If the user publicly shares an image or video on the Services, the user gives OpenAI the right to reproduce, distribute, modify, display, and perform it to operate and promote the Services, and other users a limited right to reproduce or remix it on the Services only.
- Publishing a GPT grants OpenAI a broad nonexclusive, worldwide, irrevocable, royalty-free license to the user's GPT Content, and users of that GPT a license to use or derive from GPT Content that appears in Output.

### 4.4 Restrictions (EVIDENCE FOUND)

From "What you cannot do":

- Modify, copy, lease, sell, or distribute any of OpenAI's Services. This restricts reselling access to the Service, not selling outputs.
- Automatically or programmatically extract data or Output.
- Represent that Output was human-generated when it was not.
- Use Output to develop models that compete with OpenAI.
- No reverse engineering; no using the services to infringe others' rights.

Additional duties:

- The user must evaluate Output for accuracy and appropriateness with human review before using or sharing it.
- The user must not use any Output relating to a person for any purpose that could have a legal or material impact on that person (credit, education, employment, housing, insurance, legal, medical, or other important decisions).

### 4.5 Feature-specific carve-outs (EVIDENCE FOUND)

From the Service Terms:

- Codex / code generation: Output "may be subject to third party licenses, including open source licenses." This is relevant to commercial use of generated code.
- Voice Conversations: "ChatGPT Voice Output is for non-commercial use only and may not be distributed or repackaged as a standalone audio recording or any other sound file. Any rights in Output assigned to you do not include ChatGPT Voice Output."
- Image and video: the user may not use Visual Capabilities to identify people, infer private information, or reproduce the likeness of any person without express consent and all necessary rights.
- Prompt-to-Voice (API): must disclose that speech is AI-generated; must not remove AI-origin indicators; no indemnity for this output.
- Financial Services output: informational only; subject to data-partner restrictions on use and redistribution.
- Third Party Output (for example, browse results) and content from third-party Apps included in Output are not owned by the user or by OpenAI and may be subject to third-party terms.

### 4.6 Usage Policies (EVIDENCE FOUND)

Effective 2026-12-17 (with a cryptography-attack prohibition added on that date). The version effective during most of the usage period (2026-11-20) also applies. Relevant bars:

- Do not repurpose or distribute output to harm others (fraud, scams, spam, defamation, and similar).
- Do not use someone's likeness or voice without consent in ways that could confuse authenticity.
- No academic dishonesty.
- Do not use OpenAI models or their outputs to generate, prepare, select, or supply training material or signals for models intended as alternatives to or substitutes for OpenAI models or services. This includes training data, rubrics, labels, scores, preferences, and filtering or validating data.
- Operating a model-access intermediary platform requires prior approval.

### 4.7 Attribution and disclosure (EVIDENCE FOUND)

- The Terms of Use prohibit representing Output as human-generated when it was not. No general attribution requirement to OpenAI otherwise applies when using Output.
- The Sharing and Publication Policy (updated 2022-11-14) applies to specific activities:
  - Social media, livestreaming, and demonstrations: manually review each generation; attribute the content to your name or your company; and indicate that the content is AI-generated in a way no user could reasonably miss or misunderstand.
  - Content co-authored with the OpenAI API (books, compendia): attribute to your name or company and clearly disclose the role of AI in formulating the content, with suggested stock language.
  - This policy is dated 2022 and is written for demos, livestreams, and API co-authored works. Its reach to ordinary ChatGPT output posted publicly is not explicit in the current text.

### 4.8 Consumer versus business terms (EVIDENCE FOUND)

- Individual consumer accounts are governed by the Terms of Use. Consumers can opt out of training.
- API, ChatGPT Enterprise, ChatGPT Business, and ChatGPT for Clinicians users are governed by the OpenAI Services Agreement. Under that agreement, OpenAI will only use Customer Content as necessary to provide the Services and will not use Customer Content to develop or improve the Services unless the customer explicitly agrees. Business and API customers also receive a contractual IP indemnity for Output; consumers do not.

### 4.9 Historical versions (EVIDENCE FOUND)

- Current Terms of Use: effective 2026-01-01; previous version 2024-12-11.
- The ownership clause ("you own the Output; we hereby assign to you all our right, title, and interest, if any") and the "What you cannot do" list are word-for-word the same in the 2024-12-11 version.
- Earlier lineage (2023-12-14 version, updated 2023-11-14) already contained the same ownership assignment and prohibition list.
- Jan/Feb 2024 updates were described as clarifying "your ownership rights in relation to input and output."
- Business/API side: OpenAI Services Agreement, effective 2026-01-01; previous 2025-05-01.
- Usage Policies changelog: 2026-12-17 (cryptography-attack prohibition), 2026-10-21 (training-on-outputs restrictions clarified, child-safety and high-stakes use, national security/law-enforcement and intermediary approvals, effective 2026-11-20), 2025-10-29, 2025-01-29, 2024-01-10, 2023-02-15.
- No official changelog exists for the 2026-01-01 Terms of Use rewrite. The absence of substantive ownership change is inferred by comparing the archived 2024-12-11 text, not from an official "what changed" summary.

## 5. GitHub contribution investigation

### 5.1 Commit and author statistics (EVIDENCE FOUND)

- Total commits on current branch: 229.
- Machine-readable provenance list: legal-review/ai_marked_commits.json (75 unique AI-marked commits, with SHA, date, author name, subject, and marker types).
- First commit: 8e3b93315b2acc835de25b8ab791b7709a610150 (2026-12-15), "v0.13.0 reconstructed baseline: extension from release ZIP".
- Latest commit: 5766ad2e70bda1755a592409ba43c36ab01e3f5c (2026-12-21).
- Unique commit author identities: khem73 <[REDACTED — owner email on file]> and Freebuff <dev@freebuff.com>.
- Unique committer identities: same two.
- 217 commits authored by khem73 <[REDACTED — owner email on file]>.
- 8 commits authored and committed by Freebuff <dev@freebuff.com> (2026-12-20, Sprints 15-19): SPRINT 15 end-to-end context moderation integration; Final SHA update; Sprint 16 reliability, video pipeline and performance qualification; Sprint 17 security, privacy, supply-chain and production readiness; Sprint 18 AI capability lab, model bake-off and contextual inference engine; Update Sprint 18 final SHA; Sprint 19 integrate AI orchestrator into offscreen runtime; and one further SHA update. These 8 commits touch extension/ (20 file changes), tools/ (16 file changes), and many sprint report files.

### 5.2 Commits mentioning AI tools (EVIDENCE FOUND)

No commit subject line mentions Codebuff, Freebuff, ChatGPT, OpenAI, Copilot, Claude, or Buffy. The AI tool names appear only in commit message bodies, as co-author trailers and "Generated with" lines.

Counts of commits whose full message contains the term (case-insensitive):

| Term | Commits |
|---|---|
| "codebuff" | 33 |
| "freebuff" | 42 |
| "chatgpt" or "openai" | 0 |
| "copilot" | 0 |
| "claude" | 0 |
| "gpt" | 0 |
| "buffy" | 1 |
| "generated with" | 66 (33 "Generated with Codebuff" + 33 "Generated with Freebuff") |

### 5.3 AI co-author trailers (EVIDENCE FOUND)

75 of 229 commits (about 33 percent) carry at least one AI co-author trailer or "Generated with" marker. The count of 75 is the number of unique commits; commits carrying more than one marker are counted once. See legal-review/ai_marked_commits.json for the full list of SHAs and marker types. Of these 75, 70 were authored by khem73 <[REDACTED — owner email on file]> and 5 by Freebuff <dev@freebuff.com>.

| Marker | Commits |
|---|---|
| Co-Authored-By: Codebuff <noreply@codebuff.com> | 33 |
| Co-Authored-By: Freebuff <noreply@freebuff.com> | 41 |
| Co-authored-by: Buffy <buffy@freebuff.ai> | 1 |
| "Generated with Codebuff" | 33 |
| "Generated with Freebuff" | 33 |

Date range of AI-marked commits: 2026-12-15 (first commit) through 2026-12-21.

The co-author email addresses are noreply addresses (noreply@codebuff.com, noreply@freebuff.com, buffy@freebuff.ai). These are tool identities, not legal entities claiming ownership. The trailers record that an AI tool participated in producing the commit. They do not by themselves establish which lines were human-written and which were machine-generated, nor do they transfer or assign copyright.

Limitations of co-author footers as evidence:

- A co-author trailer is a metadata claim added by the committing tool. It is not a signed legal statement.
- It does not identify the human who reviewed or accepted the change.
- It does not identify which files or lines were generated.
- It does not establish ownership or authorship under copyright law.
- It can be added or omitted at the discretion of the person making the commit.

### 5.7 Commit attribution versus authorship and ownership (EVIDENCE FOUND)

Repository commit attribution records who made the commit and which tool co-authored it. It is not the same as actual authorship of the code, and it is not the same as legal copyright ownership.

- A commit author line records the identity used to make the commit. It does not prove who wrote every line.
- A co-author trailer records that a tool participated. It does not identify which lines were generated, nor who reviewed or accepted them.
- Neither establishes copyright ownership under applicable law.
- The reconstructed baseline commit (8e3b93315b2acc835de25b8ab791b7709a610150) reconstructs a prior state from a release ZIP. It does not prove the identity of the original author of every file in that baseline.

### 5.4 Types of work in AI-marked commits (EVIDENCE FOUND)

AI-marked commits touched files across the repository. Aggregate file-change counts by top-level location:

- tools/ : 341 file changes (build scripts, tests, SBOMs, scan reports, qualification reports).
- extension/ : 162 file changes (browser extension source, rules, assets).
- evidence/ : 67 file changes.
- V014_UI_SCREENSHOTS/ : 26.
- demo/ : 11.
- store/ : 10.
- assets/ : 4.
- Root-level files: many documentation and report files (CHANGELOG.md, README.md, ARCHITECTURE.md, and numerous sprint and phase reports).

Implementation contributions are concentrated in extension/ and tools/. Testing contributions are concentrated in tools/ (test scripts and test reports). Documentation contributions are concentrated in root-level Markdown files.

No per-file or per-block origin tracking exists. The exact origin of each generated code block is not recorded.

### 5.5 Reconstructed baseline (EVIDENCE FOUND)

The first commit, 8e3b93315b2acc835de25b8ab791b7709a610150 (2026-12-15), is titled "v0.13.0 reconstructed baseline: extension from release ZIP". This commit reconstructs a prior state from a release ZIP. It is not original pre-reconstruction history. It does not prove the identity of the original author of every file in that baseline. OWNER-REPORTED and repository-documented context only.

### 5.6 ChatGPT in commit history (EVIDENCE FOUND)

The repository does not explicitly acknowledge ChatGPT in any commit message inspected. Zero commits contain "chatgpt" or "openai". This absence is not proof that no code-related assistance occurred. It only means ChatGPT assistance is not recorded in Git metadata.

### 5.8 Commits authored by Freebuff <dev@freebuff.com> (EVIDENCE FOUND)

Eight commits were authored and committed by `Freebuff <dev@freebuff.com>` on 2026-12-20 (Sprints 15-19). Author and committer identity for all eight: `Freebuff <dev@freebuff.com>`. The identity behind this account is NOT VERIFIED; no legal identity is inferred. Changed files are listed per commit.

| # | SHA | Date | Subject | Changed files |
|---|---|---|---|---|
| 1 | `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23` | 2026-12-20 | Sprint 15: end-to-end context moderation integration | SPRINT15_BROWSER_E2E_REPORT.md, SPRINT15_END_TO_END_MODERATION_REPORT.md, SPRINT15_FALSE_POSITIVE_REPORT.md, SPRINT15_KNOWN_LIMITATIONS.md, SPRINT15_MODERATION_ACCEPTANCE_MATRIX.json, SPRINT15_VIDEO_PIPELINE_REPORT.md, extension/background.js, extension/content.css, extension/content.js, extension/moderation_policy.js, extension/policy.js, extension/settings.js, extension/temporal_moderation.js, tools/model_free_bg_test.mjs, tools/sprint15_moderation_integration_test.mjs |
| 2 | `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d` | 2026-12-20 | Update final SHA in Sprint 15 report | SPRINT15_END_TO_END_MODERATION_REPORT.md |
| 3 | `76764360d6692665f5b742b5e3a20ef249a61036` | 2026-12-20 | Sprint 19: integrate AI orchestrator into offscreen runtime | extension/ai_orchestrator.js, extension/background.js, extension/model_capabilities.js, extension/moderation_policy.js, extension/offscreen.js, extension/policy.js, tools/model_bakeoff.py, tools/sprint19_nudenet_benchmark.json |
| 4 | `ad6225a976bc53a4212e66ed57885b3eb0505a87` | 2026-12-20 | Sprint 16: reliability, video pipeline and performance qualification | SPRINT16_ACCEPTANCE_MATRIX.json, SPRINT16_BROWSER_PARITY_REPORT.md, SPRINT16_DEFECT_AND_ROOT_CAUSE_REPORT.md, SPRINT16_PERFORMANCE_REPORT.md, SPRINT16_RELIABILITY_REPORT.md, SPRINT16_STRESS_TEST_REPORT.md, SPRINT16_VIDEO_PIPELINE_REPORT.md, extension/background.js, extension/offscreen.js, tools/sprint16_reliability_test.mjs |
| 5 | `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7` | 2026-12-20 | Sprint 18: AI capability lab, model bake-off and contextual inference engine | MODEL_CARD_TEMPLATE.md, SPRINT18_HANDOVER.md, extension/ai_orchestrator.js, extension/model_capabilities.js, extension/model_consensus.js, extension/moderation_policy.js, extension/temporal_moderation.js, tools/false_positive_eval_suite.json, tools/model_bakeoff.py, tools/model_benchmark_manifest.schema.json, tools/model_benchmark_test.py, tools/model_capability_test.mjs, tools/model_consensus_test.mjs, tools/model_orchestrator_test.mjs, tools/model_training_config.schema.json, tools/sprint18_nudenet_benchmark.json, tools/sprint18_phase_a_regression_test.mjs |
| 6 | `c3f337b622309ff516c0bf6e67e90d2adcd398d7` | 2026-12-20 | Sprint 17: security, privacy, supply-chain and production readiness | SPRINT17_AGPL_OWNERSHIP_READINESS.md, SPRINT17_DEPENDENCY_SUPPLY_CHAIN_REPORT.md, SPRINT17_FINAL_ACCEPTANCE_MATRIX.json, SPRINT17_GO_NO_GO_DECISION.md, SPRINT17_PRIVACY_NETWORK_AUDIT.md, SPRINT17_RELEASE_BUILD_REPORT.md, SPRINT17_SECURITY_TEST_REPORT.md, SPRINT17_SECURITY_THREAT_MODEL.md, tools/sprint17_security_test.mjs |
| 7 | `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85` | 2026-12-20 | Update Sprint 18 final SHA | SPRINT18_HANDOVER.md |
| 8 | `fd1956bf553bc37dce17b557af4f2e467f7e0583` | 2026-12-20 | Final SHA update | SPRINT15_END_TO_END_MODERATION_REPORT.md |

Total changed-file entries across these eight commits: 62.

## 6. ChatGPT contribution record (OWNER-REPORTED)

The project owner reports that ChatGPT assisted with:

- Project planning.
- Technical explanations.
- Development discussions.
- Logo and icon creation.

These are owner statements. They are not independently verified. They are recorded here as OWNER-REPORTED. No commit message, file header, or other repository record corroborates or contradicts them.

Implications noted for legal review:

- If ChatGPT was used for logo and icon creation, the OpenAI image terms apply: the user may not use Visual Capabilities to identify people, infer private information, or reproduce the likeness of any person without express consent and all necessary rights. (EVIDENCE FOUND, from OpenAI Service Terms Section 6.)
- Whether the generated images are copyrightable depends on applicable law. OpenAI's terms assign rights "if any" and "to the extent permitted by applicable law." (EVIDENCE FOUND.)
- Whether any generated image resembles a third-party trademark or copyrighted work is NOT VERIFIED.

## 7. What can be established (summary)

EVIDENCE FOUND:

1. Freebuff and Codebuff are the same company and codebase, renamed (Manicode to Codebuff to Freebuff), operated by Freebuff, Inc.
2. Freebuff, Inc. is the legal operator named in the current and prior Terms of Service.
3. Freebuff's applicable Terms (effective 2026-11-12) state that the user owns the output created using Service, including generated code, text, and assets, on free or paid plans, to the extent permitted by applicable law. Freebuff, Inc. does not claim ownership of that output.
4. Freebuff, Inc. receives a non-exclusive, worldwide, royalty-free license to host, reproduce, transmit, modify, and otherwise process Content, including for advertising, limited Codebase Evaluation, and AI-training uses described in the Privacy Policy. That license is sublicensable for Content submitted through a model or feature labelled for AI training.
5. Freebuff disclaims all warranties, including non-infringement, and the user indemnifies Freebuff, Inc. for third-party claims caused by Content that violates another person's rights, among other causes. Output is stated to be possibly false, insecure, incomplete, or infringing.
6. OpenAI's applicable Terms of Use (effective 2026-01-01) state that the user owns the Output, and OpenAI assigns to the user all of OpenAI's right, title, and interest, if any, in and to Output, to the extent permitted by applicable law. The assignment is non-exclusive; other users may receive similar output.
7. OpenAI restricts: selling or distributing the Service itself; programmatic extraction of data or Output; representing Output as human-generated; using Output to develop competing models; and using Output relating to a person for decisions with legal or material impact.
8. OpenAI's Codex terms warn that Output may be subject to third-party licenses, including open source licenses. ChatGPT Voice Output is non-commercial only and is excluded from the assignment. Image and video output may not reproduce a person's likeness without express consent and all necessary rights.
9. OpenAI's Usage Policies bar using outputs to harm others, using likenesses without consent, academic dishonesty, and using outputs to train competing models. Operating a model-access intermediary platform requires prior approval.
10. OpenAI's Sharing and Publication Policy requires attribution and AI disclosure for social media, livestreaming, demonstrations, and API co-authored works.
11. 75 of 229 commits (about 33 percent) in this repository carry an AI co-author trailer or "Generated with" marker, spanning 2026-12-15 through 2026-12-21. Commit authorship is recorded as khem73 for 217 commits and Freebuff <dev@freebuff.com> for 8 commits. Commit attribution is not the same as actual authorship or legal copyright ownership (see Section 5.7).
12. 8 commits were authored and committed by Freebuff <dev@freebuff.com> (2026-12-20, Sprints 15-19), touching extension/ and tools/ and many report files.
13. No per-file or per-block origin tracking exists. The exact origin of each generated code block is not recorded in the repository.
14. No contributor license agreements, contractor agreements, invoices, delivery records, or written permissions were found in the repository. This is recorded as an absence of evidence, not as proof of absence.
15. If the repository was connected to Freebuff Cloud, the Repository Contribution Terms may grant Freebuff, Inc. a nonexclusive license to copy, prepare, and license the contribution to partners for commercial AI training and evaluation, with the user retaining ownership.

OWNER-REPORTED:

16. The project owner reports using the Freebuff mobile app for direct GitHub editing and generated code copied into the project.
17. The project owner reports using ChatGPT for project planning, technical explanations, development discussions, and logo and icon creation.
18. The project owner's age and legal capacity are described in repository documents as minor. NOT VERIFIED; see Section 8.

NOT VERIFIED:

19. Whether Freebuff, Inc. is the same Delaware entity as Codebuff, Inc. / Manicode Inc. 5231734 (registry not checked; budget 0).
20. Whether the output-ownership clause existed in the Codebuff-era Terms (2024-10-09) or in earlier Freebuff Terms (2026-07-22, 2026-09-02).
21. Whether the repository was connected to Freebuff Cloud, and on what dates.
22. Whether Content was submitted through a model or feature labelled for AI training.
23. Whether the user held a free or paid Freebuff plan, and the account creation date.
24. Whether the user held a free or paid ChatGPT plan, and the account creation date.
25. Whether training opt-out was enabled for ChatGPT.
26. Whether ChatGPT was used for logo or icon creation, and the prompts and outputs involved.
27. Whether any generated image reproduced a real person's likeness or a third-party trademark.
28. Whether any AI-generated code reproduces third-party copyrighted or open-source code.
29. The exact origin of each generated code block (Freebuff versus ChatGPT versus human-written).
30. Whether any AI-generated code was reviewed, modified, or tested by a human before inclusion.
31. The identity behind Freebuff <dev@freebuff.com> as a commit author: whether it is the tool operating under a developer account, a separate person, or the project owner using a different identity. NOT VERIFIED.
32. The user's region and whether the Europe Terms of Use apply.

## 8. Missing evidence

- Freebuff account records: plan, dates, repository connection, contribution terms acceptance, training-labelled feature use.
- ChatGPT account records: plan, dates, training opt-out, image generation history.
- Code provenance per block: Freebuff versus ChatGPT versus human-written. Not tracked; must be recorded going forward.
- Freebuff minimum-age compliance: the repository's own documents describe the owner as a minor, while the Freebuff Terms require users to be at least 18. NOT VERIFIED; requires resolution by a qualified legal reviewer.
- Signed contributor or contractor agreements, if any.
- Invoices or delivery records for contractor work.
- Written permission or policy for AI-assisted generated code.
- Asset creation records for icons and logos.
- Parent or guardian ownership confirmation, if the owner is a minor.
- Independent legal opinion on model licence.
- Training-data rights audit.
- OISD GPL-3.0 compatibility review.
- StevenBlack upstream contributor terms verification.
- Modification notices and corresponding-source availability plan.
- Transitive runtime component verification against the staged build.

## 9. Questions requiring independent legal review

1. Does the project owner meet the minimum age (18) required by the Freebuff Terms, given the repository documents describe the owner as a minor? If not, are the Terms, including the output-ownership and license clauses, voidable or unenforceable against the owner? (REQUIRES INDEPENDENT LEGAL REVIEW)
2. Does the Freebuff output-ownership clause ("to the extent permitted by applicable law") confer usable rights in jurisdictions that do not recognise copyright in AI-generated material? (REQUIRES INDEPENDENT LEGAL REVIEW)
3. Was the repository connected to Freebuff Cloud, and if so, what is the scope and duration of the license granted under the Repository Contribution Terms? (REQUIRES INDEPENDENT LEGAL REVIEW)
4. Does any AI-generated code in the project reproduce third-party copyrighted or open-source code, and what is the effect of the OpenAI Codex warning ("may be subject to third party licenses, including open source licenses")? (REQUIRES INDEPENDENT LEGAL REVIEW)
5. Do the ChatGPT image generation terms permit commercial use of generated logos and icons, and does local copyright law recognise copyright in those images? (REQUIRES INDEPENDENT LEGAL REVIEW)
6. Are there attribution or AI-disclosure obligations under the OpenAI Sharing and Publication Policy for this project's use of ChatGPT output? (REQUIRES INDEPENDENT LEGAL REVIEW)
7. What is the effect of the Freebuff indemnification clause on the project owner if third-party claims arise from AI-generated code or assets? (REQUIRES INDEPENDENT LEGAL REVIEW)
8. Are there any obligations under the OpenAI Usage Policies (competing models, intermediary platforms) that affect this project? (REQUIRES INDEPENDENT LEGAL REVIEW)
9. What records should be created and retained going forward to establish code provenance for AI-assisted contributions? (REQUIRES INDEPENDENT LEGAL REVIEW)
10. Is Freebuff, Inc. the same legal entity as Codebuff, Inc. / Manicode Inc. 5231734, and what is the effect of any rename on the Terms? (REQUIRES INDEPENDENT LEGAL REVIEW)
11. What is the legal status of the 8 commits authored by Freebuff <dev@freebuff.com> with respect to ownership and authorship? (REQUIRES INDEPENDENT LEGAL REVIEW)

## 10. Constraints and budget

- Budget: 0 (zero) currency units. No licences purchased. No paid consultants engaged. No rights holders contacted. No signing performed. No terms accepted on the owner's behalf.
- No legal approval flags were changed. No runtime code, package contents, or distribution authorisation were changed.
- The project remains NO-GO for public distribution.
- All findings are based on publicly available terms, official sources, and repository history. Private account records were not available and are listed as unknowns, not assumed. Dates of first use were not invented.