// V026 registration conformance tests.
// Runs the mandatory conformance suite for:
//  - the production-equivalent synthetic NudeNet adapter,
//  - the existing conforming mock provider,
//  - Owen XS synthetic (research only),
//  - NotSoSafety Nano synthetic (research only),
//  - hypothetical synthetic-grid adapter (test only),
// and verifies the adapter acceptance gate.

import { runMandatoryConformance, evaluateAdapterAcceptanceGate } from "./v026_provider_conformance.mjs";
import { createConformingMockProvider } from "./v025_provider_conformance.mjs";
import {
  createNudenetSyntheticProvider,
  createOwenSyntheticProvider,
  createNanoSyntheticProvider,
  createHypotheticalSyntheticProvider,
  NUDENET_SYNTHETIC_META,
  OWEN_SYNTHETIC_META,
  NANO_SYNTHETIC_META,
  SYNTHETIC_SYNTHETIC_META,
} from "./v026_adapters.mjs";
import { EVIDENCE_SCHEMA } from "../extension/evidence.js";

function wrapMock(provider) {
  if (!provider) return null;
  provider.model = "mock-model";
  provider.modelVersion = "v1.0";
  provider.evidenceSchema = EVIDENCE_SCHEMA;
  provider.capabilities = { input: "image-bytes", output: "classification", regions: false, wholeImage: true };
  return provider;
}

const suites = [
  {
    name: "nudenet-320n synthetic",
    policyApproved: true,
    expected: {
      providerId: NUDENET_SYNTHETIC_META.id,
      model: NUDENET_SYNTHETIC_META.model,
      modelVersion: NUDENET_SYNTHETIC_META.modelVersion,
    },
    createProvider: (scenario, opts) => createNudenetSyntheticProvider(scenario, opts),
  },
  {
    name: "mock-conformance",
    policyApproved: true,
    expected: { providerId: "mock-conformance", model: "mock-model", modelVersion: "v1.0" },
    createProvider: (scenario, opts) => wrapMock(createConformingMockProvider(scenario, opts)),
  },
  {
    name: "owen-xs synthetic (research)",
    policyApproved: false,
    expected: {
      providerId: OWEN_SYNTHETIC_META.id,
      model: OWEN_SYNTHETIC_META.model,
      modelVersion: OWEN_SYNTHETIC_META.modelVersion,
    },
    createProvider: (scenario, opts) => createOwenSyntheticProvider(scenario, opts),
  },
  {
    name: "notsosafety-vision-nano synthetic (research)",
    policyApproved: false,
    expected: {
      providerId: NANO_SYNTHETIC_META.id,
      model: NANO_SYNTHETIC_META.model,
      modelVersion: NANO_SYNTHETIC_META.modelVersion,
    },
    createProvider: (scenario, opts) => createNanoSyntheticProvider(scenario, opts),
  },
  {
    name: "synthetic-grid-v1 hypothetical",
    policyApproved: true,
    expected: {
      providerId: SYNTHETIC_SYNTHETIC_META.id,
      model: SYNTHETIC_SYNTHETIC_META.model,
      modelVersion: SYNTHETIC_SYNTHETIC_META.modelVersion,
    },
    createProvider: (scenario, opts) => createHypotheticalSyntheticProvider(scenario, opts),
  },
];

let totalPassed = 0;
let totalFailed = 0;
let totalRequests = 0;
const records = [];

for (const suite of suites) {
  const result = await runMandatoryConformance(suite);
  totalPassed += result.passed;
  totalFailed += result.failed;
  totalRequests += result.requests;
  console.log(`\n${result.name}: ${result.passed} passed, ${result.failed} failed, ${result.requests} requests`);
  if (!result.ok) {
    for (const c of result.checks) {
      if (!c.ok) console.log(`  FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
    }
  }
  records.push({
    providerId: suite.expected.providerId,
    conformanceTest: true,
    passed: result.ok,
    metadataOk: result.checks.some((c) => c.label === "A provider descriptor is valid" && c.ok),
    productionReady: suite.expected.providerId === "nudenet-320n",
  });
}

// The adapter acceptance gate must reject missing or failed conformance.
const gateChecks = [];
function check(label, ok, detail = "") {
  gateChecks.push({ label, ok: Boolean(ok), detail: String(detail) });
}
const registeredOnly = ["nudenet-320n"];
const goodGate = evaluateAdapterAcceptanceGate(records, { registeredProviders: registeredOnly });
check("gate accepts NudeNet with conformance test", goodGate.ok === true, goodGate.failures.join("; "));
const missingTest = evaluateAdapterAcceptanceGate(
  [{ providerId: "nudenet-320n", conformanceTest: false, passed: true, productionReady: true }],
  { registeredProviders: registeredOnly }
);
check(
  "gate rejects adapter without conformance test",
  missingTest.ok === false && missingTest.failures.some((f) => f.includes("missing conformance test")),
  missingTest.failures.join("; ")
);
const failedRun = evaluateAdapterAcceptanceGate(
  [{ providerId: "nudenet-320n", conformanceTest: true, passed: false }],
  { registeredProviders: registeredOnly }
);
check(
  "gate rejects failed conformance",
  failedRun.ok === false && failedRun.failures.some((f) => f.includes("not passed")),
  failedRun.failures.join("; ")
);
const missingRecord = evaluateAdapterAcceptanceGate([], { registeredProviders: registeredOnly });
check(
  "gate rejects registered provider with no record",
  missingRecord.ok === false && missingRecord.failures.some((f) => f.includes("missing adapter record")),
  missingRecord.failures.join("; ")
);
const unregisteredReady = evaluateAdapterAcceptanceGate(
  [...records, { providerId: "owen-xs", conformanceTest: false, passed: false, productionReady: true }],
  { registeredProviders: registeredOnly }
);
check(
  "gate rejects production-ready research adapter without conformance",
  unregisteredReady.ok === false && unregisteredReady.failures.some((f) => f.includes("owen-xs")),
  unregisteredReady.failures.join("; ")
);
const researchGate = evaluateAdapterAcceptanceGate(
  records.filter((r) => r.providerId !== "nudenet-320n"),
  { registeredProviders: registeredOnly }
);
check(
  "gate fails when registered NudeNet record is absent even if research passes",
  researchGate.ok === false,
  researchGate.failures.join("; ")
);

const gateFailed = gateChecks.filter((c) => !c.ok);
for (const c of gateChecks) {
  if (!c.ok) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
}
console.log(
  `\nV026 conformance: ${totalPassed} passed, ${totalFailed} failed, ${totalRequests} requests; ` +
    `gate ${gateChecks.length - gateFailed.length}/${gateChecks.length}`
);
process.exit(totalFailed === 0 && gateFailed.length === 0 ? 0 : 1);
