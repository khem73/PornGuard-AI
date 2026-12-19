import { authorizeMutation, patchWeakensProtection, confirmationMatches } from "../extension/commitment.js";
import { CONFIRM_SENTENCE, DEFAULTS, saveSettings, getSettings } from "../extension/settings.js";
import {
  validateCustomKeywordText,
  validateCustomKeywordsList,
  MAX_KEYWORD_LENGTH,
  MAX_KEYWORD_ENTRIES,
} from "../extension/keywords.js";
import { serializeSiteList, parseSiteListText } from "../extension/site_export.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`); }
}

const web = (host, extra = {}) => ({
  id: extra.id || `w-${host}`,
  hostname: host,
  enabled: extra.enabled !== false,
  includeSubdomains: extra.includeSubdomains !== false,
  createdAt: 1,
});
const kw = (id, text, extra = {}) => ({
  id,
  text,
  enabled: extra.enabled !== false,
  scopes: extra.scopes || ["url", "title", "visible_text"],
  matchMode: extra.matchMode || "exact_phrase",
});

const baseSettings = {
  ...DEFAULTS,
  mode: "hide",
  revealSuggestive: false,
  enabled: true,
  blockAdult: true,
  safeSearch: true,
  shorts: true,
  longSentence: false,
  lockUntil: 0,
  categories: { social: true, gaming: false, gambling: false, dating: false },
  customBlock: [web("blocked.test", { includeSubdomains: false })],
  allowList: [web("trusted.test", { includeSubdomains: false })],
  customKeywords: [kw("k1", "bad phrase")],
  shortsPlatforms: { ...DEFAULTS.shortsPlatforms },
};

console.log("commitment: timer lock blocks protected dashboard/legacy writes");
{
  const locked = { ...baseSettings, lockUntil: Date.now() + 10 * 60000 };
  for (const [name, patch] of [
    ["enabled off", { enabled: false }],
    ["adult off", { blockAdult: false }],
    ["SafeSearch off", { safeSearch: false }],
    ["Shorts off", { shorts: false }],
    ["Shorts platform off", { shortsPlatforms: { ...locked.shortsPlatforms, youtube: false } }],
    ["category off", { categories: { social: false } }],
    ["blocked website removed", { customBlock: [] }],
    ["trusted exception added", { allowList: [...locked.allowList, web("new-trusted.test")] }],
    ["keyword disabled", { customKeywords: [{ ...locked.customKeywords[0], enabled: false }] }],
    ["sensitivity lowered", { sensitivity: "low" }],
    ["block style blur", { mode: "blur" }],
    ["reveal soft content on", { revealSuggestive: true }],
  ]) {
    const d = authorizeMutation(locked, patch);
    check(`timer lock refuses ${name}`, !d.allowed && d.code === "timer-lock" && /locked/i.test(d.message), JSON.stringify(d));
  }
  const readOnlyLike = authorizeMutation(locked, { customMessage: "stay strong" });
  check("timer lock does not block non-protected message setting", readOnlyLike.allowed, JSON.stringify(readOnlyLike));
}

console.log("commitment: Long Sentence requires exact confirmation for weakening writes");
{
  const s = { ...baseSettings, longSentence: true };
  const weakeningCases = [
    ["protection off", { enabled: false }, (p) => !p.allowed && p.requiresConfirmation],
    ["adult protection off", { blockAdult: false }, (p) => !p.allowed && p.requiresConfirmation],
    ["SafeSearch off", { safeSearch: false }, (p) => !p.allowed && p.requiresConfirmation],
    ["Shorts master off", { shorts: false }, (p) => !p.allowed && p.requiresConfirmation],
    ["Shorts platform off", { shortsPlatforms: { ...s.shortsPlatforms, instagram: false } }, (p) => !p.allowed],
    ["category off", { categories: { social: false } }, (p) => !p.allowed],
    ["blocked exact host removed", { customBlock: [] }, (p) => !p.allowed],
    ["blocked host switched from subdomains to exact", { customBlock: [web("blocked.test", { includeSubdomains: true })] }, () => false],
    ["blocked host disabled", { customBlock: [web("blocked.test", { enabled: false, includeSubdomains: false })] }, (p) => !p.allowed],
    ["trusted exception added", { allowList: [...s.allowList, web("more-trusted.test")] }, (p) => !p.allowed],
    ["trusted scope expanded to subdomains", { allowList: [web("trusted.test", { includeSubdomains: true })] }, () => false],
    ["keyword disabled", { customKeywords: [{ ...s.customKeywords[0], enabled: false }] }, (p) => !p.allowed],
    ["keyword removed", { customKeywords: [] }, (p) => !p.allowed],
    ["keyword scope reduced", { customKeywords: [{ ...s.customKeywords[0], scopes: ["url"] }] }, (p) => !p.allowed],
    ["keyword match widened", { customKeywords: [{ ...s.customKeywords[0], matchMode: "any_word" }] }, (p) => !p.allowed],
    ["sensitivity high to low", { sensitivity: "low" }, (p) => !p.allowed],
    ["block style hide to blur", { mode: "blur" }, (p) => !p.allowed],
    ["reveal soft content on", { revealSuggestive: true }, (p) => !p.allowed],
  ];
  for (const [name, patch, predicate] of weakeningCases) {
    const d = authorizeMutation(s, patch);
    if (patch.customBlock && patch.customBlock[0]?.hostname === "blocked.test" && patch.customBlock[0].includeSubdomains === true) {
      // Expanding a blocked exact host to subdomains is strengthening, not weakening.
      check("strengthening exact block to subdomains is allowed", d.allowed && !d.requiresConfirmation, JSON.stringify(d));
      continue;
    }
    if (patch.allowList && patch.allowList[0]?.hostname === "trusted.test" && patch.allowList[0].includeSubdomains === true) {
      check("trusted subdomain expansion is weakening", patchWeakensProtection(s, patch) && !d.allowed);
      continue;
    }
    check(`Long Sentence asks confirmation: ${name}`, predicate(d), JSON.stringify(d));
    check(`wrong sentence refused: ${name}`, !authorizeMutation(s, patch, { confirmationText: "wrong" }).allowed);
    check(`exact sentence allowed: ${name}`, authorizeMutation(s, patch, { confirmationText: CONFIRM_SENTENCE }).allowed);
  }
  check("sentence matching trims surrounding whitespace", confirmationMatches(`  ${CONFIRM_SENTENCE}  `));
  check("sentence matching is exact otherwise", !confirmationMatches("I choose to protect myself"));
  check("strengthening enabled on is allowed without sentence", authorizeMutation({ ...s, enabled: false }, { enabled: true }).allowed);
  check("adding a blocked host is allowed without sentence", authorizeMutation(s, { customBlock: [...s.customBlock, web("another.test")] }).allowed);
  check("adding a keyword is allowed without sentence", authorizeMutation(s, { customKeywords: [...s.customKeywords, kw("k2", "new phrase")] }).allowed);
  check("removing trusted exception is strengthening and allowed", authorizeMutation(s, { allowList: [] }).allowed);
  check("sensitivity low to high allowed without sentence", authorizeMutation(s, { sensitivity: "high" }).allowed);
  const viewed = authorizeMutation({ ...s, lockUntil: Date.now() + 60000 }, {});
  check("empty/read-only action is allowed while locked", viewed.allowed);
}

console.log("keywords: shared validation boundaries and duplicate handling");
{
  check("exactly 120 chars accepted", validateCustomKeywordText("a".repeat(MAX_KEYWORD_LENGTH)).ok);
  const long = validateCustomKeywordText("a".repeat(MAX_KEYWORD_LENGTH + 1));
  check("121 chars rejected with clear error", !long.ok && /120/.test(long.error) && long.text === "");
  const existing = [kw("k1", "Bad Phrase")];
  const dup = validateCustomKeywordText("  bad   phrase ", { existing });
  check("duplicate normalized text rejected", !dup.ok && /already exists/i.test(dup.error));
  const selfEdit = validateCustomKeywordText("Bad Phrase", { existing, ignoreId: "k1" });
  check("editing existing keyword to same text allowed", selfEdit.ok);
  const list200 = Array.from({ length: MAX_KEYWORD_ENTRIES }, (_, i) => kw(`k${i}`, `word${i}`));
  check("200 entries accepted", validateCustomKeywordsList(list200).ok);
  const list201 = [...list200, kw("k200", "word200")];
  check("201 entries rejected", !validateCustomKeywordsList(list201).ok);
  check("edit at 200 cap can still validate without adding", validateCustomKeywordText("changed word", { existing: list200, ignoreId: "k1" }).ok);
  check("duplicate full list rejected", !validateCustomKeywordsList([kw("a", "same"), kw("b", "SAME")]).ok);
  check("empty scopes rejected", !validateCustomKeywordsList([{ ...kw("a", "x"), scopes: [] }]).ok);
}

console.log("settings data layer enforces keyword limits before storage write");
{
  let stored = { ...baseSettings };
  globalThis.chrome = {
    storage: {
      local: {
        get: async () => ({ settings: stored }),
        set: async (obj) => { stored = obj.settings; },
      },
    },
  };
  let threwLong = false;
  try { await saveSettings({ customKeywords: [kw("x", "z".repeat(121))] }); } catch (e) { threwLong = /120/.test(e.message); }
  check("saveSettings rejects oversized keyword", threwLong);
  check("rejected keyword write preserves existing settings", stored.customKeywords.length === 1 && stored.customKeywords[0].text === "bad phrase");
  let threwCap = false;
  const tooMany = Array.from({ length: 201 }, (_, i) => kw(`x${i}`, `w${i}`));
  try { await saveSettings({ customKeywords: tooMany }); } catch (e) { threwCap = /200/.test(e.message); }
  check("saveSettings rejects over 200 keywords", threwCap);
  let threwDup = false;
  try { await saveSettings({ customKeywords: [kw("a", "same"), kw("b", "same")] }); } catch (e) { threwDup = /Duplicate/i.test(e.message); }
  check("saveSettings rejects duplicate keywords", threwDup);
  const saved = await saveSettings({ customKeywords: [kw("k1", "bad phrase"), kw("k2", "second")] });
  check("saveSettings accepts valid keyword list", saved.customKeywords.length === 2);
  const reread = await getSettings();
  check("valid keywords persist in settings", reread.customKeywords.length === 2);
}

console.log("legacy website export/import round-trip");
{
  const blockEntries = [
    web("exact.test", { includeSubdomains: false }),
    web("sub.test", { includeSubdomains: true }),
    web("disabled.test", { enabled: false, includeSubdomains: false }),
    "legacy-string.test",
  ];
  const allowEntries = [
    web("allowed-exact.test", { includeSubdomains: false }),
    "allowed-legacy.test",
  ];
  const blockText = serializeSiteList(blockEntries);
  const allowText = serializeSiteList(allowEntries);
  check("block export contains no [object Object]", !blockText.includes("[object Object]") && !allowText.includes("[object Object]"));
  check("block export preserves exact marker", blockText.includes("=exact.test"));
  check("block export preserves disabled exact marker", blockText.includes("!=disabled.test"));
  check("block export preserves legacy plain host line", blockText.includes("legacy-string.test"));
  check("allow export is separate from block export", !allowText.split("\n").includes("=exact.test") && !allowText.includes("sub.test") && allowText.includes("=allowed-exact.test"));
  const parsedBlock = parseSiteListText(blockText);
  check("block import has no invalid lines", parsedBlock.invalid.length === 0, JSON.stringify(parsedBlock.invalid));
  check("block round-trip count", parsedBlock.entries.length === 4);
  check("block exact scope round-trip", parsedBlock.entries[0].hostname === "exact.test" && parsedBlock.entries[0].includeSubdomains === false);
  check("block subdomain scope round-trip", parsedBlock.entries[1].hostname === "sub.test" && parsedBlock.entries[1].includeSubdomains === true);
  check("block disabled state round-trip", parsedBlock.entries[2].hostname === "disabled.test" && parsedBlock.entries[2].enabled === false && parsedBlock.entries[2].includeSubdomains === false);
  check("legacy string host imports as enabled subdomains", parsedBlock.entries[3].hostname === "legacy-string.test" && parsedBlock.entries[3].enabled === true && parsedBlock.entries[3].includeSubdomains === true);
  const parsedAllow = parseSiteListText(allowText, { isAllow: true });
  check("allow round-trip preserves exact scope", parsedAllow.entries[0].hostname === "allowed-exact.test" && parsedAllow.entries[0].includeSubdomains === false);
  check("allow round-trip preserves legacy host", parsedAllow.entries[1].hostname === "allowed-legacy.test");
  const legacyOnly = parseSiteListText("example.com\n# comment\n\nbad domain\nco.uk\n");
  check("legacy string-based list remains compatible", legacyOnly.entries.length === 1 && legacyOnly.entries[0].hostname === "example.com" && legacyOnly.entries[0].includeSubdomains === true);
  check("invalid lines are reported, not exported or imported", legacyOnly.invalid.length === 2);
  check("allow import rejects public suffix", parseSiteListText("co.uk", { isAllow: true }).invalid.length === 1);
  const doubleRound = parseSiteListText(serializeSiteList(parsedBlock.entries));
  check("second serialization round-trip is stable", JSON.stringify(doubleRound.entries) === JSON.stringify(parsedBlock.entries));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
