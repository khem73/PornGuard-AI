// V026 cache and provider-change safety tests.
// Verifies that stored scores are never reinterpreted across providers,
// models, model versions or evidence schemas. Old/incompatible records are
// rejected and rescanned by the real background.js path.

import { validateEvidence } from "../extension/evidence.js";
import { rememberedVerdict } from "../extension/policy.js";
import { createPipelineHarness } from "./v025_pipeline_harness.mjs";
import { EVIDENCE_SCHEMA } from "../extension/evidence.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log("  ok   " + name);
  } else {
    fail += 1;
    console.log("  FAIL " + name + (extra ? " -> " + extra : ""));
  }
}

const NOW = Date.now();
const nudenetExpected = {
  schemaVersion: 1,
  provider: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  maxAgeMs: 30 * 24 * 60 * 60 * 1000,
};
const hypotheticalExpected = {
  schemaVersion: 1,
  provider: "synthetic-grid-v1",
  model: "synthetic-grid",
  modelVersion: "demo-1",
  maxAgeMs: 30 * 24 * 60 * 60 * 1000,
};
const owenExpected = {
  schemaVersion: 1,
  provider: "owen-xs",
  model: "owen-xs",
  modelVersion: "2b33625727f94d117e9896bec2521d8fa030caa2",
  maxAgeMs: 30 * 24 * 60 * 60 * 1000,
};
const nanoExpected = {
  schemaVersion: 1,
  provider: "notsosafety-vision-nano",
  model: "notsosafety-vision-nano",
  modelVersion: "v0.9-preview",
  maxAgeMs: 30 * 24 * 60 * 60 * 1000,
};

function record(provider, model, modelVersion, extra = {}) {
  return {
    schemaVersion: 1,
    provider,
    model,
    modelVersion,
    explicit_score: provider === "synthetic-grid-v1" || provider === "owen-xs" ? 0.4 : 0.9,
    suggestive_score: 0.1,
    verdict: "explicit",
    ts: NOW,
    ...extra,
  };
}

console.log("v026 cache: cross-provider records are rejected, not reinterpreted");
{
  const nudenetRecord = record("nudenet-320n", "nudenet-320n", "v0.14.1");
  const accepted = rememberedVerdict(nudenetRecord, "medium", nudenetExpected);
  check("valid NudeNet record accepted by NudeNet", accepted.verdict === "explicit" && accepted.memory === true && accepted.provider === "nudenet-320n");

  const ndUnderHypo = rememberedVerdict(nudenetRecord, "medium", hypotheticalExpected);
  check("NudeNet record rejected after hypothetical provider", ndUnderHypo.error === "invalid-record" && ndUnderHypo.verdict === undefined);

  const ndUnderOwen = rememberedVerdict(nudenetRecord, "medium", owenExpected);
  check("NudeNet record rejected under Owen expectations", ndUnderOwen.error === "invalid-record");

  const owenRecord = record("owen-xs", "owen-xs", "2b33625727f94d117e9896bec2521d8fa030caa2");
  const owenOwn = rememberedVerdict(owenRecord, "medium", owenExpected);
  check("Owen research record valid only under Owen identity", owenOwn.verdict === "explicit" && owenOwn.memory === true);
  check("Owen research record rejected under NudeNet", rememberedVerdict(owenRecord, "medium", nudenetExpected).error === "invalid-record");

  const nanoRecord = record("notsosafety-vision-nano", "notsosafety-vision-nano", "v0.9-preview");
  const nanoOwn = rememberedVerdict(nanoRecord, "medium", nanoExpected);
  check("Nano research record valid only under Nano identity", nanoOwn.verdict === "explicit");
  check("Nano research record rejected under NudeNet", rememberedVerdict(nanoRecord, "medium", nudenetExpected).error === "invalid-record");
  check("Nano research record rejected under hypothetical provider", rememberedVerdict(nanoRecord, "medium", hypotheticalExpected).error === "invalid-record");

  const hypRecord = record("synthetic-grid-v1", "synthetic-grid", "demo-1");
  check("hypothetical record accepted under its identity", rememberedVerdict(hypRecord, "medium", hypotheticalExpected).verdict === "explicit");
  check("hypothetical record rejected under NudeNet", rememberedVerdict(hypRecord, "medium", nudenetExpected).error === "invalid-record");

  // Same scores under NudeNet thresholds must not be silently reused with a new verdict.
  const boundary = record("nudenet-320n", "nudenet-320n", "v0.14.1", { explicit_score: 0.4, suggestive_score: 0.7, verdict: "suggestive", ts: NOW });
  const low = rememberedVerdict(boundary, "low", nudenetExpected);
  check("record verdict must match current thresholds", low.error === "invalid-record");
}

console.log("v026 cache: model version, schema, expiry, corruption and identity fields");
{
  const base = record("nudenet-320n", "nudenet-320n", "v0.14.1");
  check("unknown model version rejected", rememberedVerdict({ ...base, modelVersion: "v9.9.9" }, "medium", nudenetExpected).error === "invalid-record");
  check("missing model version rejected", rememberedVerdict({ ...base, modelVersion: undefined }, "medium", nudenetExpected).error === "invalid-record");
  check("missing provider identity rejected", rememberedVerdict({ ...base, provider: undefined }, "medium", nudenetExpected).error === "invalid-record");
  check("missing model identity rejected", rememberedVerdict({ ...base, model: undefined }, "medium", nudenetExpected).error === "invalid-record");
  check("mismatched model identity rejected", rememberedVerdict({ ...base, model: "other-model" }, "medium", nudenetExpected).error === "invalid-record");
  check("unsupported evidence schema version rejected", rememberedVerdict({ ...base, schemaVersion: 2 }, "medium", nudenetExpected).error === "invalid-record");
  check("expired record rejected", rememberedVerdict({ ...base, ts: NOW - 31 * 24 * 60 * 60 * 1000 }, "medium", nudenetExpected).error === "invalid-record");
  check("future timestamp rejected", rememberedVerdict({ ...base, ts: NOW + 10 * 60 * 1000 }, "medium", nudenetExpected).error === "invalid-record");
  check("bad timestamp rejected", rememberedVerdict({ ...base, ts: "yesterday" }, "medium", nudenetExpected).error === "invalid-record");
  check("corrupt record (null) rejected", rememberedVerdict(null, "medium", nudenetExpected).error === "invalid-record");
  check("corrupt record (string) rejected", rememberedVerdict("explicit", "medium", nudenetExpected).error === "invalid-record");
  check("corrupt scores rejected", rememberedVerdict({ ...base, explicit_score: "0.9" }, "medium", nudenetExpected).error === "invalid-record");
  check("NaN score rejected", rememberedVerdict({ ...base, explicit_score: NaN }, "medium", nudenetExpected).error === "invalid-record");
  check("safe stored verdict rejected", rememberedVerdict({ ...base, verdict: "safe" }, "medium", nudenetExpected).error === "invalid-record");

  const evidence = {
    schema: EVIDENCE_SCHEMA,
    provider: "nudenet-320n",
    model: "nudenet-320n",
    modelVersion: "v0.14.1",
    type: "detection",
    status: "ok",
    category: "explicit",
    score: 0.9,
    explicitScore: 0.9,
    suggestiveScore: 0.1,
  };
  const known = { knownProviders: ["nudenet-320n"], expectedModel: "nudenet-320n", allowedVersions: ["v0.14.1"] };
  check("valid stored evidence passes validation", validateEvidence(evidence, known) === null);
  check("unsupported evidence schema rejected", validateEvidence({ ...evidence, schema: "pornguard-evidence/2" }, known) === "unsupported-schema");
  check("stored evidence wrong provider rejected", validateEvidence({ ...evidence, provider: "owen-xs" }, known) === "unknown-provider");
  check("stored evidence wrong model rejected", validateEvidence({ ...evidence, model: "synthetic-grid" }, known) === "model-mismatch");
  check("stored evidence wrong version rejected", validateEvidence({ ...evidence, modelVersion: "demo-1" }, known) === "unsupported-model-version");
  check("stored evidence corrupt score rejected", validateEvidence({ ...evidence, explicitScore: NaN }, known) === "invalid-score");
}

console.log("v026 cache: real background memory rejects incompatible providers and rescans");
{
  const url = "https://example.test/cached-safe.jpg";
  const owenRecord = record("owen-xs", "owen-xs", "2b33625727f94d117e9896bec2521d8fa030caa2", { explicit_score: 0.9, ts: Date.now() });
  const h = await createPipelineHarness({ storage: { mediaMemory: { [url]: owenRecord } } });
  try {
    const r = await h.classifyUrl(url);
    check("old Owen record is not reused for NudeNet", r && r.verdict === "safe", JSON.stringify(r));
    check("incompatible record triggered a fresh scan", h.pipeline.calls >= 1, String(h.pipeline.calls));
  } finally {
    h.cleanup();
  }

  const safeUrl = "https://example.test/cached-safe-2.jpg";
  const goodRecord = record("nudenet-320n", "nudenet-320n", "v0.14.1", { explicit_score: 0.95, suggestive_score: 0.1, verdict: "explicit", ts: Date.now() });
  const h2 = await createPipelineHarness({ storage: { mediaMemory: { [safeUrl]: goodRecord } } });
  try {
    const r = await h2.classifyUrl(safeUrl);
    check("matching NudeNet record is reused", r && r.verdict === "explicit" && r.memory === true, JSON.stringify(r));
    check("matching record avoided provider scan", h2.pipeline.calls === 0, String(h2.pipeline.calls));
  } finally {
    h2.cleanup();
  }

  const badVersionUrl = "https://example.test/cached-bad-version.jpg";
  const badVersionRecord = record("nudenet-320n", "nudenet-320n", "v0.13.0", { explicit_score: 0.95, verdict: "explicit", ts: Date.now() });
  const h3 = await createPipelineHarness({ storage: { mediaMemory: { [badVersionUrl]: badVersionRecord } } });
  try {
    const r = await h3.classifyUrl(badVersionUrl);
    check("old model version record is rescanned", r && r.verdict === "safe", JSON.stringify(r));
    check("old model version triggered provider scan", h3.pipeline.calls >= 1);
  } finally {
    h3.cleanup();
  }
}

console.log(`\nV026 cache/provider change: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
