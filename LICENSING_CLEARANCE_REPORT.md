# Licensing Clearance Report — PornGuard AI

Audit date: 20 December 2026

Branch: `feature/licensing-clearance-strike`

Starting SHA: `78021db9391a9b6186b968f19d2f49793ad784c6`

Status: **NO PUBLIC MODEL-CONTAINING RELEASE IS CLEARED.** This is an evidence and
decision record. It is not legal advice. No licence was purchased. No model
weight was downloaded, uploaded, shared or redistributed for this audit. No
source, model, build or release file was changed. No external message was sent.

## 1. Purpose

Stop feature development temporarily and establish the strongest legally supportable,
no-unnecessary-payment route for distributing PornGuard AI with an AI model.

This report covers:

- Route A — NotSoSafety vision nano (Apache-2.0).
- Route B — NudeNet 320n plus AGPL-3.0.
- Route C — Desert Ant Labs Moderator.
- A full component-by-component licence audit of the current repository.
- A candidate decision table.
- A ranked recommendation and fallback.

## 2. Evidence labels

- **CONFIRMED**: checked against a primary source during this audit.
- **CONTRADICTORY**: sources disagree.
- **UNCONFIRMED**: a source states it, but it is not independently established.
- **NOT DOCUMENTED**: no public evidence found.
- **BLOCKED**: public distribution is not allowed on the current evidence.

## 3. Baseline and method

Starting branch: `feature/sprint12-private-ai-beta-product-completion`

Starting SHA: `78021db9391a9b6186b968f19d2f49793ad784c6`

Method used:

- Read the pinned Hugging Face revision for NotSoSafety without downloading weights.
- Verify the metadata file hash by download: `737fba747f998547546dea94e04afecffd503bfafe9d2777a6447c181f5e2e0f`.
- Read the publisher LICENSE, NOTICE, README and metadata at the pinned revision.
- Reuse the existing NudeNet, Ultralytics, AGPL and training-data evidence already in this repository.
- Check the current state of NudeNet GitHub issues #198, #200 and #204.
- Read the Desert Ant terms and source-available licence.
- Inspect repository licence, notices, build script and third-party notices.

No model weights, raw datasets, SDK binaries or vendor accounts were used.

## 4. Route A — NotSoSafety vision nano (Apache-2.0)

Official source: https://huggingface.co/NotSoCompany/notsosafety-vision-nano

### 4.1 Exact model used by PornGuard AI

| Item | Value | Status |
|---|---|---|
| Pinned revision | `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` | CONFIRMED exists on Hugging Face |
| Commit title | `Remove internal jargon from public card, thresholds notes, and loader (v0.10-preview)` | CONFIRMED |
| Parent commit | `2ad72575968d92c2edb4fa928eb320e79e461bd3` | CONFIRMED |
| v5.1 release commit | `6abd93485426533ea38318e8459ed80584123588` | CONFIRMED |
| Model-card version | `v0.10-preview` | CONFIRMED |
| Training run | `s1-v5.1-nano` | CONFIRMED |
| Previous release | `v0.9-preview` (`s1-v3*`) remains pinned separately | CONFIRMED |
| Artifact path | `onnx/notsosafety-vision-nano.fp16.onnx` | CONFIRMED |
| Artifact size | 10,200,625 bytes (publisher page: about 9.7 MiB) | Pinned in project manifest; artifact not downloaded in this audit |
| Artifact SHA-256 | `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba` | Pinned in project manifest; artifact not downloaded in this audit |
| Metadata path | `onnx/notsosafety-vision-nano.json` | CONFIRMED |
| Metadata SHA-256 | `737fba747f998547546dea94e04afecffd503bfafe9d2777a6447c181f5e2e0f` | CONFIRMED by download in this audit |
| Labels | `vision/sexual/explicit`, `vision/violence/gore`, `vision/sexual/suggestive`, `vision/medium/photo` | CONFIRMED |
| Base model | `timm/convnext_femto.d1_in1k` | CONFIRMED |
| Base model licence | Apache-2.0 | CONFIRMED |
| Teacher model | `NotSoCompany/notsosafety-vision-large` | CONFIRMED |
| Teacher licence | Apache-2.0 | CONFIRMED |

### 4.2 Licence at the pinned revision

- The repository declares `license: apache-2.0` in model-card metadata.
- The `LICENSE` file at the pinned revision is the standard Apache License 2.0 text.
- The `NOTICE` file at the pinned revision contains:
  - `NotSoSafety Vision (Nano)`, copyright 2026 NotSoCompany.
  - Distillation from `notsosafety-vision-large` (Apache-2.0).
  - Fine-tuning on `timm/convnext_femto.d1_in1k` (Apache-2.0).
  - Training dataset attributions in `CREDITS.jsonl.gz`.
- The model card states: **Free for commercial use** under Apache License 2.0.

Status: **CONFIRMED as published licence text.**

### 4.3 Training data

The model card states training on 514,070 images:

- 248,517 first-party synthetic/rendered images.
- 265,553 real images across: e621, Danbooru, Wikimedia Commons, Open Images V7,
  SOHAS weapons, ISIC, PAD-UFES-20, PMC OA, Wellcome Collection, Met Open Access,
  Dollar Street, Simuletic, COCO, FairFace, WebSight, ScreenSpot, ChartQAPro,
  BlenderLore, and SCFD.
- Excluded: NudeNet dataset, Re-LAION-5B, and user images sent to NotSoBot.
- Copyrighted art (e621, Danbooru) and fair-use research frames are never redistributed.
- Per-image CC BY / CC BY-SA / CC0 attributions are in `CREDITS.jsonl.gz`.
- Artist opt-out requests: `optout@notsocompany.com`.

Status: **PUBLISHED AND INTERNALLY CONSISTENT, BUT NOT INDEPENDENTLY ESTABLISHED.**

The project did not independently verify training-data rights, consent, platform
terms, filtering, or the publisher's opt-out handling. The publisher's statement
is evidence. It is not proof that every source permitted the training or
downstream distribution of a model trained on those images.

### 4.4 Obligations if PornGuard AI redistributes the Work

Apache License 2.0 requires, at minimum:

1. Give recipients a copy of the Apache-2.0 licence.
2. Retain copyright, patent, trademark and attribution notices from the source form.
3. Reproduce the `NOTICE` file contents in any derivative work.
4. State changes if files are modified.
5. Do not use the licensor's trademarks except for reasonable origin description.
6. Do not add restrictions that contradict Apache-2.0.

For this precise artifact, the practical package requirements are:

- Include the Apache-2.0 `LICENSE` text.
- Include the publisher `NOTICE` text, or an equivalent readable copy.
- Include or reference `CREDITS.jsonl.gz`, because the `NOTICE` file points to it
  as the attribution record for CC BY / CC BY-SA material.
- Preserve the copyright line: `Copyright 2026 NotSoCompany`.
- Preserve base-model notices for `timm/convnext_femto.d1_in1k` and the teacher.
- Identify the exact revision and artifact hash used.
- Do not imply endorsement by NotSoCompany.
- Do not use NotSoCompany or NotSoSafety trademarks beyond origin description.
- Respect artist opt-out requests and document how they will be handled.

### 4.5 Route A unknowns

1. Whether the publisher's Apache-2.0 label independently proves every
   training-data right.
2. Whether `CREDITS.jsonl.gz` must physically accompany redistributed weights,
   or whether a documented reference and hash is enough.
3. Whether the ONNX export is covered as clearly as the PyTorch weights.
4. Whether the publisher grants commercial redistribution of this precise artifact,
   or only commercial use of the model.
5. Whether artist opt-out requests require model removal, retraining, or notice.
6. Whether `v0.10-preview` is intended for production use. The publisher lists
   known limitations and low public benchmark scores.
7. The content and licence terms of `CREDITS.jsonl.gz` were not audited in this strike.

### 4.6 Route A decision

| Question | Decision |
|---|---|
| A. Private development | **CLEAR** |
| B. Public redistribution inside an extension | **CONDITIONALLY CLEAR** |
| C. Future commercial product | **CONDITIONALLY CLEAR** |

Evidence: published Apache-2.0 licence text at the pinned revision; publisher
model card says free commercial use; `NOTICE` and `CREDITS.jsonl.gz` exist; exact
revision and metadata hash are known. Conditions: retain licence and notices,
include or reference `CREDITS.jsonl.gz`, do not modify the weights silently, do
not use trademarks beyond origin description, and obtain written confirmation of
training-data rights and commercial redistribution.

## 5. Route B — NudeNet 320n and AGPL-3.0

### 5.1 Exact model

| Item | Value |
|---|---|
| Release | `v3.4-weights` |
| File | `320n.onnx` |
| SHA-256 | `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` |
| Size | 12,150,158 bytes |
| Base | Ultralytics YOLOv8n, version metadata `8.2.46` |
| ONNX metadata licence | `AGPL-3.0 License` |

### 5.2 Licence evidence

- NudeNet repository and `v3` branch licence: AGPL-3.0.
- `v3.4-weights` release body: empty; no model-specific licence or model card.
- PyPI 3.4.2 metadata says MIT, but the same wheel contains full AGPL-3.0
  licence files and the same ONNX file.
- Maintainer comment in issue #177 states YOLOv8 requires AGPL and that the
  PyPI MIT label came from the older RetinaNet model.
- Ultralytics states trained YOLO models are AGPL-3.0 by default and that an
  Enterprise licence is required for closed or commercial use without full
  AGPL source release.
- No formal, weight-specific written grant was found.

Status: **AGPL-3.0 is the most credible licence, but the formal grant is
UNCONFIRMED.**

### 5.3 Training-data provenance

- The v3.4 training data is **not documented**.
- The ONNX metadata says `trained on data.yml`, but no dataset source, licence,
  consent record or image list is published.
- Historical v2 documentation describes 160,000 auto-labelled images. That is
  confirmed for v2 only.
- The Canadian Centre for Child Protection published a serious finding about a
  public NudeNet dataset in October 2025. The link to the exact v3.4 model is
  **not documented**.
- Issues #200 (provenance) and #204 (commercial/non-AGPL licence) have no
  comments.

### 5.4 AGPL compliance position

PornGuard AI is public under AGPL-3.0 and already ships licence and third-party
notices. However, the following gaps remain:

- Exact build commit is not published as a stable tag.
- No project-specific copyright line was found.
- No contractor or ownership record was found.
- Production build script does not enforce every downloaded asset hash.
- NudeNet and Ultralytics corresponding source is not identified.
- The intended advertising-supported use is not clearly resolved by Ultralytics
  public terms.

### 5.5 NudeNet issue status

- Issue #198 contains one project comment posted 2026-12-20. There is no
  maintainer reply as of this audit.
- Issue #177 has one maintainer comment. It is evidence, not a formal grant.
- No duplicate issue should be created.
- A follow-up should not be sent until a reasonable response window has passed.
  Suggested earliest follow-up date: 2027-01-03, unless the project owner directs
  otherwise.

### 5.6 Route B decision

| Question | Decision |
|---|---|
| A. Private development | **CONDITIONALLY CLEAR** |
| B. Public redistribution inside an extension | **BLOCKED** |
| C. Future commercial product | **UNKNOWN** |

Evidence: AGPL-3.0 repository and wheel licence files; model metadata says
AGPL-3.0; maintainer comment supports AGPL; but no formal grant, PyPI metadata
conflicts, training data is undocumented, and the C3P finding is unresolved.

## 6. Route C — Desert Ant Labs Moderator

Official terms: https://license.desertant.com/terms

Official licence: https://license.desertant.com/latest

Published terms dated 15 December 2026.

### 6.1 What the terms say

- 100,000 free Monthly Licenses per calendar month.
- One Monthly License covers one application on one device and every model that
  application runs there.
- A Monthly License expires after one month.
- Production use requires an API key from a free developer account.
- The SDK requires a License Check to run a model.
- A license request sends no user content and nothing that identifies a user.
- Attribution is required where users can reasonably find it.
- Models, SDKs and Compiled Kernels may not be redistributed on their own.
- Outputs may not be used to train a competing model.
- Offline or air-gapped use requires a custom agreement.
- Embedded devices above the free tier require a custom agreement.
- Research and teaching are free, but do not cover deploying a model in a
  commercial product or service.

### 6.2 SDK and platform evidence

- Documentation lists platforms: iOS, macOS, tvOS, visionOS, Android, Linux,
  Windows, Browser, Node.
- The JavaScript SDK runs in the browser on WebAssembly (Ant Kernels) and in
  Node with a native core.
- `Moderator.load()` downloads weights from Hugging Face, verifies them and
  caches them.
- The model is about 9.3 MB and scores images locally.
- The SDK is distributed as an npm package.

### 6.3 Conflicts and unknowns for PornGuard AI

1. Chrome and Edge Manifest V3 support is not explicitly documented.
2. Offscreen document support is not explicitly documented.
3. The API key must be protected in a public extension. The terms require an
   API key for production use, but a public extension cannot safely hide a key.
4. The License Check has no opt-out. This conflicts with a privacy-first design
   that avoids network calls.
5. Monthly licenses expire and must be renewed. Offline use needs a custom
   agreement.
6. Counting is by application and browser/device. One person using two browsers
   counts as two Active Devices.
7. The free tier may be enough for a beta, but usage above 100,000 monthly
   licenses becomes paid.
8. The terms are governed by Dutch law and contain indemnity and audit terms.
9. The SDK and compiled kernels cannot be run outside the published SDK.
10. The safety-model safeguard rule may affect how a moderation threshold is
    tuned or exposed.

### 6.4 Route C decision

| Question | Decision |
|---|---|
| A. Private development | **CONDITIONALLY CLEAR** |
| B. Public redistribution inside an extension | **CONDITIONALLY CLEAR** |
| C. Future commercial product | **CONDITIONALLY CLEAR** |

Evidence: terms permit embedding the SDK in an application and shipping it;
free tier of 100,000 monthly licenses; browser platform is listed; attribution
rule is manageable. Conditions: owner's authorised adult must review and accept
the terms, create an account and API key, handle License Checks and attribution,
and resolve MV3/offscreen and API-key protection questions before integration.
No SDK download, account creation or integration has occurred.

## 7. Full project licence audit (summary)

Detailed inventory: `THIRD_PARTY_LICENSE_INVENTORY.md`.

| Component | Version / source | Licence | Status |
|---|---|---|---|
| PornGuard AI source | repository | AGPL-3.0 | CONFIRMED |
| Browser extension package | V014.1 manifest in repo | AGPL-3.0 | CONFIRMED |
| ONNX Runtime Web | 1.31.1 | MIT | CONFIRMED |
| Emscripten / musl (in ORT WASM) | bundled | MIT / NCSA-style | CONFIRMED |
| ONNX format | format only | Apache-2.0 | CONFIRMED |
| Public Suffix List | commit `d55ac0cf` | MPL-2.0 | CONFIRMED |
| StevenBlack/hosts porn-only | merged | MIT plus upstream terms | PARTIALLY VERIFIED |
| oisd nsfw | merged | GPL-3.0 | PARTIALLY VERIFIED |
| Curated block list | project | AGPL-3.0 | CONFIRMED |
| Icons | project | AGPL-3.0 | CONFIRMED |
| Fonts | system fonts | not shipped | CONFIRMED |
| Browser platform APIs | host browser | not redistributed | CONFIRMED |
| Build scripts | repository | AGPL-3.0 project code | CONFIRMED |
| Distribution ZIPs | private owner preview only | not public | CONFIRMED |
| NudeNet 320n | v3.4-weights | UNRESOLVED / BLOCKED | BLOCKED |
| NotSoSafety nano | v0.10-preview, pinned revision | Apache-2.0 published | CONDITIONALLY CLEAR |
| Desert Ant Moderator | terms dated 15 Dec 2026 | source-available terms | CONDITIONALLY CLEAR |

Known project-level gaps:

- No project-specific copyright line was found.
- No contractor or ownership record was found.
- The exact build commit is not published as a stable tag.
- Production build hash enforcement is incomplete.
- StevenBlack and oisd upstream revisions are not fully pinned.
- The UI has no visible source-offer or licence link.

## 8. Candidate decision table

| Candidate | A. Private development | B. Public redistribution | C. Future commercial product |
|---|---|---|---|
| NotSoSafety vision nano (Route A) | CLEAR | CONDITIONALLY CLEAR | CONDITIONALLY CLEAR |
| NudeNet 320n (Route B) | CONDITIONALLY CLEAR | BLOCKED | UNKNOWN |
| Desert Ant Moderator (Route C) | CONDITIONALLY CLEAR | CONDITIONALLY CLEAR | CONDITIONALLY CLEAR |

Evidence for every cell is in sections 4, 5 and 6.

## 9. Ranking

1. **Preferred route: NotSoSafety vision nano (Route A).**
   - Actual distribution rights: strongest, because Apache-2.0 text is present at
     the pinned revision and the publisher states free commercial use.
   - Cost: zero.
   - Privacy: strong, because inference stays local and there is no licence server.
   - Browser compatibility: good, because ONNX Runtime Web and WebGPU/WASM were
     tested in Chrome and Edge.
   - Attribution: moderate. Licence, `NOTICE` and `CREDITS.jsonl.gz` must be
     handled carefully.
   - Source disclosure: low. Apache-2.0 is not copyleft.
   - Sustainability: good, but depends on a small publisher and unresolved
     training-data rights.

2. **Fallback route: Desert Ant Labs Moderator (Route C).**
   - Use only if Route A's training-data rights cannot be confirmed and the
     project owner accepts the privacy and vendor trade-offs.
   - Benefits: vendor-backed licensed/synthetic data claim, browser SDK,
     attribution rule, and a free tier.
   - Costs and risks: License Check with no opt-out, API key in a public
     extension, monthly renewal, counting by browser/device, possible paid usage,
     vendor lock-in, and terms changes by publication.

3. **Last resort: NudeNet 320n under AGPL-3.0 (Route B).**
   - Use only if written rights-holder confirmation and training-data review are
     obtained.
   - Benefits: zero cost and the project is already AGPL-3.0.
   - Blockers: unresolved formal grant, PyPI metadata conflict, Ultralytics
     relationship, undocumented training data, C3P risk signal, and commercial
     ambiguity.

## 10. Recommendation

Preferred route: **Route A, NotSoSafety vision nano**, subject to written
confirmation of training-data rights and commercial redistribution.

Fallback: **Route C, Desert Ant Labs Moderator**, subject to owner review of the
terms and resolution of MV3, API-key protection and privacy questions.

Do not proceed with Route B for public distribution unless the NudeNet and
Ultralytics questions are answered in writing and a qualified legal reviewer
accepts the result.

If the free route is legally and technically sufficient, its precise conditions
are:

- Use only pinned revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- Use only artifact `onnx/notsosafety-vision-nano.fp16.onnx`.
- Verify SHA-256 `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`
  and size 10,200,625 bytes before and after storage.
- Verify metadata SHA-256 `737fba747f998547546dea94e04afecffd503bfafe9d2777a6447c181f5e2e0f`.
- Ship Apache-2.0 `LICENSE`.
- Ship the publisher `NOTICE`.
- Ship or reference `CREDITS.jsonl.gz` with its hash.
- Preserve the copyright line and base-model notices.
- Do not use NotSoCompany or NotSoSafety trademarks except to describe origin.
- Do not add restrictions that conflict with Apache-2.0.
- Do not claim that training-data rights were independently verified.
- Keep `ACCURACY = BLOCKED` or `NOT_RUN` until valid independent evidence exists.

## 11. Remaining permission needed

If Route A cannot be cleared, the exact remaining permission needed is:

**A written statement from NotSoCompany that identifies revision
`2b91a4a71e722fd2029d9a6d06f63022a8750fe5`, artifact
`onnx/notsosafety-vision-nano.fp16.onnx`, and its SHA-256, and states that
PornGuard AI may redistribute that exact artifact in a browser extension under
Apache-2.0, together with the required notices and `CREDITS.jsonl.gz`, and that
the publisher holds or has cleared the rights for the training data listed in the
model card.**

No model engineering should proceed on the assumption that any disputed model is
cleared.

## 12. Outreach status

- NotSoCompany: draft prepared; not sent.
- NudeNet: existing issue #198 comment remains unanswered; no duplicate issue
  created; follow-up draft prepared but held until 2027-01-03.
- Desert Ant: inquiry draft prepared; not sent.
- No external message was sent on behalf of the project owner.

## 13. Evidence index

Primary sources:

- Hugging Face revision: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/commit/2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Hugging Face files: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Metadata file: https://huggingface.co/NotSoCompany/notsosafety-vision-nano/raw/2b91a4a71e722fd2029d9a6d06f63022a8750fe5/onnx/notsosafety-vision-nano.json
- NudeNet repository: https://github.com/notAI-tech/NudeNet
- NudeNet release: https://github.com/notAI-tech/NudeNet/releases/tag/v3.4-weights
- NudeNet issue #198: https://github.com/notAI-tech/NudeNet/issues/198
- NudeNet issue #177: https://github.com/notAI-tech/NudeNet/issues/177
- NudeNet issue #200: https://github.com/notAI-tech/NudeNet/issues/200
- NudeNet issue #204: https://github.com/notAI-tech/NudeNet/issues/204
- Ultralytics licence: https://www.ultralytics.com/license
- Desert Ant terms: https://license.desertant.com/terms
- Desert Ant licence: https://license.desertant.com/latest
- Desert Ant attribution: https://license.desertant.com/attribution

Supporting repository files:

- `manifests/notsosafety-nano-v5.1.json`
- `extension/notsosafety_manifest.js`
- `extension/notsosafety_policy.js`
- `extension/model_notsosafety.js`
- `NUDENET_LICENSE_EVIDENCE_MATRIX.md`
- `ULTRALYTICS_LICENSE_REQUIREMENTS.md`
- `MODEL_TRAINING_DATA_PROVENANCE_REPORT.md`
- `PORNGUARD_AGPL_COMPLIANCE_GAP_REPORT.md`
- `LICENSING_GATE_DECISION.md`
- `extension/THIRD_PARTY_NOTICES.md`
- `build.py`