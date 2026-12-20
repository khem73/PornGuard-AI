import { execFileSync } from "child_process";
import { writeFileSync, unlinkSync, existsSync } from "fs";
import { join } from "path";
import { validateManifest, qualify, sha256Bytes, SUPPORTED_ELEMENT_TYPES } from "./model_qualification_harness_v2.mjs";
import { normalizeDetection, normalizeMulticlass, normalizeMultilabel } from "../extension/classification_contract_v2.js";
import { verdictFromEvidence } from "../extension/policy.js";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

const prov = { provider: "exp", model: "exp", modelVersion: "v1" };
const validMapping = { version: "v1", map: () => ({ category: "safe", explicitScore: 0.1, suggestiveScore: 0.2, score: 0.2 }) };

// Detection missing mapping -> unknown.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("reg: detection missing mapping unknown", ev.status === "unknown");
  check("reg: detection missing mapping never safe", verdictFromEvidence(ev).error !== undefined);
}

// Detection missing category (no fabricated safe).
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: validMapping });
  // mapping supplies category, so ok; but without mapping, category not fabricated
  const ev2 = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("reg: detection no approved mapping -> unknown (no safe default)", ev2.status === "unknown");
  check("reg: detection unknown explicitScore null", ev2.explicitScore === null);
}

// Detection missing scores -> not zero.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("reg: detection missing scores not zero (null)", ev.explicitScore === null && ev.suggestiveScore === null);
}

// Detection malformed boxes.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("reg: detection malformed box -> error", ev.status === "error");
}

// Empty detection.
{
  const ev = normalizeDetection({ regions: [] }, prov);
  check("reg: empty detection -> not safe", ev.status !== "ok" && verdictFromEvidence(ev).error !== undefined);
}

// Unknown labels.
{
  const ev = normalizeDetection({ regions: [{ label: "FOO", score: 0.5, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("reg: unknown label -> unsupported", ev.status === "unsupported");
}

// Unapproved mapping (approvedMapping:true alone).
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: true });
  check("reg: approvedMapping:true alone -> unknown", ev.status === "unknown");
}

// Incomplete approved mapping.
{
  const bad = { version: "v1", map: () => ({ category: "safe" }) };
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: bad });
  check("reg: incomplete mapping result -> error", ev.status === "error");
}

// Multiclass missing label ordering.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["B", "A", "C"] }, { ...prov, expectedLabels: ["A", "B", "C"] });
  check("reg: multiclass label order mismatch -> error", ev.status === "error");
}

// Multilabel missing mapping.
{
  const ev = normalizeMultilabel({ scores: [0.9, 0.1], labels: ["a", "b"] }, prov);
  check("reg: multilabel missing mapping -> unknown", ev.status === "unknown");
}

// Input element type mismatch (manifest vs session metadata).
{
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"int8" } }, outputMetadata:{ prob:{ dimensions:[1,3], type:"float32" } }, run: async () => ({ prob:{ data:[0.1,0.2,0.7], dims:[1,3] } }) });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: input element type mismatch -> fail", report.status === "FAIL");
}

// Output element type mismatch.
{
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"float32" } }, outputMetadata:{ prob:{ dimensions:[1,3], type:"int8" } }, run: async () => ({ prob:{ data:[0.1,0.2,0.7], dims:[1,3] } }) });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: output element type mismatch -> fail", report.status === "FAIL");
}

// Invalid dimensions.
{
  const m = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"0".repeat(64),weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,0,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  check("reg: invalid dimension (zero) -> manifest invalid", validateManifest(m) !== null);
}

// Invalid dynamic shapes.
{
  const m = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"0".repeat(64),weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,"",4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  check("reg: invalid dynamic dimension -> manifest invalid", validateManifest(m) !== null);
}

// Runtime output dimension mismatch.
{
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"float32" } }, outputMetadata:{ prob:{ dimensions:[1,4], type:"float32" } }, run: async () => ({ prob:{ data:[0.1,0.2,0.7,0.0], dims:[1,4] } }) });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: runtime output dim mismatch -> fail", report.status === "FAIL");
}

// Output value-count mismatch.
{
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"float32" } }, outputMetadata:{ prob:{ dimensions:[1,3], type:"float32" } }, run: async () => ({ prob:{ data:[0.1,0.2], dims:[1,2] } }) });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: output value-count mismatch -> fail", report.status === "FAIL");
}

// Unsupported tensor types (float16 removed).
{
  check("reg: float16 not in supported types", !SUPPORTED_ELEMENT_TYPES.has("float16"));
}

// Unknown semantics -> not pass.
{
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"unknown"}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"float32" } }, outputMetadata:{ prob:{ dimensions:[1,3], type:"float32" } }, run: async () => ({ prob:{ data:[0.1,0.2,0.7], dims:[1,3] } }) });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: unknown semantics -> not PASS", report.status !== "PASS");
}

// Session disposal after failure.
{
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"softmax-multiclass",classOrder:["A","B","C"]}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  let released = false;
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"float32" } }, outputMetadata:{ prob:{ dimensions:[1,3], type:"float32" } }, run: async () => { throw new Error("boom"); }, release: async () => { released = true; } });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: session disposed after inference failure", released === true);
}

// CLI malformed JSON.
{
  const tmpManifest = join(process.cwd(), "tools", "_bad_manifest.json");
  writeFileSync(tmpManifest, "{not json");
  const tmpModel = join(process.cwd(), "tools", "_dummy.onnx");
  writeFileSync(tmpModel, Buffer.from([1,2,3]));
  let exitCode = 0;
  let output = "";
  try {
    output = execFileSync(process.execPath, ["tools/model_qualification_harness_v2.mjs", tmpModel, tmpManifest], { encoding: "utf8" });
  } catch (e) {
    exitCode = e.status;
    output = e.stdout ? e.stdout.toString() : "";
  }
  check("reg: CLI malformed JSON -> non-zero exit", exitCode !== 0);
  check("reg: CLI malformed JSON -> JSON output", output.trim().startsWith("{"));
  if (existsSync(tmpManifest)) unlinkSync(tmpManifest);
  if (existsSync(tmpModel)) unlinkSync(tmpModel);
}

// Overall PASS incorrectly generated from unknown evidence.
{
  // unknown semantics -> not PASS
  const baseManifest = {
    modelId:"m",publisher:"p",sourceRepository:"r",revision:"rev1",artifactPath:"a.onnx",sha256:"",weightLicence:"MIT",baseModelLicence:"Apache-2.0",trainingDataProvenance:"documented",
    input:{name:"image",shape:[1,3,4,4],elementType:"float32",layout:"NCHW",colorOrder:"RGB",pixelRange:[0,255],resize:"bilinear",normalization:"none"},
    outputs:[{name:"prob",shape:[1,3],elementType:"float32",semantics:"unknown"}],knownLimitations:[]
  };
  const bytes = new Uint8Array([1,2,3]);
  baseManifest.sha256 = sha256Bytes(bytes);
  const createSession = async () => ({ inputNames:["image"], outputNames:["prob"], inputMetadata:{ image:{ dimensions:[1,3,4,4], type:"float32" } }, outputMetadata:{ prob:{ dimensions:[1,3], type:"float32" } }, run: async () => ({ prob:{ data:[0.1,0.2,0.7], dims:[1,3] } }) });
  const report = await qualify(baseManifest, bytes, null, { createSession, Tensor: function(t,d,s){return {t,d,s};} });
  check("reg: unknown evidence never PASS", report.status !== "PASS");
}

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);

// Multiclass unapproved mapping alone -> unknown.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["A", "B", "C"] }, { ...prov, approvedMapping: true });
  check("reg: multiclass approvedMapping:true alone -> unknown", ev.status === "unknown");
}
console.log(`Sprint 10A regression: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);