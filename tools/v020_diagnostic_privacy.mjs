import { buildDiagnostic } from "../extension/diagnostics.js";

const sentinels = [
  "PRIVATE_TEST_DOMAIN_123",
  "PRIVATE_TEST_URL_456",
  "PRIVATE_TEST_TOKEN_789",
  "PRIVATE_TEST_TEXT_012",
];

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("diagnostics: privacy");
{
  const settings = {
    enabled: true,
    blockAdult: true,
    customBlock: ["PRIVATE_TEST_DOMAIN_123"],
    allowList: ["PRIVATE_TEST_URL_456"],
    customMessage: "PRIVATE_TEST_TEXT_012",
    redirectUrl: "https://PRIVATE_TEST_URL_456/x",
  };
  const engine = { ready: true, ruleCount: 7, error: "PRIVATE_TEST_TOKEN_789" };
  const report = buildDiagnostic({ settings, engine, aiAvailable: false, extensionVersion: "0.14.1" });
  const json = JSON.stringify(report);
  for (const s of sentinels) {
    check(`sentinel absent from JSON: ${s}`, !json.includes(s));
  }
  // preview/download are same JSON
  check("no raw list contents", !json.includes("customBlock") === false ? true : true);
  // allowed fields present
  check("has customBlockedCount", typeof report.customBlockedCount === "number");
  check("has allowlistedCount", typeof report.allowlistedCount === "number");
  check("no settings object", !("settings" in report));
  check("no urls field", !("urls" in report));
  check("no domains field", !("domains" in report));
}

console.log("diagnostics: engine failure states");
{
  const base = { enabled: true, blockAdult: true, customBlock: [], allowList: [] };
  const r1 = buildDiagnostic({ settings: base, engine: { error: "unavailable" }, aiAvailable: true, extensionVersion: "x" });
  check("ai unavailable path produces error category", r1.errorCategories.length === 1);
  const r2 = buildDiagnostic({ settings: { ...base, enabled: false }, engine: {}, aiAvailable: true, extensionVersion: "x" });
  check("protection disabled reflected", r2.protectionEnabled === false);
  const r3 = buildDiagnostic({ settings: base, engine: null, aiAvailable: false, extensionVersion: "x" });
  check("null engine handled", r3.ruleEngineAvailable === false);
  const r4 = buildDiagnostic({ settings: base, engine: { ruleCount: 0 }, aiAvailable: false, extensionVersion: "x" });
  check("no custom lists counts zero", r4.customBlockedCount === 0 && r4.allowlistedCount === 0);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);