// Experimental OwenElliott image-safety classifier provider.
// Research use only. No weights are bundled. The label order, preprocessing
// and output interpretation follow the pinned ONNX contract in engine_owen_xs.js.

import { AI_CONFIG } from "./ai_config_owen_xs.js";
import {
  INPUT,
  OWEN_MODEL,
  OWEN_MODEL_VERSION,
  OWEN_PROVIDER,
  LABELS,
  OWEN_INPUT_NAME,
  classifyProbabilities,
  evidenceFromProbabilities,
  toTensorFromRGBA,
} from "./engine_owen_xs.js";
import { EVIDENCE_SCHEMA, validateEvidence } from "./evidence.js";

// Default ONNX Runtime module; can be overridden via createProvider({ ort }).
let defaultOrt = null;
async function loadDefaultOrt() {
  if (defaultOrt) return defaultOrt;
  defaultOrt = await import("./vendor/ort/ort.wasm.min.mjs");
  return defaultOrt;
}

function resolveDep(deps, key, fallback) {
  if (deps && Object.prototype.hasOwnProperty.call(deps, key) && deps[key] !== undefined) {
    return deps[key];
  }
  return fallback;
}

export function createProvider(options = {}) {
  const deps = options && typeof options === "object" && !Array.isArray(options) ? options : {};

  let session = deps.session !== undefined ? deps.session : null;
  let loading = null;
  let canvas = null;
  let ctx = null;
  let ortModule = deps.ort !== undefined ? deps.ort : null;
  let disposed = false;

  const chromeObj = resolveDep(deps, "chrome", (typeof globalThis !== "undefined" ? globalThis.chrome : undefined));
  const fetchFn = resolveDep(deps, "fetch", (typeof globalThis !== "undefined" ? globalThis.fetch : undefined));
  const createImageBitmapFn = resolveDep(deps, "createImageBitmap", (typeof globalThis !== "undefined" ? globalThis.createImageBitmap : undefined));
  const OffscreenCanvasCtor = resolveDep(deps, "OffscreenCanvas", (typeof globalThis !== "undefined" ? globalThis.OffscreenCanvas : undefined));
  const performanceObj = resolveDep(deps, "performance", (typeof globalThis !== "undefined" ? globalThis.performance : undefined));
  const modelUrlOverride = resolveDep(deps, "modelUrl", undefined);
  const modelBytesOverride = resolveDep(deps, "modelBytes", undefined);
  const sessionFactory = resolveDep(deps, "createSession", undefined);

  async function getOrt() {
    if (ortModule) return ortModule;
    ortModule = await loadDefaultOrt();
    return ortModule;
  }

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      disposed = false;
      const ort = await getOrt();
      if (chromeObj && chromeObj.runtime && typeof chromeObj.runtime.getURL === "function") {
        try {
          ort.env.wasm.numThreads = 1;
          ort.env.wasm.proxy = false;
          ort.env.wasm.wasmPaths = chromeObj.runtime.getURL(AI_CONFIG.runtimeDir);
        } catch (err) {
          // Ignore env configuration errors in test environments.
        }
      }

      if (deps.session !== undefined) {
        session = deps.session;
        return session;
      }
      if (modelBytesOverride) {
        const bytes = modelBytesOverride instanceof Uint8Array ? modelBytesOverride : new Uint8Array(modelBytesOverride);
        if (sessionFactory) {
          session = await sessionFactory(bytes, { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
        } else {
          session = await ort.InferenceSession.create(bytes, { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
        }
        return session;
      }

      const url = modelUrlOverride || (chromeObj && chromeObj.runtime && typeof chromeObj.runtime.getURL === "function"
        ? chromeObj.runtime.getURL(AI_CONFIG.modelFile)
        : AI_CONFIG.modelFile);
      const res = await fetchFn(url);
      if (!res || !res.ok) throw new Error(`model HTTP ${res && res.status}`);
      const bytes = new Uint8Array(await res.arrayBuffer());
      if (sessionFactory) {
        session = await sessionFactory(bytes, { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
      } else {
        session = await ort.InferenceSession.create(bytes, { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
      }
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
      if (!OffscreenCanvasCtor) throw new Error("offscreen-canvas-unavailable");
      canvas = new OffscreenCanvasCtor(INPUT, INPUT);
      ctx = canvas.getContext("2d", { willReadFrequently: true });
    }
  }

  function preprocess(bitmap) {
    ensureCanvas();
    const width = bitmap.width;
    const height = bitmap.height;

    // Documented contract: bilinear resize to 224x224 (stretch, no letterboxing).
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, INPUT, INPUT);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "medium";
    ctx.drawImage(bitmap, 0, 0, INPUT, INPUT);

    const image = ctx.getImageData(0, 0, INPUT, INPUT);
    return {
      data: toTensorFromRGBA(image.data, INPUT, INPUT),
      width,
      height,
    };
  }

  function readBytes(message) {
    if (typeof message.bytes64 === "string") {
      const binary = atob(message.bytes64);
      const out = new Uint8Array(binary.length);
      for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
      return out;
    }
    if (message.bytes instanceof Uint8Array) return message.bytes;
    if (Array.isArray(message.bytes)) return new Uint8Array(message.bytes);
    throw new Error("no image bytes in the message");
  }

  async function classify(message) {
    if (disposed) throw new Error("disposed");
    const started = (performanceObj && typeof performanceObj.now === "function") ? performanceObj.now() : Date.now();
    const model = await load();

    const bytes = readBytes(message);
    const blob = new Blob([bytes], { type: (message && message.mime) || "image/jpeg" });
    const bitmap = await createImageBitmapFn(blob);
    let prepared;
    try {
      prepared = preprocess(bitmap);
    } finally {
      if (bitmap && typeof bitmap.close === "function") bitmap.close();
    }

    // Validate expected input name.
    const inputName = (model && Array.isArray(model.inputNames) && model.inputNames[0]) || null;
    if (inputName !== OWEN_INPUT_NAME) {
      throw new Error(`unexpected-input-name:${inputName}`);
    }

    const tensor = new (await getOrt()).Tensor("float32", prepared.data, [1, 3, INPUT, INPUT]);

    const outputs = await model.run({ [inputName]: tensor });
    const outputName = (model && Array.isArray(model.outputNames) && model.outputNames[0]) || null;
    if (!outputName || !Object.prototype.hasOwnProperty.call(outputs, outputName)) {
      throw new Error("missing-output");
    }
    const result = outputs[outputName];

    // Validate output tensor dimensions and element count. Reject unexpected outputs.
    const dims = result && result.dims !== undefined ? Array.from(result.dims) : null;
    if (dims !== null) {
      if (dims.length !== 2 || dims[0] !== 1 || dims[1] !== LABELS.length) {
        throw new Error(`unexpected-output-shape:${JSON.stringify(dims)}`);
      }
    }
    const data = result && result.data;
    if (!data || typeof data.length !== "number" || data.length !== LABELS.length) {
      throw new Error(`unexpected-output-length:${data ? data.length : "none"}`);
    }

    // Output is already softmax (baked into graph). Do not re-apply.
    const values = Array.from(data);
    for (const value of values) {
      if (typeof value !== "number" || !Number.isFinite(value)) throw new Error("invalid-output");
      if (value < -1e-4 || value > 1 + 1e-4) throw new Error("invalid-output");
    }
    const clipped = values.map((v) => Math.min(1, Math.max(0, v)));
    const total = clipped.reduce((a, b) => a + b, 0);
    if (!Number.isFinite(total) || total <= 0 || Math.abs(total - 1) > 1e-3) {
      throw new Error("invalid-output-sum");
    }
    const probabilities = clipped.map((v) => v / total);

    const verdict = classifyProbabilities(probabilities, (message && message.sensitivity) || "medium");
    // classifyProbabilities returns an error because no approved mapping exists.
    // We still build unknown evidence preserving the class probabilities.
    const evidence = evidenceFromProbabilities(probabilities, {
      sensitivity: (message && message.sensitivity) || "medium",
    });
    const invalid = validateEvidence(evidence, { knownProviders: [OWEN_PROVIDER] });
    if (invalid) throw new Error(`invalid-evidence:${invalid}`);
    if (evidence.status !== "ok" && evidence.status !== "unknown" && evidence.status !== "unsupported") {
      throw new Error(`evidence-${evidence.status}:${evidence.error || "no-verdict"}`);
    }

    const now = (performanceObj && typeof performanceObj.now === "function") ? performanceObj.now() : Date.now();
    return {
      verdict: "unknown",
      score: 0,
      explicit_score: 0,
      suggestive_score: 0,
      sensitivity: (message && message.sensitivity) || "medium",
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      evidence,
      ms: Math.round((now - started) * 10) / 10,
      error: evidence.status === "unknown" ? (evidence.error || "policy-not-approved") : undefined,
    };
  }

  async function dispose() {
    disposed = true;
    if (session && typeof session.release === "function") {
      try {
        await session.release();
      } catch (err) {
        // Ignore release errors.
      }
    }
    session = null;
    canvas = null;
    ctx = null;
    loading = null;
  }

  return {
    id: OWEN_PROVIDER,
    displayName: "Owen image safety XS (experimental)",
    model: OWEN_MODEL,
    modelVersion: OWEN_MODEL_VERSION,
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: { input: "image-bytes", output: "classification", regions: false, wholeImage: true },
    labelCount: AI_CONFIG.labelCount,
    load,
    classify,
    dispose,
    isReady: () => Boolean(session) && !disposed,
    isLoading: () => Boolean(loading),
  };
}