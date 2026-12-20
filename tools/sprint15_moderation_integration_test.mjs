// Sprint 15: end-to-end context moderation integration regression tests.
// Run: "$FREEBUFF_BUN" tools/sprint15_moderation_integration_test.mjs

import { moderate, MODERATION_POLICY_VERSION, normalizeModerationSettings, validateModerationSettings } from "../extension/moderation_policy.js";
import { aggregateFrameDecisions, suppressDuplicateFrames, createFrameQueue } from "../extension/temporal_moderation.js";
import { verdictFromEvidence } from "../extension/policy.js";
import { EVIDENCE_SCHEMA } from "../extension/evidence.js";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("settings: validation");
{
  const v = validateModerationSettings({ moderationProfile: "balanced", moderationSuggestiveAction: "blur", moderationUncertainAction: "uncertain" });
  check("valid settings pass", v.ok, JSON.stringify(v));
  const bad = validateModerationSettings({ moderationProfile: "nope", moderationSuggestiveAction: "delete" });
  check("invalid settings fail", !bad.ok, JSON.stringify(bad));
  const norm = normalizeModerationSettings({ profile: "strong" });
  check("strong defaults suggestive to block", norm.suggestiveAction === "block", JSON.stringify(norm));
  const norm2 = normalizeModerationSettings({ moderationExplicitThreshold: 2 });
  check("invalid threshold falls back", norm2.explicitThreshold === 0.5, JSON.stringify(norm2));
}

console.log("false positives: ordinary clothing cannot block");
{
  const cases = [
    { name: "fashion high explicit score but safe category", ev: { status: "ok", category: "safe", explicitScore: 0.99, suggestiveScore: 0.2, provider: "p", model: "m", modelVersion: "v", provenance: {} } },
    { name: "gym", ev: { status: "ok", category: "safe", explicitScore: 0.9, suggestiveScore: 0.3, provider: "p", model: "m", modelVersion: "v", provenance: {} } },
    { name: "swimwear", ev: { status: "ok", category: "safe", explicitScore: 0.85, suggestiveScore: 0.4, provider: "p", model: "m", modelVersion: "v", provenance: {} } },
  ];
  for (const c of cases) {
    const d = moderate(c.ev, { profile: "balanced" });
    check(c.name, d.decision !== "block", JSON.stringify(d));
  }
}

console.log("false positives: affection not porn");
{
  const ev = { status: "ok", category: "safe", explicitScore: 0.1, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev, { profile: "balanced" });
  check("ordinary affection allowed", d.decision === "allow", JSON.stringify(d));
}

console.log("edge: empty/invalid evidence");
{
  check("null -> uncertain", moderate(null).decision === "uncertain");
  check("empty object -> uncertain", moderate({}).decision === "uncertain");
  const nanEv = { status: "ok", category: "explicit", explicitScore: NaN, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  check("NaN score -> uncertain", moderate(nanEv).decision === "uncertain", JSON.stringify(moderate(nanEv)));
  const infEv = { status: "ok", category: "explicit", explicitScore: Infinity, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  check("Infinity score -> uncertain", moderate(infEv).decision === "uncertain", JSON.stringify(moderate(infEv)));
}

console.log("edge: conflicting/low confidence");
{
  const ev = { status: "ok", category: "explicit", explicitScore: 0.1, suggestiveScore: 0.9, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev, { profile: "balanced" });
  check("low confidence explicit -> uncertain", d.decision === "uncertain", JSON.stringify(d));
}

console.log("uncertain stays uncertain");
{
  const ev = { status: "unknown", category: null, explicitScore: null, suggestiveScore: null, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const d = moderate(ev);
  check("unknown -> uncertain (not safe)", d.decision === "uncertain" || d.decision === "blur");
  check("unknown not block", d.decision !== "block");
}

console.log("temporal: single uncertain frame does not flag video");
{
  const frames = [{ frameHash: "a", decision: "uncertain" }, { frameHash: "b", decision: "allow" }, { frameHash: "c", decision: "allow" }];
  const r = aggregateFrameDecisions(frames);
  check("not block", r.decision !== "block", JSON.stringify(r));
}

console.log("temporal: duplicate suppression bounded");
{
  const frames = Array.from({ length: 100 }, (_, i) => ({ frameHash: `f${i % 5}`, decision: "allow" }));
  const u = suppressDuplicateFrames(frames, 8);
  check("bounded to 8", u.length <= 8, String(u.length));
}

console.log("temporal: queue limit");
{
  const q = createFrameQueue(4);
  check("push 4 ok", q.push(1) && q.push(2) && q.push(3) && q.push(4));
  check("5th rejected", q.push(5) === false);
}

console.log("verdictFromEvidence integration");
{
  const ev = { schema: EVIDENCE_SCHEMA, status: "ok", type: "classification", category: "safe", explicitScore: 0.1, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} };
  const r = verdictFromEvidence(ev, "medium", { moderationProfile: "balanced" });
  check("ordinary -> safe verdict", r.verdict === "safe", JSON.stringify(r));
  check("reason code present", Array.isArray(r.reasons) && r.reasons.length > 0, JSON.stringify(r));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
