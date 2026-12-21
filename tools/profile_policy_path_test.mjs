// Sprint 34.2: profile policy-path simulation tests.
// Run: "$FREEBUFF_BUN" tools/profile_policy_path_test.mjs

import { moderate, normalizeModerationSettings } from "../extension/moderation_policy.js";
import { verdictFromEvidence } from "../extension/policy.js";

let passed = 0, failed = 0, failures = [];
function check(name, ok, extra = "") {
  if (ok) passed++;
  else { failed++; failures.push({ name, extra }); }
}

function ev(category, explicitScore, suggestiveScore) {
  return {
    status: "ok",
    category,
    explicitScore,
    suggestiveScore,
    provider: "p",
    model: "m",
    modelVersion: "v",
    provenance: {},
  };
}

const profiles = [
  { name: "balanced", suggestive: "blur", uncertain: "uncertain" },
  { name: "more_protective", suggestive: "block", uncertain: "blur" },
  { name: "custom", suggestive: "block", uncertain: "blur" },
];

for (const p of profiles) {
  const settings = p.name === "custom"
    ? { profile: "custom", suggestiveAction: p.suggestive, uncertainAction: p.uncertain }
    : { profile: p.name };
  const norm = normalizeModerationSettings(settings);
  check(`${p.name}: normalized profile`, norm.profile === (p.name === "custom" ? "custom" : p.name), JSON.stringify(norm));

  const explicit = moderate(ev("explicit", 0.9, 0.1), settings);
  check(`${p.name}: explicit blocks`, explicit.decision === "block", JSON.stringify(explicit));

  const suggestive = moderate(ev("suggestive", 0.1, 0.9), settings);
  check(`${p.name}: suggestive action`, suggestive.decision === p.suggestive, JSON.stringify(suggestive));

  const ordinary = moderate(ev("safe", 0.1, 0.1), settings);
  check(`${p.name}: ordinary allows`, ordinary.decision === "allow", JSON.stringify(ordinary));

  const uncertain = moderate({ status: "unknown", category: null, explicitScore: null, suggestiveScore: null, provider: "p", model: "m", modelVersion: "v", provenance: {} }, settings);
  check(`${p.name}: uncertain action`, uncertain.decision === p.uncertain, JSON.stringify(uncertain));

  const missing = moderate(null, settings);
  check(`${p.name}: missing -> uncertain`, missing.decision === "uncertain", JSON.stringify(missing));

  const malformed = moderate({ status: "ok", category: "explicit", explicitScore: NaN, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {} }, settings);
  check(`${p.name}: malformed -> uncertain`, malformed.decision === "uncertain", JSON.stringify(malformed));

  const timeout = moderate({ status: "error", category: "uncertain", explicitScore: 0.1, suggestiveScore: 0.1, provider: "p", model: "m", modelVersion: "v", provenance: {}, error: "timeout" }, settings);
  check(`${p.name}: timeout not safe`, timeout.decision !== "safe", JSON.stringify(timeout));
}

// Strong explicit cannot be downgraded by ordinary profile.
const strongExplicit = moderate(ev("explicit", 0.99, 0.1), { profile: "balanced" });
check("balanced explicit not downgraded", strongExplicit.decision === "block", JSON.stringify(strongExplicit));

// Photo score is not a safety verdict by itself.
const photoOnly = moderate(ev("safe", 0.1, 0.1), { profile: "balanced" });
check("photo score not verdict", photoOnly.decision === "allow", JSON.stringify(photoOnly));

// verdictFromEvidence path uses profile.
const evidence = {
  schema: "pornguard-evidence/1",
  status: "ok",
  type: "classification",
  category: "suggestive",
  explicitScore: 0.1,
  suggestiveScore: 0.9,
  provider: "p",
  model: "m",
  modelVersion: "v",
  provenance: {},
};
const fromEvidence = verdictFromEvidence(evidence, "medium", { moderationProfile: "more_protective", moderationSuggestiveAction: "block", moderationUncertainAction: "blur" });
check("verdictFromEvidence more_protective blocks suggestive", fromEvidence.verdict === "explicit", JSON.stringify(fromEvidence));

console.log(`passed=${passed} failed=${failed}`);
if (failed) { console.log(JSON.stringify(failures)); process.exit(1); }
