// Sprint 16 reliability/regression tests.
// Run: "$FREEBUFF_BUN" tools/sprint16_reliability_test.mjs

import { aggregateFrameDecisions, suppressDuplicateFrames, createFrameQueue } from "../extension/temporal_moderation.js";
import { moderate } from "../extension/moderation_policy.js";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("temporal: alternating results preserve uncertainty");
{
  const frames = [
    { frameHash: "a", decision: "allow" },
    { frameHash: "b", decision: "uncertain" },
    { frameHash: "c", decision: "allow" },
  ];
  const r = aggregateFrameDecisions(frames);
  check("not block", r.decision !== "block", JSON.stringify(r));
}

console.log("temporal: isolated spike does not block");
{
  const frames = [
    { frameHash: "a", decision: "allow" },
    { frameHash: "b", decision: "allow" },
    { frameHash: "c", decision: "block" },
    { frameHash: "d", decision: "allow" },
  ];
  const r = aggregateFrameDecisions(frames);
  check("single block not enough", r.decision !== "block", JSON.stringify(r));
}

console.log("temporal: sustained explicit blocks");
{
  const frames = [
    { frameHash: "a", decision: "block" },
    { frameHash: "b", decision: "block" },
    { frameHash: "c", decision: "block" },
    { frameHash: "d", decision: "allow" },
  ];
  const r = aggregateFrameDecisions(frames);
  check("sustained block", r.decision === "block", JSON.stringify(r));
}

console.log("temporal: stale frame results ignored by bounded history");
{
  const frames = Array.from({ length: 50 }, (_, i) => ({ frameHash: `f${i}`, decision: "allow" }));
  const r = aggregateFrameDecisions(frames, { maxFrames: 8 });
  check("bounded frames", r.uniqueFrameCount <= 8, JSON.stringify(r));
}

console.log("temporal: empty/missing frames uncertain");
{
  const r = aggregateFrameDecisions([]);
  check("empty uncertain", r.decision === "uncertain");
  const r2 = aggregateFrameDecisions(null);
  check("null uncertain", r2.decision === "uncertain");
}

console.log("moderation: invalid evidence never safe");
{
  check("null -> uncertain", moderate(null).decision === "uncertain");
  const ev = { status: "ok", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v" };
  const d = moderate(ev, { profile: "balanced" });
  check("explicit blocks", d.decision === "block");
}

console.log("queue: bounded");
{
  const q = createFrameQueue(2);
  check("push 2", q.push(1) && q.push(2));
  check("3rd rejected", q.push(3) === false);
  check("length 2", q.length() === 2);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
