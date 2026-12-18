import { normalizeText, matchCustomKeyword, customKeywordsMatch, validCustomKeywordText } from "../extension/keywords.js";

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("custom keyword validation");
check("empty rejected", !validCustomKeywordText(""));
check("whitespace rejected", !validCustomKeywordText("   "));
check("valid accepted", validCustomKeywordText("Hello World"));
check("too long rejected", !validCustomKeywordText("a".repeat(121)));

console.log("exact phrase matching");
const entry = { text: "bad phrase", enabled: true, matchMode: "exact_phrase", scopes: ["title"] };
check("exact phrase matches", matchCustomKeyword("This has Bad Phrase here", entry));
check("exact phrase case-insensitive", matchCustomKeyword("bad phrase", entry));
check("reordered words do not match", !matchCustomKeyword("phrase bad", entry));
check("substring inside word does not match", !matchCustomKeyword("badphrases", entry));

console.log("any word matching");
const anyEntry = { text: "red blue", enabled: true, matchMode: "any_word", scopes: ["title"] };
check("any word matches red", matchCustomKeyword("I like red cars", anyEntry));
check("any word matches blue", matchCustomKeyword("blue sky", anyEntry));
check("unrelated word does not match", !matchCustomKeyword("green yellow", anyEntry));
check("token boundary: redx does not match", !matchCustomKeyword("redx", anyEntry));

console.log("punctuation and normalization");
const pEntry = { text: "foo-bar", enabled: true, matchMode: "exact_phrase", scopes: ["title"] };
check("punctuation normalized", matchCustomKeyword("foo bar", pEntry));
check("disabled entry does not match", !matchCustomKeyword("bad phrase", { ...entry, enabled: false }));

console.log("scope filtering");
const entries = [entry, { text: "hiddenword", enabled: true, matchMode: "exact_phrase", scopes: ["visible_text"] }];
check("scope filters out non-matching scope", customKeywordsMatch("bad phrase", entries, "url").length === 0);
check("scope includes matching", customKeywordsMatch("bad phrase", entries, "title").length === 1);

console.log("dynamic text handled by normalize");
check("accent fold", matchCustomKeyword("BAD PHRASE", { text: "bad phrase", enabled: true, matchMode: "exact_phrase", scopes: ["title"] }));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
