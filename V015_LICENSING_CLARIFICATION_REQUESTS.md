# v0.15 Written Clarification Requests — NudeNet 320n

Date: 16 December 2026
Status: **DRAFT ONLY. NOT SENT. NO RESPONSE RECEIVED.**
Scope: preparation of written clarification requests for the exact model file
`extension/models/nudenet-320n.onnx` (SHA-256
`c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`).
No model, threshold, extension file, manifest or ZIP changed.
This is not legal advice. An unanswered request is **not** permission.

---

## 1. Request log (nothing sent yet)

| Request | Addressee | Channel (proposed) | Status | Response |
| --- | --- | --- | --- | --- |
| A | NudeNet maintainer / model rights holder (Praneeth Bedapudi; `notAI-tech/NudeNet`) | Public email from upstream `setup.py` (`praneeth@bpraneeth.com`) and/or comment on GitHub issue #198 | **DRAFT / NOT SENT** | **NONE RECEIVED** |
| B | Ultralytics legal / licensing team | Email `legal@ultralytics.com` and/or licensing form `https://ultralytics.com/request-license` | **DRAFT / NOT SENT** | **NONE RECEIVED** |

Open public issues already asking related questions, with no maintainer reply as
of 16 December 2026:

- #177 (comment from maintainer 2026-01-07 says YOLOv8 requires AGPL and PyPI
  MIT was from the older RetinaNet model)
- #198 “License clarification for PyPI NudeNet 3.4.2 and bundled 320n.onnx
  model” (2026-07-07, zero comments)
- #200 “Training-data provenance and exact 320n artifact metadata”
  (2026-08-12, zero comments)
- #204 “Licensing question: commercial / non-AGPL licence for NudeNet v3.4
  weights” (2026-10-06, zero comments)

**Approval is needed before sending either request.** Do not send from any
account, email address or web form without the user's approval. Keep any reply
verbatim and attach it to this log and the licensing addendum.

---

## 2. Request A — to the NudeNet maintainer / rights holder

**Proposed subject:**
`Written licence confirmation request for NudeNet 320n.onnx (v3.4-weights, SHA-256 c15d8273...)`

**Draft text:**

> Hello,
>
> I maintain **PornGuard AI**, a free, advertising-supported browser extension
> for Microsoft Edge. It runs fully on the user's device. The extension source
> is released under GNU AGPL-3.0. It uses NudeNet as its on-device detector.
>
> Before any further public package is distributed, I need a written licence
> confirmation for the exact model file we ship. Our file is:
>
> - File name: `nudenet-320n.onnx`
> - Size: 12,150,158 bytes
> - SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
> - Download pin in our build tool:
>   `https://github.com/notAI-tech/NudeNet/releases/download/v3.4-weights/320n.onnx`
> - The file is byte-identical to the GitHub `v3.4-weights` release asset, the
>   file `nudenet/320n.onnx` on your `v3` branch, and the file bundled inside
>   the PyPI `nudenet 3.4.2` wheel.
>
> I found conflicting licence signals:
>
> 1. The GitHub repository and its `LICENSE` file are GNU AGPL-3.0.
> 2. The PyPI `nudenet 3.4.2` metadata and `setup.py` say MIT, but the wheel's
>    `dist-info` contains AGPL-3.0 `LICENSE` and `LICENSE.md` files.
> 3. The ONNX metadata inside the file says:
>    `author: Ultralytics`, `version: 8.2.46`,
>    `license: AGPL-3.0 License (https://ultralytics.com/license)`.
> 4. The NudeNet README says the 320n model is based on Ultralytics YOLOv8n.
> 5. A maintainer comment in issue #177 (7 January 2026) said: “since yolov8 is
>    used, it has to be AGPL I believe. Pypi license was added before yolov8
>    with retinanet. I will update on pypi.”
>
> Please confirm in writing:
>
> 1. **Applicable licence:** Which licence applies to the exact `320n.onnx` file
>    with the SHA-256 above? Is it AGPL-3.0, MIT, or another licence?
> 2. **PyPI MIT metadata:** Does the PyPI MIT label apply to this exact model
>    file, or only to some package code/components? If the model is separately
>    licensed, please state its licence.
> 3. **Redistribution in our extension:** May we redistribute this model file
>    inside our free, advertising-supported Microsoft Edge extension? Does the
>    advertising-supported distribution change your answer?
> 4. **AGPL-3.0 and corresponding source:** If AGPL-3.0 applies to the weights,
>    what corresponding-source obligations arise for the model? Which training
>    code, export scripts, configuration, dataset information or other source
>    files do you require us to provide or offer?
> 5. **Notices and attribution:** What exact copyright notices, licence texts,
>    attribution wording and source links must accompany distribution?
> 6. **Ultralytics relationship:** Do you hold redistribution rights for the
>    weights, or are we also required to obtain separate terms from Ultralytics
>    for the YOLOv8n-derived model?
> 7. **Training data:** What is the provenance of the training data, and are
>    there any restrictions we must pass on to recipients?
>
> I am not asking for legal advice, only a written statement of the licence and
> redistribution conditions for this file. If possible, please also confirm
> whether you plan to publish a formal licence statement for the `v3.4-weights`
> release.
>
> Thank you,
> [Name]
> [Project contact]
>
> Attachment/link: our licensing evidence file `V015_NUDENET_LICENSING_ADDENDUM.md`
> and the SHA-256 above.

Public contact from upstream `setup.py`: `praneeth@bpraneeth.com`
(author string: BEDAPUDI PRANEETH). A GitHub issue comment on #198 or a new
issue is an alternative public channel. **Do not send without approval.**

---

## 3. Request B — to Ultralytics regarding YOLOv8-derived weights

**Proposed subject:**
`Written licensing clarification for NudeNet 320n.onnx (YOLOv8n-derived weights, SHA-256 c15d8273...)`

**Draft text:**

> Hello Ultralytics licensing team,
>
> I maintain **PornGuard AI**, a free, advertising-supported Microsoft Edge
> extension. It runs fully on the user's device and is released under GNU
> AGPL-3.0. We currently bundle a model file that appears to be derived from
> Ultralytics YOLOv8n.
>
> Exact file and provenance:
>
> - Our file: `nudenet-320n.onnx`, 12,150,158 bytes,
>   SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
> - Source: `notAI-tech/NudeNet` GitHub release `v3.4-weights` (`320n.onnx`),
>   matching the upstream `v3` branch file and the PyPI `nudenet 3.4.2` wheel
>   file.
> - Internal ONNX metadata: `author: Ultralytics`, `version: 8.2.46`,
>   date `2024-06-29`, description `Ultralytics best model trained on data.yml`,
>   `license: AGPL-3.0 License (https://ultralytics.com/license)`,
>   input `[batch, 3, 320, 320]`, 18 class labels.
> - The NudeNet README describes 320n as based on `ultralytics yolov8n`.
> - The NudeNet repository is AGPL-3.0. PyPI metadata for `nudenet 3.4.2` says
>   MIT, which conflicts with the repository, wheel licence files and model
>   metadata.
>
> Please clarify in writing:
>
> 1. **Applicable licence for these weights:** Does AGPL-3.0 apply to this
>    exact fine-tuned `320n.onnx` weight file? If not, which Ultralytics licence
>    applies?
> 2. **Redistribution in our free extension:** May we redistribute this weight
>    file inside a free, advertising-supported Microsoft Edge extension whose
>    complete source is public under AGPL-3.0? Does advertising-supported
>    distribution require a paid Ultralytics Enterprise licence, or can it be
>    done under AGPL-3.0? Please state the conditions.
> 3. **AGPL-3.0 and corresponding source:** What does “corresponding source”
>    mean for a YOLOv8n-derived model in this case? Which files must we provide
>    or offer — training code, training configuration, export script, dataset
>    information, fine-tuned weights, inference integration code, or other
>    material? Does the training data need to be included or offered?
> 4. **Notices and attribution:** What copyright notices, AGPL-3.0 licence
>    text, attribution wording, model notices and source links must accompany
>    distribution? Are there specific notice requirements for Ultralytics YOLO
>    models?
> 5. **Permitted use:** Are there restrictions from the Ultralytics Responsible
>    Use Policy or Terms that apply to a browser extension that detects and
>    blurs sexual content locally on the user's device?
> 6. **Third-party licence conflict:** How should we treat the PyPI MIT label
>    and any NudeNet maintainer statement that YOLOv8 requires AGPL-3.0? Is a
>    separate licence from Ultralytics required, and if so, what are the
>    options and costs?
> 7. **Written confirmation:** Please confirm whether Ultralytics considers
>    AGPL-3.0 compliance sufficient for this distribution, or whether a paid
>    commercial licence is required.
>
> **No purchase is authorised by this enquiry.** I am asking for written
> clarification only. I will not purchase an Enterprise licence or any paid
> service without separate approval. I am not asking for legal advice, only a
> statement of your licensing position for this exact artifact.
>
> Thank you,
> [Name]
> [Project contact]
>
> Reference: `https://www.ultralytics.com/license`,
> `https://www.ultralytics.com/legal/agpl-3-0-software-license`,
> `https://www.ultralytics.com/legal/terms-of-service` section 5.

Public contact point from Ultralytics pages: `legal@ultralytics.com`;
licensing form: `https://ultralytics.com/request-license`. **Do not send or
submit the form without approval, and do not request or accept a paid quote as
an order.**

---

## 4. Handling rules for any reply

1. Do not treat silence or an unanswered request as permission.
2. Do not change the model, thresholds, extension or ZIP while the issue is
   unresolved.
3. Save every written reply verbatim (date, sender, channel) with this log.
4. If a reply conflicts with another source, record both and escalate for
   qualified legal review.
5. If Ultralytics offers a paid licence, do not purchase it. Record the option
   and wait for user approval.
6. After written clarification, update
   `V015_NUDENET_LICENSING_ADDENDUM.md` and `V015_ZERO_COST_LICENSING_AUDIT.md`.

---

## 5. Current legal questions still open

- Licence of the exact weight file (AGPL-3.0 vs MIT vs separate terms).
- Rights holder and relationship between NudeNet and Ultralytics.
- Whether advertising-supported distribution is permitted under AGPL-3.0.
- Corresponding-source scope for fine-tuned YOLO weights.
- Training-data provenance and any rights/consent obligations.
- Exact notice, attribution and source-offer requirements.
- Whether a paid commercial licence is needed (no purchase approved).
