import { validateWindowsRulesImport } from "../extension/backup.js";
import { DEFAULTS } from "../extension/settings.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass++;
    console.log("  ok   " + name);
  } else {
    fail++;
    console.log("  FAIL " + name + (extra ? " -> " + extra : ""));
  }
}

const current = {
  ...DEFAULTS,
  enabled: false,
  shorts: true,
  safeSearch: true,
  categories: { ...DEFAULTS.categories, gaming: true },
};

const valid = {
  schemaVersion: 1,
  source: "PornGuardAI.Windows",
  exportedAt: "2027-01-02T10:00:00.000Z",
  customBlock: [
    { id: "b1", hostname: "example.com", enabled: true, includeSubdomains: true, createdAt: 1 },
  ],
  allowList: [
    { id: "a1", hostname: "school.example", enabled: true, includeSubdomains: false, createdAt: 1 },
  ],
  customKeywords: [
    { id: "k1", text: "exam notes", enabled: true, scopes: ["title", "visible_text"], matchMode: "exact_phrase" },
    { id: "k2", text: "revision", enabled: false, scopes: ["url"], matchMode: "any_word" },
  ],
};

const result = validateWindowsRulesImport(valid, current);
check("valid Windows export accepted", result.ok, JSON.stringify(result.errors));
check("block rule imported", result.ok && result.settings.customBlock[0].hostname === "example.com");
check("allow rule imported", result.ok && result.settings.allowList[0].hostname === "school.example");
check("custom keyword scopes and mode preserved", result.ok && result.settings.customKeywords[0].scopes.join(",") === "title,visible_text" && result.settings.customKeywords[1].matchMode === "any_word");
check("master protection setting preserved", result.ok && result.settings.enabled === false);
check("Shorts setting preserved", result.ok && result.settings.shorts === true);
check("safe-search setting preserved", result.ok && result.settings.safeSearch === true);
check("category settings preserved", result.ok && result.settings.categories.gaming === true);

const badDomain = validateWindowsRulesImport({ ...valid, customBlock: ["bad_domain"] }, current);
check("invalid website rejected", !badDomain.ok);
const badKeyword = validateWindowsRulesImport({
  ...valid,
  customKeywords: [{ id: "bad", text: "hello", enabled: true, scopes: [], matchMode: "exact_phrase" }],
}, current);
check("keyword without a scope rejected", !badKeyword.ok);
const tooMany = validateWindowsRulesImport({
  ...valid,
  customBlock: Array.from({ length: 201 }, (_, index) => ({
    id: "b" + index, hostname: "site" + index + ".example", enabled: true, includeSubdomains: true, createdAt: 1,
  })),
}, current);
check("200 website-rule cap enforced", !tooMany.ok);
const unknown = validateWindowsRulesImport({ ...valid, executable: "bad" }, current);
check("unknown root fields rejected", !unknown.ok);
const wrongSource = validateWindowsRulesImport({ ...valid, source: "other" }, current);
check("unknown source rejected", !wrongSource.ok);

console.log("\n" + pass + " passed, " + fail + " failed");
process.exit(fail ? 1 : 0);
