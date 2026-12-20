// Sprint 14 addendum: context-aware moderation and false-positive prevention.
// Run: "$FREEBUFF_BUN" tools/sprint14_context_moderation_test.mjs

import { moderate, MODERATION_POLICY_VERSION } from "../extension/moderation_policy.js";
import { aggregateFrameDecisions, suppressDuplicateFrames } from "../extension/temporal_moderation.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("context moderation: ordinary content stays allowed");
{
  const ev = { status: "ok", category: "safe", explicitScore: 0.1, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev, { profile: "balanced", suggestiveAction: "blur" });
  check("ordinary image is allowed", d.decision === "allow", JSON.stringify(d));
  check("ordinary reason code present", d.reasonCode === "ordinary-content", JSON.stringify(d));
  check("provider provenance present", d.provider === "p" && d.model === "m", JSON.stringify(d));
}

console.log("context moderation: clothing alone is not explicit");
{
  const ev = { status: "ok", category: "safe", explicitScore: 0.95, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  // Even a high explicit score without explicit category must not block.
  const d = moderate(ev, { profile: "balanced" });
  check("non-explicit category is not blocked", d.decision !== "block", JSON.stringify(d));
}

console.log("context moderation: suggestive is configurable");
{
  const ev = { status: "ok", category: "suggestive", explicitScore: 0.1, suggestiveScore: 0.8, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const blur = moderate(ev, { suggestiveAction: "blur" });
  const block = moderate(ev, { suggestiveAction: "block" });
  const allow = moderate(ev, { suggestiveAction: "allow" });
  check("suggestive defaults to blur", blur.decision === "blur", JSON.stringify(blur));
  check("suggestive can block", block.decision === "block", JSON.stringify(block));
  check("suggestive can allow", allow.decision === "allow", JSON.stringify(allow));
  check("suggestive reason code present", blur.reasonCode === "suggestive-blurred", JSON.stringify(blur));
}

console.log("context moderation: explicit blocks");
{
  const ev = { status: "ok", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev, { profile: "balanced" });
  check("explicit content blocks", d.decision === "block", JSON.stringify(d));
  check("explicit reason code", d.reasonCode === "explicit-content", JSON.stringify(d));
}

console.log("context moderation: unknown stays unknown");
{
  const ev = { status: "unknown", category: null, explicitScore: null, suggestiveScore: null, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev, { profile: "balanced" });
  check("unknown is not safe", d.decision !== "allow", JSON.stringify(d));
  check("unknown is not a block", d.decision !== "block", JSON.stringify(d));
  check("unknown reason code", d.reasonCode === "insufficient-evidence", JSON.stringify(d));
}

console.log("context moderation: invalid stays uncertain");
{
  const d = moderate(null, { profile: "balanced" });
  check("invalid evidence is uncertain", d.decision === "uncertain", JSON.stringify(d));
  check("invalid reason code", d.reasonCode === "invalid-evidence", JSON.stringify(d));
}

console.log("context moderation: low confidence explicit is uncertain");
{
  const ev = { status: "ok", category: "explicit", explicitScore: 0.1, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev, { profile: "balanced" });
  check("low confidence explicit is uncertain", d.decision === "uncertain", JSON.stringify(d));
}

console.log("temporal: duplicate frames suppressed");
{
  const frames = [{ frameHash: "a", decision: "allow" }, { frameHash: "a", decision: "block" }, { frameHash: "b", decision: "allow" }];
  const unique = suppressDuplicateFrames(frames);
  check("duplicate removed", unique.length === 2, String(unique.length));
}

console.log("temporal: majority block");
{
  const frames = [
    { frameHash: "a", decision: "block" },
    { frameHash: "b", decision: "block" },
    { frameHash: "c", decision: "allow" },
  ];
  const r = aggregateFrameDecisions(frames);
  check("majority block", r.decision === "block", JSON.stringify(r));
}

console.log("temporal: all allow");
{
  const frames = [
    { frameHash: "a", decision: "allow" },
    { frameHash: "b", decision: "allow" },
  ];
  const r = aggregateFrameDecisions(frames);
  check("all allow", r.decision === "allow", JSON.stringify(r));
}

console.log("temporal: empty is uncertain");
{
  const r = aggregateFrameDecisions([]);
  check("empty uncertain", r.decision === "uncertain", JSON.stringify(r));
  check("empty reason", r.reasonCode === "insufficient-frames", JSON.stringify(r));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);