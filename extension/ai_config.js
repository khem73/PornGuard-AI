// PornGuard AI image-analysis provider selection.
//
// Private development builds use NotSoSafety vision Nano v0.10-preview.
// The model-free development build replaces this file with provider: "none"
// and keeps no model weights or ONNX Runtime files in its package.

export const AI_CONFIG = {
  provider: "notsosafety-nano-experimental",
  model: "notsosafety-nano",
  modelFile: "models/notsosafety-nano.onnx",
  runtimeDir: "vendor/ort/",
  labelCount: 4,
};

export const MODEL_FREE = AI_CONFIG.provider === "none";
export const MODEL_FREE_REASON = "model-not-bundled";