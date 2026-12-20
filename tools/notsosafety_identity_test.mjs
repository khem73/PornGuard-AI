import * as manifest from "../extension/notsosafety_manifest.js";
import * as policy from "../extension/notsosafety_policy.js";
import { readFileSync } from "node:fs";
const json = JSON.parse(readFileSync("manifests/notsosafety-nano-v5.1.json", "utf8"));

let pass = 0, fail = 0;
function check(name, cond) { if (cond) { pass++; console.log("PASS", name); } else { fail++; console.log("FAIL", name); } }

check("revision", manifest.NOTSOSAFETY_REVISION === "2b91a4a71e722fd2029d9a6d06f63022a8750fe5");
check("artifact sha", manifest.NOTSOSAFETY_EXPECTED_SHA256 === "f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba");
check("size", manifest.NOTSOSAFETY_EXPECTED_SIZE === 10200625);
check("policy mapping version defined", typeof policy.NOTSOSAFETY_POLICY_MAPPING_VERSION === "string");
check("provider id defined", policy.NOTSOSAFETY_PROVIDER_ID === "notsosafety-nano-experimental");
check("json revision", json.pinnedRevision === manifest.NOTSOSAFETY_REVISION);
check("json size", json.artifact.sizeBytes === manifest.NOTSOSAFETY_EXPECTED_SIZE);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);