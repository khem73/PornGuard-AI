# Independent counsel brief — NotSoSafety Nano v0.10-preview training-data rights

**Prepared:** 27 December 2026  
**Purpose:** commission an independent written assessment of the exact model and intended browser-extension distribution.  
**Status:** factual briefing only; not legal advice, a legal opinion, or a clearance decision.

## 1. Question to be answered

Can the exact NotSoSafety Vision Nano v0.10-preview FP32 ONNX checkpoint identified below be embedded and distributed as part of a public browser extension that classifies user-visible media locally, without hosting or redistributing the training images, for the proposed distribution territories and business model?

The reviewer must reach a written **GO**, **CONDITIONAL GO**, or **NO-GO** conclusion for the defined use, identify the jurisdictions considered, state assumptions, and list any missing evidence or mitigations. The reviewer should not treat an Apache-2.0 model-file licence as proof that all underlying training material was lawfully used.

## 2. Exact artifact under review

| Field | Value |
|---|---|
| Publisher/repository | NotSoCompany / `notsosafety-vision-nano` |
| Model release | Vision Nano v0.10-preview FP32 ONNX |
| Pinned repository revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` |
| Training run identifier recorded by project | `s1-v5.1-nano` |
| Artifact path | `onnx/notsosafety-vision-nano.fp32.onnx` |
| Artifact size | 19,870,256 bytes |
| SHA-256 | `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675` |
| Model-file licence | Apache-2.0, subject to pinned LICENSE/NOTICE |
| Intended integration | ONNX model packaged in a browser extension; inference runs locally in the user's browser |
| Initial commercial model | Free public extension; any paid distribution or monetization should be assessed separately before use |

The publisher's 22 December 2026 written reply from Dan Soul (@cakedan), a NotSoCompany organization member, expressly confirms that the pinned v0.10-preview ONNX export may be bundled in publicly distributed browser extensions, including paid extensions, under Apache-2.0 with specified LICENSE/NOTICE treatment. The publisher also states that this model-file permission does not grant rights to underlying images and that it cannot guarantee third-party rights clearance for every use.

Primary reply: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb

## 3. Project-side provenance findings (to be independently verified)

The project has reconciled the publisher's Nano v5.1 manifest and the supplied `CREDITS.jsonl.gz`. The following are the project's parsed findings, not publisher-certified legal conclusions:

- Manifest-declared corpus: 514,070 images; 248,517 synthetic/rendered and 265,553 real.
- Declared sources: e621, Danbooru, Wikimedia Commons, Open Images V7, SOHAS weapons, ISIC, PAD-UFES-20, PMC OA, Wellcome Collection, Met Open Access, Dollar Street, Simuletic, COCO, FairFace, WebSight, ScreenSpot, ChartQAPro, BlenderLore and SCFD.
- Credits archive: 62,391 total records, comprising 62,376 image records and 15 dataset-level records.
- The project reconciliation identifies image-level entries for nine sources and dataset-level-only entries for eight sources.
- e621 and Danbooru are named in the training-source manifest but are absent from the parsed credits archive.
- Approx. 10,715 image records are identified as CC BY-SA material across the Wikimedia Commons subset and SOHAS records; the legal consequences for a trained model require analysis.
- The ISIC dataset-level record mentions possible CC-BY-NC material, while the parsed image records show CC-BY and CC0 only.
- The COCO dataset-level record says NC/ND items were excluded per image, but the supplied archive has no per-image records to independently verify that filtering.
- The 248,517 synthetic/rendered items do not have a complete, auditable generation/source manifest in the materials reviewed.
- The exact Nano teacher-to-student lineage and complete run-specific item/source inventory have not been produced to the project.
- The publisher's model-family/source materials refer to artwork used without licences from artists and the publisher's reply disclaims a guarantee of third-party clearance.

The supplied attribution archive is not itself a complete rights dossier. It should be checked against the exact training-run manifest, upstream dataset terms, and any publisher-held records.

## 4. Primary project evidence available

1. `NOTSOSAFETY_TRAINING_DATA_RIGHTS_AUDIT_2026-12-27.md`
2. `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md`
3. `legal-review/NOTSOSAFETY_PUBLISHER_REDISTRIBUTION_CONFIRMATION.md`
4. `legal-review/RIGHTS_AND_DISTRIBUTION_REMEDIATION_PLAN_2026-12-27.md`
5. Exact publisher reply at the HF discussion link above.
6. Pinned model release files, including LICENSE, NOTICE and CREDITS archive.
7. Publisher source overview: https://notsosafety.com/sources

Repository review branch: https://github.com/khem73/PornGuard-AI/tree/verify/ai-candidate-legacy-exclusion-20261224

The separate publisher dossier request asks for the exact Nano inventory, dataset versions/counts, teacher lineage, e621/Danbooru clarification, synthetic provenance, non-commercial/no-derivatives filtering, legal bases, opt-out/removal process and a source-count reconciliation. The assessment should be updated when a written publisher response is received.

## 5. Required independent legal analysis

Please address each question with the factual record and applicable primary authority:

1. **Territorial scope and training acts.** Identify relevant law for acquisition, downloading, storage, preprocessing, augmentation, training, validation, distillation, distribution of model weights, and commercial deployment. At minimum, consider India because the project operator is based there. Identify any additional territories in which the extension will be offered or materially marketed; do not assume that a publisher's US fair-use position is dispositive in India or elsewhere.

2. **Copyright exceptions and permissions.** For each source category, distinguish express licence/permission from a statutory exception or defence. Analyse the actual requirements and limits of any text-and-data-mining, fair-use, fair-dealing, research, or other exception relied upon. Specify whose acts and which territories the exception may cover.

3. **Source terms and restrictions.** Review e621 and Danbooru terms applicable to the exact collection dates and methods; open-data and dataset terms; image-level licence variation; non-commercial/no-derivatives restrictions; and any platform API/website terms relevant to collection and use.

4. **CC BY-SA and model weights.** Assess whether training/distillation using the identified CC BY-SA image subset creates obligations for the resulting weights, whether model weights are an adaptation/derivative work, and what attribution/share-alike or source-offer requirements, if any, apply to distributing the model in an extension.

5. **Synthetic/rendered data.** Determine the rights position of the 248,517 synthetic/rendered items, including generator model licences, source/reference material, prompts, human-created assets, and any retained third-party expression. Identify what additional records are necessary if this provenance cannot be reconstructed.

6. **Teacher/student lineage.** Review the rights and notices for every teacher checkpoint, teacher output, intermediate model, and distillation input that materially contributed to the exact Nano checkpoint.

7. **Personal data, image/person rights and other restrictions.** Assess whether any training sources contain identifiable persons or sensitive imagery and whether privacy, personality, publicity, data protection, contractual or other rights create separate restrictions. This is distinct from copyright and should not be presumed clear by an attribution record.

8. **Downstream distribution and notices.** Confirm the sufficiency of Apache-2.0 LICENSE/NOTICE compliance for the ONNX export, required attribution links, CREDITS treatment, ONNX Runtime and other bundled dependencies, and any restrictions arising from source licences or upstream model components.

9. **Opt-out, removal and complaints.** Assess whether the publisher's opt-out/removal policy is adequate for the proposed downstream use and whether an accepted request requires source deletion, model retraining/unlearning, checkpoint replacement or downstream notification.

10. **Risk and permitted scope.** Provide an artifact-specific conclusion for free public distribution in the identified browser stores, any separate conclusion for paid/commercial distribution, and conditions/mitigations. State clearly if evidence gaps prevent an affirmative opinion.

## 6. Required qualifications and independence

The reviewer should be a qualified copyright/IP lawyer or legal team with demonstrable experience in copyright licensing, software/model distribution and AI training-data questions in the territories assessed. The reviewer should:

- disclose relevant conflicts and confirm independence from the model publisher, project contributors and other interested parties;
- identify the lawyer(s), jurisdiction(s), qualifications and scope of engagement;
- distinguish facts verified directly from statements supplied by the publisher/project;
- list documents reviewed and material documents not produced;
- issue a dated written memorandum with reasoning, legal authorities, assumptions, limitations and a clear conclusion.

An informal message, model licence summary, publisher assurance, automated scan, or project-owner declaration is not a substitute for the requested independent written assessment.

## 7. Evidence still required before the reviewer can reach a final view

- Exact Nano run-specific dataset inventory and versioned source records.
- Complete teacher/student lineage and upstream checkpoint provenance.
- Explanation and auditable records for e621 and Danbooru use or written confirmation they were not used in this run.
- Provenance and licensing of all synthetic/rendered inputs.
- Source/item-level evidence for non-commercial/no-derivatives filtering and applicable CC BY-SA obligations.
- Evidence for per-item filters and any dataset-level-only licence claims.
- Publisher's written description of its legal basis and territorial assumptions for unlicensed-source training.
- Opt-out, takedown, removal and model-version handling documentation.
- Confirmation of exact intended release territories and whether any paid/commercial distribution is planned.

## 8. Decision protocol

- Do not mark `training_data_cleared=true` merely because the publisher has granted permission to redistribute the ONNX export.
- If the dossier is incomplete, the reviewer should record a conditional/no-go finding and identify the exact missing records.
- If the reviewer concludes that a source cannot be cleared for the intended distribution, exclude that source only if the publisher can establish a separately trained/retrained checkpoint that does not depend on it; a documentation-only change is insufficient.
- Any replacement checkpoint must have its own immutable artifact identity, complete provenance, model-file permission, notice package, technical validation and separate written review.
- This brief is for an independent reviewer; it does not authorize distribution or change any project release flag.

## 9. Intended use boundary

The proposed tool is a protective browser extension that locally classifies visual media and blocks or warns on policy-defined adult content. It is not intended to publish, display, host, or redistribute the source training images. That fact should be considered, but it must not be treated as proof that the earlier training acts were lawful or that all third-party restrictions disappear.

**Current project flags remain:** `training_data_cleared=false`; `public_distribution_authorized=false`.


## 10. Primary statutory reference points for counsel (not conclusions)

These official texts are starting points only. Counsel must check the versions in force, territorial reach, implementing national law and relevant case law as of the opinion date.

- **India:** Copyright Act, 1957, Section 52 (official IP India text): https://www.ipindia.gov.in/acts/copyright-act-1957/section-52-2 . The text identifies specified fair-dealing purposes. The reviewer should assess whether the actual training acts, parties and purposes fit any applicable provision; do not assume a general commercial AI-training exception.
- **European Union:** Directive (EU) 2019/790, Articles 3 and 4 (EUR-Lex): https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A32019L0790 . The reviewer should separately assess the scientific-research exception and the broader TDM exception, including lawful access, rights reservations/opt-outs and relevant Member State implementation.
- **United Kingdom:** Copyright, Designs and Patents Act 1988, Section 29A (legislation.gov.uk): https://www.legislation.gov.uk/ukpga/1988/48/section/29A . The statutory text describes copies for computational analysis for non-commercial research by a person with lawful access; do not assume it covers commercial-scale training or downstream distribution.
- **United States:** 17 U.S.C. §107 (official U.S. Code): https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title17-section107&num=0&edition=prelim . The statutory analysis is fact-specific and includes the purpose/character (including commercial nature), nature of the work, amount/substantiality and market effect.

The project must identify where collection, copying, preprocessing and training took place, where the publisher and relevant contractors operated, where the resulting model is distributed, and which territories are actually targeted. A downstream extension operator should not treat another country's exception as a universal answer.

## 11. Potential Pune IP-clinic intake (not an engagement or endorsement)

ILS Law College's Centre for Technology, IP and Media / IPR Cell states that it provides consultancy services through its IP Clinic. Its page lists +91 20 25656775 and +91 20 25658665. Official page: https://ilslaw.edu/ils-ipr-cell/ .

This is only a potential intake route. No acceptance, independence, fee waiver, capacity, conflict clearance, or cross-border expertise has been confirmed. A parent/guardian or adult operator should ask the clinic:

1. Can the IP Clinic or an affiliated independent copyright/IP lawyer review AI training-data provenance and software/model redistribution?
2. Can it produce a dated written opinion, identify the reviewer and qualifications, list reviewed records and give a reasoned GO/CONDITIONAL GO/NO-GO conclusion?
3. Can it cover India and, if relevant to the release, EU/EEA, UK and US law—or refer the cross-border parts to qualified counsel?
4. Will it run a conflict check and confirm that the reviewer is independent of NotSoCompany, Freebuff and the project contributors?
5. What are the fees, any pro-bono/clinic eligibility, documents required and expected scope? Do not assume the service is free.
6. Can it review the exact pinned artifact hash and publisher dossier rather than provide only general information?

No engagement has been made, no documents have been sent to the clinic, and no legal opinion has been obtained.
