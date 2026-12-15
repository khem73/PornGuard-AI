// PornGuard AI offscreen document: the AI engine.
//
// A service worker is stopped after about 30 seconds and does not run
// WebAssembly well, so the model lives here, in a normal page. The worker asks
// one question and gets one answer.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import { INPUT, LABELS, toTensorFromRGBA, classifyTensor } from "./engine.js";

const MODEL_FILE = "models/nudenet-320n.onnx";
const IDLE_CLOSE_MS = 5 * 60 * 1000;
const MAX_QUEUE = 8;

// One thread: threads need a cross-origin isolated page, and that would ask
// every image host for a CORP header.
ort.env.wasm.numThreads = 1;
ort.env.wasm.proxy = false;
ort.env.wasm.wasmPaths = chrome.runtime.getURL("vendor/ort/");

let session = null;
let loading = null;
let unavailable = null; // string reason, once the engine cannot run
let queueLength = 0;
let lastWork = Date.now();

let canvas = null;
let ctx = null;

const chain = { tail: Promise.resolve() };

// --------------------------------------------------------------- model load

async function loadSession() {
  if (session) return session;
  if (loading) return loading;
  loading = (async () => {
    const url = chrome.runtime.getURL(MODEL_FILE);
    const res = await fetch(url);
    if (!res.ok) throw new Error(`model HTTP ${res.status}`);
    const bytes = new Uint8Array(await res.arrayBuffer());
    const created = await ort.InferenceSession.create(bytes, {
      executionProviders: ["wasm"],
      graphOptimizationLevel: "all",
    });
    session = created;
    return session;
  })();
  try {
    return await loading;
  } catch (err) {
    unavailable = String(err && err.message ? err.message : err);
    throw err;
  } finally {
    loading = null;
  }
}

// -------------------------------------------------------------- preprocess

function ensureCanvas() {
  if (!canvas) {
    canvas = new OffscreenCanvas(INPUT, INPUT);
    ctx = canvas.getContext("2d", { willReadFrequently: true });
  }
}

// Chrome sends extension messages as JSON, so the background worker sends the
// image as base64. A real Uint8Array is still accepted, for a direct call.
function base64ToBytes(text) {
  const binary = atob(text);
  const out = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) out[i] = binary.charCodeAt(i);
  return out;
}

function readBytes(message) {
  if (typeof message.bytes64 === "string") return base64ToBytes(message.bytes64);
  if (message.bytes instanceof Uint8Array) return message.bytes;
  if (message.bytes && message.bytes.buffer instanceof ArrayBuffer) {
    return new Uint8Array(message.bytes.buffer);
  }
  throw new Error("no image bytes in the message");
}

async function decode(bytes, mime) {
  const blob = new Blob([bytes], { type: mime || "image/jpeg" });
  const bitmap = await createImageBitmap(blob);
  return bitmap;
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

// ---------------------------------------------------------------- classify

export async function classifyImage(bytes, sensitivity = "medium", mime = "image/jpeg") {
  const started = performance.now();
  const model = await loadSession();

  const bitmap = await decode(bytes, mime);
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

  const verdict = classifyTensor(
    result.data,
    result.dims,
    { width: prepared.width, height: prepared.height, input: INPUT },
    sensitivity
  );

  return { ...verdict, ms: Math.round((performance.now() - started) * 10) / 10 };
}

// --------------------------------------------------------------------- queue

function enqueue(task) {
  if (queueLength >= MAX_QUEUE) return Promise.resolve({ error: "busy" });
  queueLength += 1;
  const run = chain.tail.then(task, task);
  chain.tail = run.then(
    () => undefined,
    () => undefined
  );
  return run.finally(() => {
    queueLength -= 1;
    lastWork = Date.now();
  });
}

// ------------------------------------------------------------------ messages

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || msg.target !== "offscreen") return false;

  if (msg.type === "classifyBytes") {
    if (unavailable) {
      sendResponse({ error: "ai-unavailable", reason: unavailable });
      return false;
    }
    enqueue(() => classifyImage(readBytes(msg), msg.sensitivity, msg.mime))
      .then(sendResponse)
      .catch((err) => {
        sendResponse({ error: "ai-failed", reason: String(err && err.message ? err.message : err) });
      });
    return true;
  }

  if (msg.type === "warmUp") {
    const started = performance.now();
    enqueue(async () => {
      await loadSession();
      return { ready: true, ms: Math.round(performance.now() - started) };
    })
      .then(sendResponse)
      .catch((err) => sendResponse({ error: "ai-unavailable", reason: String(err) }));
    return true;
  }

  if (msg.type === "status") {
    sendResponse({
      ready: Boolean(session),
      loading: Boolean(loading),
      unavailable,
      queue: queueLength,
      labels: LABELS.length,
      threads: ort.env.wasm.numThreads,
    });
    return false;
  }

  if (msg.type === "close") {
    window.close();
    return false;
  }

  return false;
});

// Close this page after 5 quiet minutes so the model does not hold memory.
setInterval(() => {
  if (queueLength === 0 && Date.now() - lastWork > IDLE_CLOSE_MS) {
    window.close();
  }
}, 30 * 1000);
