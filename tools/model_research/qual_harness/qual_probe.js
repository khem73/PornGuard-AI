// Research-only Owen qualification probe. NOT production code and NOT shipped.
// It runs Owen XS and the frozen v0.14.1 path with the same timing wrapper.
// The only fetch is a chrome-extension local model URL built with
// chrome.runtime.getURL. No remote host is contacted.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import {
  OWEN_MODEL_ID,
  parseOwenOutputs,
  validateNormalisedResult,
} from "./owen_scoring.js";
import {
  classifyBaseline,
  disposeBaseline,
  loadBaselineModel,
  verifyBaselineParity,
} from "./baseline_adapter.js";

ort.env.wasm.numThreads = 1;
ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = chrome.runtime.getURL("vendor/ort/");

const OWEN_FILE = "models/owen-xs.onnx";
const OWEN_SIZE = 224;
const OWEN_LABELS = ["NSFL", "NSFW", "SFW"];

let owenSession = null;
let owenLoading = null;
let owenCanvas = null;
let owenCtx = null;

function round1(value) {
  return Math.round(value * 10) / 10;
}

function heapUsed() {
  return performance.memory && typeof performance.memory.usedJSHeapSize === "number"
    ? performance.memory.usedJSHeapSize
    : null;
}

function heapTotal() {
  return performance.memory && typeof performance.memory.totalJSHeapSize === "number"
    ? performance.memory.totalJSHeapSize
    : null;
}

async function loadOwenSession() {
  if (owenSession) return { session: owenSession, loadMs: 0, fetchMs: 0, createMs: 0 };
  if (!owenLoading) {
    owenLoading = (async () => {
      const started = performance.now();
      const url = chrome.runtime.getURL(OWEN_FILE);
      const res = await fetch(url);
      if (!res.ok) throw new Error(`model HTTP ${res.status}`);
      const bytes = new Uint8Array(await res.arrayBuffer());
      const fetchMs = performance.now() - started;
      const createStarted = performance.now();
      const session = await ort.InferenceSession.create(bytes, {
        executionProviders: ["wasm"],
        graphOptimizationLevel: "all",
      });
      const createMs = performance.now() - createStarted;
      return { session, fetchMs, createMs, loadMs: performance.now() - started };
    })();
  }
  try {
    const loaded = await owenLoading;
    owenSession = loaded.session;
    return loaded;
  } finally {
    owenLoading = null;
  }
}

function ensureOwenCanvas() {
  if (!owenCanvas) {
    owenCanvas = new OffscreenCanvas(OWEN_SIZE, OWEN_SIZE);
    owenCtx = owenCanvas.getContext("2d", { willReadFrequently: true });
  }
}

function preprocessOwen(bitmap) {
  ensureOwenCanvas();
  owenCtx.imageSmoothingEnabled = true;
  owenCtx.imageSmoothingQuality = "low";
  owenCtx.drawImage(bitmap, 0, 0, OWEN_SIZE, OWEN_SIZE);
  const rgba = owenCtx.getImageData(0, 0, OWEN_SIZE, OWEN_SIZE).data;
  const area = OWEN_SIZE * OWEN_SIZE;
  const data = new Float32Array(3 * area);
  for (let i = 0, p = 0; i < area; i += 1, p += 4) {
    data[i] = rgba[p];
    data[area + i] = rgba[p + 1];
    data[2 * area + i] = rgba[p + 2];
  }
  return data;
}

function owenPublicResult(result) {
  return {
    model_id: result.model_id,
    labels: result.labels,
    probabilities: result.probabilities,
    label_scores: result.label_scores,
    risk_scores: result.risk_scores,
    risk_score: result.risk_scores.nsfw,
    risk_score_combined: result.risk_scores.nsfw_or_nsfl,
    top_label: result.top_label,
    top_probability: result.top_probability,
    probability_sum: result.probability_sum,
  };
}

function outputSignature(modelId, output) {
  if (modelId === OWEN_MODEL_ID) {
    return JSON.stringify({
      top_label: output.top_label,
      probabilities: output.probabilities.map((value) => Number(value.toFixed(8))),
    });
  }
  return JSON.stringify({
    verdict: output.verdict,
    explicit_score: output.explicit_score,
    suggestive_score: output.suggestive_score,
    score: output.score,
    label_count: output.label_count,
  });
}

async function classifyOwen(bytes, mime) {
  const totalStart = performance.now();
  const loaded = await loadOwenSession();

  const decodeStart = performance.now();
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime }));
  const decodeMs = performance.now() - decodeStart;

  const preprocessStart = performance.now();
  let data;
  try {
    data = preprocessOwen(bitmap);
  } finally {
    bitmap.close();
  }
  const preprocessMs = performance.now() - preprocessStart;

  const tensor = new ort.Tensor("float32", data, [1, 3, OWEN_SIZE, OWEN_SIZE]);
  const runStart = performance.now();
  const outputs = await loaded.session.run({ image: tensor });
  const inferenceMs = performance.now() - runStart;

  const postStart = performance.now();
  const result = validateNormalisedResult(parseOwenOutputs(outputs));
  const postprocessMs = performance.now() - postStart;
  const output = owenPublicResult(result);

  return {
    model_id: OWEN_MODEL_ID,
    total_ms: round1(performance.now() - totalStart),
    inference_ms: round1(inferenceMs),
    decode_ms: round1(decodeMs),
    preprocess_ms: round1(preprocessMs),
    postprocess_ms: round1(postprocessMs),
    output,
    signature: outputSignature(OWEN_MODEL_ID, output),
    sum: result.probability_sum,
  };
}

async function classifyBytes(modelId, bytes, mime) {
  if (modelId === OWEN_MODEL_ID) return classifyOwen(bytes, mime);
  if (modelId === "v0.14.1") {
    const out = await classifyBaseline(bytes, mime);
    return { ...out, signature: outputSignature("v0.14.1", out.output) };
  }
  throw new Error(`unknown qualification model: ${modelId}`);
}

function b64ToBytes(text) {
  const binary = atob(text);
  const out = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
  return out;
}

function bytesToB64(bytes) {
  let binary = "";
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}

async function loadModel(modelId) {
  if (modelId === OWEN_MODEL_ID) {
    const started = performance.now();
    const loaded = await loadOwenSession();
    return {
      ok: true,
      model_id: OWEN_MODEL_ID,
      loaded_now: true,
      load_ms: round1(loaded.loadMs),
      fetch_ms: round1(loaded.fetchMs),
      session_create_ms: round1(loaded.createMs),
      total_ms: round1(performance.now() - started),
      input_names: Array.from(loaded.session.inputNames),
      output_names: Array.from(loaded.session.outputNames),
    };
  }
  if (modelId === "v0.14.1") return loadBaselineModel();
  throw new Error(`unknown qualification model: ${modelId}`);
}

// Same synthetic picture generator as tools/eval/perf_probe.js.
async function perfJpeg(width, height, seed) {
  const picture = document.createElement("canvas");
  picture.width = width;
  picture.height = height;
  const c = picture.getContext("2d");
  const gradient = c.createLinearGradient(0, 0, width, height);
  gradient.addColorStop(0, seed % 2 ? "#3355aa" : "#aa5533");
  gradient.addColorStop(1, "#f0e0d0");
  c.fillStyle = gradient;
  c.fillRect(0, 0, width, height);
  c.fillStyle = "#203040";
  c.fillRect(width * 0.2, height * 0.2, width * 0.25, height * 0.4);
  c.fillStyle = "#d0b090";
  c.beginPath();
  c.arc(width * 0.7, height * 0.45, Math.min(width, height) * 0.18, 0, Math.PI * 2);
  c.fill();
  const blob = await new Promise((resolve) => picture.toBlob(resolve, "image/jpeg", 0.85));
  return new Uint8Array(await blob.arrayBuffer());
}

window.__qual = {
  ready: false,
  models: ["v0.14.1", OWEN_MODEL_ID],
  not_production: true,
};

window.__perfImage = async (width, height, seed) =>
  bytesToB64(await perfJpeg(width, height, seed));

window.__loadModel = async (modelId) => loadModel(modelId);

window.__classify = async (modelId, imageB64, mime) =>
  classifyBytes(modelId, b64ToBytes(imageB64), mime || "image/jpeg");

window.__warmBench = async (modelId, imageB64, mime, warmup, count) => {
  const bytes = b64ToBytes(imageB64);
  const warmupCount = Math.max(0, Number(warmup) || 0);
  const measuredCount = Math.max(0, Number(count) || 0);
  let errors = 0;
  const errorMessages = [];
  let firstOutput = null;
  let lastOutput = null;
  const warmupErrors = [];
  for (let i = 0; i < warmupCount; i += 1) {
    try {
      await classifyBytes(modelId, bytes, mime || "image/jpeg");
    } catch (error) {
      warmupErrors.push(String(error && error.message ? error.message : error).slice(0, 160));
    }
  }
  const totalMs = [];
  const inferenceMs = [];
  const decodeMs = [];
  const preprocessMs = [];
  const postprocessMs = [];
  const signatures = [];
  for (let i = 0; i < measuredCount; i += 1) {
    try {
      const one = await classifyBytes(modelId, bytes, mime || "image/jpeg");
      totalMs.push(one.total_ms);
      inferenceMs.push(one.inference_ms);
      decodeMs.push(one.decode_ms);
      preprocessMs.push(one.preprocess_ms);
      postprocessMs.push(one.postprocess_ms);
      signatures.push(one.signature);
      if (!firstOutput) firstOutput = one.output;
      lastOutput = one.output;
    } catch (error) {
      errors += 1;
      if (errorMessages.length < 3) {
        errorMessages.push(String(error && error.message ? error.message : error).slice(0, 160));
      }
    }
  }
  return {
    model_id: modelId,
    requested_warmup: warmupCount,
    requested_measured: measuredCount,
    completed: totalMs.length,
    errors,
    error_messages: errorMessages,
    warmup_errors: warmupErrors.length,
    total_ms: totalMs,
    inference_ms: inferenceMs,
    decode_ms: decodeMs,
    preprocess_ms: preprocessMs,
    postprocess_ms: postprocessMs,
    signatures,
    unique_signatures: new Set(signatures).size,
    first_output: firstOutput,
    last_output: lastOutput,
    heap_used: heapUsed(),
  };
};

window.__verifyBaselineParity = async (imageB64, mime) =>
  verifyBaselineParity(b64ToBytes(imageB64), mime || "image/jpeg");

window.__dispose = async (modelId) => {
  if (modelId === OWEN_MODEL_ID) {
    const releaseSupported = Boolean(owenSession && typeof owenSession.release === "function");
    let released = false;
    let error = null;
    if (releaseSupported) {
      try {
        await owenSession.release();
        released = true;
      } catch (err) {
        error = String(err && err.message ? err.message : err).slice(0, 160);
      }
    }
    owenSession = null;
    owenCanvas = null;
    owenCtx = null;
    return {
      model_id: modelId,
      release_supported: releaseSupported,
      released,
      error,
      session_cleared: owenSession === null,
    };
  }
  if (modelId === "v0.14.1") return disposeBaseline();
  throw new Error(`unknown qualification model: ${modelId}`);
};

window.__gcIfAvailable = () => {
  if (typeof window.gc === "function") {
    window.gc();
    return true;
  }
  return false;
};

window.__memoryInfo = () => ({
  heap_used: heapUsed(),
  heap_total: heapTotal(),
  has_gc: typeof window.gc === "function",
});

window.__qual.ready = true;
