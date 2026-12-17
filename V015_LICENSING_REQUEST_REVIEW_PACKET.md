# v0.15 Licensing Request Review Packet

Date: 17 December 2026
Status: **DRAFT FOR PARENT/GUARDIAN AND QUALIFIED LEGAL REVIEWER. NOT SENT.
NO APPROVAL GIVEN.**
No email was sent. No external issue was created. No licence was purchased. No
agreement was signed. No production file, model, threshold, manifest or ZIP
changed.

This packet is an engineering and record document. It is not legal advice. It
puts the three draft requests and the review questions into one place so a
parent/guardian and a qualified legal reviewer can check them before any
contact is made.

---

## 1. What problem is being investigated

PornGuard AI is a free, advertising-supported Microsoft Edge extension. The
source code is released under GNU AGPL-3.0. It runs on the user's device and
ships a model file inside the extension package.

Two model paths are being checked:

- **NudeNet 320n** is in frozen v0.14.1. The exact model file is
  `extension/models/nudenet-320n.onnx` (SHA-256
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`).
  Its repository, wheel licence files and model metadata say AGPL-3.0, but
  PyPI metadata says MIT. The NudeNet README says it is based on Ultralytics
  YOLOv8n. Advertising-supported distribution and corresponding-source duties
  are unresolved.
- **Owen XS** is a research-only candidate (`OwenElliott/image-safety-classifier-xs`,
  pinned revision `2b33625727f94d117e9896bec2521d8fa030caa2`). The exact ONNX
  file is `onnx/image-safety-classifier-xs.onnx` (SHA-256
  `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`,
  13,137,569 bytes). Its weight licence is MIT and its base licence is
  Apache-2.0. Its training data was about 320,000 web-scraped images and the
  rights are unresolved.

Three draft requests are prepared:

- **Request A:** to the NudeNet maintainer / rights holder.
- **Request B:** to Ultralytics about the YOLOv8n-derived weights.
- **Request C:** to Owen Elliott about Owen XS.

The purpose is to ask for written facts about the exact model files and their
training data. It is not a purchase, a contract, a licence agreement or a
request for legal advice.

## 2. Plain-language summary for the parent/guardian

- PornGuard AI needs permission to redistribute a model file inside a free
  extension that shows advertisements. A licence on the model weights does not
  prove that the pictures used to train the model were used with permission.
- We do not know enough today. NudeNet has a licence conflict and an
  Ultralytics relationship question. Owen XS has a clear weight licence but
  unresolved training-data rights.
- We want to ask the rights holders for written answers, and ask a qualified
  lawyer to review the answers. **Do not send anything until you approve.**
- There is no payment, purchase, licence order, contract, account creation or
  signature in this step. Do not accept a paid offer. Do not sign an agreement.
- No personal data from users is involved. The requests use only the project
  name, the public model file details and a placeholder project contact.
- An unanswered request is **not** permission. Silence does not change the
  status.
- Please check the request text, decide YES or NO for each request, and record
  your decision in section 4. If you want a legal reviewer to look first, give
  this packet and the documents in section 3 to that reviewer.

## 3. Documents to read

- `V015_OWEN_LICENSE_RESOLUTION.md` — verified facts, partially verified
  points, unresolved points and questions RH-1 to RH-9 and LR-1 to LR-8.
- `V015_LICENSING_CLARIFICATION_REQUESTS.md` — full NudeNet requests A and B,
  marked DRAFT / NOT SENT.
- `V015_NUDENET_LICENSING_ADDENDUM.md` — NudeNet evidence trail, notice gaps
  and legal questions.
- `V015_NEXT_PHASE_MODEL_SELECTION_PLAN.md` — accepted three-path plan, gates
  and stop conditions.
- `V015_NEXT_PHASE_DECISION_MATRIX.md` — comparison of the three paths,
  outstanding licensing questions, technical risks and recommendations.
- `tools/model_research/catalog.json` — pinned licence and provenance records.

## 4. Parent/guardian review form

Fill in this form before any request is sent. Leave it blank until review.

| Review item | Response |
| --- | --- |
| I have read the plain-language summary and the request text. | YES / NO: |
| I understand that this step sends no payment and signs no contract. | YES / NO: |
| I approve sending **Request A** to the NudeNet rights holder. | YES / NO: |
| I approve sending **Request B** to Ultralytics. | YES / NO: |
| I approve sending **Request C** to Owen Elliott. | YES / NO: |
| I agree that an unanswered request is not permission. | YES / NO: |
| Name: | |
| Date: | |
| Notes or conditions: | |

**Do not send** a request without an explicit YES for that request. If any
answer is NO, that request stays unsent.

## 5. Qualified legal reviewer brief

Please review the documents in section 3 and answer the questions below in
writing. State your assumptions, the jurisdictions you considered, and any
conditions. This packet is not a request for you to contact any rights holder
or to approve a purchase or agreement.

### 5.1 Questions for Owen XS (LR-1 to LR-8)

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

### 5.2 Questions for NudeNet 320n (N-LR-1 to N-LR-10)

These are the legal questions from `V015_NUDENET_LICENSING_ADDENDUM.md`. They
apply to the frozen file `extension/models/nudenet-320n.onnx` (SHA-256
`c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`).

| ID | Exact question |
| --- | --- |
| N-LR-1 | Does AGPL-3.0 cover the `320n.onnx` weights themselves, and who is the licensor: the NudeNet author, Ultralytics, or both? |
| N-LR-2 | Are the fine-tuned 320n weights a derivative work of Ultralytics YOLOv8n, and what is "corresponding source" for the weights (training code, training data, export script, dataset provenance)? |
| N-LR-3 | Is the PyPI MIT label a separate grant for the wheel and bundled model, or stale metadata? A written statement from the maintainer is needed. |
| N-LR-4 | Does an advertising-supported local extension trigger AGPL section 13 or other duties? What conditions apply if a product site, ad provider or remote block-list hosting is added? |
| N-LR-5 | What rights permitted use of the training images, including private or social-media images? Are there consent, adult-status or age-verification issues? |
| N-LR-6 | Does Ultralytics require an AGPL compliance path or a paid commercial licence for an ad-supported extension? What are the costs and obligations? Do not purchase or accept a quote. |
| N-LR-7 | What exact licence and attribution text must appear in the package and the About/options UI, and where must the source offer appear? |
| N-LR-8 | Do Microsoft Edge Add-ons, Chrome Web Store or future ad providers impose extra review or disclosure duties for a bundled adult-content model and ad-supported product? |
| N-LR-9 | Do already-frozen v0.12.0 to v0.14.1 ZIPs need corrective notice or communication? Do not change frozen packages without approval. |
| N-LR-10 | Can an Apache-2.0 Hugging Face mirror be relied on? Engineering view: no, it is not the rights holder and conflicts with primary evidence. Legal advice is needed if anyone proposes it. |

### 5.3 Requested written legal output

For each model path, please state:

1. **CLEARED**, **CONDITIONAL** or **BLOCKED** for distribution inside the free
   advertising-supported Edge extension.
2. Any conditions, required notices, source offer or UI text.
3. What evidence is needed to close training-data provenance and privacy risk.
4. Any assumptions and any questions for the rights holder.
5. Any risks the project should record in its decision file.

| Reviewer record | Response |
| --- | --- |
| Reviewer name and role: | |
| Date: | |
| Documents reviewed: | |
| Opinion for Owen XS: | |
| Opinion for NudeNet 320n: | |
| Conditions and required notices: | |
| Assumptions and jurisdictions: | |

## 6. Draft requests for review (NOT SENT)

All requests ask only for written clarification of licence and rights facts.
Do not ask for legal advice. Do not purchase anything. Do not sign anything.

### 6.1 Request A — NudeNet maintainer / rights holder

**Proposed channel (after approval):** public contact shown in upstream
`notAI-tech/NudeNet` (`praneeth@bpraneeth.com` from `setup.py`) or a comment
on the existing open issue #198. No account or issue was created.

**Proposed subject:**
`Written licence clarification for NudeNet 320n.onnx (v3.4-weights, SHA-256 c15d8273...)`

**Exact artifact:** `nudenet-320n.onnx`, 12,150,158 bytes, SHA-256
`c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`,
byte-identical to the GitHub `v3.4-weights` release asset, the `v3` branch file
and the PyPI `nudenet 3.4.2` wheel file.

**Draft text:**

> Hello,
>
> I maintain PornGuard AI, a free, advertising-supported Microsoft Edge
> extension. It runs on the user's device. Its source is released under GNU
> AGPL-3.0. It bundles NudeNet 320n as its on-device detector.
>
> Before we distribute a new public package, please confirm in writing the
> licence for this exact file: `nudenet-320n.onnx`, 12,150,158 bytes, SHA-256
> `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
>
> I found conflicting signals: the GitHub repository and `LICENSE` are
> AGPL-3.0; the PyPI 3.4.2 wheel includes AGPL-3.0 licence files but its
> metadata says MIT; the ONNX metadata says `author: Ultralytics`,
> `license: AGPL-3.0 License`; the README says 320n is based on Ultralytics
> YOLOv8n; and a maintainer comment in issue #177 said the PyPI MIT label
> predates YOLOv8.
>
> Please confirm in writing:
>
> 1. **Applicable licence:** Which licence applies to the exact `320n.onnx`
>    file with the SHA-256 above? Is it AGPL-3.0, MIT, or another licence?
> 2. **PyPI MIT metadata:** Does the PyPI MIT label apply to this exact model
>    file, or only to some package code/components?
> 3. **Redistribution in our extension:** May we redistribute this file inside
>    our free, advertising-supported Microsoft Edge extension? Does the
>    advertising-supported distribution change your answer?
> 4. **AGPL-3.0 and corresponding source:** If AGPL-3.0 applies to the weights,
>    what corresponding-source obligations arise for the model? Which training
>    code, export scripts, configuration, dataset information or other source
>    files must we provide or offer?
> 5. **Notices and attribution:** What exact copyright notices, licence texts,
>    attribution wording and source links must accompany distribution?
> 6. **Ultralytics relationship:** Do you hold redistribution rights for the
>    weights, or must we also obtain separate terms from Ultralytics for the
>    YOLOv8n-derived model?
> 7. **Training data:** What is the provenance of the training data, and are
>    there any restrictions we must pass on to recipients?
>
> I am not asking for legal advice, only a written statement of the licence and
> redistribution conditions for this file. I am not purchasing a licence or
> signing an agreement.
>
> Thank you,
> [Name]
> [Project contact]

### 6.2 Request B — Ultralytics

**Proposed channel (after approval):** `legal@ultralytics.com` and/or
`https://ultralytics.com/request-license`. No form was submitted. No purchase
or paid quote was requested.

**Proposed subject:**
`Written licensing clarification for NudeNet 320n.onnx (YOLOv8n-derived weights, SHA-256 c15d8273...)`

**Draft text:**

> Hello Ultralytics licensing team,
>
> I maintain PornGuard AI, a free, advertising-supported Microsoft Edge
> extension. It runs on the user's device and its source is released under GNU
> AGPL-3.0. We bundle a model file that appears to be derived from Ultralytics
> YOLOv8n: `nudenet-320n.onnx`, 12,150,158 bytes, SHA-256
> `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`, from
> `notAI-tech/NudeNet` release `v3.4-weights`. Its internal metadata says
> `author: Ultralytics`, `version: 8.2.46`, `license: AGPL-3.0 License`.
>
> Please clarify in writing:
>
> 1. **Applicable licence for these weights:** Does AGPL-3.0 apply to this
>    exact fine-tuned `320n.onnx` weight file? If not, which Ultralytics
>    licence applies?
> 2. **Redistribution in our free extension:** May we redistribute this weight
>    file inside a free, advertising-supported Microsoft Edge extension whose
>    source is public under AGPL-3.0? Does advertising-supported distribution
>    require a paid Ultralytics Enterprise licence, or can it be done under
>    AGPL-3.0? Please state the conditions.
> 3. **AGPL-3.0 and corresponding source:** What is "corresponding source" for
>    a YOLOv8n-derived model in this case? Which files must we provide or
>    offer: training code, configuration, export script, dataset information,
>    fine-tuned weights, inference integration code or other material? Does the
>    training data need to be included or offered?
> 4. **Notices and attribution:** What copyright notices, AGPL-3.0 licence
>    text, attribution wording, model notices and source links must accompany
>    distribution?
> 5. **Permitted use:** Are there restrictions from the Ultralytics Responsible
>    Use Policy or Terms that apply to a local browser extension that detects
>    and blurs sexual content?
> 6. **Third-party licence conflict:** How should we treat the PyPI MIT label
>    and the NudeNet maintainer comment that YOLOv8 requires AGPL-3.0? Is a
>    separate licence from Ultralytics required?
> 7. **Written confirmation:** Does Ultralytics consider AGPL-3.0 compliance
>    sufficient for this distribution, or is a paid commercial licence required?
>
> No purchase is authorised by this enquiry. I am asking for written
> clarification only. I will not purchase an Enterprise licence or any paid
> service without separate approval, and I am not asking for legal advice.
>
> Thank you,
> [Name]
> [Project contact]

### 6.3 Request C — Owen Elliott (Owen XS)

**Proposed channel (after approval):** the public contact shown on the pinned
`OwenElliott/image-safety-classifier-xs` repository or the author's public
profile. No message or issue was created.

**Proposed subject:**
`Written licence and provenance questions for image-safety-classifier-xs ONNX (pinned revision 2b33625...)`

**Exact artifact:** `onnx/image-safety-classifier-xs.onnx`, 13,137,569 bytes,
SHA-256 `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`,
pinned revision `2b33625727f94d117e9896bec2521d8fa030caa2`.

**Draft text:**

> Hello,
>
> I maintain PornGuard AI, a free, advertising-supported Microsoft Edge
> extension released under GNU AGPL-3.0. We are researching the model
> `OwenElliott/image-safety-classifier-xs` at revision
> `2b33625727f94d117e9896bec2521d8fa030caa2`. We have not shipped it.
>
> I saw the MIT `LICENSE` and the Apache-2.0 SwiftFormer base notice. Before we
> decide whether this ONNX file can be used in a public ad-supported package,
> please answer these questions in writing:
>
> 1. Does the MIT `LICENSE` at the pinned revision cover the exact ONNX file
>    `onnx/image-safety-classifier-xs.onnx` (SHA-256
>    `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`,
>    13,137,569 bytes)? If not, which licence applies to this file?
> 2. Did you carry out the fine-tuning and do you hold the rights needed to
>    license the fine-tuned weights and this ONNX export under MIT?
> 3. What are the sources of the about 320,000 training images? Please list the
>    datasets, websites or collection methods used.
> 4. What licence, consent, terms of service or other permission applied to
>    those image sources, and did those terms allow training, model creation
>    and commercial redistribution of a derived model?
> 5. Did the training data include images of minors, private individuals,
>    personal data or non-consensual content? How were such images excluded,
>    handled or removed?
> 6. Were third-party datasets or model outputs used beyond
>    `Marqo/nsfw-image-detection-384` for label checking? Do any terms attach to
>    those labels or require notices?
> 7. What exact copyright, licence, attribution and NOTICE text must accompany
>    the ONNX file, the SwiftFormer/timm base and any fine-tuned weights? Is
>    there a NOTICE file?
> 8. Are there any restrictions on commercial use, advertising-supported
>    distribution, sublicensing or content-filtering products that are not
>    written in the repository `LICENSE`?
> 9. What is the source of the evaluation images, and what takedown or
>    correction process exists for the training data or model?
>
> I am asking only for written facts about the model and its data. I am not
> purchasing a licence, signing an agreement or asking for legal advice.
>
> Thank you,
> [Name]
> [Project contact]

## 7. Rules after approval

1. Send only the requests approved by the parent/guardian and project owner.
2. Do not create issues, send emails, submit forms, purchase licences or sign
   agreements without explicit approval for that exact action.
3. Record every reply verbatim with date, sender and channel, and attach it to
   the licensing files.
4. Do not treat silence or an unanswered request as permission.
5. If a rights holder offers a paid licence, record the offer only. Do not buy
   or accept it without separate approval.
6. If answers conflict, stop and send the conflict to qualified legal review.
7. Do not change the model, thresholds, manifest, production extension or
   historical ZIPs during this phase.
8. A written answer does not clear a model by itself. The legal gate and all
   other gates in `V015_NEXT_PHASE_MODEL_SELECTION_PLAN.md` must still pass.

## 8. Status summary

- Request A (NudeNet): **DRAFT / NOT SENT.**
- Request B (Ultralytics): **DRAFT / NOT SENT.**
- Request C (Owen Elliott): **DRAFT / NOT SENT.**
- Responses received: **NONE.**
- Owen XS: **LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC
  REDISTRIBUTION.**
- NudeNet 320n: **UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW.**
- Final model: **NO FINAL MODEL SELECTED.**
- Production v0.14.1 and historical ZIPs: **UNCHANGED.**

## 9. What remains uncertain

- Whether the parent/guardian approves any request, and which ones.
- Whether rights holders will reply, and when.
- The exact NudeNet file licence, Ultralytics relationship and ad-supported
  obligations.
- Owen XS training-data provenance, image rights, privacy and consent.
- What evidence a qualified legal reviewer will require to close the legal
  gate.
- Notice wording and package placement for either model path.
- Product decisions on NSFL/gore and the suggestive band for Owen XS.
- Real-world accuracy, precision, recall and calibration. These are
  **NOT MEASURED**.
