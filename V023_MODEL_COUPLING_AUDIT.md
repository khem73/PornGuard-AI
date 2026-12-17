# PornGuard AI V023 — Model-Specific Coupling Audit

Date: 17 December 2026
Status: AUDIT ONLY. No production code changed.

## 1. File-level coupling table

| File | Coupling type | Classification | Notes |
|---|---|---|---|
| extension/ai_config.js | provider id, model file, labelCount | A (adapter config) | Legitimate; change to switch provider. |
| extension/model_nudenet.js | ONNX import, preprocessing, LABELS, NMS, session | A (adapter) | Only file importing ORT. Correct boundary. |
| extension/engine.js | INPUT=320, NudeNet LABELS, toTensorFromRGBA (BGR), postprocess, NMS | A (adapter math) | Model-specific; should move into adapter in future. |
| extension/policy.js | EXPLICIT_CLASSES/SUGGESTIVE_CLASSES are NudeNet label names | C (accidental coupling) | Shared policy depends on NudeNet labels. A future adapter must map to these names or policy must be label-agnostic. |
| extension/offscreen.js | dynamic import of model_nudenet.js only | B (shared runtime) + A | Provider selection not abstracted; acceptable but limits plug-and-play. |
| extension/background.js | aiMode only; no model labels | B (shared) | Clean. |
| extension/content.js | no model labels | B (shared) | Clean. |

## 2. Findings

- Accidental coupling: policy.js label sets tie shared policy to NudeNet's 18 labels. This is the main blocker for a drop-in provider. A future refactor should make policy operate on normalized explicit/suggestive scores only, with label-to-score mapping inside the adapter.
- Legitimate adapter code: engine.js and model_nudenet.js correctly own preprocessing and output interpretation.
- No hardcoded class indexes found outside engine.js LABELS array.
- No model-specific thresholds outside policy.js SENSITIVITY (shared).
- Memory schema is generic (score, verdict, timestamp); versioning proposed but not implemented.

## 3. Minimal proposed fix (not applied)

Make scoreVerdict accept explicit/suggestive scores directly from the adapter instead of NudeNet labels. This is a future refactor, not required for V023. No code changed here.

## 4. Conclusion

Architecture is mostly model-independent at the runtime/message layer, but shared policy (policy.js) is coupled to NudeNet labels. This is the main technical debt for future provider integration.
