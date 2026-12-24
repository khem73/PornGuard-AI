# LB-17 AI Disclosure Review — Candidate-Specific Preliminary Assessment

Date: 2026-12-24
Status: **PRELIMINARY / NOT CLEARED**
Repository: `khem73/PornGuard-AI`
Working branch: `work/ai-production-candidate-20261224`
Candidate: PornGuard AI 0.16.0 AI-enabled review candidate
Candidate source commit: `312c15866d3cfe2f718c7a65b23bd2da45de7b87`
Candidate package SHA-256: `d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e`

## 1. Scope and evidence examined

This assessment is limited to the exact candidate identified above and the repository records currently available on the working branch.

Evidence examined:
- `FINAL_MASTER_BLOCKER_REGISTER.json` (blob `b46b71caa13e3dedf352ab36114fd6a6ed861602`).
- `AI_TOOL_PROVENANCE_RECONCILIATION.md` (blob `4a4250a7050858fc811836820dac9b5f16d30bb0`).
- `README.md` (blob `806a150b04daa0717e939f14bc688fc5d6e74df4`).
- `store/privacy.html` (blob `05b38567a34e728f81ee842b00c9ac5219c49f7d`).
- Freebuff email thread `1a26df1d62666ea2`, including the 2026-12-24 Support Bot response.

## 2. AI tool provenance currently recorded

The repository reconciliation states:
- 84 commits carry AI-tool markers (79 attributed in the register to khem73 and 5 to a Freebuff dev identity).
- Markers include Freebuff co-author, gen-Freebuff, Codebuff, gen-Codebuff and Buffy. These marker counts overlap and must not be added as unique commits.
- The reconciliation reports no ChatGPT/OpenAI/Copilot/Claude/GPT commit subjects.
- File-level provenance is being tracked, but commit metadata does not establish copyright ownership or line-level authorship.

This is a repository-record summary, not an independently verified account of every tool interaction. Any additional AI tools used outside marked commit metadata must be disclosed by the project owner/relevant contributors to the reviewer.

## 3. Product and candidate disclosures observed

The README describes:
- Chromium browser extension;
- local-first content moderation using website/keyword rules and an optional on-device image classification path;
- NotSoSafety Vision Nano v0.10-preview under a publisher-declared Apache-2.0 licence;
- ONNX Runtime Web;
- no bundled default adult-domain list in this candidate;
- no claim of universal protection or measured real-world precision/recall.

The candidate privacy draft says:
- image/video processing and model inference are intended to occur locally;
- page URL/title/visible text may be read locally for enabled keyword checks, subject to bounds and consent;
- media may be fetched from original hosts with credentials omitted, no referrer and no-store;
- model and ONNX assets are bundled;
- training-data rights remain unresolved;
- the draft is explicitly not approved for publication and lacks final operator identity/contact and retention commitments.

These are product/privacy statements. They do not, by themselves, satisfy AI-tool disclosure requirements imposed by a service provider, marketplace, or law.

## 4. Freebuff terms evidence

On 2026-12-24, Freebuff Support Bot stated that Freebuff is provided by Freebuff, Inc. and that use, including generated or edited code, is governed by the Terms of Service version effective on the relevant date. The response said the exact historical terms, generated-code rights and exceptions, legal-contact address, and historical Freebuff Cloud repository connection had been forwarded to the team.

No substantive written answer to those remaining questions was present in the reviewed thread at the time of this assessment. The current terms page is not treated as proof of the terms applicable to earlier commits. The applicable historical terms and any disclosure obligations therefore remain unresolved.

## 5. Distribution-channel review status

The target channels under consideration are:
- Chrome Web Store;
- Microsoft Edge Add-ons.

This review did **not** establish a current, authoritative, candidate-specific policy determination for either store regarding:
- disclosure of AI-generated or AI-assisted source code;
- disclosure of AI-generated imagery/icons or other assets;
- disclosure of on-device machine-learning functionality to users or reviewers;
- marketplace declarations, privacy/data-use forms, or reviewer-facing statements.

No marketplace disclosure requirement is inferred or invented here. The current store submission metadata and policy versions applicable on the submission date must be checked by a qualified reviewer before submission.

## 6. Required closure actions

1. Obtain the historical Freebuff/Codebuff/Buffy terms effective on the dates of the AI-marked commits.
2. Obtain written clarification from Freebuff on generated-code rights, applicable exceptions, attribution/disclosure duties, and the historical Cloud/repository connection.
3. Reconcile the complete AI tool inventory, including tools used outside commit markers and any generated assets.
4. Review current Chrome Web Store and Microsoft Edge Add-ons policies and submission declarations against the exact 0.16.0 package and store listing.
5. Prepare consistent user-facing and reviewer-facing disclosures. Do not claim that AI was or was not used beyond what the evidence supports.
6. Obtain qualified reviewer sign-off on the applicable terms and channel obligations.
7. Re-check the final store listing and privacy notice against the exact package hash before any submission.

## 7. Result

**FAIL — LB-17 NOT CLEARED.**

Useful provenance and product disclosures exist, and the Freebuff provider identity has been partially confirmed. However, the historical terms governing AI-generated code and the candidate-specific disclosure requirements for the intended distribution channels have not been established. This report is a preliminary engineering evidence map, not legal advice or marketplace approval.

No change is made to `public_distribution_authorized`; it remains `false`.


---

## Candidate-specific engineering reconciliation (24 December 2026)

The following engineering-document corrections were committed after reviewing the exact 0.16.0 AI-enabled candidate and its current disclosure file:

- Candidate source commit: `d83262e0a29d4df31f1d4e591b8ba76500ad3c33`.
- Candidate ZIP SHA-256: `d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e`.
- Candidate-specific engineering privacy disclosure: `store/privacy.html`. It describes bundled local NotSoSafety/ONNX inference, supported media retrieval from original hosts, consent-gated bounded page-information checks, local storage and media-verdict retention, and disabled remote updates.
- Chrome Web Store and Edge Add-ons disclosure drafts were rewritten to match this candidate's AI-enabled scope and no-default-domain-list limitation. Stale statements implying a default adult-domain list or model-free behavior were removed from those drafts.
- `PUBLIC_BETA_PRIVACY_NOTICE.md` is now explicitly labelled historical/model-free and directs reviewers away from reusing it for this AI-enabled candidate.
- Exact-package browser acceptance for workflow 104 completed successfully: Chrome 30/30 and Edge 30/30 on the candidate ZIP.

These are engineering-document consistency corrections only. They do not establish current marketplace policy requirements, the historical AI-service terms, a final privacy-policy URL, operator identity/contact, retention commitments, legal sufficiency, or qualified reviewer approval. The drafts remain unsubmitted and the candidate remains unauthorized for public distribution.

**LB-17 result remains OPEN.** A qualified reviewer must still verify current Chrome Web Store and Edge Add-ons policies and declarations against the final package and listing, confirm historical AI-tool disclosure obligations, and sign off before submission.
