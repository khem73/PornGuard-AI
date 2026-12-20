// Experimental configuration for OwenElliott/image-safety-classifier-xs.
// This file is not used by the default build. Replace ai_config.js with this
// file only in a separate, approved experimental build. No model weights are
// included in any build by default.

export const AI_CONFIG = {
  provider: "owen-image-safety-xs",
  model: "owen-image-safety-xs",
  modelFile: "models/owen-image-safety-xs.onnx",
  runtimeDir: "vendor/ort/",
  labelCount: 3,
};

export const MODEL_FREE = false;
export const MODEL_FREE_REASON = "model-not-bundled";