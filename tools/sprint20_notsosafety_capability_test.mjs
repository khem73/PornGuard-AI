import { readFileSync } from "node:fs";
import { MODEL_CANDIDATES, validateModelCapability } from "../extension/model_capabilities.js";
import { listAllowlistedProviders, allowlistedProviderMetadata } from "../extension/provider_factory.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const cap = MODEL_CANDIDATES["notsosafety-nano"];
const result = validateModelCapability(cap);
check("notsosafety capability validates", result.ok, JSON.stringify(result.errors));
check("capability has artifact sha", cap.artifactSha256 === "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675");
check("capability has artifact size", cap.modelSizeBytes === 19870256);
check("capability raw labels present", Array.isArray(cap.rawOutputLabels) && cap.rawOutputLabels.length === 4);
check("capability scene context false", cap.capabilities.sceneContext === false && cap.capabilities.contextUnderstanding === false);

const meta = allowlistedProviderMetadata("notsosafety-nano-experimental");
check("provider is allowlisted", meta !== null);
const source = readFileSync("extension/provider_factory.js", "utf8");
check("provider factory declares capability id", source.includes('capabilityId: "notsosafety-nano"'));
check("provider factory validates capability", source.includes("validateModelCapability") && source.includes("invalid-capability-declaration"));


console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);