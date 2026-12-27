# Contractor work order — rights, provenance and release-clearance review

**Prepared:** 27 December 2026  
**Project:** PornGuard AI  
**Repository:** https://github.com/khem73/PornGuard-AI  
**Status:** Scope for parent/guardian review and contractor quotation. Not an offer, signed engagement, payment authorization, legal opinion or distribution authorization.

## Important contracting and access boundary

The project owner is under 18. The current Freebuff Terms require Service users to be at least 18. A parent/guardian or other genuinely eligible adult must be the contracting party, approve any fee, handle legal correspondence and decide whether any personal/account records may be shared. The minor must not use the Service, reconnect the repository, share credentials, use another person's account, or make representations about account eligibility.

Contractors must not receive passwords, API keys, access tokens, private account recovery details or unnecessary identity documents. Any provider-held account records must be obtained by the parent/guardian using the provider's approved privacy/records procedure. Do not place personal identity or private account records in this public repository.

No contractor may acquire, download, retain or circulate explicit sexual imagery for this audit. Review metadata, licence texts, source records, existing manifests and non-explicit code only. If evidence cannot be verified without collecting such material, stop and ask the adult operator and counsel for an alternative.

## Summary of engagement

Engage independent specialists for two separately reportable workstreams. A single firm may undertake both only if it has the necessary qualifications and confirms independence/conflicts.

### Workstream A — independent copyright / AI training-data counsel

**Required expertise**
- Qualified practising copyright/IP lawyer in the principal distribution jurisdiction(s), with demonstrated experience in copyright licensing, software/model distribution and AI training-data matters.
- For any non-India distribution jurisdictions, obtain suitably qualified local counsel or clearly limit the opinion to jurisdictions the reviewer is qualified to assess.
- Written conflict check and independence declaration. The reviewer must not be affiliated with NotSoCompany, Freebuff, project contributors or a financial interest in the model.

**Exact asset in scope**

| Field | Pinned value |
|---|---|
| Model | NotSoSafety Vision Nano v0.10-preview FP32 ONNX |
| Repository revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` |
| Training run recorded by project | `s1-v5.1-nano` |
| ONNX SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` |
| ONNX size | 19,870,256 bytes |
| Weight-file permission | Publisher confirmed Apache-2.0 redistribution for this exact export, subject to LICENSE/NOTICE. This does not grant rights to training images. |

**Documents supplied**
- `NOTSOSAFETY_TRAINING_DATA_RIGHTS_AUDIT_2026-12-27.md`
- `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md`
- `legal-review/NOTSOSAFETY_PUBLISHER_REDISTRIBUTION_CONFIRMATION.md`
- `legal-review/NOTSOSAFETY_V010_PUBLISHER_DOSSIER_REQUEST_2026-12-27.md`
- `legal-review/NOTSOSAFETY_V010_INDEPENDENT_COUNSEL_BRIEF_2026-12-27.md`
- Pinned publisher response: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb

**Required tasks**
1. Verify model identity, pinned revision, exact ONNX hash and all notices.
2. Determine the actual jurisdictions for collection, copying, preprocessing, training/distillation, publisher operations and extension distribution. Provide a jurisdiction matrix; do not assume a US fair-use position governs all territories.
3. Review the exact Nano run—not a sibling Small/Large checkpoint—for the inventory of 19 declared source names and the stated 514,070 image count (248,517 synthetic/rendered; 265,553 real).
4. Reconcile the 62,391 CREDITS records (62,376 image records and 15 dataset-level records) with the run inventory. Investigate e621 and Danbooru appearing in the manifest but not in the parsed credits records.
5. Assess source-specific licence/permission and restrictions, including CC BY-SA, any non-commercial/no-derivatives restrictions, the ISIC CC-BY-NC discrepancy and the COCO exclusion claim.
6. Assess the provenance and licences of all synthetic/rendered items, including generator models, templates, prompts, reference assets and other source material.
7. Verify teacher/student lineage, upstream checkpoints, distillation data and teacher outputs.
8. Review the publisher's actual legal basis for any source used without an individual licence, distinguishing rights held/obtained from statutory exceptions or defences. Assess relevant Indian law and every additional territory actually targeted; add local counsel where needed.
9. Review opt-outs, complaints, removal, unlearning/retraining, checkpoint withdrawal and downstream notification obligations.
10. Review separate model-component and ONNX Runtime notices only to the extent relevant to the combined distribution; distinguish those from training-data rights.

**Required written deliverable**
A dated, signed legal memorandum that:
- names the lawyer(s), jurisdiction(s), credentials and conflict check;
- lists every source and record reviewed, with links, dates and hashes;
- identifies missing records and assumptions;
- gives a reasoned source-by-source and jurisdiction-by-jurisdiction analysis;
- separately addresses free browser-store distribution and any paid/commercial distribution actually intended;
- provides an explicit **GO**, **CONDITIONAL GO** or **NO-GO** for the exact model hash and defined release scope;
- lists any exclusions, notices, conditions, mitigations or further evidence required.

A generic licence summary, informal email, automated scan or statement that model weights are Apache-2.0 is not an acceptable deliverable. If key data are unavailable, the memorandum must say so and give a conditional/no-go result rather than infer clearance.

## Workstream B — independent software provenance and licence auditor

**Required expertise**
- Independent software IP/provenance auditor or software licensing specialist experienced with Git history, AI-assisted code records, open-source compliance and source-code similarity review.
- Must disclose conflicts and must not be the original Freebuff contributor or the person who authored the reviewed code.

**Exact commit set to inspect**

| Short SHA | Full SHA |
|---|---|
| `0ff40e1` | `0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23` |
| `73a0ef6` | `73a0ef6cb66d180e7895eba29dc5aa19eede3d1d` |
| `7676436` | `76764360d6692665f5b742b5e3a20ef249a61036` |
| `ad6225a` | `ad6225a976bc53a4212e66ed57885b3eb0505a87` |
| `c13a3e7` | `c13a3e740cf89a66f7d5743b3e524c29a3bf93d7` |
| `c3f337b` | `c3f337b622309ff516c0bf6e67e90d2adcd398d7` |
| `c46f0ef` | `c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85` |
| `fd1956b` | `fd1956bf553bc37dce17b557af4f2e467f7e0583` |

**Required tasks**
1. Independently reproduce the parent-to-commit diffs and verify file paths, dates, author/committer metadata and commit messages.
2. Produce a file-level and, where technically possible, line-level provenance map. Explicitly distinguish what Git proves from what it cannot prove.
3. Identify original project code, Freebuff-attributed code, manual edits, third-party snippets, copied templates, generated assets and material whose origin cannot be established. Do not assume that every line in a Freebuff-authored commit is a protectable Freebuff output.
4. Run a source-similarity and third-party licence review against likely upstream components and existing project dependencies. Record matches and evidence; do not make unsupported claims based only on similarity scores.
5. Verify root/extension AGPL-3.0 notices, corresponding-source archive, modifications notices, source offer/publication method, and component NOTICE/LICENSE obligations for the exact candidate package.
6. Map each identified contribution to the relevant Freebuff terms version only after the provider supplies or verifies the exact historical version and session/feature records.
7. Produce a schedule of unresolved rights questions for counsel; do not issue legal conclusions outside the auditor's qualifications.
8. If and only if counsel finds an ownership issue that cannot be cleared, propose a **separate, independently controlled clean-room replacement**: a spec author prepares a functional specification without copying protected expression; an independent implementer who has not reviewed the original source implements it; maintain separate workspaces, logs and commit history; use independently sourced dependencies; and have the result reviewed for functional parity and similarity. This is an optional fallback, not an automatic shortcut or retroactive cure.

**Required deliverables**
- Reproducible commit/file provenance report with hashes and scripts/commands used.
- Third-party component/licence report and SBOM for the exact candidate.
- Source similarity report with methodology, limitations and manual review findings.
- Issue list mapped to LB-08–LB-17.
- If requested, a clean-room specification and separately authored implementation evidence; do not replace production code without a separate approved change review.

## Workstream C — provider records / privacy liaison (may be performed by counsel)

This workstream must be **parent/guardian-led**. The contractor may advise on the records request but must not log into the Service, impersonate the account holder, reconnect the repository, or seek to circumvent the current age requirement.

Ask Freebuff through `support@freebuff.com` or its verified privacy/legal channel for:
- exact archived Terms, Privacy Policy and model/feature notices for relevant dates;
- account/workspace/repository connection dates and scopes;
- Codebase Evaluation records for the repository;
- session/model/feature identifiers and whether any AI-training feature was used;
- data categories, model-provider recipients and disclosures;
- separate contributor agreement/assignment/CLA or written confirmation that a reasonable records search found none;
- registered legal-mail address and authorized legal contact;
- parent/guardian-authorized access/deletion procedure, retention exceptions and downstream/model data handling.

The existing prepared draft is in the conversation history. Do not send private identity records by ordinary email. Ask for a secure verification channel and provide only the minimum information necessary. The guardian should decide whether to request access, deletion, restriction or both after understanding possible retention and model-training consequences.

## Independence, procurement and safety rules

Before engagement, the parent/guardian should:
1. Obtain written scope, qualifications, jurisdictional coverage, conflict declaration, fee quote, confidentiality terms and deliverable list.
2. Confirm who the actual contracting adult is and who will pay; do not create obligations or accept fees until approved by the adult.
3. Ask whether the provider can issue a signed written report, not just verbal advice.
4. Require source citations, document hashes, evidence tables, assumptions and uncertainty labels.
5. Prohibit unsupported clearance, backdated consent, false declarations, use of another person's identity, or fabricated evidence.
6. Prohibit uploading personal account records, credentials, private identifiers, secrets, or explicit images to the public repository or contractor workspace.
7. Require written permission before any contractor changes production code, merges a PR, publishes a package or submits a store listing.

No timeline is promised. The provider dossier and historical records may not exist or may not be made available. A contractor cannot manufacture rights that neither the project nor the publisher holds.

## Acceptance criteria and release decision

The work is accepted only when:
- all workstream deliverables are provided in writing;
- every finding is tied to exact source evidence and applicable dates/hashes;
- unverified claims are marked unknown;
- counsel explicitly decides whether the exact pinned AI model may be distributed for the defined territories and product use;
- the software auditor identifies any third-party or contributor issue with a concrete resolution path;
- the parent/guardian and the responsible publisher/operator review the exact final package hash and required declarations.

If the publisher cannot produce sufficient training-data records, or counsel cannot give an affirmative opinion on the available evidence, the AI-enabled candidate remains **NO-GO**. A separate model-free package may be evaluated under its own scope; that does not clear the AI model's training data.

## Current project flags

- `training_data_cleared=false`
- `public_distribution_authorized=false`

This work order does not change either flag, authorize release, or commit the project to hiring or paying a contractor.
