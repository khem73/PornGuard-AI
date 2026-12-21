// NotSoSafety vision Nano provider (v0.10-preview).
// Real ONNX inference. Labels and thresholds come from the official
// onnx/notsosafety-vision-nano.json metadata.

import * as ort from "./vendor/ort/ort.wasm.min.mjs";
import { AI_CONFIG } from "./ai_config.js";
import { EVIDENCE_SCHEMA, validateEvidence } from "./evidence.js";
import { normalizeMultilabel } from "./classification_contract_v2.js";
import { sha256Hex } from "./local_model_loader.js";
import {
  NOTSOSAFETY_EXPECTED_SHA256,
  NOTSOSAFETY_EXPECTED_SIZE,
  NOTSOSAFETY_REVISION,
  NOTSOSAFETY_VERSION,
  NOTSOSAFETY_LABELS,
  NOTSOSAFETY_PROVIDER_ID,
} from "./notsosafety_manifest.js";
import {
  NOTSOSAFETY_PROVIDER_ID as POLICY_PROVIDER_ID,
  NOTSOSAFETY_POLICY_MAPPING_VERSION,
  createApprovedMapping,
  notsosafetyPhotoScoreFromEvidence,
} from "./notsosafety_policy.js";

const PROVIDER_ID = NOTSOSAFETY_PROVIDER_ID;
const MODEL = "notsosafety-nano";
const MODEL_VERSION = NOTSOSAFETY_VERSION;
const INPUT_SIZE = 256;
const LABELS = NOTSOSAFETY_LABELS;

export const NOTSOSAFETY_PROVIDER = PROVIDER_ID;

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

export function createProvider() {
  let session = null;
  let loading = null;
  let canvas = null;
  let ctx = null;
  const executionProvider = "wasm";
  let confirmedExecutionProviderValue = null;

  async function configureOrt() {
    ort.env.wasm.numThreads = 1;
    ort.env.wasm.proxy = false;
    if (typeof chrome !== "undefined" && chrome.runtime && typeof chrome.runtime.getURL === "function") {
      ort.env.wasm.wasmPaths = chrome.runtime.getURL(AI_CONFIG.runtimeDir || "vendor/ort/");
    }
  }

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      let created = null;
      try {
        await configureOrt();
        const url = chrome.runtime.getURL(AI_CONFIG.modelFile);
        const res = await fetch(url);
        if (!res.ok) throw new Error(`model HTTP ${res.status}`);
        const bytes = new Uint8Array(await res.arrayBuffer());
        const actual = await sha256Hex(bytes);
        if (actual.toLowerCase() !== String(NOTSOSAFETY_EXPECTED_SHA256).toLowerCase()) {
          throw new Error("model-sha-mismatch");
        }
        if (bytes.length !== NOTSOSAFETY_EXPECTED_SIZE) {
          throw new Error("model-size-mismatch");
        }

        created = await ort.InferenceSession.create(bytes, {
          executionProviders: ["wasm"],
          graphOptimizationLevel: "all",
        });

        const inputName = created.inputNames && created.inputNames[0];
        const outputName = created.outputNames && created.outputNames[0];
        if (inputName !== "pixels") throw new Error("invalid-model-contract:input");
        if (outputName !== "probs") throw new Error("invalid-model-contract:output");
        if (!Array.isArray(created.inputNames) || created.inputNames.length !== 1) throw new Error("invalid-model-contract:input-count");
        if (!Array.isArray(created.outputNames) || created.outputNames.length !== 1) throw new Error("invalid-model-contract:output-count");

        session = created;
        created = null;
        return session;
      } catch (err) {
        if (created && typeof created.release === "function") {
          try { await created.release(); } catch (e) { /* ignore */ }
        }
        session = null;
        throw err;
      }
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
    const sensitivity = (message && typeof message.sensitivity === "string") ? message.sensitivity : "medium";
    const model = await load();
    const bytes = readBytes(message);
    const blob = new Blob([bytes], { type: message.mime || "image/jpeg" });
    const bitmap = await createImageBitmap(blob);
    if (!bitmap.width || !bitmap.height || bitmap.width < 1 || bitmap.height < 1) {
      bitmap.close();
      throw new Error("invalid-image-dimensions");
    }
    if (bitmap.width * bitmap.height > 16 * 1024 * 1024) {
      bitmap.close();
      throw new Error("image-too-large");
    }
    const preprocessStarted = performance.now();
    let prepared;
    try {
      prepared = preprocess(bitmap);
    } finally {
      bitmap.close();
    }
    const preprocessingMs = Math.max(0, performance.now() - preprocessStarted);

    const inputName = model.inputNames[0];
    const tensor = new ort.Tensor("float32", prepared.data, [1, 3, INPUT_SIZE, INPUT_SIZE]);
    const inferenceStarted = performance.now();
    let outputs;
    try {
      outputs = await model.run({ [inputName]: tensor });
    } finally {
      if (typeof tensor.dispose === "function") {
        try { tensor.dispose(); } catch (e) { /* ignore */ }
      }
    }
    const modelInferenceMs = Math.max(0, performance.now() - inferenceStarted);
    confirmedExecutionProviderValue = executionProvider;
    const result = outputs[model.outputNames[0]];
    if (!result || !Array.isArray(result.dims) || result.dims.length !== 2 || result.dims[0] !== 1 || result.dims[1] !== LABELS.length) {
      throw new Error("invalid-model-output-shape");
    }
    const scores = Array.from(result.data);
    if (result && typeof result.dispose === "function") {
      try { result.dispose(); } catch (e) { /* ignore */ }
    }
    if (scores.length !== LABELS.length) throw new Error("invalid-model-output-count");

    // Validate finiteness and range before creating evidence.
    for (const s of scores) {
      if (typeof s !== "number" || !Number.isFinite(s) || s < 0 || s > 1) {
        throw new Error("invalid-model-output");
      }
    }

    const approvedMapping = createApprovedMapping(sensitivity);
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
        approvedMapping,
      }
    );

    const photoScore = scores[LABELS.indexOf("vision/medium/photo")];
    const explicitScore = scores[LABELS.indexOf("vision/sexual/explicit")];
    const suggestiveScore = scores[LABELS.indexOf("vision/sexual/suggestive")];
    const isPhoto = photoScore >= 0.5;
    const profile = approvedMapping.profile;
    const threshold = approvedMapping.map({ scores, labels: LABELS }).threshold;
    if (evidence && evidence.provenance) {
      evidence.provenance.policyMappingVersion = NOTSOSAFETY_POLICY_MAPPING_VERSION;
      evidence.provenance.thresholdProfile = profile;
      evidence.provenance.styleCut = 0.5;
      evidence.provenance.isPhoto = isPhoto;
      evidence.provenance.photoScore = photoScore;
      evidence.provenance.explicitThreshold = threshold;
      evidence.provenance.suggestiveThreshold = 0.9313977360725403;
      evidence.provenance.revision = NOTSOSAFETY_REVISION;
      evidence.provenance.executionProvider = executionProvider;
    }

    const invalid = validateEvidence(evidence, { knownProviders: [PROVIDER_ID] });
    if (invalid) throw new Error(`invalid-evidence:${invalid}`);

    return {
      provider: PROVIDER_ID,
      model: MODEL,
      modelVersion: MODEL_VERSION,
      scores,
      labels: LABELS,
      photo_score: photoScore,
      explicit_score: evidence.explicitScore,
      suggestive_score: evidence.suggestiveScore,
      thresholdProfile: profile,
      evidence,
      ms: Math.round((performance.now() - started) * 10) / 10,
      executionProvider,
      timings: {
        preprocessingMs,
        inferenceMs: modelInferenceMs,
      },
      threads: 1,
    };
  }

  async function dispose() {
    if (session && typeof session.release === "function") {
      try { await session.release(); } catch (err) { /* ignore */ }
    }
    session = null;
    canvas = null;
    ctx = null;
    confirmedExecutionProviderValue = null;
  }

  return {
    id: PROVIDER_ID,
    displayName: "NotSoSafety Nano v0.10-preview",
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
    executionProvider: () => executionProvider,
    configuredExecutionProvider: () => executionProvider,
    confirmedExecutionProvider: () => confirmedExecutionProviderValue,
    threads: () => 1,
  };
}