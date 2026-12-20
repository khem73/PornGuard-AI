// Sprint 18 model consensus test.
import { fusePredictions, isAmbiguousPrediction } from "../extension/model_consensus.js";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const agree = fusePredictions([
  { modelId: "a", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1 },
  { modelId: "b", category: "explicit", explicitScore: 0.8, suggestiveScore: 0.2 },
]);
check("agreement explicit", agree.category === "explicit" && !agree.disagreed);

const disagree = fusePredictions([
  { modelId: "a", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1 },
  { modelId: "b", category: "safe", explicitScore: 0.1, suggestiveScore: 0.1 },
]);
check("disagreement becomes uncertain", disagree.category === "uncertain" && disagree.disagreed === true);
check("disagreement not safe", disagree.category !== "safe");

const empty = fusePredictions([]);
check("empty becomes uncertain", empty.category === "uncertain");

const unsupported = fusePredictions([{ modelId: "a", category: "safe", supported: false }]);
check("unsupported becomes uncertain", unsupported.category === "uncertain" && unsupported.supported === false);

const mixed = fusePredictions([
  { modelId: "a", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1 },
  { modelId: "b", category: "uncertain", explicitScore: null, suggestiveScore: null },
]);
check("success plus uncertain stays uncertain", mixed.category === "uncertain");
check("success plus uncertain is not agreement", mixed.reasonCode !== "model-agreement");
check("ambiguous near threshold", isAmbiguousPrediction({ category: "explicit", explicitScore: 0.52, suggestiveScore: 0.1 }, { explicitThreshold: 0.5, ambiguityMargin: 0.1 }) === true);
check("clear not ambiguous", isAmbiguousPrediction({ category: "explicit", explicitScore: 0.95, suggestiveScore: 0.1 }, { explicitThreshold: 0.5, ambiguityMargin: 0.1 }) === false);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
