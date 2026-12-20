// Experimental OwenElliott image-safety classifier provider.
// Research use only. No weights are bundled. The label order, preprocessing
// and output interpretation must be checked against real model metadata.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import { AI_CONFIG } from "./ai_config_owen_xs.js";
import {
  INPUT,
  OWEN_MODEL,
  OWEN_MODEL_VERSION,
  OWEN_PROVIDER,
  classifyProbabilities,
  evidenceFromProbabilities,
  toTensorFromRGBA,
} from "./engine_owen_xs.js";
import { EVIDENCE_SCHEMA, validateEvidence } from "./evidence.js";

ort.env.wasm.numThreads = 1;
ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = chrome.runtime.getURL(AI_CONFIG.runtimeDir);

function readBytes(message) {
  if (typeof message.bytes64 === "string") {
    const binary = atob(message.bytes64);
    const out = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
    return out;
  }
  if (message.bytes instanceof Uint8Array) return message.bytes;
  throw new Error("no image bytes in the message");
}

export function softmax(values) {
  const max = Math.max(...values);
  const exps = values.map((value) => Math.exp(value - max));
  const sum = exps.reduce((total, value) => total + value, 0);
  if (!Number.isFinite(sum) || sum <= 0) return values.map(() => 0);
  return exps.map((value) => value / sum);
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
    try {
      prepared = preprocess(bitmap);
    } finally {
      bitmap.close();
    }

    const inputName = model.inputNames[0];
    const tensor = new ort.Tensor("float32", prepared.data, [1, 3, INPUT, INPUT]);
    const outputs = await model.run({ [inputName]: tensor });
    const result = outputs[model.outputNames[0]];
    const values = Array.from(result.data);
    const flat = values.length > 3 ? values.slice(0, 3) : values;
    const probabilities = softmax(flat);

    const verdict = classifyProbabilities(probabilities, message.sensitivity);
    if (verdict.error) throw new Error(verdict.error);

    const evidence = evidenceFromProbabilities(probabilities, {
      sensitivity: message.sensitivity,
    });
    const invalid = validateEvidence(evidence, { knownProviders: [OWEN_PROVIDER] });
    if (invalid) throw new Error(`invalid-evidence:${invalid}`);
    if (evidence.status !== "ok") {
      throw new Error(`evidence-${evidence.status}:${evidence.error || "no-verdict"}`);
    }

    return {
      ...verdict,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      evidence,
      ms: Math.round((performance.now() - started) * 10) / 10,
    };
  }

  async function dispose() {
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
  }

  return {
    id: OWEN_PROVIDER,
    displayName: "Owen image safety XS (experimental)",
    model: OWEN_MODEL,
    modelVersion: OWEN_MODEL_VERSION,
    evidenceSchema: "pornguard-evidence/1",
    capabilities: { input: "image-bytes", output: "classification", regions: false, wholeImage: true },
    labelCount: AI_CONFIG.labelCount,
    load,
    classify,
    dispose,
    isReady: () => Boolean(session),
    isLoading: () => Boolean(loading),
  };
}