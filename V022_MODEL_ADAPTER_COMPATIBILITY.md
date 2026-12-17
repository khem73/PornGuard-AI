# PornGuard AI V022 — Model Adapter Compatibility

Date: 17 December 2026
Status: RESEARCH ONLY. No model integrated. No weights committed.

## 1. Candidate summary

| Candidate | Type | Input | Output | Adapter needed | Fits contract? |
|---|---|---|---|---|---|
| NudeNet 320n | Object detector | 320x320, BGR, /255 | [1,22,2100] boxes+18 labels | Existing (model_nudenet.js) | Yes (baseline) |
| Owen XS | 3-class classifier | 224x224 RGB 0..255 NCHW | [1,3] softmax | Owen adapter (owen_scoring.py/.js) | Yes |
| NotSoSafety Nano | 4-label multilabel | 256x256 letterbox, [-1,1] | [batch,4] sigmoid | Nano adapter (new) | Yes |
| NotSoSafety Small | 28-label multilabel | 256x256, SigLIP2 | [batch,28] | Large adapter | Possible, heavy |
| Marqo 384 | 2-class classifier | 384x384 normalised [-1,1] | [1,2] logits | Marqo adapter | Yes |
| AdamCodd ViT | 2-class classifier | 384x384 | [1,2] logits | ViT adapter | Possible, large |
| Viddexa nano | 5-class classifier | 224x224 ImageNet | [1,5] logits | New adapter | Possible |
| Falconsai ViT | 2-class classifier | 224x224 | [1,2] logits | New adapter | Possible, large |

## 2. Per-candidate details

### NudeNet 320n
- Preprocessing: 320x320 pad square black, BGR, /255.
- Output: 4 box coords + 18 class scores per row; NMS; scoreVerdict maps boxes to explicit/suggestive scores.
- Interpretation: detector; shared policy uses max explicit/suggestive scores.
- Storage migration: baseline schema; no migration needed for baseline.
- ORT: WASM, 1 thread, opset not single value.
- Disposal: session.release().
- Unresolved: licensing (AGPL vs MIT conflict).

### Owen XS
- Preprocessing: 224x224 RGB 0..255 NCHW.
- Output: [1,3] probabilities after softmax; labels NSFL, NSFW, SFW.
- Interpretation: adapter validates shape, finiteness, range, sum ~1.0. Maps to risk scores. Near-tie -> uncertain.
- Storage migration: ignore NudeNet records; rescan.
- ORT: WASM, 1 thread, opset 18.
- Disposal: session.release().
- Unresolved: licensing (training data).

### NotSoSafety Nano
- Preprocessing: 256x256 letterbox bicubic, pad 128, (byte/255-0.5)/0.5, optional tiling.
- Output: [batch,4] sigmoid; labels sexual/explicit, violence/gore, sexual/suggestive, medium/photo.
- Interpretation: multilabel; adapter validates shape [batch,4], finiteness, [0,1]. No softmax (already sigmoid).
- Storage migration: versioned records; ignore old.
- ORT: WASM, 1 thread, opset 18, standard ops only.
- Disposal: session.release(); tested 100 scans, no flips.
- Quantization: FP16 faithful (max drift 0.0018); INT8 drifts up to 0.33. INT8 rejected pending solution.
- Unresolved: licensing (fair use), preview status, missed ship gates.

### NotSoSafety Small
- 93M params, SigLIP2 Base, 28 labels. Large (106-373 MB). WebGPU-dependent for speed. Not tested by us. Fits contract but heavy.

## 3. Detection vs classification

- Object detection (NudeNet): boxes + class scores; scoring via max over explicit/suggestive classes; supports region blur (not used today, whole-element blur).
- Single-label classification (Owen, Marqo): one probability vector; adapter maps to risk; no boxes.
- Multilabel classification (Nano, Small): independent sigmoid scores; adapter maps each label; policy handles multiple targets.

Score mappings differ; thresholds are model-specific and must not be shared or reused across models. Thresholds remain unchanged in this phase.

## 4. ONNX Runtime requirements

- WASM, 1 thread (no cross-origin isolation required).
- ort.env.wasm.wasmPaths set to vendor/ort/.
- Standard ai.onnx ops preferred; custom domains risk incompatibility.
- Opset 17/18 tested.

## 5. Disposal and memory

- All adapters implement dispose() releasing session and canvas.
- Memory measured as process-tree (includes browser overhead); incremental model memory not reliably isolated.
- Repeated init/dispose cycles must be tested per adapter.

## 6. Storage and cached-result migration

- Records include model_id, model_sha256, policy_version, schema_version.
- On model change, old records ignored and rescanned.
- Cached results pass rememberedVerdict validation.

## 7. Remaining unresolved

- Licensing for all candidates.
- Browser preprocessing parity for Nano (bicubic vs bilinear) and tiling.
- Worker disposal/recovery tests for Nano.
- Recall/precision on governed data (not measured).
- WebGPU availability in headless Edge (not available in our env).
