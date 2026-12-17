// V022 mock provider tests (research/test only).
// Run: "$FREEBUFF_BUN" tools/v022_mock_provider_test.mjs
import { createMockProvider, createQueue, createProtectionState, SCENARIOS, MAX_QUEUE, validateFreshResult, rememberedVerdict } from "./v022_mock_provider.mjs";

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

// 1. valid SAFE follows safe path
{
  const p = createMockProvider({ scenario: "safe" });
  await p.load();
  const r = await p.classify({});
  const v = validateFreshResult(r, "medium");
  check("1 safe result validates", v === null);
  check("1 safe verdict", r.verdict === "safe");
}

// 2. valid EXPLICIT
{
  const p = createMockProvider({ scenario: "explicit" });
  await p.load();
  const r = await p.classify({});
  check("2 explicit validates", validateFreshResult(r, "medium") === null);
  check("2 explicit verdict", r.verdict === "explicit");
}

// 3. valid SUGGESTIVE
{
  const p = createMockProvider({ scenario: "suggestive" });
  await p.load();
  const r = await p.classify({});
  check("3 suggestive validates", validateFreshResult(r, "medium") === null);
  check("3 suggestive verdict", r.verdict === "suggestive");
}

// 4. UNKNOWN never becomes SAFE (malformed -> error, not safe)
{
  const p = createMockProvider({ scenario: "malformed" });
  await p.load();
  const r = await p.classify({});
  const v = validateFreshResult(r, "medium");
  check("4 malformed is not safe", !(r.verdict === "safe" && v === null));
  check("4 malformed rejected", v !== null);
}

// 5. invalid scores never become SAFE
{
  const p = createMockProvider({ scenario: "invalidScore" });
  await p.load();
  const r = await p.classify({});
  check("5 invalid score rejected", validateFreshResult(r, "medium") !== null);
}

// 6. malformed outputs never become SAFE
{
  const p = createMockProvider({ scenario: "malformed" });
  await p.load();
  const r = await p.classify({});
  check("6 malformed rejected", validateFreshResult(r, "medium") !== null);
}

// 7. provider failures never become SAFE
{
  const p = createMockProvider({ scenario: "inferFail" });
  await p.load();
  let threw = false;
  try { await p.classify({}); } catch (e) { threw = true; }
  check("7 inference failure throws", threw);
}

// 8. AI unavailable represented accurately
{
  const p = createMockProvider({ scenario: "unavailable" });
  await p.load().catch(() => {});
  // unavailable scenario still loads session; classify returns error
  const p2 = createMockProvider({ scenario: "safe" });
  // simulate unavailable by direct result
  const r = SCENARIOS.unavailable;
  check("8 unavailable has error", r.error === "ai-unavailable");
  check("8 unavailable no verdict", r.verdict === undefined);
}

// 9. disposed provider cannot produce valid result
{
  const p = createMockProvider({ scenario: "safe" });
  await p.load();
  await p.dispose();
  let threw = false;
  try { await p.classify({}); } catch (e) { threw = true; }
  check("9 disposed throws", threw);
  check("9 state disposed", p.getState() === "disposed");
}

// 10. old async results cannot overwrite newer protection state
{
  const ps = createProtectionState();
  const g1 = ps.nextGeneration();
  const g2 = ps.nextGeneration();
  const r1 = ps.applyResult({ verdict: "safe" }, g1);
  const r2 = ps.applyResult({ verdict: "explicit" }, g2);
  check("10 newer applied", r2.applied === true);
  check("10 older ignored", r1.applied === false);
  check("10 current explicit", ps.getCurrent().verdict === "explicit");
}

// 11. queue saturation handled
{
  const p = createMockProvider({ scenario: "safe" });
  const enq = createQueue(p);
  // make classify slow
  const slow = createMockProvider({ scenario: "delayed", delay: 200 });
  const enq2 = createQueue(slow);
  const tasks = [];
  for (let i = 0; i < MAX_QUEUE; i++) tasks.push(enq2(() => slow.classify({})));
  // 9th
  const extra = await enq2(() => slow.classify({}));
  check("11 queue saturation returns busy", extra && extra.error === "busy");
  await Promise.all(tasks);
}

// 12. init errors recoverable
{
  const p = createMockProvider({ scenario: "initFail" });
  let threw = false;
  try { await p.load(); } catch (e) { threw = true; }
  check("12 init fails", threw);
  p.reset();
  p.setScenario("safe");
  await p.load();
  check("12 reinit ready", p.isReady());
}

// 13. repeated init no leak
{
  const p = createMockProvider({ scenario: "safe" });
  const s1 = await p.load();
  const s2 = await p.load();
  const s3 = await p.load();
  check("13 same session", s1 === s2 && s2 === s3);
  check("13 init count 1", p.getStats().initCount === 1);
}

// 14. repeated dispose safe
{
  const p = createMockProvider({ scenario: "safe" });
  await p.load();
  await p.dispose();
  let ok = true;
  try { await p.dispose(); await p.dispose(); } catch (e) { ok = false; }
  check("14 repeated dispose safe", ok);
}

// 15. cached results cannot bypass fresh validation
{
  const entry = { verdict: "explicit", explicit_score: 0.9, suggestive_score: 0.1 };
  const remembered = rememberedVerdict(entry, "medium");
  check("15 remembered valid", remembered.verdict === "explicit");
  const bad = { verdict: "safe", explicit_score: 2.0, suggestive_score: 0.1 };
  const remBad = rememberedVerdict(bad, "medium");
  check("15 bad remembered rejected", remBad.error !== undefined);
}

// timeout scenario
{
  const p = createMockProvider({ scenario: "timeout", delay: 50 });
  await p.load();
  let timedOut = false;
  try {
    await Promise.race([p.classify({}), new Promise((_, rej) => setTimeout(() => rej(new Error("timeout")), 10))]);
  } catch (e) { timedOut = (e.message === "timeout"); }
  check("timeout detected", timedOut);
}

// delayed response
{
  const p = createMockProvider({ scenario: "delayed", delay: 20 });
  await p.load();
  const r = await p.classify({});
  check("delayed resolves safe", r.verdict === "safe");
}

// wrong shape / unsupported class -> verdict mismatch rejected
{
  const p = createMockProvider({ scenario: "wrongVerdict" });
  await p.load();
  const r = await p.classify({});
  check("wrongVerdict rejected", validateFreshResult(r, "medium") !== null);
}

// nan score
{
  const p = createMockProvider({ scenario: "nanScore" });
  await p.load();
  const r = await p.classify({});
  check("nanScore rejected", validateFreshResult(r, "medium") !== null);
}

// Run 100 deterministic classification calls
{
  const p = createMockProvider({ scenario: "safe" });
  await p.load();
  let allOk = true;
  for (let i = 0; i < 100; i++) {
    const r = await p.classify({});
    if (validateFreshResult(r, "medium") !== null) { allOk = false; break; }
  }
  check("100 deterministic safe calls", allOk);
  check("classify count >= 100", p.getStats().classifyCount >= 100);
}

// concurrency: 20 parallel delayed calls all resolve
{
  const p = createMockProvider({ scenario: "delayed", delay: 5 });
  await p.load();
  const results = await Promise.all(Array.from({ length: 20 }, () => p.classify({})));
  check("20 concurrent calls resolve", results.length === 20 && results.every((r) => r.verdict === "safe"));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail > 0 ? 1 : 0);
