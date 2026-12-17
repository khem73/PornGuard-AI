# PornGuard AI v0.16 — Zero-Cost AI Model Discovery and Selection
# Model Candidate Research

Date: 17 December 2026
Status: **RESEARCH ONLY. No model downloaded, integrated, or selected. No
production code, threshold, manifest, model, or ZIP changed.**

This document extends the v0.15 research. It adds new candidate research and
licensing evidence. It does not replace `V015_MODEL_DECISION_MATRIX.md`,
which remains the record for the three earlier paths (retain NudeNet,
adopt Owen XS, investigate another permissive alternative).

---

## 1. Purpose and method

PornGuard AI needs a model with suitable technical behaviour and sufficiently
clear permission for a free, advertising-supported browser extension. This
report investigates image-content classification and detection candidates
that could be evaluated at zero cost.

Method used:

- Read repository documentation and research code.
- Inspect the existing provider interface, adapters, and model contracts.
- Search public sources: Hugging Face, GitHub, official model repositories,
  technical documentation, and published evaluation reports.
- Record licence files, model cards, and pinned source revisions where
  available.
- Mark missing information as UNRESOLVED. No legal conclusion is made.

No model weights were downloaded. No explicit datasets were downloaded. No
production code was changed.

---

## 2. Existing architecture summary

Verified facts from repository documents:

- Baseline model: NudeNet 320n, an ONNX object detector with 18 labels and
  bounding boxes. File size 12,150,158 bytes. Opset not recorded as a
  single value in our catalog; ONNX Runtime Web 1.31.1 (MIT) is the
  runtime.
- Full build path: `background.js` fetches an image from its original host
  with credentials, then runs inference in an offscreen document.
  Model-free build returns `ai-unavailable` before any fetch.
- Shared policy layer: `policy.js` and `engine.js` in the full build.
  Whole `<img>` / `<video>` elements are blurred; boxes are used for
  scoring only.
- Provider interface: model-specific adapters (for example
  `owen_scoring.py` / `qual_harness/owen_scoring.js`) return a normalised
  result. Shared policy does not parse model output.
- Memory records: store score, verdict, and timestamp. Versioned records
  (`schema_version`, `model_id`, `model_sha256`, `policy_version`) are
  proposed but not implemented.
- Browser limits: Edge 159 tested. Chrome, Firefox, Safari, WebGPU, and
  long-session behaviour are NOT TESTED for candidates.
- Fail-closed rule: invalid model output is an error, never `safe` or zero.

Source: `V015_FINAL_HANDOVER.md`, `V015_OWEN_LEARNING_GUIDE.md`,
`V015_MODEL_DECISION_MATRIX.md`, `tools/model_research/models.py`,
`tools/model_research/catalog.json`.

---

## 3. Candidate list

Eight candidates are evaluated. Three are baselines from earlier research.
Five are new in this phase.

| # | Candidate | Type | Approx. size | Licence (declared) |
|---|-----------|------|--------------|--------------------|
| 1 | NudeNet 320n (frozen v0.14.1 baseline) | Object detector (18 labels + boxes) | 12.15 MB | UNRESOLVED (AGPL-3.0 evidence vs PyPI MIT) |
| 2 | OwenElliott/image-safety-classifier-xs | Image classifier (NSFL/NSFW/SFW) | 13.14 MB | MIT weights; Apache-2.0 base |
| 3 | Marqo/nsfw-image-detection-384 (ONNX via KanariKanaru) | Image classifier (nsfw/safe) | 22.45 MB | Apache-2.0 declared (no source LICENSE file) |
| 4 | NotSoCompany/notsosafety-vision-nano | Image classifier (4 targets) | 10.2 MB fp16 ONNX; 5.5 MB int8 ONNX | Apache-2.0 |
| 5 | AdamCodd/vit-base-nsfw-detector | Image classifier (sfw/nsfw) | 329 MB fp32 ONNX; 84 MB int8 ONNX | Apache-2.0 |
| 6 | Viddexa/nsfw-detection-2-nano | Image classifier (5 classes) | 16.3 MB safetensors | Apache-2.0 (card only; no LICENSE file) |
| 7 | Falconsai/nsfw_image_detection | Image classifier (normal/nsfw) | 343 MB safetensors | Apache-2.0 |
| 8 | deepghs/nudenet_onnx (NudeNet ONNX) | Object detector (18 labels + boxes) | 12.15 MB ONNX | Apache-2.0 (claimed) |

Additional leads recorded but not fully evaluated in this phase:
`darshan12222/lucid-nsfw-4class` (Marqo derivative, 4 classes, ~22 MB ONNX,
Apache-2.0), `khasinski/siglip2-moderation-heads` (tiny MLP heads on
SigLIP2, Apache-2.0, but requires a large base model), and Yahoo
`open_nsfw` (Apache-2.0 ONNX, old ResNet-50). These are listed in
section 9.

---

## 4. Licensing and redistribution examination

This is the most important part of the research. Each candidate is examined
separately. Missing information is UNRESOLVED.

### 4.1 NudeNet 320n (baseline)

- A. Source-code licence: AGPL-3.0 evidence in repository and wheel
  LICENSE files.
- B. Base-model licence: Ultralytics YOLOv8n; AGPL-3.0 or paid Enterprise.
- C. Fine-tuned weight licence: UNRESOLVED. AGPL-3.0 evidence conflicts
  with PyPI MIT metadata.
- D. ONNX export licence: included in the unresolved weight licence.
- E. Training-data source: not public.
- F. Dataset redistribution: not documented.
- G. Modification/redistribution: unresolved.
- H. Commercial/ad-supported use: BLOCKED pending written clarification.
- I. Attribution/notice/patent: unresolved.
- J. Gated access: no.

Source: `tools/model_research/catalog.json` (baseline entry);
`V015_MODEL_LICENSE_AUDIT.md`.

### 4.2 OwenElliott/image-safety-classifier-xs

- A. Source-code licence: MIT (repository).
- B. Base-model licence: Apache-2.0 (timm/swiftformer_xs.dist_in1k;
  SwiftFormer).
- C. Fine-tuned weight licence: MIT, `Copyright (c) 2026 Owen Elliott`.
  Real LICENSE file at pinned revision.
- D. ONNX export licence: same MIT repository artifact; no separate export
  grant.
- E. Training-data source: about 320,000 web-scraped images, proprietary,
  not released.
- F. Dataset redistribution: dataset not released; no source list or
  consent record.
- G. Modification/redistribution: MIT permits with notice; Apache-2.0 base
  notice required.
- H. Commercial/ad-supported use: declared MIT allows with notices; NOT
  CLEARED until legal review of training data.
- I. Attribution/notice/patent: MIT copyright + Apache-2.0 base notice +
  ONNX Runtime MIT + project AGPL-3.0.
- J. Gated access: no.

Source: catalog.json (owen-xs entry); pinned repo
`https://huggingface.co/OwenElliott/image-safety-classifier-xs` revision
`2b33625727f94d117e9896bec2521d8fa030caa2`.

### 4.3 Marqo/nsfw-image-detection-384 (ONNX export by KanariKanaru)

- A. Source-code licence: Apache-2.0 declared in model card; no source
  LICENSE file in the source repository.
- B. Base-model licence: Apache-2.0 (timm/vit_tiny_patch16_384).
- C. Fine-tuned weight licence: Apache-2.0 declared; no separate LICENSE
  file.
- D. ONNX export licence: Apache-2.0 (third-party export by KanariKanaru);
  export chain goes through an intermediate mirror not published by Marqo.
  Byte identity with Marqo safetensors was not independently verified by us.
- E. Training-data source: proprietary 220,000 images (100,000 NSFW +
  100,000 SFW train; 10,000 + 10,000 test). Not released.
- F. Dataset redistribution: not released.
- G. Modification/redistribution: Apache-2.0 permits with notices; export
  chain needs confirmation.
- H. Commercial/ad-supported use: declared Apache-2.0 allows with notices;
  NOT CLEARED.
- I. Attribution/notice/patent: Apache-2.0 licence text, Marqo
  attribution, KanariKanaru conversion attribution, timm/ViT attribution,
  ONNX Runtime MIT, project AGPL-3.0.
- J. Gated access: no.

Source: catalog.json (marqo-384 entry).

### 4.4 NotSoCompany/notsosafety-vision-nano

- A. Source-code licence: Apache-2.0. Repository contains LICENSE
  (11,284 bytes) and NOTICE (424 bytes). Model card says Apache-2.0 for
  weights, ONNX exports, and loader.
- B. Base-model licence: timm/convnext_femto.d1_in1k. Apache-2.0 notices
  in NOTICE.
- C. Fine-tuned weight licence: Apache-2.0 (same).
- D. ONNX export licence: Apache-2.0. ONNX files are in the same
  repository. Opset 18. Exports: fp32 (19.9 MB), fp16 (10.2 MB), int8
  (5.5 MB, CPU/WASM only).
- E. Training-data source: documented in detail. Total 493,051 images.
  Sources: generated images (rounds 2 and 3, 143,723), e621 (141,782),
  Danbooru (88,505), ordinary images (COCO, FairFace, web pages,
  screenshots, charts, 3D renders; 53,197), edited twins (21,112),
  screenshots/pages built from generated images (13,922), Wikimedia
  Commons anatomy (12,684), Open Images V7 (9,082), Met Museum Open
  Access (5,730), Wikimedia moderation index (2,350), SCFD (964).
- F. Dataset redistribution: labels only published (no pixels) for most
  sources. Generated images shared gated 18+. Real licensed images: some
  shared gated, some not. e621 and Danbooru art used under fair use; not
  shared. SCFD fair use; not shared.
- G. Modification/redistribution: Apache-2.0 permits with notices. NOTICE
  must ship.
- H. Commercial/ad-supported use: Apache-2.0 permits commercial use.
  However, fair-use reliance on e621/Danbooru art and generated images
  from bigASP/LUSTIFY (no declared licence) creates unresolved risk.
  Publisher states images were used for training without a licence and
  relied on fair use; images are not redistributed.
- I. Attribution/notice/patent: Apache-2.0 licence text, NOTICE with
  ConvNeXt-Femto notices, CREDITS.jsonl.gz (CC BY / CC BY-SA / CC0
  attributions). Artist opt-out offered.
- J. Gated access: no gated model access; some training data gated 18+.

Important publisher statements (not verified by us):
- "Some artwork was used without a licence. Artists can ask us to leave
  their work out of future versions."
- Fair use relied on for e621, Danbooru, SCFD, ScreenSpot, ChartQAPro,
  BlenderLore.
- NudeNet dataset explicitly rejected (child abuse images found).

Source: Hugging Face model card and files (checked 17 December 2026):
`https://huggingface.co/NotSoCompany/notsosafety-vision-nano`;
ONNX metadata `https://huggingface.co/NotSoCompany/notsosafety-vision-nano/raw/main/onnx/s1-v3-nano-convnext.json`;
training sources `https://notsosafety.com/sources`.

### 4.5 AdamCodd/vit-base-nsfw-detector

- A. Source-code licence: Apache-2.0 (Hugging Face metadata and card).
- B. Base-model licence: google/vit-base-patch16-384. Apache-2.0 per Google.
- C. Fine-tuned weight licence: Apache-2.0 declared; no separate LICENSE
  file in the repository file list.
- D. ONNX export licence: ONNX files present (model.onnx 329 MB, fp16
  164 MB, int8 84 MB, q4 58 MB). Apache-2.0 declared. No separate export
  grant.
- E. Training-data source: about 25,000 images (drawings, photos, 3D
  renders). No dataset list, no source breakdown.
- F. Dataset redistribution: not documented.
- G. Modification/redistribution: Apache-2.0 permits with notices.
- H. Commercial/ad-supported use: Apache-2.0 permits commercial use; but
  training-data provenance is undocumented, so NOT CLEARED.
- I. Attribution/notice/patent: Apache-2.0 notice for ViT; training data
  unknown.
- J. Gated access: no.

Publisher claims (not verified by us): 96.54% accuracy, 0.9948 AUC on an
evaluation set of unstated composition. Weak on AI-generated images
(accuracy 86.00% on generated images). Trained one epoch on 25,000
images.

Source: Hugging Face model card (checked 17 December 2026):
`https://huggingface.co/AdamCodd/vit-base-nsfw-detector`.

### 4.6 Viddexa/nsfw-detection-2-nano

- A. Source-code licence: Apache-2.0 declared in model card front matter.
  No LICENSE file in the repository file list.
- B. Base-model licence: google/efficientnet-b0. Apache-2.0 per Google.
- C. Fine-tuned weight licence: Apache-2.0 declared.
- D. ONNX export licence: no ONNX export in the repository. Only
  safetensors (16.3 MB) and config. Conversion would be needed.
- E. Training-data source: LSPD (Large-Scale Pornographic Dataset).
- F. Dataset redistribution: LSPD terms are research-only. Not available
  for commercial redistribution.
- G. Modification/redistribution: weight licence declared Apache-2.0, but
  training data is LSPD, which is research-only.
- H. Commercial/ad-supported use: NOT CLEARED. LSPD is research-only.
- I. Attribution/notice/patent: Apache-2.0 notice; paper citation
  (Akyon et al. 2023).
- J. Gated access: no.

Publisher claims (not verified by us): 93.00% macro F1, 96.82% F_safe on
LSPD test set. 5 classes: normal, hentai, porn, sexy, drawing. Intended
use includes parental control and content review.

Source: Hugging Face model card and files (checked 17 December 2026):
`https://huggingface.co/viddexa/nsfw-detection-2-nano`.

### 4.7 Falconsai/nsfw_image_detection

- A. Source-code licence: Apache-2.0 declared.
- B. Base-model licence: google/vit-base-patch16-224-in21k. Apache-2.0.
- C. Fine-tuned weight licence: Apache-2.0 declared; no LICENSE file in
  repository file list.
- D. ONNX export licence: no ONNX export in repository. Only safetensors
  (343 MB) and a quantized YOLOv9 .pt file.
- E. Training-data source: proprietary dataset of 80,000 images, two
  classes (normal, nsfw). No source breakdown.
- F. Dataset redistribution: not documented.
- G. Modification/redistribution: Apache-2.0 permits with notices.
- H. Commercial/ad-supported use: Apache-2.0 permits commercial use, but
  training data is undocumented and proprietary. NOT CLEARED.
- I. Attribution/notice/patent: Apache-2.0 notice; training data unknown.
- J. Gated access: no.

Publisher claims (not verified by us): no accuracy metric published in the
card beyond training details. 85M parameters, 224x224 input.

Source: Hugging Face model card (checked 17 December 2026):
`https://huggingface.co/Falconsai/nsfw_image_detection`.

### 4.8 deepghs/nudenet_onnx

- A. Source-code licence: Apache-2.0 declared in model card metadata.
- B. Base-model licence: Ultralytics YOLOv8n; AGPL-3.0 or paid Enterprise.
- C. Fine-tuned weight licence: same as NudeNet. The ONNX file SHA-256
  matches the frozen v0.14.1 model (12,150,158 bytes).
- D. ONNX export licence: Apache-2.0 declared by deepghs, but the weights
  are NudeNet's. The Apache claim does not override the upstream
  Ultralytics YOLOv8 licence.
- E. Training-data source: same as NudeNet (not public).
- F. Dataset redistribution: not documented.
- G. Modification/redistribution: unresolved because upstream rights are
  unresolved.
- H. Commercial/ad-supported use: NOT CLEARED.
- I. Attribution/notice/patent: unresolved.
- J. Gated access: no.

Source: Hugging Face model card (checked 17 December 2026):
`https://huggingface.co/deepghs/nudenet_onnx`.

---

## 5. Technical compatibility

| Candidate | Input | Output | Size | ONNX | Browser evidence |
|-----------|-------|--------|------|------|------------------|
| NudeNet 320n | 320x320 (detector) | raw [1, 22, 2100] → boxes + 18 labels | 12.15 MB | yes (frozen) | Existing production path (Edge) |
| Owen XS | 224x224 RGB, 0..255, NCHW | [1, 3] probabilities, Softmax in graph | 13.14 MB | yes, opset 18 | PASS in Edge 159 (3 runs, 100-scan stability) |
| Marqo 384 | 384x384 RGB, normalised [-1, 1] | [1, 2] logits, Softmax outside | 22.45 MB | yes, opset 17 (third-party) | PASS load/infer in Edge 159 |
| NotSoSafety nano | 256x256 RGB, letterbox, normalised [-1, 1] | [batch, 4] sigmoid probabilities | 10.2 MB fp16 / 5.5 MB int8 | yes, opset 18 | Not tested in our harness |
| AdamCodd ViT | 384x384 RGB (ViT processor) | [1, 2] logits | 329 MB fp32 / 84 MB int8 | yes (opset not recorded) | Transformers.js example exists; not tested by us |
| Viddexa nano | 224x224 RGB, ImageNet mean/std | [1, 5] logits | 16.3 MB safetensors | no (conversion needed) | Not tested |
| Falconsai ViT | 224x224 RGB (ViT processor) | [1, 2] logits | 343 MB safetensors | no (no ONNX in repo) | Not tested |
| deepghs NudeNet ONNX | 320x320 (detector) | raw detector output | 12.15 MB | yes | Not tested by us; same as frozen |

Adapter fit notes:

- Owen XS already has a tested adapter (`owen_scoring.py`,
  `qual_harness/owen_scoring.js`) and policy mapping
  (`owen_policy_mapping.py`). It returns normalised probabilities, not
  NudeNet boxes.
- NotSoSafety nano returns 4 calibrated probabilities (sigmoid, with
  temperatures baked in). It would need a new adapter and a policy that
  handles multi-label output. It has calibrated thresholds in
  `thresholds.json`, but those are publisher-provided and not approved by
  us.
- Marqo and Viddexa return 2-class or 5-class logits; adapters would need
  Softmax and label mapping.
- AdamCodd and Falconsai are ViT classifiers; large size makes them poor
  fits for a browser extension bundle.
- Detectors (NudeNet, deepghs) fit the existing box-based scoring path but
  carry unresolved rights.

Source: `tools/model_research/models.py`,
`tools/model_research/catalog.json`, Hugging Face model cards and ONNX
metadata (checked 17 December 2026).

---

## 6. Product suitability

Notes on fitness for a privacy-focused browser content-protection extension.

- Broad classification: Owen XS gives NSFL/NSFW/SFW. NotSoSafety nano
  gives explicit/gore/suggestive/photo. Viddexa gives 5 classes including
  sexy/suggestive. Marqo and AdamCodd/Falconsai give only nsfw/safe.
- Suggestive category: NotSoSafety and Viddexa support a suggestive band.
  Owen has no suggestive class. Marqo/AdamCodd/Falconsai collapse
  suggestive into nsfw/safe.
- False-positive risk on benign imagery: Owen shows 1.19% at threshold 0.5
  on 168 harmless synthetic drawings (illustrative only). NotSoSafety
  reports 0.745% false alarms on clean AI-generated images and passes a
  skin-tone gap gate, but misses the HAM10000 skin-lesion gate (6.50%).
  Viddexa reports high F-scores but on LSPD, which is not a benign-image
  benchmark.
- Photographs vs illustrations: NotSoSafety was trained on both photos and
  drawings and reports separate explicit-photo and explicit-drawing recall.
  Owen trained on photos, drawings, Rule 34, screenshots, AI-generated
  images, and memes.
- Low-resolution/difficult images: Not tested by us for any candidate.
- Social-feed integration: whole-element blur is already used; classifiers
  fit this without box changes. Detectors can also fit but need more
  processing.
- Region-level detection: only NudeNet and deepghs provide boxes. This
  matters if region blur is ever required; today the product blurs whole
  elements.

Source: `V015_OWEN_LEARNING_GUIDE.md` sections 4-5;
Hugging Face model cards (checked 17 December 2026).

---

## 7. Decision matrix

| Criterion | NudeNet 320n | Owen XS | Marqo 384 | NotSoSafety nano | AdamCodd ViT | Viddexa nano | Falconsai | deepghs NudeNet ONNX |
|---|---|---|---|---|---|---|---|---|
| Weight licence | UNRESOLVED | MIT (file present) | Apache-2.0 (declared, no file) | Apache-2.0 (file present) | Apache-2.0 (declared, no file) | Apache-2.0 (declared, no file) | Apache-2.0 (declared, no file) | Apache-2.0 (claimed) |
| Base licence | Ultralytics YOLOv8n (AGPL/paid) | Apache-2.0 (SwiftFormer/timm) | Apache-2.0 (timm/ViT) | Apache-2.0 (ConvNeXt-Femto/timm) | Apache-2.0 (Google ViT) | Apache-2.0 (EfficientNet-b0) | Apache-2.0 (Google ViT) | Ultralytics YOLOv8n (AGPL/paid) |
| Dataset provenance | Not public | Proprietary ~320k scraped; unresolved | Proprietary 220k scraped; unresolved | Documented in detail; includes fair-use scraping | ~25k images; undocumented | LSPD (research-only) | 80k proprietary; undocumented | Same as NudeNet |
| Redistribution terms | BLOCKED | NOT CLEARED | NOT CLEARED | NOT CLEARED | NOT CLEARED | BLOCKED (LSPD research-only) | NOT CLEARED | BLOCKED |
| Commercial/ad-supported use | BLOCKED | NOT CLEARED | NOT CLEARED | Apache-2.0 permits; fair-use risk remains | Apache-2.0 permits; provenance risk | NOT CLEARED | NOT CLEARED | BLOCKED |
| Model size | 12.15 MB | 13.14 MB | 22.45 MB | 5.5-10.2 MB ONNX | 84-329 MB ONNX | 16.3 MB (no ONNX) | 343 MB (no ONNX) | 12.15 MB |
| ONNX availability | yes (frozen) | yes, opset 18 | yes, opset 17 (third party) | yes, opset 18 | yes | no | no | yes |
| Browser compatibility | Existing Edge path | PASS Edge 159 (measured) | PASS Edge 159 (load/infer) | Not tested in our harness | Not tested by us | Not tested | Not tested | Not tested by us |
| Class coverage | 18 regions + boxes | NSFL/NSFW/SFW | nsfw/safe | explicit/gore/suggestive/photo | nsfw/safe | 5 classes incl. sexy/suggestive | nsfw/safe | 18 regions + boxes |
| Evaluation evidence | Track A (benign FPR) | Measured: memory, benchmark, stability | Measured: load/infer only | Publisher ship gates (mixed pass/miss) | Publisher accuracy on unstated eval | Publisher F-scores on LSPD | None published | None new |
| Main risks | Rights unresolved | Training-data rights | Export chain; FPR high | Fair-use scraping; preview; missed gates | Size; weak on AI-generated; undocumented data | LSPD research-only; no ONNX | Size; undocumented data | Same as NudeNet |
| Overall assessment | UNRESOLVED / BLOCKED | LICENSING REVIEW REQUIRED | LICENSING REVIEW REQUIRED | LICENSING REVIEW REQUIRED | LICENCE UNCLEAR | NOT SUITABLE (redistribution) | LICENCE UNCLEAR | NOT SUITABLE (rights) |

Statuses used: PROMISING, TECHNICALLY SUITABLE, TECHNICAL LIMITATION,
LICENCE UNCLEAR, NOT SUITABLE, NOT EVALUATED. No candidate is LEGALLY
CLEARED.

Per-candidate status summary:

- NudeNet 320n: TECHNICAL LIMITATION (rights unresolved).
- Owen XS: PROMISING (best measured technical evidence; rights unresolved).
- Marqo 384: TECHNICAL LIMITATION (performance and FPR; rights unclear).
- NotSoSafety nano: PROMISING (size, ONNX, transparency; preview, fair-use risk).
- AdamCodd ViT: TECHNICAL LIMITATION (size, data undocumented).
- Viddexa nano: NOT SUITABLE for redistribution (LSPD research-only).
- Falconsai: LICENCE UNCLEAR (data undocumented, no ONNX).
- deepghs NudeNet ONNX: NOT SUITABLE (does not resolve upstream rights).

---

## 8. Recommendations

1. Strongest technical candidate: Owen XS. It has the most measured evidence
   in our own harness (contract validation, memory profile, same-script
   benchmark, harmless-fixture stability). It remains LICENSING REVIEW
   REQUIRED.

2. Clearest documented licensing situation: NotSoSafety Vision Nano. It ships
   a real LICENSE and NOTICE, lists training sources in detail, and publishes
   CREDITS. Its transparency is high. However, it relies on fair use for
   e621/Danbooru art and on generators with no declared licence (bigASP,
   LUSTIFY). It is still NOT CLEARED.

3. Best candidate for a future browser/ONNX experiment: NotSoSafety Vision
   Nano. It is the smallest (5.5 MB int8 ONNX), has opset 18 exports, and
   covers explicit, gore, and suggestive targets. It has not been tested in
   our harness. Owen XS is the fallback if licensing blocks NotSoSafety.

4. Eliminate now:
   - Viddexa nano: LSPD training data is research-only; no ONNX export.
   - deepghs/nudenet_onnx: does not resolve NudeNet's upstream rights.
   - Falconsai: 343 MB, undocumented data, no ONNX export.
   - AdamCodd ViT: 329 MB fp32 (too large for an extension bundle),
     weak on AI-generated content, undocumented training data.
   - Marqo 384: fails the provisional performance reference on warm median
     (+62%), high benign FPR (18.33% at 0.5), export-chain uncertainty.

5. Retain the existing provider architecture unchanged. The adapter →
   normalised result → shared policy → browser response design is sound.
   No production code should change until a legal gate and a product gate
   pass. Model-specific adapters must remain separate from shared policy.

It is acceptable to recommend that no candidate is ready for production.
None is ready today.

---

## 9. Additional leads not fully evaluated

- `darshan12222/lucid-nsfw-4class`: fine-tune of Marqo 384, 4 classes
  (explicit, gore, neutral, suggestive), ~22 MB FP32 ONNX, opset 17,
  Apache-2.0. Browser extension use case. Derivative of Marqo, so it
  inherits Marqo's rights questions.
- `khasinski/siglip2-moderation-heads`: tiny MLP heads (~197k params,
  <1 MB) on SigLIP2, Apache-2.0. Requires a large SigLIP2 base model
  (not browser-friendly as a pair). NSFW AUC 99.4%.
- Yahoo `open_nsfw` (via `gawryco/opennsfw-onnx`): Apache-2.0 ONNX,
  ResNet-50, old. Training data and evaluation undocumented.

---

## 10. Source list (checked 17 December 2026)

- `https://huggingface.co/notAI-tech/NudeNet` (baseline context)
- `https://github.com/notAI-tech/NudeNet` (baseline context)
- `https://huggingface.co/OwenElliott/image-safety-classifier-xs`
- `https://huggingface.co/OwenElliott/image-safety-classifier-xs/blob/2b33625727f94d117e9896bec2521d8fa030caa2/LICENSE`
- `https://huggingface.co/Marqo/nsfw-image-detection-384`
- `https://huggingface.co/KanariKanaru/nsfw-image-detection-384-onnx`
- `https://huggingface.co/NotSoCompany/notsosafety-vision-nano`
- `https://huggingface.co/NotSoCompany/notsosafety-vision-nano/raw/main/onnx/s1-v3-nano-convnext.json`
- `https://notsosafety.com/sources`
- `https://notsosafety.com/models`
- `https://huggingface.co/AdamCodd/vit-base-nsfw-detector`
- `https://huggingface.co/viddexa/nsfw-detection-2-nano`
- `https://huggingface.co/viddexa/nsfw-detection-2-mini`
- `https://huggingface.co/Falconsai/nsfw_image_detection`
- `https://huggingface.co/deepghs/nudenet_onnx`
- `https://huggingface.co/darshan12222/lucid-nsfw-4class`
- `https://huggingface.co/khasinski/siglip2-moderation-heads`
- `https://github.com/gawryco/opennsfw-onnx`

Repository documents:
- `V015_FINAL_HANDOVER.md`
- `V015_RELEASE_READINESS_MATRIX.md`
- `V015_OWEN_LEARNING_GUIDE.md`
- `V015_NEXT_PHASE_DECISION_MATRIX.md`
- `V015_MODEL_DECISION_MATRIX.md`
- `V015_MODEL_LICENSE_AUDIT.md`
- `tools/model_research/catalog.json`
- `tools/model_research/models.py`

---

## 11. Separation of evidence types

Verified facts: file sizes, SHA-256 hashes, ONNX opsets, input/output shapes,
licence file presence, repository file listings, and our own Edge benchmark
numbers for Owen XS and Marqo. These come from repository tests, pinned
catalog entries, or direct inspection of public files.

Publisher claims: accuracy, AUC, F-scores, ship-gate results, latency
numbers, and training-data descriptions. These come from model cards and
are NOT VERIFIED by us.

Technical inference: adapter-fit notes, size suitability, and elimination
reasons. These are our engineering judgement, not measured results.

Unknown information: training-data rights, consent records, dataset
redistribution terms, and any legal status. Marked UNRESOLVED throughout.

Outstanding legal questions: whether any candidate's training data was
lawfully used; whether fair-use reliance is acceptable for an
advertising-supported product; whether third-party ONNX exports inherit the
source licence; whether NudeNet weights may be redistributed at all.

No candidate is declared legally cleared. No model is selected for
production.
---

## 12. v0.16 validation update (verified facts only)

This section records new verified information from the v0.16 experiment. It does
not change any earlier candidate status to legally cleared.

### 12.1 NotSoSafety Vision Nano (measured by us)

Pinned revision: `041103cabdb720ba15c9bfb8418ab6b9ae600d43` (`v0.9-preview`).

- ONNX: input `pixels` float32 [batch,3,256,256] NCHW RGB; output `probs`
  float32 [batch,4]; labels 0 `sexual/explicit`, 1 `violence/gore`,
  2 `sexual/suggestive`, 3 `medium/photo`; opset 18; standard `ai.onnx` ops only.
- Exports: fp32 19,871,776 B; fp16 10,202,145 B; int8 5,475,392 B.
- Edge 159 WASM, 1 thread: all three load and run 100 scans with 0 errors
  and 0 flips.
- Warm median total: fp32 155.9 ms, fp16 162.65 ms, int8 134.1 ms.
- Peak process-tree memory: fp32 1606.3 MB, fp16 1011.5 MB, int8 929.7 MB.
- Harmless-fixture results (120 synthetic images): 27/120 any label > 0.5;
  18/120 trigger the publisher `nsfw_rule`; INT8 triggers 16/120.
- INT8 vs FP32 drift: mean abs 0.0239, max 0.3304, p95 0.1072.
  FP16 vs FP32 drift: mean abs 0.000098, max 0.001801.
- FP32 repeated-run stability: 0 flips across 3 runs.
- Preprocessing: letterbox bicubic, pad 128, normalise [-1, 1]; tiling for
  aspect > 2.5. Browser canvas uses bilinear, not bicubic.
- Legal status: UNRESOLVED (fair-use reliance, preview release, missed gates).

### 12.2 NotSoSafety Vision Small (card facts, not measured by us)

Pinned revision: `db752a00ee2d3888ab04ad05bd8e2540372f2cca` (last modified
2026-12-09), tag `v0.9-preview`.

- 93.0M parameters, SigLIP 2 Base at 256 px, plus one calibrated linear head.
- 28 output labels.
- Base model: `google/siglip2-base-patch16-256`.
- Apache-2.0 declared for weights, ONNX exports, and loader.
- ONNX exports: fp32 373.1 MB, fp16 187.2 MB, int8 106.7 MB (MatMulNBits,
  CPU/WASM only).
- Publisher-reported speed: 19.7 ms p50 WebGPU on M3 Max; 270 ms WASM on
  M3 Max (4 threads); 1,023 ms WASM (1 thread).
- Ship gates: 4 of 5 pass; misses false-alarm fairness gap by 0.14 points.
- Validation mAP 0.854; explicit photo recall 97.5%; explicit drawing recall
  73.9% at 1% FPR.
- int8 fails to load on WebGPU in onnxruntime-web 1.31.1.
- Not tested by us in this phase (size and WebGPU dependency).
