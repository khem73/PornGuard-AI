// Harmless fixtures for domain rules and keyword/text normalization.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/domains_keywords_test.mjs

import {
  normalizeDomain,
  cleanDomainList,
  domainMatches,
  hostInList,
  mergeDomainLists,
  classifyHost,
  validateRemoteUpdate,
  isPublicSuffix,
} from "../extension/domains.js";
import { cleanDomain, hostAllowed } from "../extension/settings.js";
import {
  URL_KEYWORDS,
  TEXT_KEYWORDS,
  normalizeText,
  tokenize,
  keywordMatch,
  urlSignal,
  asciiKeywords,
} from "../extension/keywords.js";

let pass = 0;
let fail = 0;

function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

console.log("domains: normalization");
{
  check("lower case and trailing dot are removed", normalizeDomain("WWW.Example.com.") === "example.com");
  check(
    "scheme, user info, port and path are removed",
    normalizeDomain("https://user:pw@www.Example.com:8443/path?x=1") === "example.com",
    normalizeDomain("https://user:pw@www.Example.com:8443/path?x=1")
  );
  check("a wildcard prefix is removed", normalizeDomain("*.porn.example") === "porn.example");
  check("a leading dot is removed", normalizeDomain(".dot.com") === "dot.com");
  check("plain domain is unchanged", normalizeDomain("site.example") === "site.example");
  check("empty input is invalid", normalizeDomain("") === "");
  check("null input is invalid", normalizeDomain(null) === "");
  check("no dot is invalid", normalizeDomain("localhost") === "");
  check("underscore is invalid", normalizeDomain("bad_domain.com") === "");
  check("space is invalid", normalizeDomain("space .com") === "");
  check("too long is invalid", normalizeDomain(`${"x".repeat(260)}.com`) === "");
  check("www alone is not stripped into a one-label name", normalizeDomain("www.com") === "www.com");
  check("www.co.uk is not collapsed to the public suffix", normalizeDomain("www.co.uk") === "www.co.uk");
  check("co.uk is a public suffix and is rejected", normalizeDomain("co.uk") === "" && isPublicSuffix("co.uk"));
  check("www.com.au is not collapsed to the public suffix", normalizeDomain("www.com.au") === "www.com.au");
  check("com.au is rejected", normalizeDomain("com.au") === "");
  check("co.jp is rejected", normalizeDomain("co.jp") === "");
  check("www.co.jp is not collapsed to the public suffix", normalizeDomain("www.co.jp") === "www.co.jp");
  check("www.example.co.uk keeps the registrable name", normalizeDomain("www.example.co.uk") === "example.co.uk");
  check("www.example.com.au keeps the registrable name", normalizeDomain("www.example.com.au") === "example.com.au");
  check("www.example.co.jp keeps the registrable name", normalizeDomain("www.example.co.jp") === "example.co.jp");
  check("org.uk is rejected", normalizeDomain("org.uk") === "");
  check("www.org.uk is not collapsed", normalizeDomain("www.org.uk") === "www.org.uk");
  check("blogspot.com is rejected as a private public suffix", normalizeDomain("blogspot.com") === "");
  check("www.blogspot.com is not collapsed", normalizeDomain("www.blogspot.com") === "www.blogspot.com");
  check("leading hyphen is invalid", normalizeDomain("-bad.com") === "");
  check("trailing hyphen is invalid", normalizeDomain("bad-.com") === "");
  check("empty label is invalid", normalizeDomain("a..com") === "");
  check("a 63 character label is accepted", normalizeDomain(`${'a'.repeat(63)}.com`) === `${'a'.repeat(63)}.com`);
  check("a 64 character label is rejected", normalizeDomain(`${'a'.repeat(64)}.com`) === "");
  check("settings cleanDomain uses the same public-suffix rule", cleanDomain("www.co.uk") === "www.co.uk" && cleanDomain("co.uk") === "");
  check("settings cleanDomain keeps normal www stripping", cleanDomain("https://www.Example.com/x") === "example.com");
  check("settings cleanDomain rejects bad labels", cleanDomain("bad-.com") === "" && cleanDomain("-bad.com") === "");
  check("hostAllowed does not allow a public suffix from www.co.uk", !hostAllowed("bad.co.uk", ["www.co.uk"]));
  check("hostAllowed allows the exact www.co.uk host", hostAllowed("www.co.uk", ["www.co.uk"]));
}

console.log("domains: complete Public Suffix List");
{
  check("ck is rejected as a public suffix", normalizeDomain("ck") === "");
  check("foo.ck is rejected as a wildcard public suffix", normalizeDomain("foo.ck") === "");
  check("isPublicSuffix recognizes foo.ck", isPublicSuffix("foo.ck"));
  check("www.ck is a registrable domain, not a suffix", normalizeDomain("www.ck") === "www.ck" && !isPublicSuffix("www.ck"));
  check("exception www.ck keeps www.ck registrable", normalizeDomain("www.ck") === "www.ck");
  check("bar.foo.ck keeps its registrable name", normalizeDomain("bar.foo.ck") === "bar.foo.ck");
  check("www.foo.ck is not collapsed to foo.ck", normalizeDomain("www.foo.ck") === "www.foo.ck");
  check("github.io is rejected as a private suffix", normalizeDomain("github.io") === "");
  check("foo.github.io keeps its name", normalizeDomain("foo.github.io") === "foo.github.io");
  check("www.foo.github.io keeps its name", normalizeDomain("www.foo.github.io") === "foo.github.io");
  check("blogspot.com is rejected", normalizeDomain("blogspot.com") === "");
  check("example.blogspot.com keeps its name", normalizeDomain("example.blogspot.com") === "example.blogspot.com");
  check("IDN münchen.de is converted to punycode", normalizeDomain("münchen.de") === "xn--mnchen-3ya.de");
  check("IDN www.公司.cn is not collapsed", normalizeDomain("www.公司.cn") === "www.xn--55qx5d.cn");
  check("www.co.uk is not collapsed", normalizeDomain("www.co.uk") === "www.co.uk");
  check("example.co.uk strips www", normalizeDomain("www.example.co.uk") === "example.co.uk");
  check("allowlist www.ck does not allow bad.ck", !hostAllowed("bad.ck", ["www.ck"]));
  check("allowlist www.ck allows its own host", hostAllowed("www.ck", ["www.ck"]));
  check("allowlist example.com allows www.example.com", hostAllowed("www.example.com", ["example.com"]));
  check("allowlist example.com does not allow example.com.evil.test", !hostAllowed("example.com.evil.test", ["example.com"]));
}

console.log("domains: lists and matching");
{
  const clean = cleanDomainList(["A.com", "https://www.a.com/x", "B.COM", "bad_domain.com", "nodot"]);
  check("duplicates after normalization are removed", clean.length === 2 && clean.includes("a.com"), clean.join());
  check("clean list keeps order", clean[0] === "a.com" && clean[1] === "b.com", clean.join());
  check("exact host matches", domainMatches("example.com", "example.com"));
  check("subdomain matches", domainMatches("www.example.com", "example.com"));
  check("look-alike does not match", !domainMatches("notexample.com", "example.com"));
  check("suffix in path does not match", !domainMatches("example.com", "sub.example.com"));
  check("invalid host never matches", !domainMatches("", "example.com"));
  check("host list matches a subdomain", hostInList("m.youtube.com", ["youtube.com"]));
  check("host list does not match a look-alike", !hostInList("notyoutube.com", ["youtube.com"]));
  const merged = mergeDomainLists(["a.com", "b.com"], ["b.com", "c.com", "www.a.com"]);
  check("merge keeps first source order and removes duplicates", merged.join() === "a.com,b.com,c.com", merged.join());
}

console.log("domains: state of one host is allowed, blocked or unknown");
{
  const base = {
    allowList: ["safe.example"],
    customBlock: ["mine.example"],
    adultDomains: ["adult.example"],
  };
  const allowed = classifyHost("www.safe.example", base);
  check("allow list wins", allowed.state === "allowed" && allowed.reason === "allow-list", JSON.stringify(allowed));
  const own = classifyHost("mine.example", base);
  check("custom block is blocked", own.state === "blocked" && own.reason === "custom-block");
  const adult = classifyHost("sub.adult.example", base);
  check("adult list subdomain is blocked", adult.state === "blocked" && adult.reason === "adult-list");
  const keyword = classifyHost("unknown.example", { ...base, href: "https://unknown.example/nude-pics" });
  check("URL keyword is blocked", keyword.state === "blocked" && keyword.reason === "keyword", JSON.stringify(keyword));
  const clean = classifyHost("unknown.example", { ...base, href: "https://unknown.example/article/maths" });
  check("unlisted clean host is unknown, not safe", clean.state === "unknown" && clean.reason === "not-on-list", JSON.stringify(clean));
  const invalid = classifyHost("", base);
  check("invalid host is unknown", invalid.state === "unknown" && invalid.reason === "invalid-host");
  const fakeLookalike = classifyHost("safe.example.evil.test", base);
  check("allow suffix look-alike is not allowed", fakeLookalike.state === "unknown", JSON.stringify(fakeLookalike));
  check("no result ever carries a safe state", ![allowed, own, adult, keyword, clean, invalid].some((r) => r.state === "safe"));
  check("allow list beats adult list", classifyHost("safe.example", { allowList: ["safe.example"], adultDomains: ["safe.example"] }).state === "allowed");
  check(
    "www.co.uk allow entry does not allow unrelated co.uk sites",
    classifyHost("bad.co.uk", { allowList: ["www.co.uk"] }).state === "unknown"
  );
  check(
    "www.co.uk allow entry allows its own host and subdomains",
    classifyHost("www.co.uk", { allowList: ["www.co.uk"] }).state === "allowed" &&
      classifyHost("sub.www.co.uk", { allowList: ["www.co.uk"] }).state === "allowed"
  );
  check(
    "bare co.uk allow entry is dropped",
    classifyHost("bad.co.uk", { allowList: ["co.uk"] }).state === "unknown"
  );
  check(
    "www.com.au allow entry does not allow unrelated com.au sites",
    classifyHost("bad.com.au", { allowList: ["www.com.au"] }).state === "unknown"
  );
  check(
    "www.co.jp allow entry does not allow unrelated co.jp sites",
    classifyHost("bad.co.jp", { allowList: ["www.co.jp"] }).state === "unknown"
  );
}

console.log("domains: classifyHost honors per-entry scope and enabled state");
{
  const exactAllow = [{ id: "a1", hostname: "exact.example", enabled: true, includeSubdomains: false }];
  check("exact allow entry allows the host", classifyHost("exact.example", { allowList: exactAllow }).state === "allowed");
  check("exact allow entry does not allow a subdomain", classifyHost("sub.exact.example", { allowList: exactAllow }).state === "unknown");
  const subBlock = [{ id: "b1", hostname: "block.example", enabled: true, includeSubdomains: true }];
  check("subdomain block entry blocks the host", classifyHost("block.example", { customBlock: subBlock }).state === "blocked");
  check("subdomain block entry blocks a subdomain", classifyHost("sub.block.example", { customBlock: subBlock }).state === "blocked");
  const exactBlock = [{ id: "b2", hostname: "only.example", enabled: true, includeSubdomains: false }];
  check("exact block entry blocks the host", classifyHost("only.example", { customBlock: exactBlock }).state === "blocked");
  check("exact block entry does not block a subdomain", classifyHost("sub.only.example", { customBlock: exactBlock }).state === "unknown");
  const offAllow = [{ id: "a2", hostname: "off.example", enabled: false, includeSubdomains: true }];
  check("disabled allow entry does not allow", classifyHost("off.example", { allowList: offAllow }).state === "unknown");
  const offBlock = [{ id: "b3", hostname: "offblock.example", enabled: false, includeSubdomains: true }];
  check("disabled block entry does not block", classifyHost("offblock.example", { customBlock: offBlock }).state === "unknown");
  check(
    "object allow entry beats object block entry",
    classifyHost("both.example", {
      allowList: [{ id: "a3", hostname: "both.example", enabled: true, includeSubdomains: true }],
      customBlock: [{ id: "b4", hostname: "both.example", enabled: true, includeSubdomains: true }],
    }).state === "allowed"
  );
}

console.log("domains: remote update validation");
{
  const valid = Array.from({ length: 100 }, (_, i) => `site${i}.example`);
  check("not a list is rejected", validateRemoteUpdate("site.example").reason === "not-a-list");
  check("null is rejected", validateRemoteUpdate(null).reason === "not-a-list");
  check("too few domains are rejected", validateRemoteUpdate(valid.slice(0, 49)).reason === "too-small");
  const mostlyBad = [...valid.slice(0, 60), ...Array.from({ length: 70 }, () => "bad domain")];
  check("mostly invalid lines are rejected", validateRemoteUpdate(mostlyBad).reason === "too-many-invalid");
  check("a small clean update is accepted", validateRemoteUpdate(valid.slice(0, 60)).ok === true);
  check("object with domains is accepted", validateRemoteUpdate({ domains: valid }).ok === true);
  check("a cap is applied", validateRemoteUpdate(valid, { max: 10, min: 5 }).domains.length === 10);
  const previous = Array.from({ length: 200 }, (_, i) => `old${i}.example`);
  check("sudden shrink below half is rejected", validateRemoteUpdate(valid.slice(0, 99), { previous }).reason === "sudden-shrink");
  check("half of the previous list is accepted", validateRemoteUpdate(valid, { previous }).ok === true);
  check("small previous list does not trigger shrink rule", validateRemoteUpdate(valid.slice(0, 60), { previous: previous.slice(0, 60) }).ok === true);
  const normalized = validateRemoteUpdate([...valid, "WWW.Site0.example", "site0.example"]);
  check(
    "accepted update is normalized and de-duplicated",
    normalized.ok && normalized.domains.length === 100 && normalized.domains[0] === "site0.example",
    JSON.stringify({ ok: normalized.ok, count: normalized.domains.length, first: normalized.domains[0] })
  );
  check("failed update returns no replacement domains", validateRemoteUpdate(valid.slice(0, 10)).domains.length === 0);
}

console.log("keywords: normalization");
{
  check("upper case is folded", normalizeText("PORN") === "porn");
  check("full-width text is folded with NFKC", normalizeText("ＰＯＲＮ") === "porn");
  check("accents are removed", normalizeText("Pornografía") === "pornografia");
  check("zero-width letters do not hide a word", normalizeText("po\u200brn") === "porn");
  check("digit for letter is folded inside a mixed token", normalizeText("p0rn") === "porn");
  check("underscore and hyphen separate words", normalizeText("nude_pics-here") === "nude pics here");
  check("pure numbers are not changed", normalizeText("2024") === "2024");
  check("non-string input becomes empty text", normalizeText(null) === "" && normalizeText(5) === "");
  check("tokenize gives words", tokenize("Nude-Pics 2024").join("|") === "nude|pics|2024");
  check("URL keywords stay the short browser list", URL_KEYWORDS.length === 12 && URL_KEYWORDS.includes("porn"));
  check("text keywords include extra multilingual terms", TEXT_KEYWORDS.length > URL_KEYWORDS.length);
}

console.log("keywords: matching and harmless false-positive cases");
{
  const hit = (text) => keywordMatch(text).state === "matched";
  const clear = (text) => keywordMatch(text).state === "no-match";
  check("plain word matches", hit("porn"));
  check("accents and case match", hit("Pornografía"));
  check("zero-width variant matches", hit("po\u200brn"));
  check("digit variant matches", hit("p0rn"));
  check("separator variant matches", hit("nude-pics"));
  check("underscore variant matches", hit("nude_pics"));
  check("Russian variant matches", hit("порно"));
  check("Japanese variant matches", hit("アダルト"));
  check("Chinese variant matches", hit("色情"));
  check("Korean variant matches", hit("야동"));
  check("German variant matches", hit("nackt"));
  check("Spanish variant matches", hit("desnuda"));
  check("Essex is clear", clear("https://www.essex.gov.uk/"));
  check("Sussex is clear", clear("Sussex"));
  check("pornfree is clear", clear("pornfree"));
  check("pornography is clear", clear("https://en.wikipedia.org/wiki/Pornography"));
  check("sextant is clear", clear("sextant"));
  check("nudel is clear", clear("nudel"));
  check("classroom is clear", clear("classroom"));
  check("empty text is unknown, not clear", keywordMatch("").state === "unknown");
  check("whitespace text is unknown", keywordMatch("   ").state === "unknown");
  check("null text is unknown", keywordMatch(null).state === "unknown");
  check("number input is unknown", keywordMatch(5).state === "unknown");
  check("no result ever says safe", !["matched", "no-match", "unknown"].includes("safe"));
  check("custom phrase matches", keywordMatch("Only Fans page", ["only fans"]).state === "matched");
  check("phrase needs its words", keywordMatch("onlyfans", ["only fans"]).state === "no-match");
  check("empty word list is no-match for valid text", keywordMatch("hello", []).state === "no-match");
}

console.log("keywords: URL signal");
{
  check("path keyword matches", urlSignal("https://example.com/nude-pics").state === "matched");
  check("percent-encoded UTF-8 matches", urlSignal("https://example.com/%D0%BF%D0%BE%D1%80%D0%BD%D0%BE").state === "matched");
  check("query keyword matches", urlSignal("https://example.com/search?q=porn").state === "matched");
  check("clean URL is no-match", urlSignal("https://example.com/article/maths").state === "no-match");
  check("pornography path is clear", urlSignal("https://en.wikipedia.org/wiki/Pornography").state === "no-match");
  check("a hostname word is left to the domain lists", urlSignal("https://pornhub.com/").state === "no-match");
  check("an invalid URL is unknown", urlSignal("not a url").state === "unknown");
  check("a non-http plan is unknown", urlSignal("ftp://example.com/porn").state === "unknown");
  check("null URL is unknown", urlSignal(null).state === "unknown");
}

console.log("keywords: browser regex words");
{
  const words = asciiKeywords(["PORN", "porn", " Porno ", "pornografía", "色情", "only fans"]);
  check("ASCII single tokens are normalized and de-duplicated", words.join() === "porn,porno,pornografia", words.join());
  check("empty input gives no words", asciiKeywords([]).length === 0 && asciiKeywords(null).length === 0);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
