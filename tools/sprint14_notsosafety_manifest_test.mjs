// Sprint 14 regression: model manifest constants and import contract.
// Run: "$FREEBUFF_BUN" tools/sprint14_notsosafety_manifest_test.mjs

import { readFileSync } from "node:fs";
import {
  NOTSOSAFETY_REVISION,
  NOTSOSAFETY_VERSION,
  NOTSOSAFETY_EXPECTED_SHA256,
  NOTSOSAFETY_EXPECTED_SIZE,
  NOTSOSAFETY_LABELS,
  NOTSOSAFETY_PROVIDER_ID,
} from "../extension/notsosafety_manifest.js";

const manifest = JSON.parse(readFileSync("manifests/notsosafety-nano-v5.1.json", "utf8"));

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

check("revision matches manifest", NOTSOSAFETY_REVISION === manifest.pinnedRevision, `${NOTSOSAFETY_REVISION} !== ${manifest.pinnedRevision}`);
check("sha256 matches manifest", NOTSOSAFETY_EXPECTED_SHA256 === manifest.artifact.sha256);
check("size matches manifest", NOTSOSAFETY_EXPECTED_SIZE === manifest.artifact.sizeBytes, `${NOTSOSAFETY_EXPECTED_SIZE} !== ${manifest.artifact.sizeBytes}`);
check("labels match manifest", JSON.stringify(NOTSOSAFETY_LABELS) === JSON.stringify(manifest.outputs[0].classOrder));
check("provider id is experimental", NOTSOSAFETY_PROVIDER_ID.includes("experimental"));

// Missing import regression: model_notsosafety.js must import the size constant.
const source = readFileSync("extension/model_notsosafety.js", "utf8");
check("model_notsosafety imports NOTSOSAFETY_EXPECTED_SIZE", source.includes("NOTSOSAFETY_EXPECTED_SIZE") && source.includes('from "./notsosafety_manifest.js"'));
check("size check exists in loader", source.includes("bytes.length !== NOTSOSAFETY_EXPECTED_SIZE"));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);