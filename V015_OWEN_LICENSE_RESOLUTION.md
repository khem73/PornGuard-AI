# v0.15 Owen XS License Resolution Report

Date: 16 December 2026 (section 11 added 17 December 2026; status unchanged)
Candidate: `OwenElliott/image-safety-classifier-xs`
Pinned revision: `2b33625727f94d117e9896bec2521d8fa030caa2`
Artifact: `onnx/image-safety-classifier-xs.onnx`
SHA-256: `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`
Size: 13,137,569 bytes
OPSET: 18
Status: **LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION**

This is engineering evidence, not legal advice. No external request was sent.
No paid licence was purchased. No response from any rights holder was received.

This report completes `V015_OWEN_LICENSE_REVIEW.md`. It separates verified
facts, partially verified points and unresolved legal questions. It also
explains why an MIT declaration does not automatically clear training data.

---

## 1. What problem is being investigated

PornGuard AI is free and supported by advertising. Advertising-supported
distribution is still commercial distribution. The project must know:

- what rights each part of Owen XS grants;
- what notices and conditions apply if the ONNX file is placed inside a
  public Microsoft Edge extension package;
- whether training-data provenance blocks redistribution;
- which third-party components exist and which ones are actually shipped;
- what evidence would be enough to change the status.

A permissive weight licence is not proof of training-data rights.

## 2. Programming / evidence concepts

- **Licence chain:** the separate rights of the training data, base model,
  fine-tuned weights, ONNX export, runtime library and project code.
- **Commercial use:** use in a product that earns money, including a free
  product that shows advertisements or collects advertising revenue.
- **Redistribution:** giving copies of the model file to users inside the
  extension package.
- **Notice file:** a text file in the package that keeps copyright, licence
  text and attribution. A web link alone may not satisfy a licence condition.
- **Provenance:** where data and files came from, with an auditable record.
- **Pinned artifact:** an exact repository revision plus SHA-256 and byte
  size, so the reviewed file cannot change silently.

## 3. Exact model source and version (VERIFIED)

| Item | Value |
| --- | --- |
| Upstream repository | `OwenElliott/image-safety-classifier-xs` |
| Pinned revision | `2b33625727f94d117e9896bec2521d8fa030caa2` |
| Repo artifact | `onnx/image-safety-classifier-xs.onnx` |
| Download pin | `https://huggingface.co/OwenElliott/image-safety-classifier-xs/resolve/2b33625727f94d117e9896bec2521d8fa030caa2/onnx/image-safety-classifier-xs.onnx` |
| Model SHA-256 | `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689` |
| Model size | 13,137,569 bytes |
| Opset | 18 |
| Weight `LICENSE` SHA-256 | `974725c4c00d30a75dad1883552348f5b264f73de6945dbd7540ffe60e84ac2a` |
| Base `LICENSE-APACHE-SwiftFormer` SHA-256 | `47ebdf476fbad27d8828f767857432fb44da84f678497c0e0270e84ac54dd4a0` |
| Licence record | `tools/model_research/catalog.json` |

No weights are tracked in Git. Research copies were kept in a temporary folder
outside the repository and were deleted after testing.

## 4. Verified information

These points are supported by files, metadata or repository text checked in
the pinned revision.

1. **Fine-tuned weight licence (VERIFIED):** the repository has a real
   `LICENSE` file containing the MIT permission text and
   `Copyright (c) 2026 Owen Elliott`. The pinned README says the fine-tuned
   weights and modifications are released under the MIT License.
2. **Base model and architecture licence (VERIFIED):** the pinned README says
   the model is fine-tuned from `timm/swiftformer_xs.dist_in1k`, licensed
   under Apache-2.0. The pinned `config.json` lists `swiftformer_xs`,
   `apache-2.0`, and the SwiftFormer origin. The pinned repository includes
   `LICENSE-APACHE-SwiftFormer`, and the original SwiftFormer and timm
   repositories are Apache-2.0.
3. **Runtime (VERIFIED):** the project already vendors ONNX Runtime Web
   1.31.1 under MIT in `extension/vendor/ort/`. Owen XS adds no new runtime
   dependency and no paid API.
4. **ONNX artifact identity (VERIFIED):** the tested file is
   `onnx/image-safety-classifier-xs.onnx` at the pinned revision, with the
   exact byte size and SHA-256 above. Its input is `image` float32
   `[batch, 3, 224, 224]` and its output is `probabilities` float32
   `[batch, 3]`, with a Softmax node inside the graph.
5. **Training-data statement (VERIFIED as a statement, not as clearance):** the
   pinned model card says the model was trained on a proprietary dataset of
   about 320,000 web-scraped images, including real photos, drawings, Rule 34,
   screenshots, AI-generated images and memes. It says NSFW/SFW labels were
   checked with Marqo/nsfw-image-detection-384 and manual review, and NSFL is
   under-represented.
6. **No external permission exists (VERIFIED):** no clarification request was
   sent, no reply was received, and no written permission exists.

### Verified declared licence terms and obligations

| Component | Declared licence | Obligations if redistributed | Commercial/ad-supported use |
| --- | --- | --- | --- |
| Fine-tuned weights | MIT, Copyright (c) 2026 Owen Elliott | Include copyright and MIT permission text in copies or substantial portions; software is without warranty | Allowed by the declared MIT text with notice |
| Base model/architecture | Apache-2.0 (timm/SwiftFormer) | Include licence text, attribution/NOTICE, state modified files, keep patent terms | Allowed with conditions |
| ONNX Runtime Web | MIT | Keep copyright and permission notice | Allowed with notice |
| Project code | AGPL-3.0 | Keep project licence text and source offer | Project obligation |

MIT and Apache-2.0 permit commercial use and redistribution. Advertising
revenue alone is not listed as a prohibited use under those declared
licences. This does not resolve training-data rights.

## 5. Partially verified

These points have some evidence but need confirmation by a qualified reviewer.

1. **ONNX export coverage (PARTIALLY VERIFIED):** the exact ONNX file is
   stored in the same MIT-licensed repository revision. No separate export
   licence file was found. The repository `LICENSE` is the only declared
   licence for the artifact. A reviewer should confirm that the MIT licence is
   intended to cover this ONNX export.
2. **Redistributed notices (PARTIALLY VERIFIED):** the required copyright,
   licence and attribution texts have not been assembled into a future
   package notice file. A reviewer must confirm that every distributed file
   has complete notices. No notice file was added to production in this
   phase.
3. **Base-model attribution (PARTIALLY VERIFIED):** SwiftFormer, timm and
   `timm/swiftformer_xs.dist_in1k` attribution wording and any NOTICE
   requirements need confirmation. The repository includes the SwiftFormer
   Apache-2.0 licence file, but a complete package notice set is not yet
   prepared.
4. **Third-party dependency chain (PARTIALLY VERIFIED):** the browser package
   would ship only the ONNX artifact, not upstream Python training/export
   code. ONNX Runtime Web is already in the project. Marqo was used for label
   checking, not as a runtime dependency, and no Marqo weights are inside the
   tested Owen ONNX file. No Ultralytics/YOLO dependency exists in Owen XS.
   The full upstream export toolchain and its notices are not audited here.

### Required notices if a reviewer later clears the candidate

A future package must include, inside the package itself:

1. MIT copyright and permission text: `Copyright (c) 2026 Owen Elliott`.
2. Apache-2.0 licence text and attribution/notice for
   `timm/swiftformer_xs.dist_in1k`, SwiftFormer (Shaker et al., ICCV 2023) and
   timm (Ross Wightman).
3. A statement that the base weights were modified by fine-tuning for image
   safety classification.
4. ONNX Runtime Web MIT notice (already required by the project).
5. Project AGPL-3.0 licence text and source offer.
6. Model name, upstream repository URL, pinned revision, artifact path,
   byte size and SHA-256.
7. Any NOTICE text supplied by upstream; confirm whether one exists and keep
   it with the notices file.

No notice file was added to production, and no new ZIP was built.

## 6. Unresolved

These points block public redistribution. The status does not mean the model
has been found unlawful. It means the evidence needed for a responsible
decision is incomplete.

1. **Training-data provenance (UNRESOLVED):** the dataset is proprietary and
   not released. No image-source list, consent record, dataset card, licence
   for the images, or takedown process is published in the pinned repository.
2. **Rights in the web-scraped dataset (UNRESOLVED):** about 320,000 images
   were scraped from the web. Scraped images may include real people,
   minors, copyrighted works, personal data or sensitive content. The weight
   licence does not prove the right to train on or distribute a model derived
   from those images.
3. **Third-party training-data rights (UNRESOLVED):** no evidence shows that
   every image source permitted training, model creation or commercial use.
   The model card's mention of Marqo label checking does not grant image
   rights.
4. **Commercial redistribution in an advertising-supported product
   (UNRESOLVED):** the declared weight and base licences allow commercial use
   with notices, but overall redistribution is **NOT CLEARED** until
   training-data provenance receives qualified legal review. No external
   request was sent; silence is not permission.
5. **Applicable legal obligations (UNRESOLVED):** privacy, consent, copyright,
   consumer protection and jurisdiction questions for the dataset and model
   are outside engineering review.
6. **NSFL scope (UNRESOLVED / open product decision):** gore is
   under-represented in training and its product scope is not decided. This
   is also a product-policy limitation.

## 7. What changed in the research code and records

- No production file changed.
- Added section 11 with the final questions for written rights-holder
  clarification and qualified legal review (17 December 2026).
- Added this license resolution report and renamed the earlier draft filename
  to the required `V015_OWEN_LICENSE_RESOLUTION.md`.
- Added the research-only policy-evidence mapping module and proposal.
- Added automated checks in `tools/model_research/owen_tests.py` that keep:
  - overall status `LICENSING REVIEW REQUIRED`;
  - training-data rights `UNRESOLVED`;
  - commercial redistribution text `NOT CLEARED`;
  - recommendation `NO-GO` for production now;
  - weight licence MIT with `Owen Elliott`;
  - the new licensing document present with the exact blocked status line.
- No external clarification request was sent. No paid licence was purchased.
  No response was received. Earlier NudeNet clarification drafts remain DRAFT
  / NOT SENT and are unrelated to Owen XS.

## 8. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/owen_tests.py
```

The licence checks read `tools/model_research/catalog.json` and fail if an
edit silently changes an unresolved legal status into an approval. They also
verify the frozen production model and ZIP hashes and that `extension/` and
`dist/` have no uncommitted changes. These are record checks, not legal advice.

## 9. What remains uncertain

- **Training-data rights:** no provenance list, consent record or rights
  statement exists. Qualified legal review is required before any change.
- **ONNX export coverage:** the file sits in a MIT-licensed repository, but
  no separate export permission or NOTICE was found. Confirm in legal review.
- **Scraped-image risks:** privacy, consent, minors, copyright and takedown
  exposure are unknown.
- **Jurisdiction:** whether training and distribution comply with applicable
  law is outside engineering review.
- **Notice text:** required NOTICE/attribution files must be assembled and
  checked inside a future package.
- **Rights-holder confirmation:** no statement exists beyond the repository
  licence text. Silence is not permission.
- **NSFL scope:** gore is under-represented in training and its product role
  is not decided.

## 10. Conclusion

Qualified legal review of training-data provenance and rights is required.
ONNX export coverage and the complete notice package also need confirmation.
Until then, the honest licensing state is:

**LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC REDISTRIBUTION**

---

## 11. Final questions for rights-holder clarification and qualified legal review

Date added: 17 December 2026
Status: **DRAFT LIST — NOT SENT. NO RESPONSE RECEIVED.**
No question below changes the current status. Written answers are evidence, not
permission by themselves. Qualified legal review is still required. No external
request was sent. Send only after project-owner approval, and keep any reply
verbatim with this report.

### 11.1 Questions for written clarification from the rights holder

Addressee: Owen Elliott, author and rights holder of
`OwenElliott/image-safety-classifier-xs`, pinned revision
`2b33625727f94d117e9896bec2521d8fa030caa2`.

| ID | Exact question | Why it is needed |
| --- | --- | --- |
| RH-1 | Does the MIT `LICENSE` at the pinned revision cover the exact ONNX file `onnx/image-safety-classifier-xs.onnx` (SHA-256 `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`, 13,137,569 bytes)? If not, which licence applies to this file? | Confirms ONNX export coverage. |
| RH-2 | Did you carry out the fine-tuning and do you hold the rights needed to license the fine-tuned weights and this ONNX export under MIT? | Confirms authority to grant the licence. |
| RH-3 | What are the sources of the about 320,000 training images? Please list the datasets, websites or collection methods used. | Training-data provenance is UNRESOLVED. |
| RH-4 | What licence, consent, terms of service or other permission applied to those image sources, and did those terms allow training, model creation and commercial redistribution of a derived model? | Checks whether image rights support distribution. |
| RH-5 | Did the training data include images of minors, private individuals, personal data or non-consensual content? How were such images excluded, handled or removed? | Privacy, consent and safety risk are UNKNOWN. |
| RH-6 | Were third-party datasets or model outputs used beyond `Marqo/nsfw-image-detection-384` for label checking? Do any terms attach to those labels or require notices? | Checks the third-party dependency chain. |
| RH-7 | What exact copyright, licence, attribution and NOTICE text must accompany the ONNX file, the SwiftFormer/timm base and any fine-tuned weights? Is there a NOTICE file? | Builds the future notice package. |
| RH-8 | Are there any restrictions on commercial use, advertising-supported distribution, sublicensing or content-filtering products that are not written in the repository `LICENSE`? | Confirms no hidden restrictions. |
| RH-9 | What is the source of the evaluation images, and what takedown or correction process exists for the training data or model? | Evaluates provenance and takedown duties. |

### 11.2 Questions for qualified legal review

These questions need a qualified lawyer, not the rights holder alone. The
reviewer should see this report, the pinned repository files, the answers to
section 11.1 and the planned notice package.

| ID | Exact question | Why it is needed |
| --- | --- | --- |
| LR-1 | Given MIT on the fine-tuned weights and Apache-2.0 on the SwiftFormer/timm base, may the exact ONNX file be distributed inside PornGuard AI, a free advertising-supported Edge extension released under AGPL-3.0, if the required notices are included? | Decides the public distribution question. |
| LR-2 | What rights and liability risk arises from training on about 320,000 web-scraped images without a published source list, consent record or dataset licence? Does this risk block public or commercial distribution in the target jurisdictions? | Main blocker for Owen XS. |
| LR-3 | What evidence is enough to close training-data provenance: written rights-holder answers, an image-source list, a dataset audit or a legal opinion? Is a rights-holder statement alone enough? | Defines the exit test for the legal gate. |
| LR-4 | What duties apply for possible images of minors, private individuals, personal data or copyrighted works in the training data (for example privacy, data protection, publicity and copyright)? What must the project do before shipping? | Covers non-copyright risks. |
| LR-5 | Does advertising-supported distribution change the analysis under the declared MIT and Apache-2.0 licences, or add duties for the project? | Advertising is part of the product model. |
| LR-6 | Is the repository MIT `LICENSE` enough for the ONNX export, or is a separate written grant needed, given the README filename wording? | ONNX export coverage is only PARTIALLY VERIFIED. |
| LR-7 | Is the planned notice package enough for MIT, Apache-2.0, ONNX Runtime Web MIT and AGPL-3.0? What exact text and placement are needed in the package and UI? | Notice package is not yet assembled. |
| LR-8 | What written record should the project keep to show due diligence for this decision? | Supports an auditable final decision. |

### 11.3 What would change the status

The status changes only when all of these are recorded:

1. written answers to RH-1 to RH-9 that can be verified;
2. a qualified legal review that answers LR-1 to LR-8 and permits
   distribution of the exact pinned ONNX file in the ad-supported extension;
3. a reviewed notice package containing all required copyright, licence,
   attribution and modification statements;
4. a product decision on NSFL/gore and suggestive behaviour, plus calibrated
   thresholds from a separately approved governed dataset.

Until then the status stays **LICENSING REVIEW REQUIRED — NOT CLEARED FOR
PUBLIC REDISTRIBUTION**. No request was sent. No licence was purchased.
