// Experimental configuration for NotSoSafety vision Nano.
// Not used by default build. Requires a verified local model file.

export const AI_CONFIG = {
  provider: "notsosafety-nano-experimental",
  model: "notsosafety-nano",
  modelFile: "models/notsosafety-nano.onnx",
  runtimeDir: "vendor/ort/",
  labelCount: 4,
};

export const MODEL_FREE = false;
export const MODEL_FREE_REASON = "model-not-bundled";