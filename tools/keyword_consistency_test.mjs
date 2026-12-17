// Focused tests for keyword semantics.
// Run from guardian/: "$FREEBUFF_BUN" tools/keyword_consistency_test.mjs

import { urlSignal, keywordMatch, normalizeText, asciiKeywords } from "../extension/keywords.js";
import { KEYWORDS, keywordRegex } from "../extension/rules.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`); }
}

console.log("keywords: URL signal case and encoding");
{
  check("uppercase URL keyword matches", urlSignal("https://example.com/PORN/page").state === "matched");
  check("lowercase URL keyword matches", urlSignal("https://example.com/porn/page").state === "matched");
  check("percent-encoded keyword matches after valid decode", urlSignal("https://example.com/%70orn").state === "matched");
  check("invalid percent encoding does not throw and does not match", urlSignal("https://example.com/%zzporn").state !== "matched");
  check("trailing dot host still matches a keyword", urlSignal("https://porn.example.com./x").state === "matched");
  check("harmless word pornography does not match", urlSignal("https://example.com/pornography").state === "no-match");
  check("harmless word pornfree does not match", urlSignal("https://example.com/pornfree").state === "no-match");
  const multilingual = urlSignal("https://example.com/%D0%BF%D0%BE%D1%80%D0%BD%D0%BE");
  check("valid UTF-8 percent decoding matches multilingual keyword", multilingual.state === "matched" && multilingual.matches.includes("порно"));
}

console.log("keywords: JavaScript decoding versus browser DNR");
{
  // The browser DNR regex is ASCII-only and case-insensitive by default. It
  // does not percent-decode, so an encoded URL is not matched by the rule.
  const re = new RegExp(keywordRegex(KEYWORDS), "i");
  check("DNR regex blocks a plain porn path", re.test("https://example.com/porn/"));
  check("DNR regex is case-insensitive", re.test("https://example.com/PORN/"));
  check("DNR regex does not decode percent encoding", !re.test("https://example.com/%70orn/"));
  check("DNR regex keeps pornfree open", !re.test("https://example.com/pornfree/"));
  check("JS text matching and DNR matching are intentionally different for encoded URLs",
    urlSignal("https://example.com/%70orn").state === "matched" && !re.test("https://example.com/%70orn/"));
}

console.log("keywords: text matching");
{
  check("empty text is unknown", keywordMatch("").state === "unknown");
  check("invalid URL is unknown", urlSignal("not a url").state === "unknown");
  check("unsupported protocol is unknown", urlSignal("ftp://example.com/porn").state === "unknown");
  check("asciiKeywords removes non-ASCII terms", !asciiKeywords(["порно", "porn"]).includes("порно"));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
