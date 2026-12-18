// Test the diagnostics buildType label for both build kinds.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/diagnostics_build_type_test.mjs

import { buildDiagnostic as buildModelBacked } from "../extension/diagnostics.js";
import { buildDiagnostic as buildModelFree } from "../dev/model-free/extension/diagnostics.js";

let pass = 0;
let fail = 0;

function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

console.log("diagnostics: model-backed build");
{
  const report = buildModelBacked({
    settings: { enabled: true, blockAdult: true, customBlock: [], allowList: [] },
    engine: { ruleCount: 10 },
    aiAvailable: true,
    extensionVersion: "0.14.1",
  });
  check("buildType is model-backed", report.buildType === "model-backed", report.buildType);
  check("aiAvailable stays separate", report.aiAvailable === true);
}

console.log("diagnostics: model-free build");
{
  const report = buildModelFree({
    settings: { enabled: true, blockAdult: true, customBlock: [], allowList: [] },
    engine: { ruleCount: 10 },
    aiAvailable: false,
    extensionVersion: "0.14.1",
  });
  check("buildType is model-free", report.buildType === "model-free", report.buildType);
  check("aiAvailable stays separate", report.aiAvailable === false);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);