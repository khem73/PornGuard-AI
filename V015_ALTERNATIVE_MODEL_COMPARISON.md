# v0.15 Alternative Model Comparison — Research Only

Date: 16 December 2026
Status: **RESEARCH / PROPOSED ONLY. No alternative model weights were
downloaded, converted, trained, replaced or integrated. No extension, manifest,
threshold, model or ZIP was changed.**
This is an engineering comparison, not legal advice. Licence and provenance
facts come from public primary metadata checked on 16 December 2026. Legal
review is still required for any chosen model.

---

## 1. Goal and what matters

We need a local, offline, free detector for PornGuard AI. It must run inside the
Microsoft Edge extension with no paid API, no cloud inference and no mandatory
server. We prefer a model whose **weight file** has clear permissive
redistribution terms (MIT, Apache-2.0 or BSD), with usable training-data
provenance.

Important constraint found during research: **NudeNet is an object detector**
(it returns body-part labels and boxes). Most alternative NSFW models are
**image classifiers** (they return one NSFW/SFW probability or a small class
set). A classifier is not a drop-in replacement. It would need changes to
`engine.js`, `policy.js`, labels, scoring, blur behaviour and thresholds. M7 is
not approved, so no such change is proposed for implementation now.

Existing evaluation rules stay: harmless synthetic fixtures only for Track A,
no explicit material, and no Track B without approval.

---

## 2. Summary table (engineering view, not legal advice)

| Candidate | Source and version | Licence on actual weights (evidence) | Commercial redistribution (engineering view) | Training/data provenance | Size and format | Browser / ONNX readiness | Performance requirement | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **NudeNet 320n** (current) | `notAI-tech/NudeNet` release `v3.4-weights`; SHA-256 `c15d8273…0f0f` | Repo + wheel licence files AGPL-3.0; ONNX metadata AGPL-3.0 Ultralytics; PyPI metadata says MIT (conflict) | **BLOCKED / unresolved** for new ad-supported package | Upstream says YOLOv8n-based; training data provenance not public | 12.15 MB ONNX, 320×320 detector, 18 labels | Production path already tested in Edge | Current v0.14.1 baseline | **Keep frozen; do not ship new package until resolved** |
| **OwenElliott/image-safety-classifier-s** (also xs/m/l) | HF `OwenElliott/image-safety-classifier-s` | **MIT** for fine-tuned weights (`LICENSE` file); base `timm/swiftformer_s.dist_in1k` Apache-2.0 (`LICENSE-APACHE-SwiftFormer`) | **Yes, subject to MIT/Apache notices** (weight licence files are explicit) | Proprietary dataset of ~320,000 web-scraped images; NSFL/NSFW labels partly checked with Marqo; dataset not released | s ONNX 23.70 MB (fp32), 5.65M params; xs 13.14 MB; m 46.31 MB; l 111.12 MB | **ONNX provided**, 224×224, preprocessing and softmax inside graph; 3 classes NSFL/NSFW/SFW | Small SwiftFormer; likely fast in WASM, but **NOT MEASURED** in Edge | **Top candidate to evaluate**; classifier only; provenance risk |
| **Marqo/nsfw-image-detection-384** | HF `Marqo/nsfw-image-detection-384` | Model card and HF metadata say **Apache-2.0**; no separate LICENSE file in source repo. Third-party ONNX export includes Apache-2.0 notice | **Yes, subject to Apache-2.0 notices**; confirm licence text with exact artifact | Proprietary dataset ~220,000 images (100k NSFW + 100k SFW train; 10k + 10k test), includes real photos, drawings, Rule 34, memes, AI images; not released | Source safetensors 22.40 MB; ONNX export 22.45 MB, opset 17; ViT-tiny 384×384, 2 classes | **ONNX exports exist** (ICIJ and KanariKanaru third-party); 384×384 input, resize bicubic, mean/std 0.5 | ViT-tiny at 384×384; probably heavier than 224×224 SwiftFormer; **NOT MEASURED** in Edge | **Second candidate to evaluate**; small and permissive, but 384 input and third-party conversion need verification |
| **AdamCodd/vit-base-nsfw-detector** | HF `AdamCodd/vit-base-nsfw-detector` | Model card and HF metadata say **Apache-2.0**; no separate LICENSE file listed | **Yes, subject to Apache-2.0 notices** | ~25,000 images (drawings, real photos); dataset sources not listed or released; model card warns it is strict about cleavage/skin and worse on AI images | ONNX: q4f16 50.30 MB, q4 57.93 MB, int8/quantized 88.50 MB, fp16 172.39 MB, fp32 344.57 MB; ViT-base 384×384 | **Transformers.js ONNX ready** in repo | Large ViT-base; heavier than current 320n; quantized accuracy loss warned; **NOT MEASURED** in Edge | Lower priority; large size and weaker provenance detail |
| **Freepik/nsfw_image_detector** | HF `Freepik/nsfw_image_detector` | **MIT** model card/licence; base EVA02 `timm/eva02_base_patch14_448...` MIT | **Yes, subject to MIT notice** | 100,000 synthetically labelled images; manual bias-aware check; source image collection details not fully public | 172.73 MB safetensors; EVA02-base, 448×448, 4 classes neutral/low/medium/high; no ONNX file | **No ONNX provided**; conversion and quantisation needed | Card reports GPU timings (10–28 ms on RTX 3090), not browser WASM; likely heavy; **NOT MEASURED** | Heavy; research only unless a small quantised ONNX variant is tested |
| **Falconsai/nsfw_image_detection** | HF `Falconsai/nsfw_image_detection` | Model card and HF metadata say **Apache-2.0**; no LICENSE file listed | **Yes, subject to Apache-2.0 notices** | “Proprietary dataset” of 80,000 images; little provenance detail | 343.22 MB safetensors; ViT-base, 224×224, 2 classes; no ONNX | Needs conversion; large file | Large ViT-base; **NOT MEASURED** in Edge | Low priority; size and provenance detail |
| **Bumble private-detector** | `bumble-tech/private-detector` (repo and weight archive) | Repo **Apache-2.0**; weight archive (Google Cloud) has no separate licence notice found in README/repo; confirm terms for the archive | **Likely yes under Apache-2.0, but weight-archive terms need written confirmation** | Bumble internal dataset of “lewd images”; not public; paper describes model but dataset/consent details limited | Weight ZIP 593.08 MB (SavedModel + checkpoint); EfficientNetV2, TensorFlow SavedModel, no ONNX | **No ONNX**; needs TensorFlow→ONNX conversion and size reduction | Heavy archive; conversion required; **NOT MEASURED** in Edge | Research only; heavy and TensorFlow-based |
| **OpenNSFW2 / Yahoo Open-NSFW** | `bhky/opennsfw2` v0.19.0 + Yahoo `open_nsfw` | Wrapper code **MIT**; Yahoo repo **BSD-2-Clause**; weights `open_nsfw_weights.h5` (24.22 MB) hosted in opennsfw2 v0.1.0 release; exact weight-file coverage should be confirmed | **Likely yes under BSD-2/MIT with notices**; confirm weights are covered | Yahoo 2016 model; repo discontinued; training data/provenance not documented in detail | H5/Keras 24.22 MB; 224×224 crop pipeline; no ONNX | **No ONNX**; conversion needed; older architecture | Unknown browser speed; old model; no recent benchmark | Low priority; legacy and conversion required |
| **NSFWJS / GantMan nsfw_model** | `infinitered/nsfwjs` v4.4.0 + `GantMan/nsfw_model` | NSFWJS code **MIT**; `nsfw_model` repo has MIT-style `LICENSE.md` but says third-party material has other licences, GitHub API shows “Other/NOASSERTION”; weights not separately documented | **Needs confirmation** for exact weight files and third-party training material | README says trained on 60+ GB of data from `nsfw_data_scraper`; training data not distributable; third-party rights unclear | TFJS models: MobileNetV2 ~2.75 MB, MobileNetV2Mid ~4.44 MB, InceptionV3 ~22.6 MB (with JSON); no ONNX | TFJS native, **not ONNX**; conversion needed | Small MobileNet possible, but older model | Not preferred; licence and provenance for weights are unclear |
| **Excluded: deepghs/nudenet_onnx mirror** | HF mirror | Mirror tag says `apache-2.0`; upstream NudeNet is AGPL-3.0 | **Not reliable**; mirror is not rights holder | Same NudeNet weights | — | — | — | **Exclude**; do not rely on third-party mirror licence |
| **Excluded: EraX Anti-NSFW** | HF `erax-ai/EraX-Anti-NSFW-V1.1` | Card says Apache-2.0, but weights are YOLO11-based; Ultralytics terms say YOLO models need AGPL or Enterprise | **Conflicting / unclear** | Not needed | YOLO11 weight files | — | — | **Exclude** until licence conflict is resolved |
| **Excluded: desert-ant-labs/moderator** | HF `desert-ant-labs/moderator` | Custom **source-available** licence `desert-ant-labs-source-available` | **No — not a permissive open licence**; terms at `https://license.desertant.com/` | Claims controlled public-domain/CC and generated data | 9.32 MB CoreML/LiteRT package; no ONNX | Not ONNX | — | **Exclude** unless terms change and are approved |
| **Exploratory: lucid-nsfw-4class** | HF `darshan12222/lucid-nsfw-4class` | Tagged Apache-2.0; fine-tune of Marqo | Possible under Apache-2.0, but single-author/low-maturity model | Self-collected social-feed data + public datasets; raw data not released; card notes platform copyright/ToS limits | 22.52 MB FP32 ONNX, 4 classes including gore | ONNX ready | Accuracy 0.815 on own validation; **NOT MEASURED** in Edge | Optional later check; low maturity and provenance concerns |

---

## 3. Detailed notes on the most relevant options

### 3.1 OwenElliott/image-safety-classifier family (leading candidate)

- Source: `https://huggingface.co/OwenElliott/image-safety-classifier-s`
  (also `-xs`, `-m`, `-l`).
- Weights licence: MIT `LICENSE` (Copyright 2026 Owen Elliott) plus base
  SwiftFormer Apache-2.0 licence file. Exact weight licence is written in the
  repository, not only in metadata. Commercial use and redistribution are
  allowed under MIT, with copyright and licence notice; include Apache-2.0
  notice for the SwiftFormer base.
- Architecture/input: SwiftFormer classification, 224×224 RGB, 3 labels
  `NSFL`, `NSFW`, `SFW`. ONNX graph includes normalisation and softmax; input
  pixel values 0–255. We would ignore `NSFL` (gore) or map only `NSFW` unless
  product requirements change; that is a product decision.
- Sizes: xs ONNX 13.14 MB (3.5M params), s ONNX 23.70 MB (5.65M params),
  m ONNX 46.31 MB (12.1M params), l ONNX 111.12 MB (28.5M params). The xs
  weight is close to the current 12.15 MB model; handling differences would
  still need testing.
- Claimed evaluation: model card reports accuracy 97.76% / 97.99% / 98.06% /
  98.20% for xs/s/m/l on the author's dataset, and vendor-run comparisons with
  Marqo and Falconsai. These are **not independently verified**.
- Limitations: the dataset is proprietary and web-scraped (~320,000 images,
  including drawings, Rule 34, memes, AI images). NSFL is under-represented.
  No dataset or exact image-source list is released. The card says use at your
  own risk. Training-data provenance and rights still need legal review even
  though the weight licence is MIT.
- Why promising: explicit MIT weight licence, real ONNX file, small enough for
  browser, 224×224 input, no paid API, no YOLO/AGPL conflict.

### 3.2 Marqo/nsfw-image-detection-384 (strong second candidate)

- Source: `https://huggingface.co/Marqo/nsfw-image-detection-384`.
- Licence: Apache-2.0 declared in model card/metadata. The source repository
  does not list a separate LICENSE file; ask for/confirm a licence text with
  the exact weight file before distribution. Third-party ONNX export
  `KanariKanaru/nsfw-image-detection-384-onnx` includes `LICENSE-APACHE-2.0.txt`
  and `MODEL_NOTICES.md`; the ONNX file SHA-256 is
  `e9350e576608afe4b57a089ffeb0ebafa1389cdcea4882dd61df28c45f1c24d2`
  (from that repo's `SHA256SUMS`; not independently reproduced by us because we
  did not download weights). ICIJ also publishes an Apache-2.0 ONNX export.
- Architecture/input: ViT-tiny, 384×384, 2 classes NSFW/SFW, bicubic resize,
  mean/std 0.5; opset 17. Source safetensors 22.40 MB; ONNX export 22.45 MB.
- Claimed evaluation: 98.56% accuracy on the authors' proprietary 20,000-image
  test set (10k NSFW/10k SFW), trained on ~220,000 images. Threshold curves are
  published, but the dataset is not public and the test is vendor-run.
- Limitations: proprietary dataset includes scraped/web material, Rule 34 and
  AI images; dataset not released; no independent benchmark. 384×384 ViT
  inference in WASM may be slower or use more memory than current 320×320
  YOLOv8n; must be measured. Needs a classifier-to-blur-policy redesign.

### 3.3 AdamCodd/vit-base-nsfw-detector (utility candidate)

- Source: `https://huggingface.co/AdamCodd/vit-base-nsfw-detector`.
- Licence: Apache-2.0 in model card/metadata; no separate LICENSE file listed.
- ONNX sizes: quantized/int8 88.50 MB, q4 57.93 MB, q4f16 50.30 MB, fp16
  172.39 MB, fp32 344.57 MB. Transformers.js ready.
- Claimed evaluation: accuracy 0.9654, AUC 0.9948 on its own test; on generated
  images accuracy drops to 0.8600. The card warns quantised ONNX slightly
  lowers accuracy and the model treats cleavage/skin as NSFW.
- Provenance: ~25,000 drawings/photos; exact dataset sources not listed;
  not released. Base `google/vit-base-patch16-384` is Apache-2.0.
- Limitations: large ViT-base, 384×384; quantisation accuracy risk; likely
  heavier than current model; provenance detail weak.

### 3.4 Freepik/nsfw_image_detector (higher-quality labels, but heavy)

- Source: `https://huggingface.co/Freepik/nsfw_image_detector`.
- Licence: MIT (Copyright 2025 Freepik Company S.L.); base EVA02 model MIT.
- Model: EVA02-base, 448×448, 4 classes neutral/low/medium/high; 172.73 MB
  safetensors; no ONNX in repo. Trained on 100,000 synthetically labelled
  images with deduplication and manual bias checks. Speed card uses RTX 3090
  GPU (10–28 ms), not browser WASM.
- Limitations: too large as-is for the extension; ONNX export and
  quantisation required; source image collection details need checking;
  internal benchmark only.

### 3.5 Other candidates and exclusions

- **Falconsai/nsfw_image_detection**: Apache-2.0, 343 MB ViT-base, 224×224,
  80k proprietary images, no ONNX. Large and provenance opaque.
- **Bumble private-detector**: Apache-2.0 repo; EfficientNetV2 TensorFlow
  SavedModel in a 593 MB ZIP; internal dataset; no ONNX; needs conversion and
  size reduction; confirm weight archive licence.
- **OpenNSFW2 / Yahoo Open-NSFW**: old Yahoo model; wrapper MIT, upstream
  BSD-2-Clause; 24.22 MB H5 weights; no ONNX; discontinued upstream; datasets
  and performance documentation limited.
- **NSFWJS / GantMan nsfw_model**: NSFWJS code MIT, small TFJS models
  (2.75–22.6 MB), but underlying weights and 60+ GB scraped training data have
  unclear/third-party terms; TFJS not ONNX.
- **deepghs/nudenet_onnx**: third-party mirror labelled apache-2.0 while the
  upstream is AGPL-3.0; not the rights holder. **Exclude.**
- **EraX Anti-NSFW**: claims Apache-2.0 but uses YOLO11; conflicts with
  Ultralytics AGPL/Enterprise terms. **Exclude.**
- **desert-ant-labs/moderator**: custom source-available licence, not
  permissive; no ONNX. **Exclude.**
- **darshan12222/lucid-nsfw-4class**: Apache-2.0 fine-tune of Marqo, 22.5 MB
  ONNX, but self-collected social data, raw data withheld, 0.815 accuracy on
  own validation, low maturity. Optional later check only.

---

## 4. Technical and commercial implications

### 4.1 Detector to classifier is a product change

NudeNet returns multiple body-part detections with boxes. The current extension
uses those labels and scores in `engine.js` and `policy.js` (low/medium/high
explicit and suggestive thresholds). All permissive candidates found are
single-label or small-class classifiers. Replacing NudeNet would require:

- new model loading and inference code (ONNX op compatibility check);
- a new score mapping and threshold policy;
- new blur decisions (whole-image blur instead of body-part detection);
- new tests and a new evaluation; thresholds would have to be recalibrated;
- a new privacy/store listing description if behaviour changes.

That work is **NOT APPROVED** and is not done here.

### 4.2 Size, speed and memory

- Current ONNX model: 12.15 MB; v0.14.1 package: 35.4 MB; cold median about
  2.4 s and warm median about 0.27 s in the v0.15 M4 test.
- A candidate must stay near the package size limit and the provisional 20%
  regression limit for speed and peak memory. None of the candidates has been
  measured in Edge yet.
- Smallest promising ONNX files: Owen xs 13.14 MB and Marqo export 22.45 MB.
  Input sizes differ (224×224 SwiftFormer vs 384×384 ViT-tiny), so file size
  alone does not predict speed.

### 4.3 Licence and commercial implications

- OwenElliott and Freepik have explicit MIT weight licences; Marqo, AdamCodd
  and Falconsai declare Apache-2.0 in metadata/card (some without a separate
  LICENSE file); OpenNSFW2/Yahoo are MIT/BSD-2. Permissive licences generally
  allow commercial use and redistribution with copyright/licence notices.
  They do **not** remove the need to check training-data provenance and
  third-party rights.
- Most candidate training sets are proprietary or scraped and not released.
  Permissive weight licence plus unclear training-data rights is better than
  current AGPL ambiguity, but is not zero risk. Legal review is still needed,
  especially for advertising-supported distribution.
- No candidate requires a paid API or cloud service. ONNX runs locally.
- No paid licence, Enterprise plan or service is authorised or purchased.
- The project can remain AGPL-3.0 even if a permissive model is chosen, or
  switch later only if approved; keep current `LICENSE` and notices.

---

## 5. Recommended evaluation methodology (for future approval)

Do not start until the user approves a candidate evaluation. Suggested steps:

1. **Legal gate first.** Capture the exact licence text and source URL for the
   weight file; record SHA-256 and file size; confirm base-model licence and
   notice needs; record training-data provenance; get written clarification if
   any term is unclear. Store evidence in a licensing file. No integration
   before this gate.
2. **Download-free comparison first.** Use only metadata and public model cards.
   Download a candidate weight only after approval, into a temporary folder
   outside `guardian/`.
3. **Adapter test in the existing harness.** Use the real Edge path
   (`offscreen.js` canvas preprocess, ONNX Runtime Web WASM) and harmless
   synthetic fixtures only. Measure:
   - tensor agreement between browser canvas and Python copy;
   - false positives, stability across 3 runs, score margins, near-gate items;
   - cold/warm latency and peak memory against v0.14.1 baseline (20% limit);
   - package size impact and CSP/opset compatibility.
4. **Do not use vendor accuracy as our result.** Record vendor claims separately
   and label our numbers **NOT MEASURED** until tested. Use the same fixed
   synthetic fixture set and seed for comparison; do not tune or remove
   difficult fixtures.
5. **Future governed set.** Precision, recall, TP, FN and FNR stay
   **NOT MEASURED** until a separately approved governed dataset exists
   (minimum 200 positives / 400 negatives). No explicit material is required,
   viewed, labelled or stored by us for Track A. Any Track B work needs separate
   approval and governance.
6. **Threshold mapping and product review.** Decide whether whole-image blur
   with a classifier is acceptable, how to handle the NSFL/gore class (exclude
   or map), and whether suggestive/explicit levels can still be represented.
7. **Final decision record.** Compare legal evidence, measured Edge results,
   package size, provenance risk and product behaviour. Do not replace the
   model without approval.

---

## 6. Recommended next steps

1. **Keep v0.14.1 frozen.** Do not build a v0.15 ZIP or package an unresolved
   model.
2. **Review and approve the two clarification requests in
   `V015_LICENSING_CLARIFICATION_REQUESTS.md`.** Send only after approval; log
   any reply verbatim. Silence is not permission.
3. **If a fallback path is wanted, approve research only** on the top two
   candidates:
   - `OwenElliott/image-safety-classifier-s` (or `-xs` for smaller size): MIT
     weights, ONNX, 224×224;
   - `Marqo/nsfw-image-detection-384` with a verified ONNX export: Apache-2.0,
     ONNX, 384×384.
   First ask for/confirm a separate licence file for Marqo, and get legal review
   of training-data provenance for both.
4. **Do not purchase** an Ultralytics Enterprise licence or any other paid
   service. Do not download, train, convert or integrate any alternative model
   until approved.
5. **Prepare notices** for any future package (model MIT/Apache notice +
   copyright, base-model notice, ONNX Runtime MIT notice, block-list notices,
   project AGPL-3.0 licence). Do not modify frozen v0.14.1.
6. **Wait for user review** before model replacement, threshold changes,
   licensing purchases or release packaging.

---

## 7. Limitations of this research

- Metadata was read from public Hugging Face, GitHub, PyPI and vendor pages on
  16 December 2026. Licences can change; re-check before distribution.
- No alternative weight file was downloaded, hashed or run. Reported sizes come
  from public file listings. Accuracy numbers are vendor claims, not our
  measurements. Browser speed/memory and ONNX WebAssembly compatibility are
  **NOT TESTED**.
- Training-data provenance is incomplete for almost every candidate. A
  permissive model weight licence does not by itself prove training-data rights
  or resolve privacy/consent issues.
- This document is engineering research, not legal advice. Qualified legal
  review is required before any model is shipped.
