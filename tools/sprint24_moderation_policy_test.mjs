// Sprint 24: moderation policy tests.
// Run: "$FREEBUFF_BUN" tools/sprint24_moderation_policy_test.mjs

import { readFileSync } from "node:fs";
import { notsosafetyVerdict, createApprovedMapping } from "../extension/notsosafety_policy.js";
import { moderate, interpretEvidence, normalizeModerationSettings } from "../extension/moderation_policy.js";
import { makeEvidence } from "../extension/evidence.js";

let pass=0, fail=0;
function check(n,ok,e=""){ if(ok){pass++;console.log("  ok   "+n);}else{fail++;console.log("  FAIL "+n+(e?" -> "+e:""));} }

// Photo is not a safe/unsafe score: high photo score changes threshold branch but verdict still explicit if explicit high.
{
  const r = notsosafetyVerdict(0.9, 0.1, 0.95, "medium");
  check("high photo + high explicit => explicit", r.verdict === "explicit");
  const r2 = notsosafetyVerdict(0.05, 0.1, 0.95, "medium");
  check("high photo + low scores => safe", r2.verdict === "safe");
}
// Violence flag never auto-blocks (violence is not an adult verdict).
{
  const r = notsosafetyVerdict(0.05, 0.1, 0.5, "medium");
  check("violence flag false", r.violenceFlagged === false);
}
// Missing scores rejected.
{
  check("missing explicit rejected", notsosafetyVerdict(null, 0.1, 0.5, "medium").error === "invalid-score");
  check("missing suggestive rejected", notsosafetyVerdict(0.1, null, 0.5, "medium").error === "invalid-score");
  check("missing photo rejected", notsosafetyVerdict(0.1, 0.1, null, "medium").error === "invalid-score");
}
// Malformed evidence -> uncertain.
{
  const ev = makeEvidence({ provider: "notsosafety-nano-experimental", model: "notsosafety-nano", modelVersion: "v0.10-preview", status: "error", error: "inference-timeout", category: null, explicitScore: null, suggestiveScore: null, classes: [], provenance: { revision: "2b91a4a71e722fd2029d9a6d06f63022a8750fe5" } });
  const m = moderate(ev, { moderationProfile: "balanced", moderationSuggestiveAction: "blur", moderationUncertainAction: "uncertain" });
  check("timeout evidence -> uncertain/blur not safe", m.decision === "uncertain" || m.decision === "blur");
  check("not allow", m.decision !== "allow");
}
// Force uncertain never safe.
{
  const ev = makeEvidence({ provider: "notsosafety-nano-experimental", model: "notsosafety-nano", modelVersion: "v0.10-preview", status: "ok", category: "safe", explicitScore: 0.05, suggestiveScore: 0.05, classes: [{label:"vision/sexual/explicit",score:0.05}], provenance: { revision: "2b91a4a71e722fd2029d9a6d06f63022a8750fe5" } });
  const m = moderate(ev, { moderationProfile: "balanced", moderationSuggestiveAction: "blur", moderationUncertainAction: "uncertain", forceUncertain: true });
  check("force uncertain not allow", m.decision !== "allow");
}
// Settings survive: normalizeModerationSettings defaults.
{
  const s = normalizeModerationSettings({});
  check("default profile balanced", s.moderationProfile === "balanced");
  check("default suggestive blur", s.moderationSuggestiveAction === "blur");
  check("default uncertain uncertain", s.moderationUncertainAction === "uncertain");
}
// interpretEvidence: high explicit stays explicit; high suggestive stays suggestive.
{
  const ev = makeEvidence({ provider: "x", model: "m", modelVersion: "v", status: "ok", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1, classes: [], provenance: {} });
  check("interpret explicit", interpretEvidence(ev).category === "explicit");
}

console.log(`\nSprint 24 policy tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
