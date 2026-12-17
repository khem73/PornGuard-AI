// PornGuard AI image-analysis provider selection.
//
// The default build uses NudeNet 320n, the frozen v0.14.1 model. The
// model-free development build replaces this file with provider: "none" and
// keeps no model weights or ONNX Runtime files in its package.

export const AI_CONFIG = {
  provider: "nudenet-320n",
  model: "nudenet-320n",
  modelFile: "models/nudenet-320n.onnx",
  runtimeDir: "vendor/ort/",
  labelCount: 18,
};

export const MODEL_FREE = AI_CONFIG.provider === "none";
export const MODEL_FREE_REASON = "model-not-bundled";
