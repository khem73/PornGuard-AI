// Sprint 18 model capability contract test.
import { validateModelCapability, makeModelCapability, scoreForLabel, MODEL_CANDIDATES } from "../extension/model_capabilities.js";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const cap = makeModelCapability({
  modelId: "test-model",
  revision: "r1",
  architecture: "test-arch",
  outputLabels: ["explicit", "suggestive"],
  classificationType: "multiclass",
  capabilities: { image: true, video: false },
  scoreSemantics: { type: "probability", calibrated: false },
  calibrationStatus: "uncalibrated",
  runtime: { backend: "wasm", onnxOpset: 13 },
  modelSizeBytes: 12345,
  hardwareBackends: ["wasm"],
  knownLimitations: ["test"],
  licence: { name: "MIT", distributionState: "private-dev" },
});

const v = validateModelCapability(cap);
check("valid capability passes", v.ok, v.errors.join(","));
check("missing label returns null not zero", scoreForLabel(cap, { explicit: 0.2 }, "suggestive") === null);
check("present label returns score", scoreForLabel(cap, { explicit: 0.2 }, "explicit") === 0.2);
check("invalid capability fails", !validateModelCapability({}).ok);
check("candidates present", Object.keys(MODEL_CANDIDATES).length >= 3);
check("notsosafety candidate valid", validateModelCapability(MODEL_CANDIDATES["notsosafety-nano"]).ok);
check("nudenet has 18 raw labels", MODEL_CANDIDATES["nudenet-320n"].rawOutputLabels.length === 18);
check("nudenet no scene context", MODEL_CANDIDATES["nudenet-320n"].capabilities.sceneContext === false);
check("nudenet artifact sha preserved", MODEL_CANDIDATES["nudenet-320n"].artifactSha256 === "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f");

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
