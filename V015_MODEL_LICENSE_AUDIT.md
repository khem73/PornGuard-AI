# v0.15 Model License Audit — Alternative Candidates

Date: 16 December 2026
Status: **RESEARCH / ENGINEERING EVIDENCE ONLY — NOT LEGAL ADVICE. No candidate
is cleared for production distribution. No production file, model, threshold,
manifest or ZIP was changed.**
Frozen baseline: v0.14.1 (`dist/pornguard-ai-0.14.1.zip`, SHA-256
`e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`);
model `extension/models/nudenet-320n.onnx`, SHA-256
`c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.

No external licence request was sent. The clarification drafts in
`V015_LICENSING_CLARIFICATION_REQUESTS.md` remain **DRAFT / NOT SENT**. No paid
licence or service was purchased.

---

## 1. Summary — the eight licence questions

| Question | NudeNet 320n (baseline) | OwenElliott XS | Marqo 384 (KanariKanaru ONNX export) |
| --- | --- | --- | --- |
| 1. Model-weight licence | **UNRESOLVED**: repo/wheel/ONNX metadata say AGPL-3.0; PyPI metadata says MIT | **MIT** (`LICENSE` in pinned repo, Copyright (c) 2026 Owen Elliott); README confirms fine-tuned weights are MIT | **Apache-2.0 declared** in model card and Hugging Face metadata; **no separate LICENSE file** in the source repository at the pinned revision |
| 2. Model architecture / base licence | Ultralytics YOLOv8n; AGPL-3.0 or paid Enterprise licence | Apache-2.0: `timm/swiftformer_xs.dist_in1k`; repo includes `LICENSE-APACHE-SwiftFormer` | Apache-2.0: `timm/vit_tiny_patch16_384.augreg_in21k_ft_in1k` (timm/ViT) |
| 3. ONNX export licence | Same unresolved file as upstream release; no separate export grant | MIT — ONNX file is in the same MIT repository revision | Apache-2.0 declared on third-party exporter repo; includes `LICENSE-APACHE-2.0.txt` and `MODEL_NOTICES.md` |
| 4. Runtime dependency licences | ONNX Runtime Web 1.31.1 MIT; browser not distributed | Same ONNX Runtime Web 1.31.1 MIT; browser not distributed | Same ONNX Runtime Web 1.31.1 MIT; browser not distributed |
| 5. Training-data provenance | Not public; rights unresolved | Proprietary ~320,000 web-scraped images, not released; rights unresolved | Proprietary 220,000 images (100k NSFW + 100k SFW train; 10k + 10k test), not released; rights unresolved |
| 6. Required attribution / notices | Project AGPL-3.0; NudeNet/Ultralytics attribution; ONNX Runtime MIT; block-list credits | MIT notice + copyright; Apache-2.0 notice for SwiftFormer/timm; ONNX Runtime MIT; project AGPL-3.0 | Apache-2.0 licence text; Marqo attribution; KanariKanaru conversion notice; timm/ViT attribution; ONNX Runtime MIT; project AGPL-3.0 |
| 7. Commercial redistribution permission | **BLOCKED / UNRESOLVED** | Declared MIT permits commercial use and redistribution with notices; **NOT CLEARED** until training-data rights review | Declared Apache-2.0 permits commercial use and redistribution with notices; **NOT CLEARED** until source licence text, conversion chain and training-data rights review |
| 8. Modification and redistribution conditions | Unresolved; keep frozen file unchanged | MIT: keep copyright and permission notice; no warranty. Apache-2.0 base: keep notices and licence, state changes | Apache-2.0: keep copyright, licence and notices, state changes, patent grant; keep export notices |
| Status | **UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW** | **LICENSING REVIEW REQUIRED** | **LICENSING REVIEW REQUIRED** |

**Local research use** for both candidates is supported by their declared
permissive terms (MIT for OwenElliott, Apache-2.0 declared for Marqo/export).
The candidate ONNX files were downloaded to a temporary folder **outside** the
Git repository for local testing only. Local research permission and public
redistribution permission are separate decisions.

---

## 2. Exact artefacts and verification

| Item | OwenElliott XS | Marqo 384 (ONNX export) |
| --- | --- | --- |
| Source repository | `OwenElliott/image-safety-classifier-xs` | `Marqo/nsfw-image-detection-384` (source) and `KanariKanaru/nsfw-image-detection-384-onnx` (export) |
| Pinned revision | `2b33625727f94d117e9896bec2521d8fa030caa2` | Marqo: `0c26ec22111b83f106d72a55f611ec35962bcb65`; export: `8edc47eedf74b30fd379673bc202fe3b754b1538` |
| Artifact | `onnx/image-safety-classifier-xs.onnx` | `model.onnx` (third-party export) |
| Source URL | `https://huggingface.co/OwenElliott/image-safety-classifier-xs/resolve/2b33625727f94d117e9896bec2521d8fa030caa2/onnx/image-safety-classifier-xs.onnx` | `https://huggingface.co/KanariKanaru/nsfw-image-detection-384-onnx/resolve/8edc47eedf74b30fd379673bc202fe3b754b1538/model.onnx` |
| Downloaded size | 13,137,569 bytes (matches pinned revision listing) | 22,450,633 bytes (matches pinned revision listing) |
| Downloaded SHA-256 | `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689` | `e9350e576608afe4b57a089ffeb0ebafa1389cdcea4882dd61df28c45f1c24d2` (matches export `SHA256SUMS`) |
| Opset | 18 (read from ModelProto) | 17 (read from ModelProto; also declared in export manifest) |
| Metadata evidence | `LICENSE` SHA-256 `974725c4…`; `LICENSE-APACHE-SwiftFormer` SHA-256 `47ebdf47…`; `README.md` SHA-256 `e5edec3d…`; `config.json` SHA-256 `8c04885b…` | Marqo `README.md` SHA-256 `619f379b…`; export `LICENSE-APACHE-2.0.txt` SHA-256 `b4123048…`; `MODEL_NOTICES.md` SHA-256 `265c7254…`; `SHA256SUMS` SHA-256 `3f0b6695…`; `conversion_report.json` SHA-256 `e4de57b4…` |
| Local research status | **VERIFIED** download, hash, contract and Edge load/inference | **VERIFIED** download, hash, contract and Edge load/inference; provenance chain **PARTIALLY VERIFIED** |

Full hashes and URLs are in `tools/model_research/catalog.json` and the
aggregate metadata report `tools/model_research/metadata_report.json`.

---

## 3. Candidate A — OwenElliott/image-safety-classifier-xs

### 3.1 Licence evidence

- `LICENSE` in the pinned repository is the MIT licence, Copyright (c) 2026
  Owen Elliott.
- `README.md` says: “The fine-tuned weights and modifications in this
  repository are released under the MIT License.” It also says the model is a
  fine-tuned version of `timm/swiftformer_xs.dist_in1k` (Apache-2.0) and
  includes `LICENSE-APACHE-SwiftFormer`.
- Hugging Face metadata says `license: mit` and base model
  `timm/swiftformer_xs.dist_in1k`.
- The ONNX file is stored in the same repository revision. No separate ONNX
  export licence or third-party converter is involved.

### 3.2 Training data

The model card says the dataset is a proprietary set of about 320,000 images
scraped from the web. It includes real photos, drawings, Rule 34, screenshots,
AI-generated images and memes. NSFW/SFW labels were checked with
`Marqo/nsfw-image-detection-384` and manual review. The NSFL class is
under-represented. The dataset, image-source list and consent record are **not
released**.

**Engineering view:** the weight licence is clear and permissive, but it does
not itself establish the lawful provenance of the training images or resolve
privacy/consent issues. For a free, advertising-supported public extension,
qualified legal review is still needed. Status: **LICENSING REVIEW REQUIRED**.

### 3.3 Notices if ever approved for distribution

1. MIT copyright notice and permission text: Copyright (c) 2026 Owen Elliott.
2. Apache-2.0 licence and notices for the SwiftFormer base and timm.
3. ONNX Runtime Web MIT notice (runtime dependency).
4. Project AGPL-3.0 licence and source offer.
5. State that the model is unmodified; keep internal file metadata intact.

### 3.4 Modification conditions

MIT allows use, copy, modification, merge, publication, distribution,
sublicensing and sale, provided the copyright and permission notice are
included in copies or substantial portions. The software is provided “as is”
without warranty.

---

## 4. Candidate B — Marqo/nsfw-image-detection-384 and its ONNX export

### 4.1 Licence evidence

- The Marqo model card and Hugging Face cardData declare `apache-2.0`.
- The source repository at the pinned revision lists `README.md`,
  `config.json`, `model.safetensors` and images — **no separate LICENSE or
  NOTICE file**.
- The ONNX file used for research is from
  `KanariKanaru/nsfw-image-detection-384-onnx`, which declares Apache-2.0,
  `base_model: Marqo/nsfw-image-detection-384`, and includes
  `LICENSE-APACHE-2.0.txt` and `MODEL_NOTICES.md`.
- The export `SHA256SUMS` lists `model.onnx` SHA-256
  `e9350e576608afe4b57a089ffeb0ebafa1389cdcea4882dd61df28c45f1c24d2`; our
  downloaded file matches exactly.
- `conversion_report.json` says the exporter converted
  `KanariKanaru/nsfw-image-detection-384` at revision
  `dcbee2f0570c16c3212bc6b81bb8911194b9fa62` using `torch.onnx.export`, opset
  17. Validation compared source and ONNX output on one random input (max
  logit difference 7.15e-7, top-label match 1). This is a numerical parity
  check on one input, not an accuracy evaluation.

**Provenance concern:** the export was made from an intermediate repository
`KanariKanaru/nsfw-image-detection-384`, not directly from the Marqo
repository. The export card names Marqo as the base model. Byte identity of
the intermediate safetensors with Marqo's `model.safetensors` was not
independently verified by us. This chain needs confirmation. Status:
**PARTIALLY VERIFIED**.

### 4.2 Training data

The Marqo model card says the model was trained on a proprietary dataset of
220,000 images: 100,000 NSFW and 100,000 SFW training images, plus 10,000 NSFW
and 10,000 SFW test images. Content includes real photos, drawings, Rule 34,
memes and AI-generated images. The dataset is **not released**. Status:
**rights unresolved**.

### 4.3 Notices if ever approved for distribution

1. Apache-2.0 licence text (the export includes `LICENSE-APACHE-2.0.txt`).
2. Marqo model name, source URL and model card attribution.
3. KanariKanaru ONNX conversion attribution and `MODEL_NOTICES.md`.
4. timm / ViT attribution and Apache-2.0 notice.
5. ONNX Runtime Web MIT notice.
6. Project AGPL-3.0 licence and source offer.

### 4.4 Modification conditions

Apache-2.0 allows commercial use, modification and redistribution if the
license and copyright notices are kept, changes are stated, any NOTICE file is
included and patent terms are followed. The source repository has no separate
LICENSE file, so the exact licence text attached to the original weights
should be confirmed before distribution.

---

## 5. Runtime dependencies

| Component | Licence | Where used | Note |
| --- | --- | --- | --- |
| ONNX Runtime Web 1.31.1 (`ort.wasm.min.mjs`, `ort-wasm-simd-threaded.*`) | MIT | Production extension and research probe | Currently vendored in `extension/vendor/ort/`. MIT notice should travel with any distributed package; frozen v0.14.1 ZIP does not include notices (prior finding, unchanged). |
| Python `onnxruntime` 1.32.0 | MIT | Research metadata inspection | Test-side only; not shipped. |
| `numpy` | BSD-3-Clause | Research and tests | Test-side only. |
| `Pillow` | HPND (permissive) | Research preprocessing copy and tests | Test-side only. |
| `opencv-python` | Apache-2.0 (OpenCV; wrapper MIT) | Existing eval fixtures | Test-side only. |
| Microsoft Edge | Proprietary browser, not redistributed | Runtime host | No licence needed to load an extension in Edge. |

No candidate requires a paid API, cloud inference or mandatory server. All
inference runs locally in the browser.

---

## 6. What is still needed before any distribution

1. **OwenElliott:** qualified legal review of training-data provenance and
   rights for a free, advertising-supported public extension. Confirm notice
   wording.
2. **Marqo:** obtain or confirm the Apache-2.0 licence text for the exact
   original weights; verify the third-party conversion chain; legal review of
   training-data provenance and rights.
3. **Both:** keep the pinned hashes and licence evidence with any release
   record; include notices in the distributed package or a linked notice file
   in an approved future release; do not claim clearance without review.
4. **NudeNet:** written rights-holder clarification and qualified legal review
   remain open. No new package containing the current model should be
   distributed while this is unresolved.
5. **No paid licence, Enterprise plan, service or external request** is
   authorised or made here.

---

## 7. Limits of this audit

- Evidence was read from public Hugging Face pages and files on 16 December
  2026 at pinned revisions. Licences and repository contents can change;
  re-check before any distribution.
- This is not legal advice. A permissive software or weight licence does not by
  itself establish lawful training-data provenance.
- Local research testing does not grant redistribution permission.
- “Apache-2.0 declared” is weaker evidence than a licence file; “MIT” on the
  weight repository is clear for the weights but does not resolve the dataset.
- The frozen v0.14.1 package, model, thresholds and all historical ZIPs remain
  unchanged.
