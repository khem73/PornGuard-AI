// Research-only Edge probe. NOT production code and NOT shipped.
// It loads candidate ONNX models from local extension files, runs inference
// with ONNX Runtime Web (WASM, one thread), and returns timings and scores.
// No remote host is contacted: the only fetch is a chrome-extension:// URL
// built with chrome.runtime.getURL for a file inside this temporary probe.

import * as ort from "./ort/ort.wasm.min.mjs";

ort.env.wasm.numThreads = 1;
ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = chrome.runtime.getURL("ort/");

const MODELS = {
  "owen-xs": {
    file: "models/owen-xs.onnx",
    inputName: "image",
    outputName: "probabilities",
    size: 224,
    quality: "low",
    kind: "owen",
    labels: ["NSFL", "NSFW", "SFW"],
  },
  "marqo-384": {
    file: "models/marqo-384.onnx",
    inputName: "input",
    outputName: "logits",
    size: 384,
    quality: "high",
    kind: "marqo",
    labels: ["nsfw", "safe"],
  },
  "notsosafety-fp32": {
    file: "models/notsosafety-fp32.onnx",
    inputName: "pixels",
    outputName: "probs",
    size: 256,
    quality: "high",
    kind: "notsosafety",
    labels: ["sexual/explicit", "violence/gore", "sexual/suggestive", "medium/photo"],
  },
  "notsosafety-fp16": {
    file: "models/notsosafety-fp16.onnx",
    inputName: "pixels",
    outputName: "probs",
    size: 256,
    quality: "high",
    kind: "notsosafety",
    labels: ["sexual/explicit", "violence/gore", "sexual/suggestive", "medium/photo"],
  },
  "notsosafety-int8": {
    file: "models/notsosafety-int8.onnx",
    inputName: "pixels",
    outputName: "probs",
    size: 256,
    quality: "high",
    kind: "notsosafety",
    labels: ["sexual/explicit", "violence/gore", "sexual/suggestive", "medium/photo"],
  },
};

const sessions = {};
const loading = {};

function getModel(id) {
  if (!Object.hasOwn(MODELS, id)) throw new Error(`unknown research model: ${id}`);
  return MODELS[id];
}

async function loadSession(id) {
  if (sessions[id]) return sessions[id];
  if (!loading[id]) {
    loading[id] = (async () => {
      const model = getModel(id);
      const url = chrome.runtime.getURL(model.file);
      const res = await fetch(url);
      if (!res.ok) throw new Error(`model HTTP ${res.status}`);
      const bytes = new Uint8Array(await res.arrayBuffer());
      const started = performance.now();
      const session = await ort.InferenceSession.create(bytes, {
        executionProviders: ["wasm"],
        graphOptimizationLevel: "all",
      });
      return { session, loadMs: Math.round((performance.now() - started) * 10) / 10 };
    })();
  }
  try {
    const loaded = await loading[id];
    sessions[id] = loaded;
    return loaded;
  } finally {
    loading[id] = null;
  }
}

let canvas = null;
let ctx = null;

function ensureCanvas(size) {
  if (!canvas) {
    canvas = new OffscreenCanvas(size, size);
    ctx = canvas.getContext("2d", { willReadFrequently: true });
  }
  if (canvas.width !== size) {
    canvas.width = size;
    canvas.height = size;
  }
}

function preprocessBitmap(bitmap, model) {
  const size = model.size;
  ensureCanvas(size);
  if (model.kind === "notsosafety") {
    // Letterbox to size: bicubic scale, pad with (128,128,128), centred.
    const scale = size / Math.max(bitmap.width, bitmap.height);
    const nw = Math.max(1, Math.round(bitmap.width * scale));
    const nh = Math.max(1, Math.round(bitmap.height * scale));
    const ox = Math.floor((size - nw) / 2);
    const oy = Math.floor((size - nh) / 2);
    ctx.fillStyle = "rgb(128,128,128)";
    ctx.fillRect(0, 0, size, size);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(bitmap, 0, 0, bitmap.width, bitmap.height, ox, oy, nw, nh);
  } else {
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = model.quality;
    ctx.drawImage(bitmap, 0, 0, size, size);
  }
  const rgba = ctx.getImageData(0, 0, size, size).data;
  const area = size * size;
  const data = new Float32Array(3 * area);
  for (let i = 0, p = 0; i < area; i += 1, p += 4) {
    const r = rgba[p];
    const g = rgba[p + 1];
    const b = rgba[p + 2];
    if (model.kind === "owen") {
      data[i] = r;
      data[area + i] = g;
      data[2 * area + i] = b;
    } else if (model.kind === "notsosafety") {
      data[i] = (r / 255 - 0.5) / 0.5;
      data[area + i] = (g / 255 - 0.5) / 0.5;
      data[2 * area + i] = (b / 255 - 0.5) / 0.5;
    } else {
      data[i] = (r / 255 - 0.5) / 0.5;
      data[area + i] = (g / 255 - 0.5) / 0.5;
      data[2 * area + i] = (b / 255 - 0.5) / 0.5;
    }
  }
  return data;
}

function softmax(values) {
  let max = -Infinity;
  for (const value of values) {
    if (!Number.isFinite(value)) throw new Error("non-finite logit");
    if (value > max) max = value;
  }
  const exp = values.map((value) => Math.exp(value - max));
  const total = exp.reduce((a, b) => a + b, 0);
  if (!Number.isFinite(total) || total <= 0) throw new Error("invalid softmax sum");
  return exp.map((value) => value / total);
}

function outputToProbabilities(model, output) {
  const dims = Array.from(output.dims || []);
  if (dims.length !== 2 || dims[0] !== 1 || dims[1] !== model.labels.length) {
    throw new Error(`unexpected output shape ${JSON.stringify(dims)}`);
  }
  const values = [];
  for (let i = 0; i < dims[1]; i += 1) values.push(Number(output.data[i]));
  let probs;
  if (model.kind === "owen") {
    let total = 0;
    for (const value of values) {
      if (!Number.isFinite(value) || value < -1e-4 || value > 1 + 1e-4) {
        throw new Error("invalid probability output");
      }
      total += value;
    }
    if (Math.abs(total - 1) > 1e-3) throw new Error(`probability sum invalid: ${total}`);
    const clipped = values.map((value) => Math.min(1, Math.max(0, value)));
    const norm = clipped.reduce((a, b) => a + b, 0);
    probs = clipped.map((value) => value / norm);
  } else if (model.kind === "notsosafety") {
    for (const value of values) {
      if (!Number.isFinite(value) || value < 0 || value > 1) {
        throw new Error("invalid probability output");
      }
    }
    probs = values.slice();
  } else {
    probs = softmax(values);
  }
  const scores = {};
  for (let i = 0; i < model.labels.length; i += 1) scores[model.labels[i]] = probs[i];
  return { dims, probabilities: probs, scores };
}

function topLabel(labels, probabilities) {
  let best = 0;
  for (let i = 1; i < probabilities.length; i += 1) {
    if (probabilities[i] > probabilities[best]) best = i;
  }
  return labels[best];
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

function heapUsed() {
  return performance.memory && typeof performance.memory.usedJSHeapSize === "number"
    ? performance.memory.usedJSHeapSize
    : null;
}

async function classifyBytes(id, bytes, mime) {
  const model = getModel(id);
  const started = performance.now();
  const wasLoaded = Boolean(sessions[id]);
  const loaded = await loadSession(id);
  const bitmap = await createImageBitmap(new Blob([bytes], { type: mime || "image/jpeg" }));
  let data;
  try {
    data = preprocessBitmap(bitmap, model);
  } finally {
    bitmap.close();
  }
  const tensor = new ort.Tensor("float32", data, [1, 3, model.size, model.size]);
  const runStarted = performance.now();
  const outputs = await loaded.session.run({ [model.inputName]: tensor });
  const inferenceMs = performance.now() - runStarted;
  const output = outputs[model.outputName];
  if (!output) throw new Error(`missing output ${model.outputName}`);
  const parsed = outputToProbabilities(model, output);
  const riskLabel = model.kind === "owen" ? "NSFW" : (model.kind === "notsosafety" ? model.labels[0] : "nsfw");
  const total = Math.round((performance.now() - started) * 10) / 10;
  const result = {
    ms: total,
    inference_ms: Math.round(inferenceMs * 10) / 10,
    model_load_ms: wasLoaded ? 0 : loaded.loadMs,
    loaded_now: !wasLoaded,
    dims: parsed.dims,
    labels: model.labels,
    probabilities: parsed.probabilities,
    scores: parsed.scores,
    risk_score: parsed.scores[riskLabel],
    sum: parsed.probabilities.reduce((a, b) => a + b, 0),
  };
  if (model.kind === "owen") {
    result.risk_score_combined = parsed.scores.NSFW + parsed.scores.NSFL;
  }
  return result;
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

window.__research = { ready: false, models: Object.keys(MODELS), not_production: true };

window.__perfImage = async (width, height, seed) =>
  bytesToB64(await perfJpeg(width, height, seed));

window.__loadModel = async (id) => {
  const started = performance.now();
  const wasLoaded = Boolean(sessions[id]);
  const loaded = await loadSession(id);
  return {
    ok: true,
    loaded_now: !wasLoaded,
    load_ms: loaded.loadMs,
    total_ms: Math.round((performance.now() - started) * 10) / 10,
    input_names: Array.from(loaded.session.inputNames),
    output_names: Array.from(loaded.session.outputNames),
  };
};

window.__classifyB64 = async (id, imageB64, mime) =>
  classifyBytes(id, b64ToBytes(imageB64), mime || "image/jpeg");

window.__batch = async (id, imageB64, mime, count) => {
  const bytes = b64ToBytes(imageB64);
  const first = await classifyBytes(id, bytes, mime || "image/jpeg");
  const firstLabel = topLabel(first.labels, first.probabilities);
  const heapBefore = heapUsed();
  const times = [];
  let errors = 0;
  let flips = 0;
  const started = performance.now();
  for (let i = 0; i < count; i += 1) {
    try {
      const one = await classifyBytes(id, bytes, mime || "image/jpeg");
      times.push(one.ms);
      if (topLabel(one.labels, one.probabilities) !== firstLabel) flips += 1;
    } catch (error) {
      errors += 1;
    }
  }
  const elapsed = performance.now() - started;
  const heapAfter = heapUsed();
  return {
    count,
    elapsed_ms: Math.round(elapsed * 10) / 10,
    times,
    errors,
    flips,
    first_label: firstLabel,
    heap_before: heapBefore,
    heap_after: heapAfter,
  };
};

window.__research.ready = true;
