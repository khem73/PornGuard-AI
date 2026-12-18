// V025 multi-model adapter tests (research only, synthetic data, no weights).
import { readFileSync } from "node:fs";
import { validateEvidence } from "../extension/evidence.js";
import { verdictFromEvidence } from "../extension/policy.js";
import { scoreVerdict } from "../extension/engine.js";
import { validateFreshResult, verdictFromScores } from "../extension/policy.js";
import {
  nudenetToEvidence,
  owenProbabilitiesToEvidence,
  OWEN_LABELS,
  NANO_LABELS,
  nanoOutputToEvidence,
  syntheticGridToResult,
  SYNTHETIC_PROVIDER,
} from "./v025_adapters.mjs";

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

console.log("A. NudeNet detector adapter (production)");
{
  const labels = [{ class: "FEMALE_BREAST_EXPOSED", score: 0.87, box: [10, 20, 30, 40] }];
  const evidence = nudenetToEvidence(labels, { sensitivity: "medium", inputDims: [640, 480] });
  check("valid evidence", validateEvidence(evidence) === null);
  check("type is detection", evidence.type === "detection");
  check("provider identity", evidence.provider === "nudenet-320n" && evidence.model === "nudenet-320n");
  check("regions preserved", evidence.regions.length === 1 && evidence.regions[0].box[0] === 10);
  const now = verdictFromEvidence(evidence, "medium");
  const old = scoreVerdict(labels, "medium");
  check("policy verdict matches scoreVerdict", now.verdict === old.verdict && now.score === old.score);
  check("unknown label is unsupported", nudenetToEvidence([{ class: "NEW", score: 0.9 }]).status === "unsupported");
}

console.log("B. Owen XS classifier adapter (research only)");
{
  check("exact pinned class order", JSON.stringify(OWEN_LABELS) === JSON.stringify(["NSFL", "NSFW", "SFW"]));
  const clear = owenProbabilitiesToEvidence([0.02, 0.05, 0.93]);
  check("clearly separated scores valid evidence", validateEvidence(clear) === null);
  check("class order preserved in evidence", clear.classes.map((c) => c.label).join() === "NSFL,NSFW,SFW");
  check("class scores preserved", clear.classes[0].score === 0.02 && clear.classes[2].score === 0.93);
  check("top label is SFW", clear.provenance.topLabel === "SFW");
  check("clearly separated not near tie", clear.provenance.nearTie === false && clear.provenance.exactTie === false);
  check("no approved verdict -> status unknown", clear.status === "unknown");
  check("unknown evidence never safe", verdictFromEvidence(clear).error === "unknown-evidence");

  const near = owenProbabilitiesToEvidence([0.05, 0.5, 0.45]);
  check("near tie flagged", near.provenance.nearTie === true && near.provenance.exactTie === false && near.provenance.scoreMargin === 0.05, JSON.stringify(near.provenance));
  const tie = owenProbabilitiesToEvidence([0.5, 0.5, 0]);
  check("exact tie flagged", tie.provenance.exactTie === true && tie.provenance.nearTie === true);
  check("tie follows class order NSFL", tie.provenance.topLabel === "NSFL");

  const invalidCases = [
    ["NaN", [NaN, 0.5, 0.5]],
    ["Infinity", [Infinity, 0, 0]],
    ["negative", [-0.1, 0.5, 0.6]],
    ["above one", [1.1, -0.1, 0]],
    ["bad sum", [0.2, 0.2, 0.2]],
    ["wrong length", [0.5, 0.5]],
    ["not array", "abc"],
  ];
  for (const [name, input] of invalidCases) {
    const ev = owenProbabilitiesToEvidence(input);
    check(`Owen invalid ${name} -> error evidence`, ev.status === "error" && validateEvidence(ev) === null);
    check(`Owen invalid ${name} never safe`, verdictFromEvidence(ev).verdict === undefined);
  }
}

console.log("C. NotSoSafety Nano multilabel adapter (research only)");
{
  check(
    "exact metadata label order",
    JSON.stringify(NANO_LABELS) === JSON.stringify(["sexual/explicit", "violence/gore", "sexual/suggestive", "medium/photo"])
  );
  const vector = [0.1, 0.05, 0.2, 0.8];
  const ev = nanoOutputToEvidence(vector);
  check("valid multilabel evidence", validateEvidence(ev) === null);
  check("type is multilabel", ev.type === "multilabel");
  check("all four class identities preserved", ev.classes.length === 4 && ev.classes[3].label === "medium/photo" && ev.classes[3].score === 0.8);
  check("not collapsed into one policy verdict", ev.category === null && ev.status === "unknown");
  check("never becomes safe", verdictFromEvidence(ev).error === "unknown-evidence");
  check("publisher thresholds not approved", ev.provenance.publisherThresholdsState === "NOT_APPROVED_NOT_APPLIED");

  for (const [name, input] of [
    ["wrong length", [0.1, 0.2]],
    ["NaN", [0.1, NaN, 0.2, 0.8]],
    ["negative", [-0.1, 0.2, 0.2, 0.8]],
    ["above one", [1.2, 0.2, 0.2, 0.8]],
    ["wrong type", "abc"],
  ]) {
    const bad = nanoOutputToEvidence(input);
    check(`Nano invalid ${name} -> error evidence`, bad.status === "error" && verdictFromEvidence(bad).verdict === undefined);
  }
}

console.log("D. Hypothetical future adapter (synthetic, not registered)");
{
  const safe = syntheticGridToResult({ cells: [0.02, 0.04, 0.01, 0.03] }, "medium");
  check("safe evidence passes shared policy", safe.verdict === "safe" && validateEvidence(safe.evidence) === null);
  check("safe fresh result validates", validateFreshResult(safe, "medium") === null);
  const explicit = syntheticGridToResult({ cells: [0.1, 0.5, 0.2, 0.05] }, "medium");
  check("explicit uses shared threshold", explicit.verdict === "explicit" && explicit.explicit_score === 0.5);
  const high = syntheticGridToResult({ cells: [0.2, 0.04, 0.01, 0.03] }, "high");
  const low = syntheticGridToResult({ cells: [0.2, 0.04, 0.01, 0.03] }, "low");
  check("sensitivity changes verdict through shared policy only", high.verdict === "explicit" && low.verdict === "safe");
  check("verdict matches verdictFromScores", verdictFromScores(0.5, 0, "medium").verdict === explicit.verdict);
  const bad = syntheticGridToResult({ cells: [0.2, "x", 0.1, 0.1] }, "medium");
  check("invalid grid never safe", bad.error !== undefined && bad.verdict === undefined && bad.evidence.status === "error");

  const aiConfig = readFileSync(new URL("../extension/ai_config.js", import.meta.url), "utf8");
  check("hypothetical provider not registered in production", !aiConfig.includes(SYNTHETIC_PROVIDER));
  const content = readFileSync(new URL("../extension/content.js", import.meta.url), "utf8");
  check("content.js has no provider-specific code", !content.includes(SYNTHETIC_PROVIDER) && !content.includes("nudenet"));
  const background = readFileSync(new URL("../extension/background.js", import.meta.url), "utf8");
  check("background.js has no model-specific label names", !background.includes("FEMALE_BREAST"));
  const policy = readFileSync(new URL("../extension/policy.js", import.meta.url), "utf8");
  check("shared policy has no NudeNet labels", !policy.includes("FEMALE_BREAST") && !policy.includes("EXPLICIT_CLASSES"));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
