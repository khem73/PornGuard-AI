// V025 provider conformance suite runner.
// Runs the reusable framework plus at least 200 deterministic mock-provider
// requests, including concurrent batches and failure cases.
import {
  runProviderConformance,
  createConformingMockProvider,
  classifyThroughPolicy,
  MAX_QUEUE,
} from "./v025_provider_conformance.mjs";
import { createQueue } from "../extension/queue.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log("  ok   " + name);
  } else {
    fail += 1;
    console.log("  FAIL " + name + (extra ? " -> " + extra : ""));
  }
}

const expected = { providerId: "mock-conformance", model: "mock-model", modelVersion: "v1.0" };
const createProvider = (scenario = "safe", opts = {}) =>
  createConformingMockProvider(scenario, { ...opts, ...expected });

const suite = await runProviderConformance({
  name: "mock-conformance",
  createProvider,
  expected,
});

for (const item of suite.checks) {
  check(item.label, item.ok, item.detail);
}
console.log(`\nConformance suite: ${suite.passed} passed, ${suite.failed} failed, ${suite.requests} classify calls`);
check("conformance suite has no failures", suite.failed === 0);

// ------------------------------------------------ 200 deterministic requests
console.log("\n200-request deterministic workload");
{
  const provider = createConformingMockProvider("safe", expected);
  await provider.load();

  const scenarios = ["safe", "explicit", "suggestive", "unknown", "error", "malformed", "invalidScore", "wrongDims", "unsupportedClass"];
  let total = 0;
  let valid = 0;
  let neverSafe = 0;
  let failures = 0;
  const verdictCounts = { safe: 0, explicit: 0, suggestive: 0 };

  // 180 sequential mixed requests.
  for (let i = 0; i < 180; i += 1) {
    const scenario = scenarios[i % scenarios.length];
    provider.setScenario(scenario);
    total += 1;
    const r = await classifyThroughPolicy(provider, { sensitivity: "medium" }, expected);
    if (r.evidenceError === null && r.verdict && r.freshError === null) {
      valid += 1;
      verdictCounts[r.verdict] = (verdictCounts[r.verdict] || 0) + 1;
    } else if (r.verdict !== "safe") {
      neverSafe += 1;
    } else {
      failures += 1;
    }
  }

  // 16 concurrent valid requests through the shared serial queue in two
  // batches equal to the queue limit (8 each).
  provider.setScenario("safe");
  const queue = createQueue(MAX_QUEUE);
  const concurrent = [];
  for (let i = 0; i < MAX_QUEUE; i += 1) concurrent.push(queue.enqueue(() => classifyThroughPolicy(provider, { sensitivity: "medium" }, expected)));
  const batch1 = await Promise.all(concurrent);
  total += batch1.length;
  valid += batch1.filter((r) => r.evidenceError === null && r.verdict === "safe" && r.freshError === null).length;

  const concurrent2 = [];
  for (let i = 0; i < MAX_QUEUE; i += 1) concurrent2.push(queue.enqueue(() => classifyThroughPolicy(provider, { sensitivity: "medium" }, expected)));
  const batch2 = await Promise.all(concurrent2);
  total += batch2.length;
  valid += batch2.filter((r) => r.evidenceError === null && r.verdict === "safe" && r.freshError === null).length;

  // 4 concurrent failing requests.
  provider.setScenario("inferFail");
  const failBatch = await Promise.all(
    Array.from({ length: 4 }, () => classifyThroughPolicy(provider, { sensitivity: "medium" }, expected))
  );
  total += failBatch.length;
  neverSafe += failBatch.filter((r) => r.threw && r.verdict !== "safe").length;

  check("at least 200 requests were run", total >= 200, String(total));
  check("valid requests passed the evidence boundary", valid === (180 / scenarios.length) * 3 + MAX_QUEUE * 2, `${valid}`);
  check("invalid requests never became safe", neverSafe === 180 - (180 / scenarios.length) * 3 + 4, `${neverSafe}`);
  check("no invalid request leaked as safe", failures === 0, String(failures));
  check("verdict counts include explicit and suggestive", verdictCounts.explicit > 0 && verdictCounts.suggestive > 0 && verdictCounts.safe > 0);
  console.log(`  requests=${total} valid=${valid} rejectedOrNotSafe=${neverSafe} verdicts=${JSON.stringify(verdictCounts)}`);
  await provider.dispose();
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
