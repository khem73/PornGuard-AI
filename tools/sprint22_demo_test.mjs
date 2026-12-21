// Sprint 22: live demo integration tests.
// Run: "$FREEBUFF_BUN" tools/sprint22_demo_test.mjs

import { readFileSync } from "node:fs";

let pass = 0; let fail = 0;
function check(name, ok, extra="") {
  if (ok) { pass++; console.log("  ok   " + name); }
  else { fail++; console.log("  FAIL " + name + (extra ? " -> " + extra : "")); }
}

const html = readFileSync("extension/demo.html","utf8");
const js = readFileSync("extension/demo.js","utf8");
const css = readFileSync("extension/demo.css","utf8");
const manifest = readFileSync("extension/manifest.json","utf8");

check("demo html exists", html.length > 1000);
check("consumer manifest does not expose demo resources", !manifest.includes("demo.html") && !manifest.includes("demo.css") && !manifest.includes("demo.js"));
check("demo uses real inference path", js.includes('type: "classifyData"'));
check("demo does not hardcode scores", !js.includes("scores: [0.9, 0.9, 0.9, 0.9]"));
check("demo shows REAL MODEL INFERENCE", js.includes("REAL MODEL INFERENCE"));
check("demo shows SIMULATED", js.includes("(SIMULATED)"));
check("demo imports MODERATION_POLICY_VERSION", js.includes("MODERATION_POLICY_VERSION"));
check("demo verifies artifact sha", js.includes("NOTSOSAFETY_EXPECTED_SHA256"));
check("demo shows revision", js.includes("NOTSOSAFETY_REVISION"));
check("demo uses example.test", js.includes("example.test"));
check("demo css has real badge", css.includes(".real"));
check("demo css has simulated badge", css.includes(".simulated"));

console.log(`\nSprint 22 demo tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
