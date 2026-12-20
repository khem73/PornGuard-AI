// NudeNet 320n provider: model-specific preprocessing and inference.
// This is the only file that imports ONNX Runtime and the NudeNet engine.
// The runtime and policy live in offscreen.js, engine.js and policy.js.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import { AI_CONFIG } from "./ai_config.js";
import {
  INPUT,
  NUDENET_MODEL,
  NUDENET_MODEL_VERSION,
  NUDENET_PROVIDER,
  classifyTensor,
  evidenceFromLabels,
  toTensorFromRGBA,
} from "./engine.js";
import { EVIDENCE_SCHEMA, validateEvidence } from "./evidence.js";

// One thread: threads need a cross-origin isolated page, and that would ask
// every image host for a CORP header.
ort.env.wasm.numThreads = 1;
ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = chrome.runtime.getURL(AI_CONFIG.runtimeDir);

function base64ToBytes(text) {
  const binary = atob(text);
  const out = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
  return out;
}

function readBytes(message) {
  if (typeof message.bytes64 === "string") return base64ToBytes(message.bytes64);
  if (message.bytes instanceof Uint8Array) return message.bytes;
  throw new Error("no image bytes in the message");
}

export function createProvider() {
  let session = null;
  let loading = null;
  let canvas = null;
  let ctx = null;

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      const url = chrome.runtime.getURL(AI_CONFIG.modelFile);
      const res = await fetch(url);
      if (!res.ok) throw new Error(`model HTTP ${res.status}`);
      const bytes = new Uint8Array(await res.arrayBuffer());
      session = await ort.InferenceSession.create(bytes, {
        executionProviders: ["wasm"],
        graphOptimizationLevel: "all",
      });
      return session;
    })();
    try {
      return await loading;
    } finally {
      loading = null;
    }
  }

  function ensureCanvas() {
    if (!canvas) {
      canvas = new OffscreenCanvas(INPUT, INPUT);
      ctx = canvas.getContext("2d", { willReadFrequently: true });
    }
  }

  // Pad to a square with black on the right and bottom only, like
  // cv2.copyMakeBorder in nudenet.py. The picture stays in the top-left corner.
  function preprocess(bitmap) {
    ensureCanvas();
    const width = bitmap.width;
    const height = bitmap.height;
    const side = Math.max(width, height) || 1;
    const targetWidth = Math.max(1, Math.round((width * INPUT) / side));
    const targetHeight = Math.max(1, Math.round((height * INPUT) / side));

    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, INPUT, INPUT);
    ctx.imageSmoothingEnabled = true;
    // "low" is plain bilinear, the closest match to OpenCV's INTER_LINEAR.
    ctx.imageSmoothingQuality = "low";
    ctx.drawImage(bitmap, 0, 0, targetWidth, targetHeight);

    const image = ctx.getImageData(0, 0, INPUT, INPUT);
    return {
      data: toTensorFromRGBA(image.data, INPUT, INPUT),
      width,
      height,
    };
  }

  async function classify(message) {
    const started = performance.now();
    const model = await load();
    const bytes = readBytes(message);
    const blob = new Blob([bytes], { type: message.mime || "image/jpeg" });
    const bitmap = await createImageBitmap(blob);
    let prepared;
    const preprocessStarted = performance.now();
    try {
      prepared = preprocess(bitmap);
    } finally {
      bitmap.close();
    }
    const preprocessMs = performance.now() - preprocessStarted;

    const inputName = model.inputNames[0];
    const tensor = new ort.Tensor("float32", prepared.data, [1, 3, INPUT, INPUT]);
    const inferenceStarted = performance.now();
    const outputs = await model.run({ [inputName]: tensor });
    const inferenceMs = performance.now() - inferenceStarted;
    const result = outputs[model.outputNames[0]];
    const verdict = classifyTensor(
      result.data,
      result.dims,
      { width: prepared.width, height: prepared.height, input: INPUT },
      message.sensitivity
    );
    // Normalized evidence is the production boundary. Invalid or unsupported
    // output is an error; it never becomes a safe answer.
    const evidence = evidenceFromLabels(verdict.labels, {
      sensitivity: message.sensitivity,
      inputDims: [prepared.width, prepared.height],
    });
    const invalid = validateEvidence(evidence, { knownProviders: [NUDENET_PROVIDER] });
    if (invalid) throw new Error(`invalid-evidence:${invalid}`);
    if (evidence.status !== "ok") {
      throw new Error(`evidence-${evidence.status}:${evidence.error || "no-verdict"}`);
    }
    const totalMs = performance.now() - started;
    return {
      ...verdict,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      evidence,
      ms: Math.round(totalMs * 10) / 10,
      timings: {
        preprocessingMs: Math.round(preprocessMs * 10) / 10,
        inferenceMs: Math.round(inferenceMs * 10) / 10,
        totalMs: Math.round(totalMs * 10) / 10,
      },
    };
  }

  async function dispose() {
    if (session && typeof session.release === "function") {
      try {
        await session.release();
      } catch (err) {
        // A release failure must not stop the page from closing.
      }
    }
    session = null;
    canvas = null;
    ctx = null;
  }

  return {
    id: NUDENET_PROVIDER,
    displayName: "NudeNet 320n",
    model: NUDENET_MODEL,
    modelVersion: NUDENET_MODEL_VERSION,
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: { input: "image-bytes", output: "detection", regions: true, wholeImage: false },
    labelCount: AI_CONFIG.labelCount,
    load,
    classify,
    dispose,
    isReady: () => Boolean(session),
    isLoading: () => Boolean(loading),
    executionProvider: () => "wasm",
    configuredExecutionProvider: () => "wasm",
    confirmedExecutionProvider: () => (session ? "wasm" : null),
    runtimeInfo: () => ({
      configured: "wasm",
      confirmed: session ? "wasm" : null,
      actual: session ? "wasm" : null,
    }),
  };
}
