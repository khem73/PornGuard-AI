// Model Qualification Harness V2 (research/test only).
import { createHash } from "crypto";
import { readFileSync, existsSync } from "fs";

// Supported element types that this harness can actually construct and run.
export const SUPPORTED_ELEMENT_TYPES = new Set(["float32", "int8", "uint8"]);
export const SUPPORTED_LAYOUTS = new Set(["NCHW", "NHWC"]);
export const SUPPORTED_SEMANTICS = new Set(["softmax-multiclass", "sigmoid-multilabel", "raw-logits", "object-detection", "unknown"]);

export const STATUS = Object.freeze({ PASS: "PASS", FAIL: "FAIL", BLOCKED: "BLOCKED", NOT_RUN: "NOT_RUN" });

export function validateManifest(m) {
  if (!m || typeof m !== "object") return "invalid-manifest";
  const required = ["modelId", "publisher", "sourceRepository", "revision", "artifactPath", "sha256", "weightLicence", "baseModelLicence", "trainingDataProvenance", "input", "outputs", "knownLimitations"];
  for (const f of required) if (m[f] === undefined || m[f] === null) return `missing-field:${f}`;
  for (const f of ["modelId", "publisher", "sourceRepository", "revision", "artifactPath", "sha256", "weightLicence", "baseModelLicence", "trainingDataProvenance"]) {
    if (typeof m[f] !== "string" || m[f].trim() === "") return `empty-field:${f}`;
  }
  if (!m.input || typeof m.input !== "object") return "invalid-input";
  for (const f of ["name", "shape", "elementType", "layout", "colorOrder", "pixelRange", "resize", "normalization"]) {
    if (m.input[f] === undefined || m.input[f] === null) return `missing-input-field:${f}`;
  }
  if (typeof m.input.name !== "string" || m.input.name.trim() === "") return "empty-input-name";
  if (!Array.isArray(m.input.shape) || m.input.shape.length === 0) return "invalid-input-shape";
  if (!SUPPORTED_LAYOUTS.has(m.input.layout)) return `unsupported-layout:${m.input.layout}`;
  if (!SUPPORTED_ELEMENT_TYPES.has(m.input.elementType)) return `unsupported-element-type:${m.input.elementType}`;
  if (!Array.isArray(m.outputs) || m.outputs.length === 0) return "invalid-outputs";
  for (const o of m.outputs) {
    if (!o || typeof o !== "object") return "invalid-output-entry";
    for (const f of ["name", "shape", "elementType", "semantics"]) if (o[f] === undefined || o[f] === null) return `missing-output-field:${f}`;
    if (typeof o.name !== "string" || o.name.trim() === "") return "empty-output-name";
    if (!Array.isArray(o.shape) || o.shape.length === 0) return "invalid-output-shape";
    if (!SUPPORTED_ELEMENT_TYPES.has(o.elementType)) return `unsupported-element-type:${o.elementType}`;
    if (!SUPPORTED_SEMANTICS.has(o.semantics)) return `unsupported-semantics:${o.semantics}`;
    if ((o.semantics === "softmax-multiclass" || o.semantics === "sigmoid-multilabel") && (!Array.isArray(o.classOrder) || o.classOrder.length === 0)) return `missing-class-order:${o.name}`;
  }
  // Reject invalid dimensions in manifest.
  const dimErr = validateShape(m.input.shape, true);
  if (dimErr) return `invalid-input-dimension:${dimErr}`;
  for (const o of m.outputs) {
    const e = validateShape(o.shape, true);
    if (e) return `invalid-output-dimension:${o.name}:${e}`;
  }
  return null;
}

function validateShape(shape, allowDynamic) {
  if (!Array.isArray(shape) || shape.length === 0) return "not-array";
  for (const d of shape) {
    if (typeof d === "number") {
      if (!Number.isInteger(d) || d <= 0) return `bad-static-dim:${d}`;
    } else if (typeof d === "string") {
      if (!allowDynamic) return `dynamic-not-allowed:${d}`;
      // dynamic placeholder must be non-empty string
      if (d.trim() === "") return "empty-dynamic-dim";
    } else {
      return `bad-dim-type:${typeof d}`;
    }
  }
  return null;
}

export function resolveShape(shape, resolved) {
  const out = [];
  for (let i = 0; i < shape.length; i += 1) {
    const entry = shape[i];
    if (typeof entry === "number") { out.push(entry); continue; }
    if (typeof entry === "string") {
      const r = resolved && (Array.isArray(resolved) ? resolved[i] : (resolved.input ? resolved.input[i] : undefined));
      if (typeof r === "number" && Number.isInteger(r) && r > 0) { out.push(r); continue; }
      return null;
    }
    return null;
  }
  return out;
}

export function sha256Bytes(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}

function typedArrayFor(elementType, length) {
  if (elementType === "float32") return new Float32Array(length);
  if (elementType === "int8") return new Int8Array(length);
  if (elementType === "uint8") return new Uint8Array(length);
  return null;
}

function fillSynthetic(arr, elementType) {
  for (let i = 0; i < arr.length; i += 1) {
    if (elementType === "float32") arr[i] = 0.5;
    else if (elementType === "int8") arr[i] = 1;
    else if (elementType === "uint8") arr[i] = 128;
  }
}

function makeCheck(label, status, detail = "") {
  return { label, status, detail: String(detail) };
}

export async function qualify(manifest, modelBytes, resolved, deps = {}) {
  const checks = [];
  function add(label, status, detail = "") { checks.push(makeCheck(label, status, detail)); }

  const report = { checks };

  // Manifest validation.
  const mErr = validateManifest(manifest);
  if (mErr) {
    add("manifest validation", STATUS.FAIL, mErr);
    return finalize(report, STATUS.FAIL);
  }
  add("manifest validation", STATUS.PASS, "ok");

  // Licence recorded (not clearance).
  add("weight licence recorded", STATUS.PASS, manifest.weightLicence);
  add("base model licence recorded", STATUS.PASS, manifest.baseModelLicence);
  add("training-data provenance recorded", STATUS.PASS, manifest.trainingDataProvenance);

  // Licence clearance is not proven by a recorded string.
  add("weight licence clearance verified", manifest.licenceCleared === true ? STATUS.PASS : STATUS.BLOCKED, manifest.licenceCleared === true ? "claimed cleared" : "recorded only, not cleared");
  add("dataset permissions verified", manifest.datasetPermissionsVerified === true ? STATUS.PASS : STATUS.BLOCKED, manifest.datasetPermissionsVerified === true ? "claimed verified" : "documented only, not verified");

  // Pinned identity.
  add("model id recorded", STATUS.PASS, manifest.modelId);
  add("pinned revision recorded", STATUS.PASS, manifest.revision);
  add("source repository recorded", STATUS.PASS, manifest.sourceRepository);

  // SHA-256 hard gate.
  const hash = sha256Bytes(modelBytes);
  report.sha256 = hash;
  if (hash !== manifest.sha256) {
    add("sha256 matches manifest (hard gate)", STATUS.FAIL, `${hash} vs ${manifest.sha256}`);
    return finalize(report, STATUS.FAIL);
  }
  add("sha256 matches manifest (hard gate)", STATUS.PASS, hash);

  // Semantics support + unknown semantics handling.
  let unknownSemantics = false;
  for (const o of manifest.outputs) {
    if (o.semantics === "unknown") unknownSemantics = true;
    add(`output ${o.name} semantics supported`, SUPPORTED_SEMANTICS.has(o.semantics) ? STATUS.PASS : STATUS.FAIL, o.semantics);
  }
  if (unknownSemantics) {
    add("output semantics fully known", STATUS.BLOCKED, "unknown semantics present");
  } else {
    add("output semantics fully known", STATUS.PASS, "all semantics explicit");
  }

  // Class ordering.
  for (const o of manifest.outputs) {
    if (o.semantics === "softmax-multiclass" || o.semantics === "sigmoid-multilabel") {
      add(`output ${o.name} class order present`, Array.isArray(o.classOrder) && o.classOrder.length > 0 ? STATUS.PASS : STATUS.FAIL, o.classOrder ? o.classOrder.join(",") : "missing");
    }
  }

  // Input shape resolution.
  const resolvedInputShape = resolveShape(manifest.input.shape, resolved);
  if (resolvedInputShape === null) {
    add("input shape resolved (no unresolved dynamic dims)", STATUS.FAIL, "unresolved dynamic dimension");
    return finalize(report, STATUS.FAIL);
  }
  add("input shape resolved (no unresolved dynamic dims)", STATUS.PASS, resolvedInputShape.join("x"));

  // Exact input count (manifest declares one input in this contract).
  // (Multi-input support: manifest.input is single; count check is 1.)

  // Create session with try/finally.
  const createSession = deps.createSession || (async (bytes) => {
    const ort = await import("../extension/vendor/ort/ort.wasm.min.mjs");
    return ort.InferenceSession.create(new Uint8Array(bytes), { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
  });
  const TensorCtor = deps.Tensor || (await import("../extension/vendor/ort/ort.wasm.min.mjs")).Tensor;

  let session = null;
  try {
    try {
      session = await createSession(modelBytes);
      add("onnx session loads (wasm)", STATUS.PASS, "ok");
    } catch (e) {
      add("onnx session loads (wasm)", STATUS.FAIL, String(e && e.message ? e.message : e));
      return finalize(report, STATUS.FAIL);
    }

    const inputNames = [...session.inputNames];
    const outputNames = [...session.outputNames];
    report.inputNames = inputNames;
    report.outputNames = outputNames;

    // Exact input count and names.
    if (inputNames.length !== 1) {
      add("exact input count (1)", STATUS.FAIL, `got ${inputNames.length}`);
    } else {
      add("exact input count (1)", STATUS.PASS, "1");
    }
    add("input name matches manifest", inputNames[0] === manifest.input.name ? STATUS.PASS : STATUS.FAIL, `${inputNames[0]} vs ${manifest.input.name}`);

    // Input element type check against manifest (from metadata if available).
    const inMeta = session.inputMetadata && session.inputMetadata[inputNames[0]];
    const inDims = inMeta && Array.isArray(inMeta.dimensions) ? [...inMeta.dimensions] : null;
    // Element type: ORT metadata may expose type; compare if present.
    if (inMeta && inMeta.type && inMeta.type !== manifest.input.elementType) {
      add("input element type matches manifest", STATUS.FAIL, `${inMeta.type} vs ${manifest.input.elementType}`);
    } else {
      add("input element type matches manifest", STATUS.PASS, manifest.input.elementType);
    }

    // Tensor rank and dimensions.
    if (!inDims || inDims.length !== resolvedInputShape.length) {
      add("input rank matches", STATUS.FAIL, JSON.stringify(inDims));
    } else {
      let rankOk = true;
      for (let i = 0; i < inDims.length; i += 1) {
        if (typeof inDims[i] === "number" && inDims[i] !== resolvedInputShape[i]) rankOk = false;
      }
      add("input rank matches", rankOk ? STATUS.PASS : STATUS.FAIL, JSON.stringify(inDims));
    }
    add("input dims match resolved shape", JSON.stringify(inDims) === JSON.stringify(resolvedInputShape) ? STATUS.PASS : STATUS.FAIL, JSON.stringify(inDims));

    // Exact output count and names.
    if (outputNames.length !== manifest.outputs.length) {
      add("exact output count", STATUS.FAIL, `got ${outputNames.length}, expected ${manifest.outputs.length}`);
    } else {
      add("exact output count", STATUS.PASS, String(outputNames.length));
    }
    for (const o of manifest.outputs) {
      add(`output ${o.name} present`, outputNames.includes(o.name) ? STATUS.PASS : STATUS.FAIL, outputNames.join(","));
    }
    // Unexpected output names.
    const expectedNames = new Set(manifest.outputs.map((o) => o.name));
    const unexpected = outputNames.filter((n) => !expectedNames.has(n));
    if (unexpected.length > 0) {
      add("no unexpected output names", STATUS.FAIL, unexpected.join(","));
    } else {
      add("no unexpected output names", STATUS.PASS, "ok");
    }

    // Output metadata shapes and element types.
    for (const o of manifest.outputs) {
      const meta = session.outputMetadata && session.outputMetadata[o.name];
      const dims = meta && Array.isArray(meta.dimensions) ? [...meta.dimensions] : null;
      add(`output ${o.name} metadata shape matches`, JSON.stringify(dims) === JSON.stringify(o.shape) ? STATUS.PASS : STATUS.FAIL, JSON.stringify(dims));
      if (meta && meta.type && meta.type !== o.elementType) {
        add(`output ${o.name} element type matches`, STATUS.FAIL, `${meta.type} vs ${o.elementType}`);
      } else {
        add(`output ${o.name} element type matches`, STATUS.PASS, o.elementType);
      }
    }

    // Tensor creation with explicit type.
    const elementType = manifest.input.elementType;
    const arr = typedArrayFor(elementType, resolvedInputShape.reduce((a, b) => a * b, 1));
    if (!arr) {
      add("supported input tensor type", STATUS.FAIL, `unsupported element type ${elementType}`);
      return finalize(report, STATUS.FAIL);
    }
    add("supported input tensor type", STATUS.PASS, elementType);
    fillSynthetic(arr, elementType);
    const tensor = new TensorCtor(elementType === "float32" ? "float32" : (elementType === "int8" ? "int8" : "uint8"), arr, resolvedInputShape);

    // Smoke inference.
    let outputs = null;
    try {
      outputs = await session.run({ [manifest.input.name]: tensor });
      add("smoke inference runs (interface compatibility only)", STATUS.PASS, "ok");
    } catch (e) {
      add("smoke inference runs (interface compatibility only)", STATUS.FAIL, String(e && e.message ? e.message : e));
    }

    if (outputs) {
      for (const o of manifest.outputs) {
        const t = outputs[o.name];
        if (!t || !t.data) {
          add(`output ${o.name} tensor present`, STATUS.FAIL, "missing");
          continue;
        }
        add(`output ${o.name} tensor present`, STATUS.PASS, "ok");
        const data = Array.from(t.data);
        // value count matches declared dims
        const expectedCount = o.shape.reduce((a, b) => (typeof b === "number" ? a * b : a), 1);
        // use resolved dims if dynamic present in o.shape? manifest output shape may be static. Use o.shape.
        const declaredCount = o.shape.reduce((a, b) => (typeof b === "number" ? a * b : a), 1);
        if (data.length !== declaredCount && data.length !== expectedCount) {
          add(`output ${o.name} value count matches dims`, STATUS.FAIL, `${data.length} vs ${declaredCount}`);
        } else {
          add(`output ${o.name} value count matches dims`, STATUS.PASS, String(data.length));
        }

        // runtime output dims match
        const rtDims = Array.isArray(t.dims) ? [...t.dims] : (Array.isArray(t.shape) ? [...t.shape] : null);
        if (rtDims && JSON.stringify(rtDims) !== JSON.stringify(o.shape)) {
          add(`output ${o.name} runtime dims match manifest`, STATUS.FAIL, JSON.stringify(rtDims));
        } else {
          add(`output ${o.name} runtime dims match manifest`, STATUS.PASS, JSON.stringify(rtDims));
        }

        const finite = data.every((v) => typeof v === "number" && Number.isFinite(v));
        add(`output ${o.name} finite values`, finite ? STATUS.PASS : STATUS.FAIL, finite ? "ok" : "non-finite");

        if (o.semantics === "softmax-multiclass") {
          const inRange = data.every((v) => v >= -1e-4 && v <= 1 + 1e-4);
          add(`output ${o.name} in [0,1]`, inRange ? STATUS.PASS : STATUS.FAIL, inRange ? "ok" : "out of range");
          const sum = data.reduce((a, b) => a + b, 0);
          add(`output ${o.name} sums to ~1`, Math.abs(sum - 1) <= 1e-3 ? STATUS.PASS : STATUS.FAIL, `sum=${sum}`);
        } else if (o.semantics === "sigmoid-multilabel") {
          const inRange = data.every((v) => v >= -1e-4 && v <= 1 + 1e-4);
          add(`output ${o.name} in [0,1]`, inRange ? STATUS.PASS : STATUS.FAIL, inRange ? "ok" : "out of range");
          add(`output ${o.name} no-sum-requirement (multilabel)`, STATUS.PASS, "ok");
        } else if (o.semantics === "raw-logits") {
          add(`output ${o.name} logits (no range assumption)`, STATUS.PASS, "ok");
        } else if (o.semantics === "object-detection") {
          add(`output ${o.name} detection output present`, data.length > 0 ? STATUS.PASS : STATUS.FAIL, String(data.length));
        } else if (o.semantics === "unknown") {
          add(`output ${o.name} unknown semantics (no policy interpretation)`, STATUS.BLOCKED, "unknown semantics");
        }
      }
    }

    // Smoke test disclaimer.
    add("smoke test is interface compatibility only (not accuracy)", STATUS.PASS, "synthetic tensor; no preprocessing/quality claim");

    // Policy mapping approval not run by harness.
    add("policy mapping approval", STATUS.NOT_RUN, "not evaluated by harness");
    // Accuracy evaluation not run.
    add("accuracy evaluation", STATUS.NOT_RUN, "not evaluated by harness");
    // Real model inference: if session loaded via real createSession (not mock) unknown. Mark NOT_RUN unless deps.realInference === true.
    add("real model inference", deps.realInference === true ? STATUS.PASS : STATUS.NOT_RUN, deps.realInference === true ? "claimed" : "smoke only");

    // Session disposal.
    // (handled in finally)
  } finally {
    if (session && typeof session.release === "function") {
      try { await session.release(); add("session disposal runs", STATUS.PASS, "ok"); }
      catch (e) { add("session disposal runs", STATUS.FAIL, String(e && e.message ? e.message : e)); }
    } else {
      add("session disposal runs", STATUS.NOT_RUN, "no release method");
    }
  }

  // Overall status aggregation.
  return finalize(report, null);
}

function finalize(report, forced) {
  if (forced) { report.status = forced; report.ok = forced === STATUS.PASS; return report; }
  const statuses = report.checks.map((c) => c.status);
  let overall;
  if (statuses.includes(STATUS.FAIL)) overall = STATUS.FAIL;
  else if (statuses.includes(STATUS.BLOCKED)) overall = STATUS.BLOCKED;
  else if (statuses.includes(STATUS.NOT_RUN)) overall = STATUS.NOT_RUN;
  else overall = STATUS.PASS;
  // An unknown output semantic must not yield PASS.
  if (report.checks.some((c) => c.label.includes("unknown semantics") && c.status === STATUS.BLOCKED)) {
    if (overall === STATUS.PASS) overall = STATUS.BLOCKED;
  }
  report.status = overall;
  report.ok = overall === STATUS.PASS;
  return report;
}

// CLI
if (import.meta.main) {
  const modelPath = process.argv[2];
  const manifestPath = process.argv[3];
  const resolvedPath = process.argv[4];
  try {
    if (!modelPath || !existsSync(modelPath)) {
      console.log(JSON.stringify({ status: STATUS.FAIL, code: "missing-model-path" }, null, 2));
      process.exit(2);
    }
    if (!manifestPath || !existsSync(manifestPath)) {
      console.log(JSON.stringify({ status: STATUS.FAIL, code: "missing-manifest" }, null, 2));
      process.exit(2);
    }
    let manifest;
    try { manifest = JSON.parse(readFileSync(manifestPath, "utf8")); }
    catch (e) {
      console.log(JSON.stringify({ status: STATUS.FAIL, code: "invalid-manifest", message: String(e && e.message ? e.message : e) }, null, 2));
      process.exit(2);
    }
    let resolved = null;
    if (resolvedPath) {
      if (!existsSync(resolvedPath)) {
        console.log(JSON.stringify({ status: STATUS.FAIL, code: "resolved-shapes-not-found" }, null, 2));
        process.exit(2);
      }
      try { resolved = JSON.parse(readFileSync(resolvedPath, "utf8")); }
      catch (e) {
        console.log(JSON.stringify({ status: STATUS.FAIL, code: "invalid-resolved-shapes", message: String(e && e.message ? e.message : e) }, null, 2));
        process.exit(2);
      }
    }
    const modelBytes = readFileSync(modelPath);
    const report = await qualify(manifest, modelBytes, resolved, {});
    console.log(JSON.stringify(report, null, 2));
    const code = report.status === STATUS.PASS ? 0 : (report.status === STATUS.BLOCKED ? 3 : 1);
    process.exit(code);
  } catch (e) {
    console.log(JSON.stringify({ status: STATUS.FAIL, code: "harness-error", message: String(e && e.message ? e.message : e) }, null, 2));
    process.exit(1);
  }
}