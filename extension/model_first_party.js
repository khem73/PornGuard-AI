// First-party ONNX provider. Registered for private integration testing only.
// No verdict is emitted until an evaluated artifact and policy mapping are approved.
import { EVIDENCE_SCHEMA, makeEvidence, validateEvidence } from "./evidence.js";
import { sha256Hex } from "./local_model_loader.js";
import {
  FIRST_PARTY_MODEL_ID, FIRST_PARTY_PROVIDER_ID, FIRST_PARTY_MODEL_VERSION,
  FIRST_PARTY_MODEL_FILE, FIRST_PARTY_RUNTIME_DIR, FIRST_PARTY_EXPECTED_SHA256,
  FIRST_PARTY_EXPECTED_SIZE, FIRST_PARTY_INPUT_SIZE, FIRST_PARTY_LABELS,
  FIRST_PARTY_ARTIFACT_STATUS,
} from "./first_party_model_manifest.js";

function readBytes(message) {
  if (typeof message?.bytes64 === "string") {
    const binary = atob(message.bytes64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }
  if (message?.bytes instanceof Uint8Array) return message.bytes;
  if (Array.isArray(message?.bytes)) return new Uint8Array(message.bytes);
  throw new Error("no-image-bytes");
}

export function createProvider(deps = {}) {
  let ort = deps.ort || null;
  const chromeApi = deps.chrome || globalThis.chrome;
  const fetchFn = deps.fetch || globalThis.fetch;
  const Canvas = deps.OffscreenCanvas || globalThis.OffscreenCanvas;
  const bitmapFactory = deps.createImageBitmap || globalThis.createImageBitmap;
  let session = deps.session || null;
  let loading = null;
  let canvas = null;
  let ctx = null;
  let disposed = false;
  // Test seams allow lifecycle races to be exercised without shipping a model.
  const artifactStatus = deps.artifactStatus ?? FIRST_PARTY_ARTIFACT_STATUS;
  const expectedSha256 = deps.expectedSha256 ?? FIRST_PARTY_EXPECTED_SHA256;
  const expectedSize = deps.expectedSize ?? FIRST_PARTY_EXPECTED_SIZE;
  const modelFile = deps.modelFile ?? FIRST_PARTY_MODEL_FILE;
  const runtimeDir = deps.runtimeDir ?? FIRST_PARTY_RUNTIME_DIR;

  async function load() {
    if (disposed) throw new Error("provider-disposed");
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      if (artifactStatus !== "evaluated" ||
          !/^[a-f0-9]{64}$/i.test(expectedSha256) ||
          !Number.isInteger(expectedSize) || expectedSize <= 0) {
        throw new Error("first-party-artifact-not-evaluated-or-pinned");
      }
      // Do not load the heavy ONNX runtime for an untrained/unpinned
      // artifact. In particular, the research adapter must fail closed
      // before touching WASM or its runtime assets.
      if (!ort) {
        try {
          ort = await import("./vendor/ort/ort.wasm.min.mjs");
        } catch (err) {
          throw new Error("onnx-runtime-unavailable");
        }
      }
      if (disposed) throw new Error("provider-disposed");
      if (!ort?.InferenceSession?.create || !ort?.Tensor) throw new Error("onnx-runtime-unavailable");
      if (!chromeApi?.runtime?.getURL || typeof fetchFn !== "function") throw new Error("extension-model-fetch-unavailable");
      ort.env.wasm.numThreads = 1;
      ort.env.wasm.proxy = false;
      ort.env.wasm.wasmPaths = chromeApi.runtime.getURL(runtimeDir);
      const response = await fetchFn(chromeApi.runtime.getURL(modelFile));
      if (!response?.ok) throw new Error(`first-party-model-http-${response?.status ?? "error"}`);
      const bytes = new Uint8Array(await response.arrayBuffer());
      if (disposed) throw new Error("provider-disposed");
      if (bytes.byteLength !== expectedSize) throw new Error("first-party-model-size-mismatch");
      if ((await sha256Hex(bytes)).toLowerCase() !== expectedSha256.toLowerCase()) {
        throw new Error("first-party-model-sha-mismatch");
      }
      const created = await ort.InferenceSession.create(bytes, {
        executionProviders: ["wasm"], graphOptimizationLevel: "all",
      });
      if (disposed) {
        try { await created.release?.(); } catch (err) { /* release best-effort during disposal */ }
        throw new Error("provider-disposed");
      }
      if (created.inputNames?.length !== 1 || created.inputNames[0] !== "pixels" ||
          created.outputNames?.length !== 1 || created.outputNames[0] !== "probabilities") {
        await created.release?.();
        throw new Error("first-party-model-contract-mismatch");
      }
      session = created;
      return session;
    })();
    try { return await loading; } finally { loading = null; }
  }

  function prepare(bitmap) {
    if (!Canvas) throw new Error("offscreen-canvas-unavailable");
    if (!canvas) {
      canvas = new Canvas(FIRST_PARTY_INPUT_SIZE, FIRST_PARTY_INPUT_SIZE);
      ctx = canvas.getContext("2d", { willReadFrequently: true });
      if (!ctx) throw new Error("canvas-context-unavailable");
    }
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(bitmap, 0, 0, FIRST_PARTY_INPUT_SIZE, FIRST_PARTY_INPUT_SIZE);
    const rgba = ctx.getImageData(0, 0, FIRST_PARTY_INPUT_SIZE, FIRST_PARTY_INPUT_SIZE).data;
    const plane = FIRST_PARTY_INPUT_SIZE * FIRST_PARTY_INPUT_SIZE;
    const data = new Float32Array(3 * plane);
    for (let i = 0; i < plane; i += 1) {
      data[i] = rgba[i * 4] / 255;
      data[plane + i] = rgba[i * 4 + 1] / 255;
      data[2 * plane + i] = rgba[i * 4 + 2] / 255;
    }
    return data;
  }

  async function classify(message) {
    if (disposed) throw new Error("provider-disposed");
    if (typeof bitmapFactory !== "function") throw new Error("image-decoder-unavailable");
    const started = performance.now();
    const active = await load();
    const bytes = readBytes(message);
    const bitmap = await bitmapFactory(new Blob([bytes], { type: message?.mime || "image/jpeg" }));
    if (disposed) {
      bitmap.close?.();
      throw new Error("provider-disposed");
    }
    let pixels;
    const prepStart = performance.now();
    try {
      const width = bitmap.width;
      const height = bitmap.height;
      const pixelCount = width * height;
      if (!Number.isSafeInteger(width) || !Number.isSafeInteger(height) ||
          width <= 0 || height <= 0 || !Number.isSafeInteger(pixelCount) ||
          pixelCount > 16 * 1024 * 1024) {
        throw new Error("invalid-or-oversized-image");
      }
      pixels = prepare(bitmap);
    } finally { bitmap.close?.(); }
    const preprocessingMs = performance.now() - prepStart;
    const tensor = new ort.Tensor("float32", pixels, [1, 3, FIRST_PARTY_INPUT_SIZE, FIRST_PARTY_INPUT_SIZE]);
    const inferenceStart = performance.now();
    let outputs;
    try {
      if (disposed) throw new Error("provider-disposed");
      outputs = await active.run({ pixels: tensor });
      if (disposed) throw new Error("provider-disposed");
    } finally { tensor.dispose?.(); }
    const inferenceMs = performance.now() - inferenceStart;
    const output = outputs?.probabilities;
    if (!output || output.dims?.length !== 2 || output.dims[0] !== 1 ||
        output.dims[1] !== FIRST_PARTY_LABELS.length || output.data?.length !== 2) {
      throw new Error("first-party-model-output-shape-mismatch");
    }
    const scores = Array.from(output.data);
    if (!scores.every(v => Number.isFinite(v) && v >= 0 && v <= 1) ||
        Math.abs(scores.reduce((a,b)=>a+b,0)-1) > 0.001) {
      throw new Error("first-party-model-output-invalid");
    }
    // No approved calibration/threshold mapping exists yet. Preserve raw scores
    // as class evidence but return UNKNOWN, never a fabricated safe/blocked verdict.
    const evidence = makeEvidence({
      provider: FIRST_PARTY_PROVIDER_ID, model: FIRST_PARTY_MODEL_ID,
      modelVersion: FIRST_PARTY_MODEL_VERSION, status: "unknown",
      type: "classification", category: null, explicitScore: null, suggestiveScore: null,
      score: null, classes: FIRST_PARTY_LABELS.map((label, i) => ({ label, score: scores[i] })),
      inputDims: [FIRST_PARTY_INPUT_SIZE, FIRST_PARTY_INPUT_SIZE],
      error: "policy-not-approved",
      provenance: { artifactStatus, policyMapping: "not-approved" },
    });
    const invalid = validateEvidence(evidence, { knownProviders: [FIRST_PARTY_PROVIDER_ID] });
    if (invalid) throw new Error(`invalid-first-party-evidence:${invalid}`);
    return {
      provider: FIRST_PARTY_PROVIDER_ID, model: FIRST_PARTY_MODEL_ID,
      modelVersion: FIRST_PARTY_MODEL_VERSION, labels: FIRST_PARTY_LABELS,
      scores, evidence, ms: performance.now() - started,
      executionProvider: "wasm",
      timings: { preprocessingMs, inferenceMs },
    };
  }

  async function dispose() {
    disposed = true;
    const active = session;
    session = null; canvas = null; ctx = null;
    if (active?.release) await active.release();
  }

  return {
    id: FIRST_PARTY_PROVIDER_ID, displayName: "PornGuard First-party CNN (research)",
    model: FIRST_PARTY_MODEL_ID, modelVersion: FIRST_PARTY_MODEL_VERSION,
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: { input: "image-bytes", output: "classification", regions: false, wholeImage: true },
    load, classify, dispose, isReady: () => Boolean(session),
    isLoading: () => Boolean(loading), executionProvider: () => "wasm",
    configuredExecutionProvider: () => "wasm", confirmedExecutionProvider: () => session ? "wasm" : null,
  };
}
