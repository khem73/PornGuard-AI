# v0.15 Owen XS Licence Review

Date: 16 December 2026
Candidate: `OwenElliott/image-safety-classifier-xs`
Pinned revision: `2b33625727f94d117e9896bec2521d8fa030caa2`
Status: **LICENSING REVIEW REQUIRED. NOT CLEARED FOR DISTRIBUTION.**
This is engineering evidence, not legal advice. No external request was sent.
No paid licence was purchased. No response from any rights holder was received.

---

## 1. What problem is being investigated

PornGuard AI is a free, advertising-supported Edge extension. Before any new
model could ship inside it, the project must know:

- who owns the model weights and what licence applies;
- what licence applies to the base model and its architecture;
- whether the ONNX export is covered;
- where the training images came from and whether their rights allow use;
- what notices and conditions apply if the model is redistributed;
- whether training-data rights are clear enough for a public free package.

The model card declares the **MIT licence** for the fine-tuned weights. That is
promising. It is **not enough** to prove training-data rights.

## 2. Programming / evidence concept

This task is about **provenance** and **structured licence records**.

- **Provenance** means the history of a file or model: where it came from, at
  which exact version, and what changes were made.
- A **pinned revision** is a fixed version identifier (a 40-character commit
  hash here). It prevents "the model changed later" problems.
- A **SHA-256 hash** is a fingerprint of the exact bytes. Two files with the
  same hash are byte-identical.
- The research catalog (`tools/model_research/catalog.json`) stores these facts
  per model in separate sections, so a clear weight licence cannot hide an
  unclear training-data status.

## 3. How the current research records work

`catalog.json` separates:

1. `model_weights` — licence, copyright, evidence file and hash.
2. `architecture_base` — base model and its licence.
3. `onnx_export` — licence covering the exact ONNX file.
4. `runtime_dependency` — ONNX Runtime Web (MIT), already vendored.
5. `training_data` — source, provenance and rights status.

For Owen XS the catalog currently says:

- Weights: MIT, `Copyright (c) 2026 Owen Elliott`, LICENSE file in the pinned
  repository revision, LICENSE file SHA-256
  `974725c4c00d30a75dad1883552348f5b264f73de6945dbd7540ffe60e84ac2a`.
- Base: `timm/swiftformer_xs.dist_in1k`, Apache-2.0. The repository includes
  `LICENSE-APACHE-SwiftFormer` (SHA-256
  `47ebdf476fbad27d8828f767857432fb44da84f678497c0e0270e84ac54dd4a0`).
- ONNX export: stored as `onnx/image-safety-classifier-xs.onnx` in the same MIT
  repository revision. SHA-256
  `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`,
  13,137,569 bytes, opset 18.
- Runtime: ONNX Runtime Web 1.31.1, MIT, already in `extension/vendor/ort/`.
- Training data: **proprietary, not released**, about 320,000 images scraped
  from the web; rights status **UNRESOLVED**.

## 4. What was verified again in this phase

The following evidence was re-read from the pinned public repository pages on
16 December 2026. No request was sent to the author or any rights holder.

### 4.1 Exact weight copyright licence

Pinned `LICENSE` (revision `2b3362...`) says:

> Copyright (c) 2026 Owen Elliott

It contains the standard MIT permission text: use, copy, modify, merge,
publish, distribute, sublicense and sell, with the condition that the
copyright and permission notice are included in copies or substantial
portions. The software is provided "as is" without warranty.

The pinned README also says: "The fine-tuned weights and modifications in this
repository are released under the MIT License."

**Finding:** MIT for the fine-tuned weights is clearly declared in a real
licence file at the pinned revision. **Status: VERIFIED for the weight licence
text. Redistribution still needs notices and legal review of the training data.**

### 4.2 Base model and architecture

Pinned README says the model is a fine-tuned version of
`timm/swiftformer_xs.dist_in1k`, licensed under Apache-2.0, and refers to
`LICENSE-APACHE-SwiftFormer`. The pinned `config.json` lists architecture
`swiftformer_xs`, base config licence `apache-2.0`, origin URL
`https://github.com/Amshaker/SwiftFormer` and paper arXiv:2303.15446.

Checks on 16 December 2026:

- pinned `LICENSE-APACHE-SwiftFormer` contains Apache License 2.0;
- the original `Amshaker/SwiftFormer` repository `LICENSE` is Apache-2.0;
- the `huggingface/pytorch-image-models` (timm) `LICENSE` is Apache-2.0,
  Copyright 2019 Ross Wightman.

**Finding:** Base and architecture licence is Apache-2.0. Apache-2.0 allows
commercial use and redistribution, but it requires keeping copyright, licence
and NOTICE/attribution information and stating modified files. **Status:
VERIFIED for the base licence text; notice preparation is still required.**

### 4.3 ONNX export

The exact tested ONNX file is stored in the same MIT-licensed repository at
the pinned revision. Its byte size and SHA-256 match `catalog.json`:

- `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`
- 13,137,569 bytes
- opset 18 (verified with a small protobuf reader and ONNX Runtime CPU).

The pinned repository tree has no separate export licence file. The same MIT
repository licence is the only declared licence for that artifact.

**Finding:** The export appears covered by the MIT weight repository licence.
There is no separate export grant. **Status: PARTIALLY VERIFIED.** A qualified
reviewer should confirm the ONNX file is intended as a covered repository
artifact and that the README's ONNX filename wording does not create a
different artifact (the README example names the root file, while the pinned
tree stores it under `onnx/`; the tested file is the one pinned in the
catalog).

### 4.4 Third-party components and runtime

- Runtime: ONNX Runtime Web 1.31.1, MIT, already vendored in the project. No
  new runtime dependency is added by Owen XS.
- Base architecture: SwiftFormer and timm, Apache-2.0 (above).
- The pinned model card links to evaluation images and other OwenElliott
  model sizes, but the candidate uses only the ONNX artifact and code in the
  pinned repository. No Marqo runtime or Marqo weights are inside the tested
  Owen ONNX file.
- The model card says NSFW/SFW labels were checked with
  `Marqo/nsfw-image-detection-384` and manual review. That is a training
  labelling statement, not a runtime dependency. It does not transfer Marqo's
  licence to the Owen weights, and it does not resolve image rights.

### 4.5 Training data and provenance (main blocker)

Pinned model card statements:

- trained on a **proprietary dataset of about 320,000 images scraped from the
  web**;
- content includes real photos, drawings, Rule 34, screenshots, AI-generated
  images and memes;
- NSFW and SFW classes were checked with Marqo's model, with manual review for
  confident mismatches;
- NSFL (gore) is very under-represented;
- the dataset is not released and no image-source list, consent record or
  dataset card is published in the pinned repository.

The pinned repository tree contains only licence files, config, README,
evaluation images, `model.safetensors`, `pytorch_model.bin` and the ONNX file.
There is no dataset, source list or rights record.

**Finding:** Training-data provenance and rights are **UNRESOLVED**. A
permissive weight licence does not prove the right to use or distribute a model
trained on web-scraped images, including images that may depict real people or
copyrighted material. This is the main reason the candidate is **LICENSING
REVIEW REQUIRED**, not cleared.

### 4.6 Commercial redistribution in a free ad-supported extension

From an engineering reading of the declared licences:

- MIT allows commercial use and redistribution with the MIT copyright and
  permission notice.
- Apache-2.0 allows commercial use and redistribution with notices, licence
  text, change statements and patent terms.
- A free extension supported by advertising is still a commercial/public
  distribution context, so notices and licence texts matter.

**Finding:** The declared weight/base licences do not forbid the planned
distribution. **However**, distribution is **NOT CLEARED** until qualified
legal review resolves training-data provenance and confirms notices. Do not
ship Owen XS inside a public package yet.

### 4.7 Required notices if the project later ships Owen XS

If a qualified reviewer clears the candidate, the package must include at
least:

1. MIT copyright and permission notice: `Copyright (c) 2026 Owen Elliott`.
2. Apache-2.0 licence text and attribution/notice for
   `timm/swiftformer_xs.dist_in1k`, SwiftFormer (Shaker et al., ICCV 2023) and
   timm (Ross Wightman).
3. Statement that the base weights were modified by fine-tuning for image
   safety classification.
4. ONNX Runtime Web MIT notice (already required by the project).
5. Project AGPL-3.0 licence text and source offer.
6. Model name, upstream repository URL, pinned revision and exact SHA-256.

The notices must be checked inside the final package, not only in the
repository README.

## 5. What changed in the research code

- No production file changed.
- The catalogue and prior licence audit files were read and checked; their
  status remains `LICENSING REVIEW REQUIRED`.
- New automated checks in `tools/model_research/owen_tests.py` assert that the
  catalogue keeps Owen XS at `LICENSING REVIEW REQUIRED`, keeps training-data
  rights `UNRESOLVED`, keeps the commercial statement `NOT CLEARED`, keeps the
  recommendation as `NO-GO` for production now, and records the MIT copyright.
- The ONNX output validation report (`owen_output_validation_report.json`)
  records the exact tested hash, size and opset.

## 6. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/owen_tests.py
```

The licence checks are deterministic string/JSON checks against the pinned
catalog. They do not prove legal clearance. They guard against accidentally
turning an unresolved status into an approval in the research records.

## 7. What remains uncertain

- **Training-data rights:** no dataset, source list, consent record or rights
  statement exists. Qualified legal review is required.
- **Takedown and privacy risk:** scraped web images may include people,
  minors, copyrighted drawings or personal content. The model card does not
  address this.
- **NSFL scope:** gore is under-represented in training. This is a product and
  safety limitation, not only a licence issue.
- **ONNX artifact coverage:** the same MIT repository covers the ONNX file,
  but there is no separate export grant or NOTICE. Confirm in legal review.
- **Jurisdiction:** whether the training and distribution comply with local
  law is outside engineering review.
- No response from the rights holder exists. Silence is not permission. The
  earlier clarification drafts remain **DRAFT / NOT SENT**.

**Status summary:** weight licence MIT (verified text); base Apache-2.0
(verified); ONNX export same repository MIT (partially verified); runtime MIT
(verified in project); training data **UNRESOLVED**; commercial redistribution
**NOT CLEARED**; overall **LICENSING REVIEW REQUIRED**.
