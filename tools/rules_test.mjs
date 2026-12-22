// Test the network rules without a browser.
// Run: "$FREEBUFF_BUN" tools/rules_test.mjs   (from the guardian folder)

import {
  buildRules,
  PRIORITY,
  SAFE_SEARCH,
  KEYWORDS,
  MAX_REGEX_DOMAINS,
  MAX_REGEX_CHARS,
  regexFor,
  redirectTarget,
  categoryList,
  cleanList,
  cleanRemoteDomains,
  keywordRegex,
} from "../extension/rules.js";

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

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

const PAGE = "chrome-extension://abc/blocked.html";
const ADULT = ["pornhub.com", "www.xvideos.com", "example-porn.net"];

console.log("rules: safe search");
{
  const rules = buildRules({ settings: { safeSearch: true }, blockedPageUrl: PAGE });
  check("one rule per search engine", rules.length === SAFE_SEARCH.length, String(rules.length));
  check(
    "google gets safe=active",
    rules.some((r) =>
      r.condition.requestDomains.includes("google.com") &&
      r.action.redirect.transform.queryTransform.addOrReplaceParams[0].key === "safe"
    )
  );
  check("only main_frame is redirected", rules.every((r) => r.condition.resourceTypes.includes("main_frame")));
  check("only a search page is touched", rules.every((r) => Boolean(r.condition.urlFilter)));
}

console.log("rules: whitelist");
{
  const rules = buildRules({
    settings: { allowList: ["safe-site.com"], customBlock: ["safe-site.com"] },
    blockedPageUrl: PAGE,
  });
  const allow = rules.filter((r) => r.action.type === "allow");
  check("allow rule exists", allow.length === 1);
  check("allow has top priority", allow[0].priority === PRIORITY.allow);
  check(
    "allow beats the block rule",
    allow[0].priority > Math.max(...rules.filter((r) => r.priority !== PRIORITY.allow).map((r) => r.priority))
  );

  const suffixRules = buildRules({
    settings: {
      allowList: ["www.co.uk", "co.uk", "www.com.au", "com.au", "www.co.jp", "co.jp", "bad-.com"],
    },
    blockedPageUrl: PAGE,
  });
  const allowDomains = suffixRules
    .filter((r) => r.action.type === "allow")
    .flatMap((r) => r.condition.requestDomains || []);
  check(
    "allow rules keep only registrable public-suffix entries",
    allowDomains.join() === "www.co.uk,www.com.au,www.co.jp",
    allowDomains.join()
  );
  check("allow rules never contain a bare public suffix", !allowDomains.includes("co.uk") && !allowDomains.includes("com.au") && !allowDomains.includes("co.jp"));
  check("allow rules drop invalid labels", !allowDomains.includes("bad-.com"));
}

console.log("rules: block list");
{
  const rules = buildRules({ settings: {}, adultDomains: ADULT, blockedPageUrl: PAGE });
  const page = rules.filter((r) => r.condition.resourceTypes.includes("main_frame"));
  const sub = rules.filter((r) => r.action.type === "block" && r.condition.resourceTypes.includes("image"));
  check("one page rule for three domains", page.length === 1, String(page.length));
  check("page goes to the block screen", page[0].action.redirect.regexSubstitution === `${PAGE}?u=\\0`);
  check("subresources are blocked", sub.length === 1);
  check("block rules use the adult priority", page[0].priority === PRIORITY.adult);
  check("regex stays small", page[0].condition.regexFilter.length <= MAX_REGEX_CHARS);
}

console.log("rules: priority order");
{
  const rules = buildRules({
    settings: { customBlock: ["mine.com"], categories: {}, allowList: [] },
    adultDomains: ["adult.com"],
    categoryDomains: ["game.com"],
    blockedPageUrl: PAGE,
  });
  const page = rules.filter((r) => r.action.type === "redirect" && r.condition.resourceTypes.includes("main_frame"));
  // A rule may match by regexFilter (named block page) or by requestDomains.
  const byHost = (host) =>
    page.find((r) =>
      r.condition.regexFilter
        ? new RegExp(r.condition.regexFilter).test(`https://${host}/x`)
        : (r.condition.requestDomains || []).includes(host)
    );
  check("own list wins over a category", byHost("mine.com").priority > byHost("game.com").priority);
  check("a category wins over the adult list", byHost("game.com").priority > byHost("adult.com").priority);
  check("a category uses requestDomains, not a regex", !byHost("game.com").condition.regexFilter);
  check("a category still sends the page to the block screen", Boolean(byHost("game.com").action.redirect.extensionPath));
  check("the adult list keeps the site name in the link", Boolean(byHost("adult.com").condition.regexFilter));
};

console.log("rules: plain fallback");
{
  const rules = buildRules({ settings: {}, adultDomains: ADULT, blockedPageUrl: PAGE, plain: true });
  const page = rules.filter((r) => r.action.type === "block" && r.condition.resourceTypes.includes("main_frame"));
  check("plain mode blocks the page", page.length === 1, String(page.length));
  check("plain mode has no block screen", !rules.some((r) => r.action.redirect && r.action.redirect.regexSubstitution));
  check("plain mode keeps the adult priority", page[0] && page[0].priority === PRIORITY.adult);
  const custom = buildRules({
    settings: { redirectUrl: "https://example.org/why" },
    adultDomains: ["adult.com"],
    blockedPageUrl: PAGE,
    plain: true,
  });
  check("plain mode drops the custom link too", !custom.some((r) => r.action.type === "redirect"));
  check("plain mode still hides the site", custom.every((r) => r.action.type === "block" || r.action.type === "allow"));
}

console.log("rules: custom redirect");
{
  const url = "https://example.org/why";
  const target = redirectTarget({ redirectUrl: url }, PAGE);
  const rules = buildRules({ settings: { redirectUrl: url }, adultDomains: ADULT, blockedPageUrl: PAGE });
  check("a full link is accepted", target.url === url);
  check("the page rule uses the link", rules.some((r) => r.action.redirect && r.action.redirect.url === url));
  check("a broken link falls back to the block screen", redirectTarget({ redirectUrl: "nope" }, PAGE).blockedPageUrl === PAGE);
}

console.log("rules: regex");
{
  const re = new RegExp(regexFor(["pornhub.com"]));
  check("plain host matches", re.test("https://pornhub.com/view"));
  check("subdomain matches", re.test("https://de.pornhub.com/x"));
  check("port matches", re.test("http://pornhub.com:8080/x"));
  check("look-alike host is safe", !re.test("https://notpornhub.com/x"));
  check("other host is safe", !re.test("https://example.com/pornhub.com"));
  check("clean list drops junk", cleanList(["A.com", "", "#x", "nodot", "a.com"]).length === 1);
  check(
    "clean list drops public suffixes and bad labels",
    cleanList(["co.uk", "www.co.uk", "bad-.com", "-bad.com", "a..com"]).join() === "www.co.uk"
  );
}

console.log("rules: adult words");
{
  const rules = buildRules({
    settings: {},
    adultDomains: ADULT,
    keywords: KEYWORDS,
    blockedPageUrl: PAGE,
  });
  const wordRules = rules.filter((r) => r.priority === PRIORITY.keyword);
  check("one word rule only", wordRules.length === 1, String(wordRules.length));
  const rule = wordRules[0];
  check(
    "the word rule sends a page away",
    rule && rule.action.type === "redirect" && rule.condition.resourceTypes.includes("main_frame")
  );
  const re = new RegExp(rule.condition.regexFilter);
  check("a porn subreddit matches", re.test("https://www.reddit.com/r/porn/"));
  check("a nude link matches", re.test("https://example.com/nude-pics"));
  check("an nsfw page matches", re.test("https://www.reddit.com/r/nsfw"));
  check("essex is safe", !re.test("https://www.essex.gov.uk/x"));
  check("pornfree is safe", !re.test("https://www.reddit.com/r/pornfree/"));
  check("the wikipedia article is safe", !re.test("https://en.wikipedia.org/wiki/pornography"));
  check("an empty word list adds no rule", buildRules({ settings: {} }).length === 0);
  check(
    "plain mode never redirects",
    buildRules({ settings: {}, keywords: KEYWORDS, blockedPageUrl: PAGE, plain: true }).every(
      (r) => r.action.type !== "redirect"
    )
  );
  check("the whitelist beats a word", PRIORITY.allow > PRIORITY.keyword);
}

console.log("rules: sites that hide behind a friendly name");
{
  const rules = buildRules({
    settings: {},
    adultDomains: ["superchatlive.com"],
    keywords: KEYWORDS,
    blockedPageUrl: PAGE,
  });
  const listing = rules.filter(
    (r) => r.priority === PRIORITY.adult && r.condition.resourceTypes.includes("main_frame")
  );
  check("the site gets a page rule", listing.length === 1, String(listing.length));
  const re = new RegExp(listing[0].condition.regexFilter);
  check("superchatlive is blocked", re.test("https://superchatlive.com/"));
  check("its www host is blocked", re.test("https://www.superchatlive.com/room/1"));
  check("a look-alike stays open", !re.test("https://notsuperchatlive.com/"));
}

console.log("rules: remote block list");
{
  const clean = cleanRemoteDomains([
    "NewSite.com",
    "https://www.other.com/watch/path",
    ".dot.com",
    "  space .com ",
    "no-dot",
    "bad_domain.com",
    "newSite.com",
    `${"x".repeat(300)}.com`,
  ]);
  check("a plain domain is kept and made lower case", clean.includes("newsite.com"), clean.join());
  check("the scheme, www and the path are dropped", clean.includes("other.com"), clean.join());
  check("a leading dot is dropped", clean.includes("dot.com"), clean.join());
  check("a line with a space is dropped", !clean.some((d) => /\s/.test(d)));
  check("a line with no dot is dropped", !clean.includes("no-dot"));
  check("a host with an underscore is dropped", !clean.includes("bad_domain.com"));
  check("a duplicate is kept once", clean.filter((d) => d === "newsite.com").length === 1);
  check("a very long line is dropped", clean.every((d) => d.length <= 253));
  check("an empty answer is possible", cleanRemoteDomains([]).length === 0);
  check(
    "the cap works",
    cleanRemoteDomains(Array.from({ length: 30 }, (_, i) => `a${i}.com`), 5).length === 5
  );
  check("a string instead of a list is ignored", cleanRemoteDomains("pornhub.com").length === 0);
}

console.log("rules: size");
{
  const many = Array.from({ length: 3000 }, (_, i) => `site${i}.example`);
  const rules = buildRules({ settings: {}, adultDomains: many, blockedPageUrl: PAGE });
  const ids = new Set(rules.map((r) => r.id));
  check("rule ids are unique", ids.size === rules.length);
  check(
    "every regex fits the browser memory limit",
    rules.every((r) => !r.condition.regexFilter || r.condition.regexFilter.length <= MAX_REGEX_CHARS)
  );
  check("under the Chrome limit of 5000", rules.length < 5000, String(rules.length));
  const redirects = rules.filter(
    (r) => r.action.type === "redirect" && r.condition.resourceTypes.includes("main_frame")
  );
  const covered = (host) =>
    redirects.some((r) =>
      r.condition.regexFilter
        ? new RegExp(r.condition.regexFilter).test(`https://${host}/`)
        : (r.condition.requestDomains || []).includes(host)
    );
  const missing = many.filter((d) => !covered(d));
  check("3000 domains are covered", missing.length === 0, missing.slice(0, 3).join());
}

console.log("rules: large domain list stays under the rule limit");
{
  const many = Array.from({ length: 20000 }, (_, i) => `s${i}.example`);
  const rules = buildRules({
    settings: {},
    adultDomains: many,
    keywords: KEYWORDS,
    blockedPageUrl: PAGE,
  });
  check("20000 domains use fewer than 200 rules", rules.length < 200, String(rules.length));
  check("the whole set stays under 5000", rules.length < 5000);
  const pageRules = rules.filter(
    (r) => r.priority === PRIORITY.adult && r.condition.resourceTypes.includes("main_frame")
  );
  check("the short named part keeps the site name", pageRules.some((r) => Boolean(r.condition.regexFilter)));
  check("the long rest uses requestDomains", pageRules.some((r) => Array.isArray(r.condition.requestDomains)));
  check(
    "requestDomains stays at the browser cap of 1000",
    pageRules.every((r) => !r.condition.requestDomains || r.condition.requestDomains.length <= 1000)
  );
  const covered = (host) =>
    pageRules.some((r) =>
      r.condition.regexFilter
        ? new RegExp(r.condition.regexFilter).test(`https://${host}/`)
        : (r.condition.requestDomains || []).includes(host)
    );
  const missing = many.filter((d) => !covered(d));
  check("all 20000 domains are covered", missing.length === 0, missing.slice(0, 3).join());
}

console.log("rules: keyword normalization");
{
  const re = new RegExp(keywordRegex(["PORN", "porn", " Porno ", "pornografía", "色情"]));
  check("upper case and duplicates are folded", re.test("https://example.com/porn/"), re.source);
  check("an accented Latin word folds to ASCII", re.test("https://example.com/pornografia/"), re.source);
  check("the word still needs a boundary", !re.test("https://example.com/pornfree/"), re.source);
  check("empty input gives an empty pattern", keywordRegex([]) === "" && keywordRegex(null) === "");
  check("non-ASCII-only input adds no browser regex", keywordRegex(["色情"]) === "");
}

console.log("rules: the browser memory limit (Edge 159)");
{
  // A 150 domain list in one regex made updateDynamicRules fail in the browser:
  // "Rule with id 4 was skipped as the regexFilter value exceeded the 2KB
  // memory limit when compiled". Small groups are the fix, so pin the size.
  const curated = readFileSync(join(dirname(fileURLToPath(import.meta.url)), "..", "extension", "blocklist.txt"), "utf8")
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter((line) => line && !line.startsWith("#") && line.includes("."));
  const rules = buildRules({ settings: {}, adultDomains: curated, keywords: KEYWORDS, blockedPageUrl: PAGE });
  const page = rules.filter((r) => r.action.type === "redirect" && r.priority === PRIORITY.adult);
  check("the curated list is split into groups", page.length > 1, String(page.length));
  check(
    "no group holds more than " + MAX_REGEX_DOMAINS + " domains",
    page.every((r) => r.condition.regexFilter.length <= MAX_REGEX_CHARS)
  );
  check("every curated domain is in some rule", page.length * MAX_REGEX_DOMAINS >= curated.length);
  check("the whole set stays under 100 rules", rules.length < 100, String(rules.length));
  const covered = (host) => page.some((rule) => new RegExp(rule.condition.regexFilter).test(`https://${host}/`));
  check("xhamster.com is in the curated source list", curated.includes("xhamster.com"));
  check("xhamster.com root host matches a packaged rule", covered("xhamster.com"));
  check("www.xhamster.com matches a packaged rule", covered("www.xhamster.com"));
  check("media.xhamster.com subdomain matches a packaged rule", covered("media.xhamster.com"));
  check("look-alike xhamster.com.evil.test does not match", !covered("xhamster.com.evil.test"));
  check("hotmaals.art is in the curated source list", curated.includes("hotmaals.art"));
  check("hotmaals.art root host matches a packaged rule", covered("hotmaals.art"));
  check("www.hotmaals.art matches a packaged rule", covered("www.hotmaals.art"));
  check("media.hotmaals.art subdomain matches a packaged rule", covered("media.hotmaals.art"));
  check("look-alike hotmaals.art.evil.test does not match", !covered("hotmaals.art.evil.test"));
  check("unrelated clean host does not match", !covered("example.org"));
  const re = new RegExp(page[0].condition.regexFilter);
  check("the first domain still matches", re.test(`https://${curated[0]}/x`), curated[0]);
}

console.log("rules: categories");
{
  const all = { gaming: ["twitch.tv"], dating: ["tinder.com"] };
  check("only chosen categories", categoryList({ categories: { dating: true } }, all).join() === "tinder.com");
  check("nothing chosen gives nothing", categoryList({}, all).length === 0);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
