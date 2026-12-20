import { validateEvidence } from "../extension/evidence.js";
import { verdictFromEvidence } from "../extension/policy.js";
import {
  normalizeDetection,
  normalizeMulticlass,
  normalizeMultilabel,
  normalizeFailure,
  normalizeUnknown,
  isValidApprovedMapping,
} from "../extension/classification_contract_v2.js";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

const prov = { provider: "exp", model: "exp", modelVersion: "v1" };

const validMapping = {
  version: "v1",
  map: (raw) => ({ category: "safe", explicitScore: 0.1, suggestiveScore: 0.2, score: 0.2 }),
};

// Detection: preserves regions and labels (no approved mapping -> unknown).
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }], category: "safe", explicitScore: 0, suggestiveScore: 0, score: 0 }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection evidence validates", validateEvidence(ev, { knownProviders: [prov.provider] }) === null);
  check("detection type", ev.type === "detection");
  check("detection regions preserved", ev.regions.length === 1 && ev.regions[0].label === "FACE");
  check("detection no mapping -> unknown", ev.status === "unknown");
  check("detection unknown never safe", verdictFromEvidence(ev).error !== undefined);
}

// Detection: approved mapping with real scores.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }], category: "safe", explicitScore: 0, suggestiveScore: 0, score: 0 }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: validMapping });
  check("detection approved status ok", ev.status === "ok");
  check("detection approved explicitScore from mapping", ev.explicitScore === 0.1);
}

// Detection: approvedMapping:true alone is NOT sufficient.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }], category: "safe", explicitScore: 0, suggestiveScore: 0, score: 0 }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: true });
  check("detection approvedMapping:true alone -> unknown", ev.status === "unknown");
}

// Detection: missing mapping version invalid.
{
  const bad = { map: () => ({ category: "safe", explicitScore: 0.1, suggestiveScore: 0.2, score: 0.2 }) };
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: bad });
  check("detection invalid mapping -> unknown", ev.status === "unknown");
}

// Detection: unsupported class.
{
  const ev = normalizeDetection({ regions: [{ label: "NEW", score: 0.9, box: [0, 0, 4, 4] }], category: "safe", explicitScore: 0, suggestiveScore: 0, score: 0 }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection unsupported status", ev.status === "unsupported");
  check("detection unsupported never safe", verdictFromEvidence(ev).error !== undefined);
}

// Detection: malformed box -> error.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection malformed box error", ev.status === "error");
}
// Detection: missing box -> error.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9 }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection missing box error", ev.status === "error");
}
// Detection: fabricated box not allowed (no default).
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9 }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection no fabricated box", ev.regions === undefined || ev.status === "error");
}

// Detection: empty result -> not safe by default.
{
  const ev = normalizeDetection({ regions: [] }, prov);
  check("detection empty -> unknown", ev.status === "unknown");
  check("detection empty never safe", verdictFromEvidence(ev).error !== undefined);
}
// Detection: empty with explicit negative flag.
{
  const ev = normalizeDetection({ regions: [] }, { ...prov, emptyResultIsNegative: true, approvedMapping: validMapping });
  check("detection empty negative ok", ev.status === "ok");
}

// Detection: malformed.
{
  const ev = normalizeDetection(null, prov);
  check("detection malformed error", ev.status === "error");
}

// Detection: invalid score.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 1.5, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection invalid score error", ev.status === "error");
}

// Detection: unknown label -> unsupported.
{
  const ev = normalizeDetection({ regions: [{ label: "FOO", score: 0.5, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection unknown label unsupported", ev.status === "unsupported");
}

// Detection: approved mapping returning missing scores -> error.
{
  const badMapping = { version: "v1", map: () => ({ category: "safe" }) };
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }] }, { ...prov, knownLabels: new Set(["FACE"]), approvedMapping: badMapping });
  check("detection incomplete mapping result -> error", ev.status === "error");
}

// Multiclass: preserves probabilities, unknown without approved mapping.
{
  const ev = normalizeMulticlass({ probabilities: [0.1, 0.2, 0.7], labels: ["A", "B", "C"] }, prov);
  check("multiclass evidence validates", validateEvidence(ev, { knownProviders: [prov.provider] }) === null);
  check("multiclass status unknown", ev.status === "unknown");
  check("multiclass classes preserved", ev.classes.length === 3 && Math.abs(ev.classes[2].score - 0.7) < 1e-9);
  check("multiclass never safe", verdictFromEvidence(ev).error !== undefined);
  check("multiclass no invented explicit score", ev.explicitScore === null);
}

// Multiclass: approvedMapping:true alone insufficient.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["A", "B", "C"] }, { ...prov, approvedMapping: true });
  check("multiclass approvedMapping:true alone -> unknown", ev.status === "unknown");
}

// Multiclass: approved mapping with real scores.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["A", "B", "C"] }, { ...prov, approvedMapping: validMapping });
  check("multiclass approved status ok", ev.status === "ok");
  check("multiclass approved explicitScore", ev.explicitScore === 0.1);
}

// Multiclass: class order mismatch.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["B", "A", "C"] }, { ...prov, expectedLabels: ["A", "B", "C"] });
  check("multiclass class order mismatch -> error", ev.status === "error");
}

// Multiclass: invalid probabilities.
{
  const ev = normalizeMulticlass({ probabilities: [0.1, 1.2, 0.7] }, prov);
  check("multiclass invalid probs error", ev.status === "error");
}

// Multiclass: missing label ordering with expectedLabels but no labels provided (defaults) -> mismatch if expected provided.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05] }, { ...prov, expectedLabels: ["A", "B", "C"] });
  check("multiclass default labels mismatch -> error", ev.status === "error");
}

// Multilabel: preserves independent scores.
{
  const ev = normalizeMultilabel({ scores: [0.9, 0.1, 0.5, 0.2], labels: ["a", "b", "c", "d"] }, prov);
  check("multilabel evidence validates", validateEvidence(ev, { knownProviders: [prov.provider] }) === null);
  check("multilabel status unknown", ev.status === "unknown");
  check("multilabel classes preserved", ev.classes.length === 4 && Math.abs(ev.classes[0].score - 0.9) < 1e-9);
  check("multilabel never safe", verdictFromEvidence(ev).error !== undefined);
}

// Multilabel: approvedMapping:true alone insufficient.
{
  const ev = normalizeMultilabel({ scores: [0.9, 0.1, 0.5, 0.2], labels: ["a", "b", "c", "d"] }, { ...prov, approvedMapping: true });
  check("multilabel approvedMapping:true alone -> unknown", ev.status === "unknown");
}

// Multilabel: approved mapping.
{
  const ev = normalizeMultilabel({ scores: [0.9, 0.1, 0.5, 0.2], labels: ["a", "b", "c", "d"] }, { ...prov, approvedMapping: validMapping });
  check("multilabel approved status ok", ev.status === "ok");
}

// Multilabel: invalid scores.
{
  const ev = normalizeMultilabel({ scores: [0.9, NaN, 0.5, 0.2] }, prov);
  check("multilabel invalid scores error", ev.status === "error");
}

// Multilabel: class order mismatch.
{
  const ev = normalizeMultilabel({ scores: [0.9, 0.1, 0.5, 0.2], labels: ["b", "a", "c", "d"] }, { ...prov, expectedLabels: ["a", "b", "c", "d"] });
  check("multilabel class order mismatch -> error", ev.status === "error");
}

// Failure: never safe.
{
  const ev = normalizeFailure({ ...prov, error: "inference-failed" });
  check("failure status error", ev.status === "error");
  check("failure never safe", verdictFromEvidence(ev).error !== undefined);
}

// Unknown: never safe.
{
  const ev = normalizeUnknown(prov);
  check("unknown status", ev.status === "unknown");
  check("unknown never safe", verdictFromEvidence(ev).error !== undefined);
  check("unknown explicitScore null", ev.explicitScore === null);
}

// isValidApprovedMapping
{
  check("isValidApprovedMapping valid", isValidApprovedMapping(validMapping) === true);
  check("isValidApprovedMapping true alone", isValidApprovedMapping(true) === false);
  check("isValidApprovedMapping null", isValidApprovedMapping(null) === false);
}

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Classification contract V2: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);