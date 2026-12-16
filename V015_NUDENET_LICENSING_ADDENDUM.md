# v0.15 NudeNet 320n Component Licensing Addendum

Date: 16 December 2026
Component: `extension/models/nudenet-320n.onnx`
Frozen baseline: v0.14.1 (`dist/pornguard-ai-0.14.1.zip`, SHA-256
`e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`)
Status: **engineering and licensing evidence review only — not legal advice.
Redistribution in a new advertising-supported package is UNRESOLVED and BLOCKED
pending written rights-holder clarification and qualified legal review.**
No model, hash, package, manifest or threshold was changed.

---

## 1. Answers in brief

| Question | Finding | Status |
| --- | --- | --- |
| Exact origin of our ONNX file | `320n.onnx` from NudeNet `v3.4-weights` (2024-06-30). Our file is byte-identical to (a) the GitHub release asset, (b) the upstream `v3` branch file `nudenet/320n.onnx`, and (c) the file bundled inside the PyPI `nudenet 3.4.2` wheel. | **VERIFIED** |
| Exact upstream release and download source | Release tag `v3.4-weights` in `notAI-tech/NudeNet`, asset `320n.onnx`, asset id `176831997`, URL `https://github.com/notAI-tech/NudeNet/releases/download/v3.4-weights/320n.onnx`. `build.py` pins this URL as `MODEL_URL`. | **VERIFIED** |
| Matching SHA-256 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` (size 12,150,158 bytes). Matches all three sources above. | **VERIFIED** |
| Licence attached to the repository | **AGPL-3.0**. GitHub API reports `AGPL-3.0`; branch `v3` has `LICENSE` and `LICENSE.md` (GNU Affero General Public License v3). | **VERIFIED** |
| Licence attached to the specific model release/weights | No licence statement in the release page body. Primary evidence points to **AGPL-3.0**: model ONNX metadata says `license: AGPL-3.0 License (https://ultralytics.com/license)` and `author: Ultralytics`; NudeNet README says 320n is based on Ultralytics YOLOv8n; maintainer comment in issue #177 (2026-01-07) says YOLOv8 requires AGPL and PyPI's MIT was from the older RetinaNet model. | **PARTIALLY VERIFIED / no formal written model-specific grant** |
| Does PyPI MIT metadata cover this exact model file? | **No reliable basis.** PyPI metadata and `setup.py` say MIT, but the same 3.4.2 wheel contains AGPL-3.0 `LICENSE` / `LICENSE.md` files in `dist-info`, the repo is AGPL-3.0, and the model metadata says AGPL-3.0. The maintainer called the PyPI MIT label stale. Do not assume MIT applies to the weights. | **VERIFIED conflict / MIT does not reliably cover the file** |
| Can the model be redistributed inside our advertising-supported extension? | The project is already AGPL-3.0, which aligns with AGPL-3.0 obligations, but the model-specific grant, Ultralytics/YOLOv8 derivative-work question, training-data provenance and advertising interaction are not resolved. **Do not publicly distribute a new package containing this model until resolved.** | **UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW** |
| Written clarification from the rights holder | Not obtained. Issues #198 (2026-07-07), #200 (2026-08-12) and #204 (2026-10-06) are open with zero comments as of 2026-12-16. Only the issue #177 comment from the maintainer exists. No direct message was sent by this review; a draft is in section 7. | **BLOCKED / NOT OBTAINED** |

---

## 2. Exact artifact identity and provenance

### 2.1 Our file

| Field | Value |
| --- | --- |
| Path in package | `extension/models/nudenet-320n.onnx` |
| Size | 12,150,158 bytes (11.6 MiB) |
| SHA-256 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` |
| First tracked in this repo | Commit `8e3b933` (v0.13.0 reconstructed baseline) |
| Download pin in build tool | `build.py`: `MODEL_URL = "https://github.com/notAI-tech/NudeNet/releases/download/v3.4-weights/320n.onnx"` |
| Local source found by `build.py` | Installed `nudenet` Python package `320n.onnx` (same SHA-256) |
| Input/output contract | Input `images` float `[batch, 3, height, width]`; output `output0` float `[batch, 22, anchors]`; 18 class labels; 320×320 expected |
| Internal ONNX metadata | producer `pytorch`; graph `main_graph`; author `Ultralytics`; version `8.2.46`; date `2024-06-29T12:33:11.874221`; description `Ultralytics best model trained on data.yml`; task `detect`; imgsz `[320, 320]`; **license `AGPL-3.0 License (https://ultralytics.com/license)`** |

### 2.2 Matching upstream sources (all three verified to the same SHA-256)

| Source | Details | Size | SHA-256 | Status |
| --- | --- | ---: | --- | --- |
| GitHub release asset | `notAI-tech/NudeNet` tag `v3.4-weights`, published 2024-06-30 by `bedapudi6788`, asset `320n.onnx`, asset id `176831997`; downloaded through the GitHub release API asset URL (`https://api.github.com/repos/notAI-tech/NudeNet/releases/assets/176831997` with `Accept: application/octet-stream`). Release API has no digest field for this 2024 asset. | 12,150,158 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | **VERIFIED** |
| Upstream repo file, branch `v3` | `https://raw.githubusercontent.com/notAI-tech/NudeNet/v3/nudenet/320n.onnx` | 12,150,158 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | **VERIFIED** |
| PyPI wheel `nudenet 3.4.2` | Wheel `nudenet-3.4.2-py3-none-any.whl`, published 2024-07-03; wheel SHA-256 `5937dbd84e5d8e5de038f08ffea5a1bb50a08475776bf2b4795914ce0eaf0331`; `RECORD` lists `nudenet/320n.onnx` (base64 SHA-256 `wV2Cc62tLQqS8BTMaastbDEaBnd6VVRfLE60b1GRHw8`); installed file hash matches ours. | 12,150,158 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | **VERIFIED** |

Reproduction notes (commands used from the project host):

```bash
sha256sum extension/models/nudenet-320n.onnx
# c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
sha256sum /tmp/release_api_320n.onnx
# c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
sha256sum /tmp/repo_320n.onnx
# c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
python -c "import onnxruntime as ort; s=ort.InferenceSession('extension/models/nudenet-320n.onnx'); print(s.get_modelmeta().custom_metadata_map)"
```

---

## 3. Licence evidence trail

| Evidence | What it says | Source |
| --- | --- | --- |
| Repository API metadata | `spdx_id: AGPL-3.0`, name `GNU Affero General Public License v3.0`, default branch `v3` | `https://api.github.com/repos/notAI-tech/NudeNet` |
| Repository licence file | GNU Affero General Public License v3; `LICENSE` and `LICENSE.md` both 34,523 bytes; file SHA `0ad25db4bd1d86c452db3f9602ccdbe172438f52` | `https://raw.githubusercontent.com/notAI-tech/NudeNet/v3/LICENSE` |
| Release page for weights | Tag `v3.4-weights`, assets `320n.onnx`, `320n.pt`, `640m.onnx`, `640m.pt`; empty release body; no separate licence text | `https://api.github.com/repos/notAI-tech/NudeNet/releases/tags/v3.4-weights` |
| NudeNet README | Model table: `320n | 320x320 | ultralytics yolov8n` | `https://raw.githubusercontent.com/notAI-tech/NudeNet/v3/README.md` |
| Model internal metadata | `author: Ultralytics`, `version: 8.2.46`, `license: AGPL-3.0 License (https://ultralytics.com/license)`, `description: Ultralytics best model trained on data.yml` | Read from our ONNX file with ONNX Runtime |
| PyPI project metadata | `License: MIT`, classifier `License :: OSI Approved :: MIT License`; `setup.py` line `license="MIT"` | `https://pypi.org/pypi/nudenet/3.4.2/json`; upstream `setup.py` |
| PyPI 3.4.2 wheel contents | `dist-info/LICENSE` and `dist-info/LICENSE.md` are the **GNU AGPL-3.0** text (34,523 bytes each); `dist-info/METADATA` still says `License: MIT` | Installed `site-packages/nudenet-3.4.2.dist-info/RECORD`, `LICENSE`, `METADATA` |
| Maintainer comment, issue #177 | `since yolov8 is used, it has to be AGPL I believe. Pypi license was added before yolov8 with retinanet. I will update on pypi.` — user `bedapudi6788`, collaborator, 2026-01-07 | `https://api.github.com/repos/notAI-tech/NudeNet/issues/177/comments` |
| Open clarification issues | #198 “License clarification for PyPI NudeNet 3.4.2 and bundled 320n.onnx model” (2026-07-07), #200 “Training-data provenance and exact 320n artifact metadata” (2026-08-12), #204 “Licensing question: commercial / non-AGPL licence for NudeNet v3.4 weights” (2026-10-06): all open, zero comments as of 2026-12-16 | GitHub issues API |
| Ultralytics licence | GNU AGPL-3.0 | `https://raw.githubusercontent.com/ultralytics/ultralytics/main/LICENSE` |
| Alternative redistribution source | Hugging Face `deepghs/nudenet_onnx` page says `apache-2.0`, but that is a third-party mirror and not the rights holder; the same 320n file SHA is listed in a downstream manifest | Web search; not used as licence authority |

**Assessment of the PyPI MIT discrepancy:** the MIT string exists only in
package metadata/setup classifier. The same wheel ships the AGPL-3.0 licence
files, the model metadata itself declares AGPL-3.0 and names Ultralytics as
author, the repository is AGPL-3.0, and the maintainer stated the MIT label was
from the pre-YOLOv8 model. The PyPI MIT metadata therefore does not provide a
reliable licence for this exact model file.

---

## 4. Redistribution question for our advertising-supported extension

What is true today:

- PornGuard AI itself is released under **AGPL-3.0** (`LICENSE`).
- The model is redistributed inside the extension ZIP as
  `models/nudenet-320n.onnx`.
- No paid API, cloud inference or licence fee exists today.
- The current v0.14.1 ZIP has **no** `LICENSE` or `NOTICE.md` file inside its 30
  files. The repository has `LICENSE` and `NOTICE.md`, but they do not travel
  inside the ZIP.

Engineering view (not legal advice):

1. AGPL-3.0 permits redistribution and commercial use **if** its conditions are
   met. Those conditions include providing the licence text, notices,
   corresponding source for the covered work, and offering source to users who
   interact with a modified version over a network (section 13).
2. The NudeNet weights are very likely covered by AGPL-3.0 (and possibly
   Ultralytics AGPL-3.0 as a YOLOv8n derivative). Keeping the extension under
   AGPL-3.0 and publishing the extension source is consistent with this, but
   the “corresponding source” for the weights themselves is unclear.
3. The maintainer has not given a formal, written, weight-specific licence
   statement. The rebuttable public comment is supportive of AGPL-3.0, not a
   grant.
4. Advertising-supported distribution adds questions about how AGPL-3.0 applies
   to an ad-supported product, whether store or ad-provider terms conflict, and
   whether any Ultralytics commercial licence is needed. These need qualified
   legal review.
5. **Therefore:** do not publicly distribute a new package containing this
   model until the redistribution issue is resolved. Do not replace the model,
   change its hash or alter the frozen v0.14.1 package as part of this review.

---

## 5. What must accompany distribution

If distribution is approved after legal review, the following should travel
with or be clearly linked from the distributed extension (the current v0.14.1
ZIP lacks items 1–4 inside the package; this is a finding only and was not
changed):

| Item | Required content | Duty / basis | Status |
| --- | --- | --- | --- |
| 1. Project AGPL licence | Full GNU AGPL-3.0 text (project `LICENSE`) and copyright notice; no-warranty statement; source access link | Project own licence; AGPL-3.0 distribution duties | **FINDING: not inside v0.14.1 ZIP** |
| 2. NudeNet / model notice and attribution | Name `NudeNet`; upstream repo `https://github.com/notAI-tech/NudeNet`; model `320n.onnx` from release `v3.4-weights`; exact download URL; SHA-256 `c15d8273…0f0f`; licence `AGPL-3.0`; statement that 320n is based on Ultralytics YOLOv8n (metadata version 8.2.46); link to Ultralytics licence | AGPL-3.0 notices and attribution; provenance clarity | **FINDING: repo `NOTICE.md` has a short credit only; not inside ZIP** |
| 3. NudeNet AGPL-3.0 licence text | Full AGPL-3.0 text (upstream `LICENSE`) or the project AGPL-3.0 text with copyright notices | AGPL-3.0 requires licence text with copies | **FINDING: not inside v0.14.1 ZIP** |
| 4. Corresponding source / source offer | Extension source repository; exact model file and provenance; any available training/export source or a written statement of what is unavailable; source offer for network users if section 13 applies | AGPL-3.0 source duty; legal review needed for weights/training source | **PROFESSIONAL REVIEW** |
| 5. ONNX Runtime Web 1.31.1 notice | MIT copyright and permission notice; link `https://github.com/microsoft/onnxruntime` | MIT notice must travel with copies | **FINDING: repo `NOTICE.md` only; not inside ZIP** |
| 6. Block-list notices | StevenBlack/hosts porn-only MIT attribution plus upstream credits; oisd nsfw GPL-3.0 licence and source link `https://github.com/sjhgvr/oisd` | MIT attribution; GPL-3.0/AGPL-3.0 notice and source | **FINDING: repo `NOTICE.md` only; not inside ZIP** |
| 7. Interactive licence notice | Check whether About/options UI should show the AGPL licence notice and warranty disclaimer | AGPL-3.0 appropriate notices for interactive use; legal review | **PROFESSIONAL REVIEW** |
| 8. No modification of model metadata | Keep the internal Ultralytics/AGPL-3.0 metadata intact | Preserves provenance and attribution | **VERIFIED unchanged** |

Do not modify the frozen v0.14.1 ZIP to insert these notices. Add them only in
an approved future release, if and when licensing is resolved.

---

## 6. Questions that require qualified legal review

1. **Weight licence:** Does AGPL-3.0 cover the `320n.onnx` weights themselves,
   and who is the licensor — NudeNet author, Ultralytics, or both?
2. **Derivative work / source scope:** Are the fine-tuned 320n weights a
   derivative work of Ultralytics YOLOv8n, and what constitutes “corresponding
   source” for the weights (training code, training data, export script,
   dataset provenance)?
3. **PyPI MIT metadata:** Is the PyPI MIT label a separate grant for the wheel
   and bundled model, or a stale metadata error? A written statement from the
   maintainer is needed.
4. **Advertising and AGPL section 13:** Does an advertising-supported local
   extension trigger network-source obligations or other AGPL duties? What
   conditions apply if a product website, ad provider or remote block-list
   hosting is added?
5. **Training-data rights and privacy:** What rights permitted use of training
   images, including any private or social-media images, and are there consent,
   adult-status or age-verification issues? Issue #200 asks these questions and
   has no public answer.
6. **Ultralytics terms and commercial licence:** Does Ultralytics require an
   AGPL compliance path or a paid commercial licence for an ad-supported
   extension? What are the costs and obligations?
7. **Notice wording and UI:** What exact licence/attribution text must appear in
   the package and About/options UI, and where must the source offer appear?
8. **Store and ad-provider rules:** Do Microsoft Edge Add-ons, Chrome Web Store or
   future ad providers impose extra review or disclosure duties for a bundled
   adult-content model and ad-supported product?
9. **Historical packages:** Do already-frozen v0.12.0–v0.14.1 ZIPs require any
   corrective notice or communication? (They must not be changed without
   approval.)
10. **Third-party mirrors:** Can an Apache-2.0 Hugging Face mirror be relied on?
    Engineering view: no, it is not the rights holder and conflicts with primary
    evidence; legal advice needed if anyone proposes it.

---

## 7. Draft written clarification request (not sent)

Full formal drafts for both the NudeNet rights holder and Ultralytics are in
`V015_LICENSING_CLARIFICATION_REQUESTS.md`. Alternative model research is in
`V015_ALTERNATIVE_MODEL_COMPARISON.md`. No external request was sent; no reply
was received.

No message was sent during this review. Send only with user approval and from an
authorised channel. The public maintainer contact in upstream `setup.py` is
Praneeth Bedapudi (`praneeth@bpraneeth.com`); an issue comment is another
public channel. A concise draft follows:

> Subject: Written licence clarification for NudeNet 320n.onnx (v3.4-weights)
>
> Hello,
>
> I maintain PornGuard AI, a free, ad-supported, local-only browser extension
> released under AGPL-3.0. It bundles `320n.onnx` with SHA-256
> `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`,
> byte-identical to the `v3.4-weights` release asset and the PyPI `nudenet 3.4.2`
> wheel file.
>
> I found conflicting licence signals: the NudeNet repository and wheel licence
> files are AGPL-3.0, the ONNX metadata says `AGPL-3.0 License` and
> `author: Ultralytics`, but PyPI metadata and `setup.py` say MIT. A maintainer
> comment in issue #177 said the PyPI MIT label predates YOLOv8.
>
> Please confirm in writing:
> 1. The exact licence that applies to `320n.onnx` (v3.4-weights, SHA-256 above).
> 2. Whether the PyPI MIT metadata applies to this model file or is stale.
> 3. Whether distribution inside an AGPL-3.0 browser extension, including an
>    advertising-supported free extension, meets your licence conditions, and
>    what notices/source you require.
> 4. Whether any Ultralytics commercial licence is needed, and what source files
>    constitute the corresponding source for these weights.
> 5. Any authoritative licence text and attribution wording you want included.
>
> Thank you.

Related open issues to watch: #177, #198, #200, #204.

---

## 8. Action list (not executed now)

1. Obtain written clarification from the NudeNet rights holder; update this
   addendum with the response.
2. Obtain qualified legal review of AGPL-3.0 weight/source obligations,
   Ultralytics terms, advertising use, training-data provenance and notice
   wording.
3. Until resolved, do not publicly distribute a new package containing the
   model, do not replace or modify the model, and do not change frozen v0.14.1.
4. In a future approved release, add `LICENSE` and a clear
   `THIRD_PARTY_NOTICES` file inside the package (or a prominent store-listing
   link plus source offer) covering items 1–6 in section 5.
5. Keep the model file and its metadata unchanged; keep the SHA-256 hash in the
   release record.
