# LB-02 Supplemental Rights Research and Closure Assessment

Date: 26 December 2026  
Target: NotSoSafety Vision Nano v0.10-preview, immutable revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`, training run `s1-v5.1-nano`, FP32 ONNX SHA-256 `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.

**Purpose:** Record public-source research and distinguish facts established from issues that cannot responsibly be marked cleared. This is a project evidence assessment, not independent legal advice or a legal opinion.

## Executive disposition

- Publisher's permission to redistribute the pinned model weights: **EVIDENCED** (LB-01; separate from this review).
- Publicly described source categories: **DOCUMENTED**.
- Exact per-record training-run rights chain: **NOT ESTABLISHED**.
- Synthetic count difference (3,804): **UNEXPLAINED**.
- Generator-specific licences/notices: **INCOMPLETE**.
- Potentially non-commercial records and missing source/author/credit fields: **NOT RECONCILED**.
- Independent qualified legal review: **NOT PERFORMED**.
- Keep `training_data_cleared=false` and `public_distribution_authorized=false`.

No image pixels or gated dataset contents were accessed. Research was limited to public documentation, metadata, project-held attribution records and legal/licensing materials.

## 1. Publisher confirmation for each source

The publisher's v0.10 model-family documentation identifies 19 real-data source categories and states that certain copyrighted artwork and fair-use research frames are not redistributed. It says per-image CC BY / CC BY-SA / CC0 attributions are held in CREDITS. This is a publisher statement about its data practices, not a rights grant from every underlying creator. The model-weight licence and the training-image rights are expressly separate.

### Source-by-source evidence matrix

| Source/category in project manifest | Evidence found | Closure assessment |
|---|---|---|
| e621 | Publisher model-family documentation describes copyrighted artwork in this source category as not redistributed. No source-specific training permission, licence, lawful-access evidence or legal basis was found in the project record. | **OPEN** — non-redistribution does not establish training permission. |
| Danbooru | Same publisher statement as above; absent from the parsed image-level CREDITS source labels. No source-specific training-rights evidence found. | **OPEN** — publisher must explain source use and legal basis. |
| Wikimedia Commons | 11,543 image-level credit records, with mixed CC BY / CC BY-SA / CC0 / public-domain variants. Commons says each file has its own licence and warns reusers to verify the file-level status. | **PARTIAL** — records exist, but per-record rights and SA obligations need validation. |
| Open Images V7 | 29,704 CREDITS records marked CC BY 2.0. Official V7 documentation distinguishes image licence (CC BY 2.0) from annotation licence (CC BY 4.0) and expressly says it does not warrant every image's licence status; each image should be verified. | **PARTIAL** — source declaration and credits exist; original-image rights need sampling/record validation. |
| SOHAS weapons category | 5,210 CREDITS records marked CC BY-SA 4.0. | **PARTIAL** — licence string and credits are recorded; upstream record validation and SA analysis remain. This report does not investigate or link to weapon-related content. |
| ISIC | 9,473 image records in CREDITS: 8,826 CC BY and 647 CC0. Dataset-level record also lists CC BY-NC as a possible per-image licence. ISIC confirms each image has an individual CC0, CC BY or CC BY-NC licence and that commercial use of NC images needs additional permission. | **OPEN** — no NC image appears in the parsed records, but dataset-level metadata does not establish that no NC image was used. Need exact training IDs and per-image licence verification. |
| PAD-UFES-20 | One image-level credit record marked CC BY 4.0, plus dataset-level entry. | **OPEN** — one record does not reconcile the actual number used or establish full source terms. |
| PMC OA | 2,534 image-level records described as CC BY. | **PARTIAL** — source records exist; article-level licence, figure-level provenance and any excluded/restricted content require verification. |
| Wellcome Collection | 2,626 image records: 1,958 Public Domain Mark and 668 CC BY 4.0. Wellcome explains CC BY permits commercial reuse with attribution, but other rights (including moral, privacy and publicity rights) may remain. | **PARTIAL** — credit records exist; exact object-level provenance and non-copyright rights are not independently checked. |
| Met Open Access | Dataset-level CREDITS entry marked CC0; no image-level records. | **OPEN** — exact objects and rights/metadata not reconciled to training IDs. |
| Dollar Street | 927 image-level records marked CC BY 4.0. | **PARTIAL** — credit evidence exists; source-item rights and privacy/personality considerations remain unverified. |
| Simuletic | 358 image-level records marked CC BY 4.0. | **PARTIAL** — credit evidence exists; exact upstream items and rights chain not independently sampled. |
| COCO | Dataset-level entry gives mixed terms and says NC/ND material was excluded per image; no image-level CREDITS records. | **OPEN** — no per-image exclusion log or training-ID reconciliation was available to verify the publisher's statement. |
| FairFace | Dataset-level entry marked CC BY 4.0; no image-level records. | **OPEN** — exact dataset revision, underlying image rights and training membership need evidence. |
| WebSight | Dataset-level entry marked CC BY 4.0; no image-level records. | **OPEN** — exact dataset revision and per-record rights not reconciled. |
| ScreenSpot | Dataset-level entry marked Apache-2.0; no image-level records. | **OPEN** — determine whether the licence covers all underlying images or only dataset code/annotations; obtain exact revision and provenance. |
| ChartQAPro | Dataset-level entry marked MIT; no image-level records. | **OPEN** — MIT label alone does not establish rights in any embedded third-party images or source material. |
| BlenderLore | Dataset-level entry marked Apache-2.0; no image-level records. | **OPEN** — identify exactly what the licence covers and reconcile underlying generated/third-party assets. |
| SCFD | Dataset-level entry marked MIT; no image-level records. | **OPEN** — identify exactly what the licence covers and reconcile underlying source assets. |

### Important interpretation

A dataset's repository-level licence may cover annotations, metadata, code or a curated compilation rather than every embedded image. The exact object-level rights and licence scope must be checked. A source label and licence string are evidence leads, not proof that the licence applies to every image or permits the specific training acts.

The publisher's statement that copyrighted artwork is not redistributed is useful, but does not answer whether the publisher had permission, relied on an exception, or used another legal basis for copying those works during training.

## 2. The 3,804 synthetic-record difference

Project evidence records:
- Publisher model-card declaration: 248,517 synthetic/rendered images in the 514,070-image run.
- Synthetic dataset metadata previously reported by the project: 244,713 records marked as included in the s1-v5.1 training split.
- Arithmetic difference: 248,517 − 244,713 = **3,804**.

Research found no public publisher statement explaining this exact difference. The synthetic dataset repository is marked as sensitive/gated and its public listing reports licence `other`; the repository listing does not itself supply a complete public generator-rights schedule.

Plausible explanations (not findings) include additional synthetic sources not represented in that one dataset, different counting units, post-filtered records, duplicates, or a metadata snapshot mismatch. None may be selected as the explanation without the publisher's split manifest.

**Closure requirement:** publisher-signed reconciliation table identifying every synthetic source and split, with counts, immutable dataset revisions, duplicate/filter policy, and a checksum or run manifest tying the exact records to `s1-v5.1-nano`.

**Status: OPEN — no defensible explanation established.**

## 3. Synthetic generator licence and notice evidence

The project reconciliation records references to generator families/licence labels including Apache-2.0 and CreativeML OpenRAIL++-M, plus SDXL fine-tunes whose exact notices/revisions were not declared in the reviewed metadata.

What public evidence establishes:
- The synthetic dataset's Hugging Face listing is marked `License: other`; that is not a blanket grant for all generated image contents or all upstream generator models.
- Open RAIL-family licences include use-based restrictions and distribution/notice conditions. A copied model or derivative may carry conditions; the precise licence version and exact generator checkpoint matter.
- The model publisher's statement that synthetic images are first-party generated/rendered does not itself establish the licence for every generator checkpoint, fine-tune, embedding, LoRA, source asset or generated output.

Missing:
1. Exact generator model IDs, revisions and hashes for every synthetic record group.
2. Full licence and NOTICE files for each exact checkpoint/fine-tune.
3. Evidence that each generator licence permits the relevant use and any downstream model training.
4. Mapping from each of the 248,517 declared synthetic records to the generator and the exact s1-v5.1 split.
5. Identification of any third-party assets, LoRAs, embeddings or reference inputs used in generation, and their permissions.
6. Complete source notices for the reported SDXL fine-tune entries.

**Status: OPEN — public metadata is not a complete generator rights package.**

## 4. Potentially restricted material and missing attribution

### ISIC / possible CC BY-NC
ISIC's official terms state that each image is licensed separately under CC0, CC BY or CC BY-NC, and its FAQ says CC BY-NC images may not be used commercially without additional permission from the rights holder. The CREDITS archive's 9,473 ISIC image records show CC BY and CC0 only, but the dataset-level record lists CC BY-NC as a possible licence. The absence of an NC record from the credits archive does not prove that no NC item entered training, because the credits archive is not shown to be a complete per-image training manifest.

Required: exact ISIC image IDs in the training run, each image's licence snapshot at acquisition, and evidence that all NC items were excluded or separately licensed.

### Missing CREDITS fields
The archive audit found 31,481 image records without `license_url`, 376 without author and 97 without credit. A missing field is not proof of infringement or absence of a licence. It is, however, a provenance and attribution gap until the publisher supplies the source URL, author/credit and applicable licence or explains why a field is inapplicable.

### Dataset-level-only sources
Eight sources have dataset-level entries but no image-level entries. For each, the publisher must identify whether the dataset-level licence covers the underlying media or only the dataset compilation/annotations, and provide a complete per-image manifest where rights vary by item.

### Copyrighted artwork and research frames
The publisher describes some artwork and research frames as not redistributed. The underlying training-copy question remains separate. A statement that material was not placed in the model package does not establish that its acquisition and training use were authorised.

**Status: OPEN — publisher reconciliation and item-level evidence required.**

## 5. Independent review of licence obligations

### What public legal materials establish

- Creative Commons' own AI-training primer explains that CC licence conditions apply when copyright permission is required; it describes attribution, ShareAlike, NonCommercial and NoDerivatives implications and notes that training involves copying and that memorisation can create additional questions.
- CC BY-SA permits commercial reuse subject to attribution and ShareAlike; the difficult question is whether and how trained weights constitute an adaptation of source works. The CC primer gives a conservative approach but does not decide this model-specific legal question.
- ISIC's per-image licensing terms require checking the licence for each image; NC material is not automatically commercially reusable.
- The U.S. Copyright Office's May 2025 report identifies unresolved, fact-specific fair-use considerations, including market harm and licensing markets; it does not provide blanket clearance for this model.
- India's Copyright Act section 52(1)(a) describes fair dealing for specified purposes such as private/personal use including research, criticism/review and reporting. The December 2025 DPIIT working paper discusses uncertainty about applying that purpose-specific exception to AI training and proposes a policy framework. That paper is a consultation/policy proposal, not an enacted blanket licence or automatic clearance for this model.
- The DPIIT paper itself notes the need to establish the statutory purpose and factual fair-dealing case; it does not declare all commercial AI training lawful.

### Preliminary issue list for an independent reviewer

1. Governing law and territorial acts: where the training copies were acquired, stored and processed; where the publisher and downstream distributor operate.
2. Lawful access and site/database terms for each source.
3. Whether source licences cover image copying for model training and subsequent commercial deployment.
4. Whether CC BY-SA obligations attach to the trained weights, and whether attribution and ShareAlike conditions have been met.
5. Whether any CC BY-NC or CC BY-ND material was used.
6. Whether copyrighted artwork and research frames were used under a valid licence or a defensible exception.
7. Whether generator-model licences and third-party inputs permit synthetic image creation and downstream training.
8. Privacy, publicity, moral rights, medical-image and other non-copyright restrictions.
9. Whether any opt-outs or takedown requests apply to the exact training records.
10. Whether publisher warranties/representations or indemnities exist and what they actually cover.

**Status: NOT PERFORMED.** This assistant's desk research is not an independent review and cannot be relabelled as one. A qualified reviewer must examine the complete immutable manifest, relevant source terms and the actual training/deployment facts.

## 6. Evidence requests already sent and remaining publisher response

The project mailbox contains the consolidated request sent to `optout@notsocompany.com` on 2026-12-26 asking for:
- the exact complete dataset inventory;
- training permission basis for each source;
- e621/Danbooru clarification;
- synthetic source/generator licences;
- third-party restrictions and exceptions;
- written confirmation tied to the exact pinned revision.

No substantive reply to that request was present in the mailbox check recorded for this report.

The most efficient publisher response would be one authenticated rights/provenance packet containing:
- complete 514,070-row manifest or secure independent-auditor access;
- exact synthetic split reconciliation;
- per-source terms/permissions and lawful-access basis;
- generator revisions, licences, notices and input provenance;
- all NC/ND exclusions and the filtering audit;
- explanation for each missing attribution field;
- confirmation of opt-outs and any claims/limitations.

## 7. Final closure decision

| Requested item | Research outcome | Can be closed as cleared? |
|---|---|---|
| Publisher confirmation of rights basis for each exact-run source | Publisher source names and partial attribution records documented; no source-by-source rights grant/exception packet. | **No** |
| 3,804-record difference | Difference independently calculated; no publisher explanation or split manifest. | **No** |
| Complete synthetic generator licence/notice evidence | Public dataset metadata and licence-family leads found; exact generator/revision/notice map missing. | **No** |
| Potentially restricted material and missing attribution | ISIC NC risk, missing fields and dataset-only sources precisely identified; item-level reconciliation missing. | **No** |
| Independent licence review | Applicable legal questions and official guidance assembled; no independent qualified reviewer engaged. | **No** |

### What is closed by this research

- Public publisher statements and exact model pin are documented.
- Source inventory is mapped to the packaged CREDITS archive.
- The 3,804 difference is confirmed arithmetically.
- The ISIC NC issue and archive metadata gaps are specifically identified.
- Public legal guidance and jurisdictional uncertainty are documented.
- The publisher request is confirmed sent.

### What is not closed

No source-level rights chain, count explanation, complete generator licence package or independent legal opinion has been produced. Accordingly, the training-data rights blocker must remain **OPEN / NOT CLEARED**. Do not change `training_data_cleared` or public distribution authorization.

## Sources

Publisher and project:
- NotSoCompany model-family card (v0.11 page retains v0.10 as previous release; use only as corroborative source-family disclosure, not as exact Nano run proof): https://huggingface.co/NotSoCompany/notsosafety-vision-small
- Pinned Nano revision: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Publisher's model redistribution clarification and express training-image caveat: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
- Labels-only dataset (metadata; no image pixels accessed): https://huggingface.co/datasets/NotSoCompany/notsosafety-dataset-vision-images-labels
- Synthetic dataset listing (gated; no image pixels accessed): https://huggingface.co/datasets/NotSoCompany/notsosafety-vision-media-images-synthetic

Licensing and source terms:
- Creative Commons, Using CC-Licensed Works for AI Training: https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/
- CC BY-SA 4.0 deed: https://creativecommons.org/licenses/by-sa/4.0/deed.en
- ISIC Terms: https://www.isic-archive.com/terms-conditions
- ISIC FAQ: https://www.isic-archive.com/blank-1
- Open Images V7 licence statement: https://storage.googleapis.com/openimages/web/factsfigures_v7.html
- Wikimedia Commons reuse guidance: https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en
- Wellcome CC BY guidance: https://wellcome.org/research-funding/guidance/ending-a-grant/open-access-guidance/creative-commons-attribution-licence-cc

Legal context:
- India Copyright Act 1957, section 52: https://copyright.gov.in/Copyright_Act_1957/chapter_xi.html
- DPIIT Working Paper on Generative AI and Copyright, December 2025: https://www.dpiit.gov.in/static/uploads/2025/12/ff266bbeed10c48e3479c941484f3525.pdf
- U.S. Copyright Office, Copyright and Artificial Intelligence, Part 3: Generative AI Training (May 2025): https://copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-3-Generative-AI-Training-Report-Pre-Publication-Version.pdf

Project audit records:
- `LB02_TRAINING_DATA_CREDITS_AUDIT.md`
- `legal-review/TRAINING_DATA_PROVENANCE_RECONCILIATION.md`
- `legal-review/LB02_EVIDENCE_COLLECTION_2026-12-26.md`
- `manifests/notsosafety-nano-v5.1.json`
- `extension/model_provenance.json`
