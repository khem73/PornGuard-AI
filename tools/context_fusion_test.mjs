import { fuseModeration, normalizeContext, CONTEXT_FUSION_VERSION } from "../extension/context_fusion.js";
import { makeEvidence } from "../extension/evidence.js";

let passed = 0, failed = 0, failures = [];
function check(name, cond, detail) {
  if (cond) passed++; else { failed++; failures.push({ name, detail }); }
}

function ev(explicit, suggestive, category) {
  return makeEvidence({
    provider: "notsosafety-nano-experimental",
    model: "notsosafety-nano",
    modelVersion: "v0.10-preview",
    status: "ok",
    type: "multilabel",
    category: category || (explicit >= 0.9 ? "explicit" : suggestive >= 0.9 ? "suggestive" : "safe"),
    explicitScore: explicit,
    suggestiveScore: suggestive,
  });
}

const settings = { suggestiveThreshold: 0.5, explicitThreshold: 0.5, uncertainAction: "uncertain", suggestiveAction: "blur" };

// 1. Strong explicit never downgraded by ordinary context.
const strongCtx = { available: true, quality: "high", signals: { pageTitle: "family photos" }, keywords: { adult: 0, ordinary: 2 }, domainCategory: "general" };
const r1 = fuseModeration(ev(0.99, 0.1, "explicit"), strongCtx, settings);
check("strong explicit stays block", r1.decision === "block", JSON.stringify(r1));
check("strong explicit contribution", r1.contextContribution === "explicit-not-downgraded", JSON.stringify(r1));

// 2. Missing context not safe.
const r2 = fuseModeration(ev(0.3, 0.4, "safe"), null, settings);
check("missing context ordinary stays allow", r2.decision === "allow", JSON.stringify(r2));

const r3 = fuseModeration(ev(0.4, 0.6, "suggestive"), null, settings);
check("missing context suggestive not softened", r3.contextReasonCode === "missing-context-not-safe", JSON.stringify(r3));

// 3. Weak keyword matches do not trigger explicit.
const weakCtx = { available: true, quality: "low", signals: { pageTitle: "adult content keywords" }, keywords: { adult: 3, ordinary: 0 }, domainCategory: "general" };
const r4 = fuseModeration(ev(0.1, 0.2, "safe"), weakCtx, settings);
check("weak context does not block", r4.decision === "allow", JSON.stringify(r4));

// 4. Domain category does not determine every image.
const adultDomainCtx = { available: true, quality: "high", signals: { pageTitle: "news" }, keywords: { adult: 0, ordinary: 1 }, domainCategory: "adult" };
const r5 = fuseModeration(ev(0.1, 0.2, "safe"), adultDomainCtx, settings);
check("adult domain ordinary stays allow", r5.decision === "allow", JSON.stringify(r5));

// 5. Borderline suggestive can be softened by high-quality ordinary context.
const borderCtx = { available: true, quality: "high", signals: { pageTitle: "beach holiday" }, keywords: { adult: 0, ordinary: 2 }, domainCategory: "general" };
const r6 = fuseModeration(ev(0.2, 0.55, "suggestive"), borderCtx, settings);
check("borderline suggestive softened", r6.decision === "allow", JSON.stringify(r6));

// 6. Strong suggestive not softened.
const r7 = fuseModeration(ev(0.2, 0.95, "suggestive"), borderCtx, settings);
check("strong suggestive stays moderated", r7.decision !== "allow", JSON.stringify(r7));

// 7. Uncertain evidence stays uncertain.
const r8 = fuseModeration(makeEvidence({ provider: "notsosafety-nano-experimental", model: "notsosafety-nano", modelVersion: "v0.10-preview", status: "error", error: "boom" }), borderCtx, settings);
check("error evidence uncertain", r8.decision !== "allow", JSON.stringify(r8));

// 8. Conflicting evidence distinguishable: adult keywords in context don't override but reason recorded.
const conflictCtx = { available: true, quality: "high", signals: { pageTitle: "adult" }, keywords: { adult: 2, ordinary: 0 }, domainCategory: "general" };
const r9 = fuseModeration(ev(0.1, 0.2, "safe"), conflictCtx, settings);
check("adult keywords do not block ordinary", r9.decision === "allow", JSON.stringify(r9));
check("weak context ignored reason", r9.contextReasonCode === "weak-context-ignored", JSON.stringify(r9));

// 9. Missing context stays unknown for uncertain visual.
const r10 = fuseModeration(ev(0.4, 0.4, "uncertain" ), null, settings);
// ev category uncertain not standard; make evidence with category uncertain
const r10b = fuseModeration(makeEvidence({ provider: "notsosafety-nano-experimental", model: "notsosafety-nano", modelVersion: "v0.10-preview", status: "ok", type: "multilabel", category: "uncertain", explicitScore: 0.4, suggestiveScore: 0.4 }), null, settings);
check("uncertain stays uncertain", r10b.decision !== "allow", JSON.stringify(r10b));

console.log(`passed=${passed} failed=${failed}`);
if (failed) { console.log(JSON.stringify(failures, null, 2)); process.exit(1); }
