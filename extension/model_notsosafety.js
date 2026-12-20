// NotSoSafety vision Nano experimental provider.
// Real ONNX inference using the verified v5.1 contract. Not production.
// Labels and thresholds come from onnx/notsosafety-vision-nano.json.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import { AI_CONFIG } from "./ai_config.js";
import { EVIDENCE_SCHEMA, validateEvidence } from "./evidence.js";
import { normalizeMultilabel } from "./classification_contract_v2.js";

const PROVIDER_ID = "notsosafety-nano-experimental";
const MODEL = "notsosafety-nano";
const MODEL_VERSION = "v5.1";
const INPUT_SIZE = 256;
const LABELS = [
  "vision/sexual/explicit",
  "vision/violence/gore",
  "vision/sexual/suggestive",
  "vision/medium/photo",
];

// Verified thresholds at 1% FPR (metadata). Used only for documentation;
// policy mapping stays in the adapter and is experimental.
const THRESHOLDS = {
  "vision/sexual/explicit": 0.9389947652816772,
  "vision/violence/gore": 0.8652719855308533,
  "vision/sexual/suggestive": 0.9313977360725403,
  "vision/medium/photo": 0.3620031774044037,
};

export const NOTSOSAFETY_PROVIDER = PROVIDER_ID;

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

export function createProvider() {
  let session = null;
  let loading = null;
  let canvas = null;
  let ctx = null;

  ort.env.wasm.numThreads = 1;
  ort.env.wasm.proxy = false;
  ort.env.wasm.wasmPaths = chrome.runtime.getURL(AI_CONFIG.runtimeDir || "vendor/ort/");

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      let bytes = null;
      // Try locally stored model first (IndexedDB).
      try {
        const { loadModelBytes } = await import("./local_model_loader.js");
        const rec = await loadModelBytes();
        if (rec && rec.bytes) bytes = new Uint8Array(rec.bytes);
      } catch (e) {
        // fall through
      }
      if (!bytes) {
        const url = chrome.runtime.getURL(AI_CONFIG.modelFile);
        const res = await fetch(url);
        if (!res.ok) throw new Error(`model HTTP ${res.status}`);
        bytes = new Uint8Array(await res.arrayBuffer());
      }
      // Optional SHA verification if stored in chrome.storage.local.
      try {
        const stored = await chrome.storage.local.get("notsosafetyModelSha256");
        const expected = stored && stored.notsosafetyModelSha256;
        if (expected && typeof crypto !== "undefined" && crypto.subtle) {
          const digest = await crypto.subtle.digest("SHA-256", bytes);
          const hex = Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
          if (hex !== String(expected).toLowerCase()) {
            throw new Error("model-sha-mismatch");
          }
        }
      } catch (err) {
        if (String(err && err.message).includes("model-sha-mismatch")) throw err;
      }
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
      canvas = new OffscreenCanvas(INPUT_SIZE, INPUT_SIZE);
      ctx = canvas.getContext("2d", { willReadFrequently: true });
    }
  }

  // Letterbox to 256x256, pad (128,128,128), bicubic.
  function preprocess(bitmap) {
    ensureCanvas();
    const width = bitmap.width;
    const height = bitmap.height;
    const scale = INPUT_SIZE / Math.max(width, height);
    const nw = Math.max(1, Math.round(width * scale));
    const nh = Math.max(1, Math.round(height * scale));
    const ox = Math.floor((INPUT_SIZE - nw) / 2);
    const oy = Math.floor((INPUT_SIZE - nh) / 2);

    ctx.fillStyle = "rgb(128,128,128)";
    ctx.fillRect(0, 0, INPUT_SIZE, INPUT_SIZE);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(bitmap, ox, oy, nw, nh);

    const image = ctx.getImageData(0, 0, INPUT_SIZE, INPUT_SIZE);
    const data = new Float32Array(3 * INPUT_SIZE * INPUT_SIZE);
    // NCHW, RGB, normalize (byte/255 -0.5)/0.5
    for (let i = 0; i < INPUT_SIZE * INPUT_SIZE; i += 1) {
      const r = image.data[i * 4];
      const g = image.data[i * 4 + 1];
      const b = image.data[i * 4 + 2];
      data[i] = (r / 255 - 0.5) / 0.5;
      data[INPUT_SIZE * INPUT_SIZE + i] = (g / 255 - 0.5) / 0.5;
      data[2 * INPUT_SIZE * INPUT_SIZE + i] = (b / 255 - 0.5) / 0.5;
    }
    return { data, width, height };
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
    const tensor = new ort.Tensor("float32", prepared.data, [1, 3, INPUT_SIZE, INPUT_SIZE]);
    const outputs = await model.run({ [inputName]: tensor });
    const result = outputs[model.outputNames[0]];
    const scores = Array.from(result.data).slice(0, LABELS.length);

    // Preserve independent scores; no softmax/sigmoid added (model already sigmoid).
    const evidence = normalizeMultilabel(
      {
        scores,
        labels: LABELS,
        classes: LABELS.map((l, i) => ({ label: l, score: scores[i] })),
      },
      {
        provider: PROVIDER_ID,
        model: MODEL,
        modelVersion: MODEL_VERSION,
        inputDims: [INPUT_SIZE, INPUT_SIZE],
        expectedLabels: LABELS,
        approvedMapping: null, // experimental: no approved mapping yet
      }
    );

    const invalid = validateEvidence(evidence, { knownProviders: [PROVIDER_ID] });
    if (invalid) throw new Error(`invalid-evidence:${invalid}`);

    return {
      provider: PROVIDER_ID,
      model: MODEL,
      modelVersion: MODEL_VERSION,
      scores,
      labels: LABELS,
      evidence,
      ms: Math.round((performance.now() - started) * 10) / 10,
    };
  }

  async function dispose() {
    if (session && typeof session.release === "function") {
      try { await session.release(); } catch (err) { /* ignore */ }
    }
    session = null;
    canvas = null;
    ctx = null;
  }

  return {
    id: PROVIDER_ID,
    displayName: "NotSoSafety Nano (experimental)",
    model: MODEL,
    modelVersion: MODEL_VERSION,
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: { input: "image-bytes", output: "multilabel", regions: false, wholeImage: true },
    labelCount: LABELS.length,
    load,
    classify,
    dispose,
    isReady: () => Boolean(session),
    isLoading: () => Boolean(loading),
  };
}
