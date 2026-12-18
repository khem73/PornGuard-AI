// V026 adapter acceptance gate focused tests (no conformance run here).
import { evaluateAdapterAcceptanceGate } from "./v026_provider_conformance.mjs";
import { listAllowlistedProviders } from "../extension/provider_factory.js";

const checks = [];
function check(label, ok, detail = "") {
  checks.push({ label, ok: Boolean(ok), detail: String(detail) });
}

const registered = listAllowlistedProviders();
check("registry lists only NudeNet", JSON.stringify(registered) === JSON.stringify(["nudenet-320n"]), registered.join(","));

const ok = evaluateAdapterAcceptanceGate(
  [{ providerId: "nudenet-320n", conformanceTest: true, passed: true, metadataOk: true, productionReady: true }]
);
check("passing registered adapter accepted", ok.ok === true && ok.failures.length === 0, ok.failures.join("; "));

const noTest = evaluateAdapterAcceptanceGate([{ providerId: "nudenet-320n", conformanceTest: false, passed: true }]);
check(
  "adapter without conformance test fails",
  noTest.ok === false && noTest.failures.includes("nudenet-320n: missing conformance test"),
  noTest.failures.join("; ")
);

const noRecord = evaluateAdapterAcceptanceGate([]);
check(
  "adapter without any record fails",
  noRecord.ok === false && noRecord.failures.includes("nudenet-320n: missing adapter record"),
  noRecord.failures.join("; ")
);

const failed = evaluateAdapterAcceptanceGate([{ providerId: "nudenet-320n", conformanceTest: true, passed: false }]);
check(
  "failed conformance fails",
  failed.ok === false && failed.failures.includes("nudenet-320n: conformance not passed"),
  failed.failures.join("; ")
);

const badMeta = evaluateAdapterAcceptanceGate([
  { providerId: "nudenet-320n", conformanceTest: true, passed: true, metadataOk: false },
]);
check(
  "failed metadata check fails",
  badMeta.ok === false && badMeta.failures.includes("nudenet-320n: metadata check failed"),
  badMeta.failures.join("; ")
);

const researchOk = evaluateAdapterAcceptanceGate([
  { providerId: "nudenet-320n", conformanceTest: true, passed: true, metadataOk: true },
  { providerId: "synthetic-grid-v1", conformanceTest: true, passed: true, productionReady: false },
]);
check("research adapter passing does not fail gate", researchOk.ok === true, researchOk.failures.join("; "));

const researchReady = evaluateAdapterAcceptanceGate([
  { providerId: "nudenet-320n", conformanceTest: true, passed: true, metadataOk: true },
  { providerId: "owen-xs", conformanceTest: false, passed: false, productionReady: true },
]);
check(
  "production-ready adapter without test fails",
  researchReady.ok === false && researchReady.failures.includes("owen-xs: production-ready without conformance test"),
  researchReady.failures.join("; ")
);

const onlyResearch = evaluateAdapterAcceptanceGate(
  [{ providerId: "owen-xs", conformanceTest: true, passed: true }],
  { registeredProviders: [] }
);
check("empty registry accepts registered research records", onlyResearch.ok === true, onlyResearch.failures.join("; "));

const failedChecks = checks.filter((c) => !c.ok);
for (const c of checks) {
  if (!c.ok) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
}
console.log(`V026 adapter gate: ${checks.length - failedChecks.length} passed, ${failedChecks.length} failed`);
process.exit(failedChecks.length === 0 ? 0 : 1);
