import { validateBackup, BACKUP_SCHEMA_VERSION, SUPPORTED_BACKUP_VERSIONS } from "../extension/backup.js";
import { DEFAULTS, normalizeSettings } from "../extension/settings.js";

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("backup: custom keywords v2");

const kw = [
  { id: "k1", text: "bad phrase", enabled: true, scopes: ["url","title"], matchMode: "exact_phrase" },
  { id: "k2", text: "red blue", enabled: false, scopes: ["visible_text"], matchMode: "any_word" },
];
const v2 = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, customKeywords: kw } });
check("v2 backup accepted", v2.ok, JSON.stringify(v2.errors));
check("enabled state preserved", v2.ok && v2.settings.customKeywords[0].enabled === true);
check("disabled state preserved", v2.ok && v2.settings.customKeywords[1].enabled === false);
check("matchMode preserved", v2.ok && v2.settings.customKeywords[1].matchMode === "any_word");
check("scopes preserved", v2.ok && v2.settings.customKeywords[0].scopes.join(",") === "url,title");

console.log("backup: v1 backup migrates (no customKeywords)");
const v1 = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS } });
check("v1 backup accepted", v1.ok);
check("v1 gets default customKeywords", v1.ok && Array.isArray(v1.settings.customKeywords) && v1.settings.customKeywords.length === 0);

console.log("backup: malformed custom keyword rejected");
const bad = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, customKeywords: [{ id:"x", text:"", enabled:true, scopes:["url"], matchMode:"exact_phrase" }] } });
check("empty text rejected", !bad.ok);
const bad2 = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, customKeywords: [{ id:"x", text:"hi", enabled:true, scopes:[], matchMode:"exact_phrase" }] } });
check("empty scopes rejected", !bad2.ok);
const bad3 = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, customKeywords: "nope" } });
check("non-array rejected", !bad3.ok);

console.log("backup: normalized settings round-trip");
const normalized = normalizeSettings({ ...DEFAULTS, moderationProfile: "more_protective" });
const exported = {};
for (const key of Object.keys(DEFAULTS)) exported[key] = normalized[key];
const roundTrip = validateBackup({ schemaVersion: 2, settings: exported });
check("exported normalized settings are accepted", roundTrip.ok, JSON.stringify(roundTrip.errors));
check("numeric moderation thresholds are preserved", roundTrip.ok && roundTrip.settings.moderationExplicitThreshold === normalized.moderationExplicitThreshold, String(roundTrip.ok && roundTrip.settings.moderationExplicitThreshold));
const badThreshold = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, moderationExplicitThreshold: { bad: true } } });
check("non-scalar moderation threshold is rejected", !badThreshold.ok);

console.log("backup: enabled/disabled preserved round-trip");
const restored = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, customKeywords: kw } });
check("round-trip count", restored.ok && restored.settings.customKeywords.length === 2);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
