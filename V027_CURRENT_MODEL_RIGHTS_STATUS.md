# V027 Current Model Rights Status

Date: 18 December 2026
Status: **Engineering evidence review only. Not legal advice. No candidate is
cleared for public redistribution. No rights holder was contacted. No licence
was purchased. No training dataset or explicit material was accessed.**

This updates `V017_MODEL_RIGHTS_AND_PROVENANCE_LEDGER.md` using public primary
documentation checked on 18 December 2026. It does not repeat all earlier
research and does not overwrite earlier dated reports.

## 1. Summary

| Candidate | Technical/runtime status | Rights status for public redistribution |
| --- | --- | --- |
| NudeNet 320n (`v3.4-weights` / frozen model) | Existing production runtime provider; V027 real Edge validation passed | **BLOCKED / UNRESOLVED** |
| Owen XS | Research only, not registered | **BLOCKED / UNRESOLVED** |
| NotSoSafety Nano (`v0.9-preview`) | Research only, not registered | **BLOCKED / UNRESOLVED** |
| NotSoSafety Small (`v0.9-preview`) | Not integrated, not tested with weights | **BLOCKED / UNRESOLVED** |

No primary-source change was found that would clear any candidate.

## 2. NudeNet 320n

### 2.1 Exact artifact

- Bundled file: `extension/models/nudenet-320n.onnx`, 12,150,158 bytes.
- SHA-256 verified in V027:
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- Source: `notAI-tech/NudeNet` release tag `v3.4-weights`, asset `320n.onnx`
  (asset id `176831997`), published 2024-06-30.
- Local ONNX metadata read on 18 December 2026: author `Ultralytics`, version
  `8.2.46`, task `detect`, imgsz `[320, 320]`, license
  `AGPL-3.0 License (https://ultralytics.com/license)`, 18 class labels.

### 2.2 What the primary metadata says today

| Item | Current finding | Status |
| --- | --- | --- |
| GitHub repository metadata | `notAI-tech/NudeNet` still reports `AGPL-3.0` (GNU Affero General Public License v3.0), default branch `v3`. Repo metadata updated 2026-10-23. | Verified from API |
| Weight release page | Tag `v3.4-weights` is unchanged: created 2024-06-30, release body empty, no separate licence field; `320n.onnx` asset size 12,150,158, `digest: null`. | Verified from release API |
| PyPI package metadata | `nudenet` 3.4.2 (released 2024-07-03) still shows `License: MIT` in package metadata. | Verified conflict |
| Maintainer clarification issues | Issues #198 (licence clarification), #200 (training-data provenance / exact 320n metadata) and #204 (commercial / non-AGPL licence question) still have **no comments** when checked on 2026-12-18. | Open / no written grant |
| Weight licence | Conflict remains: repo and model metadata point to AGPL-3.0; PyPI package metadata says MIT. Earlier maintainer comment (#177) said the PyPI licence was from the pre-YOLOv8 model, but no formal weight-specific licence grant exists. | **Unresolved** |
| ONNX export permission | Same unresolved weight licence; export is a release asset from the same project. | **Unresolved** |
| Training-data provenance | No primary documentation of datasets, collection rights or restrictions. Issue #200 has no reply. | **Documentation incomplete** |
| Redistribution into an advertising-supported public extension | Not established. AGPL obligations, possible YOLOv8 derivative-work questions and data provenance need qualified legal review. | **BLOCKED** |

**Conclusion:** The package MIT string must not be treated as a licence for the
separately distributed `320n.onnx` weights. NudeNet remains the only runtime
provider in the existing production build, but that is technical enablement,
not legal clearance. Keep unresolved candidates BLOCKED for public
redistribution.

## 3. Owen XS

Sources checked: Hugging Face model card and repository metadata for
`OwenElliott/image-safety-classifier-xs`.

| Item | Current finding | Status |
| --- | --- | --- |
| Fine-tuned weights | Model card says fine-tuned weights and modifications in the repository are released under the MIT License. HF page metadata: `License: mit`. | Verified from publisher text |
| Base model | Fine-tuned from `timm/swiftformer_xs.dist_in1k`, licensed Apache-2.0; repository includes `LICENSE-APACHE-SwiftFormer`. | Verified from publisher text |
| ONNX export | ONNX variants are in the same MIT repository; preprocessing is baked in. No separate export licence text; the MIT repository licence is the only stated grant. | Publisher claim / no separate grant |
| Training data | Card states training on a proprietary dataset of about 320,000 web-scraped images (real photos, drawings, Rule 34, screenshots, AI-generated images, memes, etc.); NSFW/SFW checks used `Marqo/nsfw-image-detection-384` plus manual review. NSFL is under-represented. | Publisher statement; rights not documented |
| Training-data rights | No dataset release, no collection rights or licences, no notice about rights holders. Card says users are responsible for evaluating suitability and legal compliance. | **Unresolved** |
| Required notices | MIT copyright/permission text and Apache-2.0 base notice/attribution. | Identified, not shipped for this candidate |

**Conclusion:** The MIT-labelled fine-tuned weights and Apache-2.0 base model
do not resolve the proprietary web-scraped training data. Research only;
**BLOCKED** for public redistribution.

## 4. NotSoSafety Nano

Sources checked: Hugging Face model card `NotSoCompany/notsosafety-vision-nano`
(`v0.9-preview`, release commit `041103c…`) and the publisher training-data
page `https://notsosafety.com/sources` (source terms last checked by publisher
5 December 2026).

| Item | Current finding | Status |
| --- | --- | --- |
| Weights and ONNX exports | Model card: Apache 2.0 (weights, ONNX exports, and loader). HF metadata: `apache-2.0`. Files include fp16/fp32/int8 ONNX, LICENSE and NOTICE. | Declared licence |
| Base model notices | `ConvNeXt-Femto` backbone `timm/convnext_femto.d1_in1k`, Apache-2.0; teacher `NotSoCompany/notsosafety-vision-large` Apache-2.0; notices in `NOTICE`. | Verified from publisher text |
| Training-data provenance | Publisher lists 493,051 training images by source: generated images (29%, publisher-made using generators including bigASP and LUSTIFY which declare no licence), e621 (29%, fair use, no licence), Danbooru (18%, fair use, no licence), ordinary images (11%), edited twins (4%), screenshots (3%), licensed Wikimedia/Open Images/Met sources, SCFD (fair use). | Publisher claim, detailed |
| Source attribution records | `CREDITS.jsonl.gz` covers CC BY / CC BY-SA / CC0 sources. Labels-only dataset `notsosafety-vision-labels-images` (Apache-2.0 annotations, no images) is public. | Attribution exists for licensed subset only |
| Does attribution establish rights for all data? | **No.** Publisher states drawings from e621 and Danbooru were used without a licence from artists, relying on fair use; generated images include generators with no declared licence; opt-out applies only to future versions; Danbooru mirror MIT tags cover packaging only. | **Unresolved** |
| Preview status | `v0.9-preview` passes 3 of 5 ship gates and is published ahead of v1.0. | Publisher statement |
| Redistribution | Apache-2.0 obligations for code/weights/ONNX are identifiable, but the training-data basis is not a content licence. | **BLOCKED** |

**Conclusion:** Apache-labelled weights and ONNX export terms, base-model
notices and partial credit records are necessary but not sufficient. They do
not establish rights for all training data. Research only; **BLOCKED** for
public redistribution.

## 5. NotSoSafety Small

Sources checked: Hugging Face model card
`NotSoCompany/notsosafety-vision-small` (`v0.9-preview`, training run
`s1-v3-small`, finished 2026-12-08) and the same publisher training-data page.

| Item | Current finding | Status |
| --- | --- | --- |
| Artifact and licence | 93M-parameter SigLIP 2 Base classifier; model card says Apache 2.0 (weights, ONNX exports, loader); HF metadata `apache-2.0`. ONNX exports: fp16 (187.2 MB), fp32 (373.1 MB), int8 (106.7 MB). | Declared licence; not downloaded |
| Base model notices | SigLIP 2 Base (`google/siglip2-base-patch16-256`), Apache-2.0; notices in `NOTICE`. Teacher `s1-v3` (large) is the same teacher as Nano. | Verified from publisher text |
| Training-data provenance | Same 493,051 training images as Nano/s1-v3, distilled from the same teacher. Same source list and fair-use/no-licence concerns (e621, Danbooru, SCFD, generated images with no-licence generators). | Publisher claim; rights unresolved |
| Attribution / notices | CREDITS and NOTICE files exist in the same pattern as Nano. | Partial attribution |
| Release status | `v0.9-preview` passes 4 of 5 ship gates; misses the false-alarm fairness gap by 0.14 percentage points. Published ahead of v1.0. | Publisher statement |

**Conclusion:** V017 recorded Small as not evaluated. Public documentation now
shows a preview release with explicit Apache-2.0 declarations for weights and
ONNX exports, but the training-data rights position is unchanged from Nano and
remains unresolved. Not integrated, not downloaded in V027; **BLOCKED** for
public redistribution.

## 6. What would change a status

Only primary, written evidence from the rights holder or qualified review of
the exact artifact's licence chain, training-data basis and distribution route
can change a rights gate. Technical tests, source credits, permissive labels on
some components, opt-out processes or fair-use statements do not by themselves
clear redistribution. No legal conclusion is made in this report.
