// V025 evidence schema edge-case tests. Uses the real extension/evidence.js.
import {
  validateEvidence,
  makeEvidence,
  EVIDENCE_SCHEMA,
  EVIDENCE_STATUSES,
  EVIDENCE_TYPES,
  EVIDENCE_CATEGORIES,
  MAX_EVIDENCE_REGIONS,
  MAX_EVIDENCE_CLASSES,
} from "../extension/evidence.js";
import { verdictFromEvidence } from "../extension/policy.js";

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

const base = () => ({
  schema: EVIDENCE_SCHEMA,
  provider: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  status: "ok",
  type: "detection",
  category: "explicit",
  explicitScore: 0.9,
  suggestiveScore: 0.1,
  score: 0.9,
  classes: [{ label: "FEMALE_BREAST_EXPOSED", score: 0.9 }],
  regions: [{ label: "FEMALE_BREAST_EXPOSED", score: 0.9, box: [10, 10, 20, 20] }],
  inputDims: [640, 480],
  provenance: { adapter: "test" },
  error: null,
});

check("valid detection evidence", validateEvidence(base()) === null);
check("valid classification evidence", validateEvidence({ ...base(), type: "classification", regions: [], inputDims: [224, 224] }) === null);
check("valid multilabel evidence", validateEvidence({ ...base(), type: "multilabel", category: "suggestive", explicitScore: 0.1, suggestiveScore: 0.7, score: 0.7, regions: [] }) === null);

console.log("numeric and structural defects");
{
  const cases = [
    ["NaN score", { ...base(), explicitScore: NaN }, "invalid-score"],
    ["Infinity score", { ...base(), explicitScore: Infinity }, "invalid-score"],
    ["negative score", { ...base(), explicitScore: -0.001 }, "invalid-score"],
    ["score above one", { ...base(), explicitScore: 1.001 }, "invalid-score"],
    ["suggestive NaN", { ...base(), suggestiveScore: NaN }, "invalid-score"],
    ["score above one on summary", { ...base(), score: 1.5 }, "invalid-score"],
    ["missing regions array", { ...base(), regions: "none" }, "invalid-region"],
    ["missing classes array", { ...base(), classes: {} }, "invalid-classes"],
    ["invalid bbox length", { ...base(), regions: [{ label: "X", score: 0.9, box: [1, 2, 3] }] }, "invalid-region"],
    ["negative bbox", { ...base(), regions: [{ label: "X", score: 0.9, box: [-1, 0, 3, 3] }] }, "invalid-region"],
    ["NaN bbox", { ...base(), regions: [{ label: "X", score: 0.9, box: [0, 0, NaN, 3] }] }, "invalid-region"],
    ["bbox outside dims", { ...base(), regions: [{ label: "X", score: 0.9, box: [630, 0, 20, 20] }] }, "invalid-region"],
    ["invalid dimensions", { ...base(), inputDims: [0, 480] }, "invalid-dims"],
    ["negative dimensions", { ...base(), inputDims: [640, -1] }, "invalid-dims"],
    ["fractional dimensions", { ...base(), inputDims: [640.5, 480] }, "invalid-dims"],
    ["unknown category", { ...base(), category: "nsfw" }, "unknown-category"],
    ["unknown provider identity", { ...base(), provider: "BAD PROVIDER!" }, "unknown-provider"],
    ["provider not in known list", base(), "unknown-provider"],
    ["unsupported schema", { ...base(), schema: "pornguard-evidence/99" }, "unsupported-schema"],
    ["missing schema", { ...base(), schema: undefined }, "unsupported-schema"],
    ["unknown status", { ...base(), status: "maybe" }, "invalid-status"],
    ["unknown type", { ...base(), type: "segmentation" }, "invalid-type"],
    ["missing type", { ...base(), type: null }, "invalid-type"],
    ["missing category", { ...base(), category: null }, "unknown-category"],
    ["error without message", { ...base(), status: "error", category: null, error: null }, "missing-error"],
    ["unknown with category", { ...base(), status: "unknown", error: "x" }, "verdict-without-ok-status"],
    ["unsupported with safe category", { ...base(), status: "unsupported", category: "safe", error: "x" }, "verdict-without-ok-status"],
    ["model mismatch", base(), "model-mismatch"],
    ["unsupported model version", base(), "unsupported-model-version"],
  ];
  for (const [name, evidence, code] of cases) {
    const options =
      name === "provider not in known list"
        ? { knownProviders: ["other-provider"] }
        : name === "model mismatch"
          ? { expectedModel: "other-model" }
          : name === "unsupported model version"
            ? { allowedVersions: ["v0.0.0"] }
            : {};
    const result = validateEvidence(evidence, options);
    check(`${name} rejected`, result === code, `got ${result}, want ${code}`);
  }
  check("too many regions rejected", validateEvidence({ ...base(), regions: Array.from({ length: MAX_EVIDENCE_REGIONS + 1 }, () => ({ label: "X", score: 0.1, box: [0, 0, 1, 1] })) }) === "invalid-region");
  check("too many classes rejected", validateEvidence({ ...base(), classes: Array.from({ length: MAX_EVIDENCE_CLASSES + 1 }, () => ({ label: "X", score: 0.1 })) }) === "invalid-classes");
  const huge = base();
  huge.provenance = { blob: "x".repeat(70000) };
  check("oversized evidence object rejected", validateEvidence(huge) === "evidence-too-large");
  const circular = base();
  circular.provenance = {};
  circular.provenance.self = circular.provenance;
  circular.provenance.self.self = circular.provenance;
  circular.provenance.loop = circular;
  circular.provenance.loop.provenance = circular.provenance;
  circular.provenance.extra = circular;
  check("circular evidence rejected", validateEvidence(circular) !== null);
}

console.log("status set and fail-closed policy");
{
  check("statuses set", EVIDENCE_STATUSES.size === 4 && EVIDENCE_STATUSES.has("unsupported"));
  check("types set", EVIDENCE_TYPES.size === 3 && EVIDENCE_TYPES.has("detection") && EVIDENCE_TYPES.has("classification") && EVIDENCE_TYPES.has("multilabel"));
  check("categories set", EVIDENCE_CATEGORIES.size === 3);

  const unknown = verdictFromEvidence(makeEvidence({ provider: "nudenet-320n", model: "nudenet-320n", status: "unknown" }));
  check("unknown evidence error", unknown.error === "unknown-evidence" && unknown.verdict === undefined);
  const unsupported = verdictFromEvidence(makeEvidence({ provider: "nudenet-320n", model: "nudenet-320n", status: "unsupported", error: "unsupported-class" }));
  check("unsupported evidence error", unsupported.error === "unsupported-evidence" && unsupported.verdict === undefined);
  const error = verdictFromEvidence(makeEvidence({ provider: "nudenet-320n", model: "nudenet-320n", status: "error", error: "infer-failed" }));
  check("error evidence error", error.error === "infer-failed" && error.verdict === undefined);
  const invalid = verdictFromEvidence({ provider: "nudenet-320n", status: "ok" });
  check("invalid evidence error", invalid.error === "invalid-evidence" && invalid.verdict === undefined);
  const ok = verdictFromEvidence(makeEvidence({ provider: "nudenet-320n", model: "nudenet-320n", type: "classification", category: "safe", score: 0.01 }));
  check("valid safe evidence passes", ok.verdict === "safe");
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
