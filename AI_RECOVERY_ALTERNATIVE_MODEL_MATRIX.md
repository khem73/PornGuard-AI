# AI Recovery — Alternative Model Matrix

Date: 2026-12-19

## Candidates evaluated

### OwenElliott/image-safety-classifier-xs
- Weights licence: MIT. Base: Apache-2.0 (swiftformer_xs).
- Gated: No.
- Training data: ~320k web-scraped images (proprietary, unreleased). NSFL under-represented.
- Size: 3.04M params, 13.1 MB ONNX (FP32). Input 224x224 RGB. Output: 3-class classification (NSFL/NSFW/SFW). No bounding boxes.
- ONNX: Yes (FP32 only; FP16 advertised but not in repo).
- Browser: secondary evidence of ORT Web WASM. No official browser benchmark.
- Quantization: None shipped; export your own.
- Verdict: CONDITIONAL — tiny and permissive, but ONNX availability gap and unverified browser performance.

### KanariKanaru/nsfw-image-detection-384-onnx (Marqo ViT-tiny)
- Weights licence: Apache-2.0. Base: Apache-2.0 (Marqo, fine-tuned from timm ViT-tiny).
- Gated: No.
- Training data: 220k proprietary images (100k NSFW + 100k SFW + 20k test). No release.
- Size: 5.6M params, 22.45 MB ONNX (FP32). Input 384x384. Output: 2-class (NSFW/SFW). No bounding boxes.
- ONNX: Yes (Opset 17, FP32). ICIJ export adds reproducible export + SHA-256.
- Browser: not browser-tested by publisher; ORT Web WASM should support it.
- Quantization: 8 MB INT8 build exists (MatMulNBits) but browser support unverified.
- Verdict: CONDITIONAL — clean Apache-2.0, binary only, larger input.

### NotSoCompany/notsosafety-vision-nano
- Weights licence: Apache-2.0. Base: Apache-2.0 (ConvNeXt femto).
- Size: 4.84M params, 10.2 MB FP16 / 5.5 MB INT8 ONNX. Input 256x256. Output: 4-target multi-label (sexual/explicit, violence/gore, sexual/suggestive, medium/photo).
- Browser: explicitly browser-oriented; FP16 for WebGPU, INT8 for WASM. No browser timing measured.
- Verdict: CONDITIONAL — most browser-oriented, but preview quality (fails 2/5 safety gates).

### Other candidates (Falconsai, AdamCodd, Freepik, EraX)
- All permissively licensed but 86M+ params, 50-344 MB ONNX, 224-448 input. Too heavy for a lightweight extension.
- EraX is detection (YOLO11) but AGPL base — licence conflict.

### NudeNet (reference)
- Detection (bounding boxes), 320x320, YOLOv8n. AGPL. Strongest browser proof (in-browser demo). NO-GO for closed/permissive extension.

## Capability comparison

- **Classification (OwenElliott, Marqo, NotSoSafety, Falconsai, AdamCodd, Freepik)**: whole-image verdict. Replacing NudeNet's object detector with a classifier means blurring the entire media element rather than a specific region. Simpler, fewer false positives on small regions, but loses spatial precision and may blur more content.
- **Detection (NudeNet, EraX)**: bounding boxes. Allows targeted blur of specific regions. More complex, but preserves more non-explicit content.
- **Video**: classification requires frame sampling + per-frame verdict; detection requires per-frame region tracking.

## Approval requirement

No candidate is approved yet. Owner must approve before implementation. A model must not be approved merely because its repository shows MIT or Apache-2.0 (training data rights separate).