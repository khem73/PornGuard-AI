# AI Recovery Audit — Corrections Addendum

Date: 2026-12-19
Branch: `ai-recovery-feasibility-audit`
Parent commit (audit delivery): `767c2386bf0d71233ec79587bb8fc82a97e3e0c6`
This corrections document was added in the commit recorded in the commit history (see final message).
Nature: Documentation only. No model selection, download, execution or integration is authorised.

## 1. Corrections to previous statements

### 1.1 Verification count

The earlier AI recovery audit referred to "110 verification checks". That figure is wrong.

The authoritative record is `guardian/tools/final_dev_build_verification.json`, produced by `guardian/tools/verify_final_dev_build.py`.

- Total checks: 31
- Passed: 31
- Failed: 0
- Status: PASS
- Generated at: 2026-12-19T11:15:50
- Build folder: `dist/pornguard-ai-v031-dev`
- Build ZIP: `dist/pornguard-ai-v031-dev.zip`

The 31 checks cover: build folder and ZIP presence, manifest fields, bundled NudeNet model SHA-256, runtime files, build files, ZIP SHA-256 record, V030 ZIP and branch unchanged, source-model identity, real Edge install, network rules, dashboard sections, build type, runtime Ready state, WASM init, six capabilities, one harmless local image scan, not flagged, and valid scan latency.

No earlier or different build's test count should be used to describe the current verification.

### 1.2 Prototype status

The model-backed prototype evidence (see section 2) establishes only:

- A. Implemented in source code: yes.
- B. Smoke-tested in a real Edge development build: yes, limited (model Ready, one synthetic image).
- C. Independently validated against a representative benchmark: no.

One synthetic harmless image scan is not AI accuracy validation. It proves the inference path runs and counts a scan. It does not prove detection accuracy, recall, precision, or false-positive/false-negative rates.

## 2. Model-backed prototype evidence

### 2.1 Exact evidence (from `guardian/tools/final_dev_build_verification.json`)

- Model: NudeNet 320n, file `models/nudenet-320n.onnx`.
- Model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- ONNX Runtime Web version: 1.31.1 (from `build.py` `ORT_VERSION`).
- Execution provider: `wasm`.
- Initialisation time: 386 ms.
- Init outcome: success.
- One synthetic image inference: 282 ms average/max, 0 failed, 0 timeouts.
- Video frames scanned: 0.
- Build folder: `dist/pornguard-ai-v031-dev`.
- Build ZIP: `dist/pornguard-ai-v031-dev.zip` (SHA-256 `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd`).
- Reproducible build command: `python build.py` (model-backed profile; see `build.py`).
- Extension ID observed: `bhajaljiflonplgcipbibglpbafmkahm`.

### 2.2 Git commit tie-in

The verification JSON records `v030BranchHead` as `fff48b1f150af2448918786a7c60b6b13894555c` (branch `v030-final-product-acceptance`). The current AI recovery branch HEAD is `767c2386bf0d71233ec79587bb8fc82a97e3e0c6`. The verification was run against the v031 dev build; the exact commit of the source tree used is not recorded in the JSON. This gap should be closed in future verification runs by recording the source commit in the report.

### 2.3 Edge version

The Edge browser version used for the verification run is not recorded in `guardian/tools/final_dev_build_verification.json`. Future runs should record it.

## 3. Licence analysis — NudeNet route reassessed

The project already uses AGPL-3.0. AGPL is therefore not automatically an absolute blocker for this project. The assessment must separate five things.

### 3.1 Repository/source code licence

- NudeNet repository: AGPL-3.0 (changed from MIT in commit `b5e7fa8`, 2023-11-06).
- PyPI still declares MIT (stale). The author stated in issue #177 that YOLOv8 makes it AGPL.

### 3.2 YOLOv8 base licence

- Ultralytics YOLOv8: AGPL-3.0 by default. Proprietary use requires an Enterprise licence.

### 3.3 Model-weight licence

- No separate weights licence or model card exists for 320n.
- The author's statement in #177 is the clearest public position: AGPL applies because YOLOv8 is used.
- No express grant or denial for redistribution in a browser extension was found.
- Four commercial-licence requests (#197, #198, #204, #206) remain open with no maintainer reply.

### 3.4 Distribution obligations

- AGPL permits redistribution with compliance: provide the licence and notices, and make corresponding source available.
- A closed-source/proprietary extension is not clearly permitted without AGPL compliance or additional permission.
- Since this project is already AGPL-3.0, full AGPL compliance is a credible open-source route, provided all obligations are met.

### 3.5 Training-data provenance (independent issue)

- The v3 README does not document the 320n training dataset.
- Issue #200 (dataset provenance) has no maintainer response.
- Historical data collection (v2 era): Reddit NSFW subreddits, PornHub thumbnails, GantMan's dataset, Facebook profile images.
- The Canadian Centre for Child Protection reported in October 2025 that a NudeNet dataset contained nearly 680 known or suspected CSAM/harmful images.
- This finding is about a dataset, not proof that the exact v3.4 320n artifact used that exact dataset. The connection is not established. It is a serious risk signal, not proof.

### 3.6 Conclusion

- AGPL is not an automatic blocker because the project already uses AGPL-3.0.
- Complete AGPL compliance is a credible open-source route if all obligations are met.
- Training-data provenance remains an independent, unresolved issue.
- The CSAM finding is a risk signal, not proof about the v3.4 320n artifact.

## 4. Candidate evidence gaps

### 4.1 OwenElliott/image-safety-classifier-xs

- Repository: `OwenElliott/image-safety-classifier-xs` (Hugging Face).
- Exact revision: not pinned in the earlier audit; must be recorded before use.
- ONNX artifact: `onnx/image-safety-classifier-xs.onnx` (FP32, 13.14 MB). FP16 advertised but not present in the repository listing.
- SHA-256: not published; must be computed and recorded.
- Weight licence: MIT. Base: Apache-2.0 (swiftformer_xs).
- Training data: ~320,000 web-scraped images; proprietary, unreleased. NSFL under-represented.
- Training-data rights: not documented.
- Input/output: 224×224 RGB, NCHW [1,3,224,224], float 0–255; softmax inside graph. Output: 3-class (NSFL, NSFW, SFW). Classification only, no bounding boxes.
- Browser inference evidence: secondary (a gist reports ORT Web WASM usage). No official browser benchmark.
- Accuracy: no independent reproducible benchmark published.
- Parameter count discrepancy: model card rounds to 3.5M; Hugging Face API reports 3.04M parameters. Both figures appear in sources; the discrepancy is unresolved.

### 4.2 KanariKanaru/nsfw-image-detection-384-onnx (Marqo ViT-tiny)

- Repository: `KanariKanaru/nsfw-image-detection-384-onnx` (Hugging Face). ICIJ export: `ICIJ/nsfw-image-detection-384-onnx`.
- Exact revision: not pinned; must be recorded.
- ONNX artifact: `model.onnx` (Opset 17, FP32, 22.45 MB). Input `input` [1,3,384,384]; output `logits` [1,2].
- SHA-256: not published for Kanari; ICIJ export provides reproducible export + SHA-256 verification.
- Weight licence: Apache-2.0. Base: Apache-2.0 (Marqo, fine-tuned from timm ViT-tiny).
- Training data: 220,000 proprietary images (100k NSFW + 100k SFW + 20k test). No release.
- Training-data rights: not documented.
- Capability: binary classification (NSFW/SFW). No bounding boxes.
- Browser inference evidence: none published by the publisher.
- Accuracy: Marqo's own claims only; no independent reproducible benchmark.
- Quantization: 8 MB INT8 build exists (MatMulNBits) but browser support unverified.

### 4.3 NotSoCompany/notsosafety-vision-nano

- Repository: `NotSoCompany/notsosafety-vision-nano` (Hugging Face).
- ONNX artifacts: 10.2 MB FP16, 19.9 MB FP32, 5.5 MB static INT8. Input 256×256.
- Weight licence: Apache-2.0. Base: Apache-2.0 (ConvNeXt femto).
- Training data: distilled from NotSoSafety large on 493,051 images. Preview release.
- Capability: 4-target multi-label (sexual/explicit, violence/gore, sexual/suggestive, medium/photo). Classification only.
- Browser inference evidence: card calls it browser-friendly; recommends FP16 for WebGPU/GPU, INT8 for WASM/CPU. No browser timing measured.
- The five safety gates: the author's internal safety gates. The full list is not published. Two failed: skin-lesion false-alarm gate and skin-tone missed-NSFW gate. Three passed.
- Accuracy: no independent reproducible benchmark.

### 4.4 Other candidates

- Falconsai/nsfw_image_detection: Apache-2.0, 85.8M params, 343 MB FP32, 224×224, binary. Too heavy for a lightweight extension.
- AdamCodd/vit-base-nsfw-detector: Apache-2.0, 86.1M params, 384×384, binary. 50–88 MB quantized. Heavy.
- Freepik/nsfw_image_detector: MIT, 86.4M params, 448×448, 4-class. Heavy, no official ONNX.
- EraX-Anti-NSFW-V1.1: Apache-2.0 card, but base Ultralytics YOLO11 is AGPL-3.0. Licence conflict. Detection capability.

### 4.5 General rule

No candidate may be described as legally cleared while its training-data rights remain unresolved. A permissive weight licence does not resolve rights in the training images.

## 5. Updated architecture comparison

### 5.1 Detection (current NudeNet) versus classification (proposed alternatives)

- Bounding boxes: detection returns regions; classification returns a whole-image verdict. Replacing detection with classification loses spatial precision.
- Blur scope: detection allows region-specific blur; classification requires blurring the entire media element. This may blur more non-explicit content.
- Missed small regions: a classifier may miss a small explicit region that a detector would catch, because the whole-image score is diluted.
- False positives: a classifier may flag an entire image because of a small suggestive region, increasing false positives on whole-element blur.
- User experience: region-specific blur is less disruptive; whole-element blur hides more content.
- Video frames: detection tracks regions across frames; classification gives a per-frame verdict with no region tracking. Aggregation logic differs.

### 5.2 Performance

- No assumption that classifiers are automatically more accurate or faster. Measured evidence is required. The only measured latency is 282 ms for one synthetic image on NudeNet 320n in Edge WASM.

## 6. Browser feasibility evidence

- WASM baseline: preserved as the always-available provider. Single thread (no cross-origin isolation required).
- WebGPU: investigated as a separate optional performance path only. Not a hard requirement.
- Any final recommendation must be based on measured target-browser behaviour, not theoretical compatibility.

## 7. GO / CONDITIONAL / NO-GO for each path

| Path | Verdict | Reason |
|------|---------|--------|
| A. Retain NudeNet under AGPL + data clearance | CONDITIONAL | AGPL compliance is credible for an open-source project, but training-data provenance and CSAM risk signal must be resolved first. |
| B. Replace with a permissive, rights-clear model | CONDITIONAL | Permissive weight licences exist, but no candidate has verified training-data rights, browser benchmarks, or independent accuracy. |
| C. Develop/fine-tune own model on licensed data | CONDITIONAL | Highest legal confidence if licensed data is used, but requires resources, data, and expertise not yet available. |

No path is GO today. All three remain open.

## 8. Exact owner decisions required

1. Whether to pursue AGPL compliance for NudeNet (path A) or require a non-AGPL route.
2. Whether to accept training-data provenance risk or require full documentation.
3. Which candidate to prototype first (OwenElliott xs recommended for size, but not approved).
4. Whether to fund qualified adult testers and licensed benchmark data.
5. Whether to invest in path C (own model) as a long-term option.
6. Confirmation that no explicit benchmark data will be handled by the owner (minor).
7. Whether to accept the architecture change from region-based blur to whole-element blur if a classifier is chosen.
8. Whether the model-free build remains as a permanent fallback or is phased out after an AI-backed candidate passes all gates.

## Restrictions honoured

- No new model downloads.
- No model execution or replacement.
- No source-code integration.
- No changes to the frozen V037 release.
- No public distribution of any model-backed build.
- No accuracy claims without an approved benchmark.
- Owner (minor) excluded from sensitive benchmark handling.