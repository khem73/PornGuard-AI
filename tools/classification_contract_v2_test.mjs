import { validateEvidence } from "../extension/evidence.js";
import { verdictFromEvidence } from "../extension/policy.js";
import {
  normalizeDetection,
  normalizeMulticlass,
  normalizeMultilabel,
  normalizeFailure,
  normalizeUnknown,
} from "../extension/classification_contract_v2.js";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

const prov = { provider: "exp", model: "exp", modelVersion: "v1" };

// Detection: preserves regions and labels.
{
  const ev = normalizeDetection({ regions: [{ label: "FACE", score: 0.9, box: [0, 0, 4, 4] }], category: "safe", explicitScore: 0, suggestiveScore: 0, score: 0 }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection evidence validates", validateEvidence(ev, { knownProviders: [prov.provider] }) === null);
  check("detection type", ev.type === "detection");
  check("detection regions preserved", ev.regions.length === 1 && ev.regions[0].label === "FACE");
}

// Detection: unsupported class.
{
  const ev = normalizeDetection({ regions: [{ label: "NEW", score: 0.9, box: [0, 0, 4, 4] }], category: "safe", explicitScore: 0, suggestiveScore: 0, score: 0 }, { ...prov, knownLabels: new Set(["FACE"]) });
  check("detection unsupported status", ev.status === "unsupported");
  check("detection unsupported never safe", verdictFromEvidence(ev).error !== undefined);
}

// Detection: malformed.
{
  const ev = normalizeDetection(null, prov);
  check("detection malformed error", ev.status === "error");
}

// Multiclass: preserves probabilities, unknown without approved mapping.
{
  const ev = normalizeMulticlass({ probabilities: [0.1, 0.2, 0.7], labels: ["A", "B", "C"] }, prov);
  check("multiclass evidence validates", validateEvidence(ev, { knownProviders: [prov.provider] }) === null);
  check("multiclass status unknown", ev.status === "unknown");
  check("multiclass classes preserved", ev.classes.length === 3 && Math.abs(ev.classes[2].score - 0.7) < 1e-9);
  check("multiclass never safe", verdictFromEvidence(ev).error !== undefined);
}

// Multiclass: invalid probabilities.
{
  const ev = normalizeMulticlass({ probabilities: [0.1, 1.2, 0.7] }, prov);
  check("multiclass invalid probs error", ev.status === "error");
}

// Multiclass: no invented explicit score without approved mapping (explicitScore null).
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["A", "B", "C"] }, prov);
  check("multiclass no invented explicit score", ev.explicitScore === null);
}

// Multiclass: approved mapping path.
{
  const ev = normalizeMulticlass({ probabilities: [0.9, 0.05, 0.05], labels: ["A", "B", "C"], category: "explicit", explicitScore: 0.9, suggestiveScore: 0.05, score: 0.9 }, { ...prov, approvedMapping: true });
  check("multiclass approved status ok", ev.status === "ok");
  check("multiclass approved category", ev.category === "explicit");
}

// Multilabel: preserves independent scores.
{
  const ev = normalizeMultilabel({ scores: [0.9, 0.1, 0.5, 0.2], labels: ["a", "b", "c", "d"] }, prov);
  check("multilabel evidence validates", validateEvidence(ev, { knownProviders: [prov.provider] }) === null);
  check("multilabel status unknown", ev.status === "unknown");
  check("multilabel classes preserved", ev.classes.length === 4 && Math.abs(ev.classes[0].score - 0.9) < 1e-9);
  check("multilabel never safe", verdictFromEvidence(ev).error !== undefined);
}

// Multilabel: invalid scores.
{
  const ev = normalizeMultilabel({ scores: [0.9, NaN, 0.5, 0.2] }, prov);
  check("multilabel invalid scores error", ev.status === "error");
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
}

// No invented safe probability: unknown evidence has null explicitScore.
{
  const ev = normalizeUnknown(prov);
  check("unknown explicitScore null", ev.explicitScore === null);
}

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Classification contract V2: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);