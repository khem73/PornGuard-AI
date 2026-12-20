// Model Qualification Harness V2 (research/test only).
import { createHash } from "crypto";
import { readFileSync, existsSync } from "fs";

export const SUPPORTED_SEMANTICS = new Set(["softmax-multiclass", "sigmoid-multilabel", "raw-logits", "object-detection", "unknown"]);
export const SUPPORTED_LAYOUTS = new Set(["NCHW", "NHWC"]);
export const SUPPORTED_ELEMENT_TYPES = new Set(["float32", "float16", "int8", "uint8"]);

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
  if (!Array.isArray(m.outputs) || m.outputs.length === 0) return "invalid-outputs";
  for (const o of m.outputs) {
    if (!o || typeof o !== "object") return "invalid-output-entry";
    for (const f of ["name", "shape", "elementType", "semantics"]) if (o[f] === undefined || o[f] === null) return `missing-output-field:${f}`;
    if (!SUPPORTED_SEMANTICS.has(o.semantics)) return `unsupported-semantics:${o.semantics}`;
    if (!SUPPORTED_ELEMENT_TYPES.has(o.elementType)) return `unsupported-element-type:${o.elementType}`;
  }
  if (!SUPPORTED_LAYOUTS.has(m.input.layout)) return `unsupported-layout:${m.input.layout}`;
  if (!SUPPORTED_ELEMENT_TYPES.has(m.input.elementType)) return `unsupported-element-type:${m.input.elementType}`;
  return null;
}

export function resolveShape(shape, resolved) {
  const out = [];
  for (let i = 0; i < shape.length; i += 1) {
    const entry = shape[i];
    if (typeof entry === "number") { out.push(entry); continue; }
    if (typeof entry === "string") {
      const r = resolved && resolved[i];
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

// qualify(manifest, modelBytes, resolved, deps)
// deps: { createSession, Tensor, runOverride? }
export async function qualify(manifest, modelBytes, resolved, deps = {}) {
  const report = { ok: true, checks: [] };
  function add(label, ok, detail = "") { report.checks.push({ label, ok: Boolean(ok), detail: String(detail) }); if (!ok) report.ok = false; }

  const mErr = validateManifest(manifest);
  add("manifest required fields", mErr === null, mErr || "ok");
  if (mErr) return report;

  add("weight licence recorded", typeof manifest.weightLicence === "string" && manifest.weightLicence.length > 0, manifest.weightLicence);
  add("base model licence recorded", typeof manifest.baseModelLicence === "string" && manifest.baseModelLicence.length > 0, manifest.baseModelLicence);
  add("training-data provenance recorded", typeof manifest.trainingDataProvenance === "string" && manifest.trainingDataProvenance.length > 0, manifest.trainingDataProvenance);

  const hash = sha256Bytes(modelBytes);
  report.sha256 = hash;
  add("sha256 computed", true, hash);
  add("sha256 matches manifest (hard gate)", hash === manifest.sha256, `${hash} vs ${manifest.sha256}`);
  if (hash !== manifest.sha256) return report;

  add("model id recorded", typeof manifest.modelId === "string" && manifest.modelId.length > 0, manifest.modelId);
  add("pinned revision recorded", typeof manifest.revision === "string" && manifest.revision.length > 0, manifest.revision);
  add("source repository recorded", typeof manifest.sourceRepository === "string" && manifest.sourceRepository.length > 0, manifest.sourceRepository);

  for (const o of manifest.outputs) {
    add(`output ${o.name} semantics supported`, SUPPORTED_SEMANTICS.has(o.semantics), o.semantics);
  }
  for (const o of manifest.outputs) {
    if (o.semantics === "softmax-multiclass" || o.semantics === "sigmoid-multilabel") {
      add(`output ${o.name} class order present`, Array.isArray(o.classOrder) && o.classOrder.length > 0, o.classOrder ? o.classOrder.join(",") : "missing");
    }
  }

  const resolvedInputShape = resolveShape(manifest.input.shape, resolved && resolved.input);
  add("input shape resolved (no unresolved dynamic dims)", resolvedInputShape !== null, resolvedInputShape ? resolvedInputShape.join("x") : "unresolved");
  if (resolvedInputShape === null) return report;

  // Create session via injected factory.
  const createSession = deps.createSession || (async (bytes) => {
    const ort = await import("../extension/vendor/ort/ort.wasm.min.mjs");
    return ort.InferenceSession.create(new Uint8Array(bytes), { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
  });
  const TensorCtor = deps.Tensor || (await import("../extension/vendor/ort/ort.wasm.min.mjs")).Tensor;

  let session = null;
  try {
    session = await createSession(modelBytes);
    add("onnx session loads", true);
  } catch (e) {
    add("onnx session loads", false, String(e && e.message ? e.message : e));
    return report;
  }

  const inputNames = [...session.inputNames];
  const outputNames = [...session.outputNames];
  report.inputNames = inputNames;
  report.outputNames = outputNames;

  add("input name matches manifest", inputNames[0] === manifest.input.name, `${inputNames[0]} vs ${manifest.input.name}`);

  const inMeta = session.inputMetadata && session.inputMetadata[inputNames[0]];
  const inDims = inMeta && Array.isArray(inMeta.dimensions) ? [...inMeta.dimensions] : null;
  add("input dims match resolved shape", JSON.stringify(inDims) === JSON.stringify(resolvedInputShape), JSON.stringify(inDims));

  for (const o of manifest.outputs) {
    const meta = session.outputMetadata && session.outputMetadata[o.name];
    const dims = meta && Array.isArray(meta.dimensions) ? [...meta.dimensions] : null;
    add(`output ${o.name} present`, outputNames.includes(o.name), outputNames.join(","));
    add(`output ${o.name} dims match manifest`, JSON.stringify(dims) === JSON.stringify(o.shape), JSON.stringify(dims));
  }

  // Smoke inference.
  const shape = resolvedInputShape;
  const total = shape.reduce((a, b) => a * b, 1);
  const inputData = new Float32Array(total);
  for (let i = 0; i < total; i += 1) inputData[i] = 128;
  const tensor = new TensorCtor("float32", inputData, shape);

  let outputs = null;
  try {
    if (session.run) outputs = await session.run({ [manifest.input.name]: tensor });
    else if (deps.run) outputs = await deps.run(session, { [manifest.input.name]: tensor });
    add("smoke inference runs", true);
  } catch (e) {
    add("smoke inference runs", false, String(e && e.message ? e.message : e));
  }

  if (outputs) {
    for (const o of manifest.outputs) {
      const t = outputs[o.name];
      if (!t || !t.data) { add(`output ${o.name} tensor present`, false, "missing"); continue; }
      add(`output ${o.name} tensor present`, true);
      const data = Array.from(t.data);
      const finite = data.every((v) => typeof v === "number" && Number.isFinite(v));
      add(`output ${o.name} finite`, finite);

      if (o.semantics === "softmax-multiclass") {
        const inRange = data.every((v) => v >= -1e-4 && v <= 1 + 1e-4);
        add(`output ${o.name} in [0,1]`, inRange);
        const sum = data.reduce((a, b) => a + b, 0);
        add(`output ${o.name} sums to ~1`, Math.abs(sum - 1) <= 1e-3, `sum=${sum}`);
      } else if (o.semantics === "sigmoid-multilabel") {
        const inRange = data.every((v) => v >= -1e-4 && v <= 1 + 1e-4);
        add(`output ${o.name} in [0,1]`, inRange);
        add(`output ${o.name} no-sum-requirement (multilabel)`, true);
      } else if (o.semantics === "raw-logits") {
        add(`output ${o.name} logits (no range assumption)`, true);
      } else if (o.semantics === "object-detection") {
        add(`output ${o.name} detection output present`, data.length > 0);
      } else if (o.semantics === "unknown") {
        add(`output ${o.name} unknown semantics (no policy interpretation)`, true);
      }
    }
  }

  // Disposal.
  try {
    if (typeof session.release === "function") await session.release();
    add("session disposal runs", true);
  } catch (e) {
    add("session disposal runs", false, String(e && e.message ? e.message : e));
  }

  return report;
}

// CLI
if (import.meta.main) {
  const modelPath = process.argv[2];
  const manifestPath = process.argv[3];
  const resolvedPath = process.argv[4];
  if (!modelPath || !existsSync(modelPath)) { console.log(JSON.stringify({ ok: false, code: "missing-model-path" }, null, 2)); process.exit(2); }
  if (!manifestPath || !existsSync(manifestPath)) { console.log(JSON.stringify({ ok: false, code: "missing-manifest" }, null, 2)); process.exit(2); }
  const manifest = JSON.parse(readFileSync(manifestPath, "utf8"));
  let resolved = null;
  if (resolvedPath && existsSync(resolvedPath)) resolved = JSON.parse(readFileSync(resolvedPath, "utf8"));
  const modelBytes = readFileSync(modelPath);
  const report = await qualify(manifest, modelBytes, resolved, {});
  console.log(JSON.stringify(report, null, 2));
  process.exit(report.ok ? 0 : 1);
}