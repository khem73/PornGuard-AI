// Sprint 21: NotSoSafety production engine integration tests.
// Run: "$FREEBUFF_BUN" tools/sprint21_notsosafety_engine_test.mjs

import { readFileSync } from "node:fs";
import {
  NOTSOSAFETY_REVISION,
  NOTSOSAFETY_VERSION,
  NOTSOSAFETY_EXPECTED_SHA256,
  NOTSOSAFETY_EXPECTED_SIZE,
  NOTSOSAFETY_LABELS,
  NOTSOSAFETY_PROVIDER_ID,
} from "../extension/notsosafety_manifest.js";
import { MODEL_CANDIDATES, validateModelCapability } from "../extension/model_capabilities.js";
import { listAllowlistedProviders, isAllowlistedProvider } from "../extension/provider_factory.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const modelSrc = readFileSync("extension/model_notsosafety.js", "utf8");
const offscreenSrc = readFileSync("extension/offscreen.js", "utf8");
const factorySrc = readFileSync("extension/provider_factory.js", "utf8");

// 1. Model acquisition identity.
check("revision pinned", NOTSOSAFETY_REVISION === "2b91a4a71e722fd2029d9a6d06f63022a8750fe5");
check("version pinned", NOTSOSAFETY_VERSION === "v0.10-preview");
check("sha pinned", NOTSOSAFETY_EXPECTED_SHA256 === "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675");
check("size pinned", NOTSOSAFETY_EXPECTED_SIZE === 19870256);
check("four labels in order", JSON.stringify(NOTSOSAFETY_LABELS) === JSON.stringify(["vision/sexual/explicit","vision/violence/gore","vision/sexual/suggestive","vision/medium/photo"]));

// 2. Hash verification present.
check("loader fetches model", modelSrc.includes("chrome.runtime.getURL(AI_CONFIG.modelFile)"));
check("loader computes sha256", modelSrc.includes("sha256Hex(bytes)"));
check("loader compares sha", modelSrc.includes("model-sha-mismatch"));
check("loader compares size", modelSrc.includes("model-size-mismatch"));

// 3. Wrong hash / wrong size (source-level rejection).
check("sha mismatch throws", modelSrc.includes("throw new Error(\"model-sha-mismatch\")"));
check("size mismatch throws", modelSrc.includes("throw new Error(\"model-size-mismatch\")"));

// 4. Invalid ONNX output shape / class count.
check("input name validated", modelSrc.includes("invalid-model-contract:input"));
check("output name validated", modelSrc.includes("invalid-model-contract:output"));
check("output shape validated", modelSrc.includes("invalid-model-output-shape"));
check("output count validated", modelSrc.includes("invalid-model-output-count"));
check("invalid scores validated", modelSrc.includes("invalid-model-output"));

// 5. Model unavailable state.
check("offscreen tracks unavailable", offscreenSrc.includes("let unavailable"));
check("model-free path returns unavailable", offscreenSrc.includes("ai-unavailable"));
check("status exposes unavailable", offscreenSrc.includes("unavailable,"));

// 6. Session init failure + cleanup.
check("load catches errors", modelSrc.includes("} catch (err) {"));
check("created session released on failure", modelSrc.includes("created.release()"));
check("session nulled on failure", modelSrc.includes("session = null;"));
check("dispose releases session", modelSrc.includes("session.release()"));
check("dispose nulls session", modelSrc.includes("session = null;\n    canvas = null;"));

// 7. Single reusable session (no create per classify).
const createCount = (modelSrc.match(/InferenceSession\.create/g) || []).length;
check("session created only in load", createCount === 1);
check("classify does not create session", !modelSrc.split("async function classify")[1].includes("InferenceSession.create"));

// 8. Repeated inference reuses session (classify calls load).
check("classify awaits load", modelSrc.includes("const model = await load();"));

// 9. Provider registration.
check("only notsosafety allowlisted", JSON.stringify(listAllowlistedProviders()) === JSON.stringify(["notsosafety-nano-experimental"]));
check("provider allowlisted", isAllowlistedProvider("notsosafety-nano-experimental"));
check("nudenet not allowlisted", !isAllowlistedProvider("nudenet-320n"));

// 10. Capability compatibility.
const cap = MODEL_CANDIDATES["notsosafety-nano"];
const capCheck = validateModelCapability(cap);
check("capability validates", capCheck.ok, JSON.stringify(capCheck.errors));
check("four raw labels", cap.rawOutputLabels.length === 4);
check("scene context false", cap.capabilities.sceneContext === false);

// 11. Offscreen messaging.
check("classifyBytes handled", offscreenSrc.includes('msg.type === "classifyBytes"'));
check("status handled", offscreenSrc.includes('msg.type === "status"'));
check("warmUp handled", offscreenSrc.includes('msg.type === "warmUp"'));
check("provider from config not message", factorySrc.includes("config.provider") && !factorySrc.includes("msg.provider"));

// 12. Timeout and recovery.
check("inference timeout constant", offscreenSrc.includes("INFERENCE_TIMEOUT_MS = 10000"));
check("stalled provider tracking", offscreenSrc.includes("stalledProvider"));
check("retire provider on late result", offscreenSrc.includes("retireProvider(active)"));
check("provider generation", offscreenSrc.includes("providerGeneration"));

// 13. No false success when model absent.
check("isReady checks session", modelSrc.includes("isReady: () => Boolean(session)"));

console.log(`\nSprint 21 engine tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
