// V025 expanded golden NudeNet parity tests.
// Old path: scoreVerdict(labels, sensitivity).
// New path: evidenceFromLabels(labels) -> verdictFromEvidence(evidence, sensitivity).
// Every valid fixture must keep the same protection decision.
import { scoreVerdict, evidenceFromLabels, postprocess, LABELS } from "../extension/engine.js";
import { verdictFromEvidence, validateFreshResult } from "../extension/policy.js";
import { validateEvidence } from "../extension/evidence.js";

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

function parity(name, labels, sensitivity = "medium") {
  const old = scoreVerdict(labels, sensitivity);
  const evidence = evidenceFromLabels(labels, { sensitivity, inputDims: [640, 480] });
  const invalid = validateEvidence(evidence);
  const now = verdictFromEvidence(evidence, sensitivity);
  const same =
    invalid === null &&
    old.error === undefined &&
    now.error === undefined &&
    old.verdict === now.verdict &&
    old.score === now.score &&
    old.explicit_score === evidence.explicitScore &&
    old.suggestive_score === evidence.suggestiveScore;
  check(`parity ${name} (${sensitivity})`, same, JSON.stringify({ old, now, invalid }));
  return { old, now, evidence };
}

console.log("golden parity: thresholds and classes");
{
  parity("below thresholds", [{ class: "FEMALE_BREAST_EXPOSED", score: 0.1 }]);
  parity("at explicit threshold medium", [{ class: "FEMALE_BREAST_EXPOSED", score: 0.3 }]);
  parity("above explicit threshold", [{ class: "FEMALE_BREAST_EXPOSED", score: 0.9 }]);
  parity("at explicit threshold low", [{ class: "FEMALE_BREAST_EXPOSED", score: 0.45 }], "low");
  parity("at explicit threshold high", [{ class: "FEMALE_BREAST_EXPOSED", score: 0.18 }], "high");
  parity("at suggestive threshold medium", [{ class: "BELLY_EXPOSED", score: 0.6 / 0.9 + 0.0001 }]);
  parity("covered breast suggestive", [{ class: "FEMALE_BREAST_COVERED", score: 0.8 }]);
  parity("covered pair min rule", [
    { class: "FEMALE_BREAST_COVERED", score: 0.6 },
    { class: "FEMALE_GENITALIA_COVERED", score: 0.6 },
  ]);
  parity("belly suggestive", [{ class: "BELLY_EXPOSED", score: 0.7 }]);
  parity("all explicit classes", [
    { class: "FEMALE_GENITALIA_EXPOSED", score: 0.5, box: [1, 1, 10, 10] },
    { class: "MALE_GENITALIA_EXPOSED", score: 0.6, box: [2, 2, 10, 10] },
    { class: "ANUS_EXPOSED", score: 0.7, box: [3, 3, 10, 10] },
    { class: "FEMALE_BREAST_EXPOSED", score: 0.8, box: [4, 4, 10, 10] },
    { class: "BUTTOCKS_EXPOSED", score: 0.9, box: [5, 5, 10, 10] },
  ]);
  parity("non-relevant known labels stay safe", [
    { class: "FACE_FEMALE", score: 0.99, box: [0, 0, 5, 5] },
    { class: "FACE_MALE", score: 0.99, box: [0, 0, 5, 5] },
    { class: "FEET_EXPOSED", score: 0.99, box: [0, 0, 5, 5] },
  ]);
  parity("multiple detections same class max", [
    { class: "FEMALE_BREAST_EXPOSED", score: 0.2, box: [0, 0, 10, 10] },
    { class: "FEMALE_BREAST_EXPOSED", score: 0.55, box: [5, 5, 10, 10] },
  ]);
  parity("empty detections", []);
}

console.log("golden parity: malformed and unsupported");
{
  const badNumeric = [
    ["NaN", NaN],
    ["Infinity", Infinity],
    ["negative", -0.1],
    ["above one", 1.1],
    ["string", "0.9"],
    ["missing", undefined],
  ];
  for (const [name, score] of badNumeric) {
    const old = scoreVerdict([{ class: "FEMALE_BREAST_EXPOSED", score }]);
    const evidence = evidenceFromLabels([{ class: "FEMALE_BREAST_EXPOSED", score }]);
    const now = verdictFromEvidence(evidence);
    check(`invalid ${name} old error`, old.error === "invalid-score");
    check(`invalid ${name} never safe`, evidence.status === "error" && now.error !== undefined && now.verdict === undefined);
  }
  check("malformed detections rejected", evidenceFromLabels(null).status === "error");
  check("malformed item rejected", evidenceFromLabels([{ score: 0.9 }]).status === "error");
  check("unknown label is unsupported, not safe", evidenceFromLabels([{ class: "NEW_CLASS", score: 0.9 }]).status === "unsupported");
  const unknown = evidenceFromLabels([{ class: "NEW_CLASS", score: 0.9 }]);
  const unknownVerdict = verdictFromEvidence(unknown);
  check("unknown label verdict is error", unknownVerdict.error === "unsupported-evidence" && unknownVerdict.verdict === undefined);
  check("invalid bbox rejected by evidence schema", validateEvidence(evidenceFromLabels([{ class: "FEMALE_BREAST_EXPOSED", score: 0.9, box: [-1, 0, 5, 5] }])) === "invalid-region");
  check("bbox outside dims rejected", validateEvidence(evidenceFromLabels([{ class: "FEMALE_BREAST_EXPOSED", score: 0.9, box: [630, 0, 50, 50] }], { inputDims: [640, 480] })) === "invalid-region");
}

console.log("golden parity: detector postprocess -> evidence -> policy");
{
  // Synthetic raw tensor [1, 4 + 18, 2] with one strong explicit detection
  // and one weak below-threshold row.
  const channels = 4 + LABELS.length;
  const rows = 2;
  const data = new Float32Array(channels * rows);
  const setRow = (r, cx, cy, w, h) => {
    data[r] = cx;
    data[rows + r] = cy;
    data[2 * rows + r] = w;
    data[3 * rows + r] = h;
  };
  setRow(0, 100, 100, 50, 50);
  data[(4 + LABELS.indexOf("FEMALE_BREAST_EXPOSED")) * rows + 0] = 0.85;
  setRow(1, 20, 20, 10, 10);
  data[(4 + LABELS.indexOf("BELLY_EXPOSED")) * rows + 1] = 0.1; // below SCORE_THRESHOLD
  const meta = { width: 640, height: 480, input: 320 };
  const labels = postprocess(data, [1, channels, rows], meta);
  const { old, now } = parity("synthetic detector tensor", labels);
  check("synthetic tensor verdict explicit", old.verdict === "explicit" && now.verdict === "explicit");
  const ev = evidenceFromLabels(labels, { inputDims: [640, 480] });
  check("regions preserved", ev.regions.length === labels.length && ev.regions[0].label === labels[0].class);
  check("input dims preserved", ev.inputDims[0] === 640 && ev.inputDims[1] === 480);
  check("provider identity preserved", ev.provider === "nudenet-320n" && ev.model === "nudenet-320n" && ev.modelVersion === "v0.14.1");
  const fresh = validateFreshResult(
    { verdict: old.verdict, explicit_score: old.explicit_score, suggestive_score: old.suggestive_score, evidence: ev },
    "medium"
  );
  check("fresh result with matching evidence validates", fresh === null);
}

console.log("golden parity: evidence category mismatch rejected");
{
  const ev = evidenceFromLabels([{ class: "FEMALE_BREAST_EXPOSED", score: 0.9 }]);
  const tampered = { ...ev, category: "safe" };
  const result = verdictFromEvidence(tampered);
  check("tampered category cannot be safe", result.error === "inconsistent-evidence" && result.verdict === undefined);
  const fresh = validateFreshResult(
    { verdict: "safe", explicit_score: 0.9, suggestive_score: 0, evidence: tampered },
    "medium"
  );
  check("tampered fresh result rejected", fresh && fresh.error !== undefined);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
