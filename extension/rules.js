// PornGuard AI network rules. Pure functions only: no browser API here, so the
// same code runs under Bun in tools/rules_test.mjs.
//
// Order of power (higher priority wins):
//   allow list (300) > safe search (260) > own block list (200)
//   > categories (150) > adult list (100) > adult words (90)

import { cleanDomainList, normalizeDomain, websiteEntryHostname, websiteEntryEnabled, websiteEntryIncludesSubdomains } from "./domains.js";
import { URL_KEYWORDS, asciiKeywords, customUrlAsciiKeywords } from "./keywords.js";

// The adult word list lives in keywords.js and is re-exported here for callers.
export { URL_KEYWORDS as KEYWORDS };

export const PRIORITY = {
  allow: 300,
  safeSearch: 260,
  customBlock: 200,
  category: 150,
  adult: 100,
  keyword: 90,
};

// Adult words. They catch a new site that is not on the list yet, for example
// "https://www.reddit.com/r/porn/" or "https://example.com/nude-pics".
// A word must stand alone: "essex.gov.uk" and "pornfree" do not match.
const MAIN_FRAME = ["main_frame"];
const SUB_FRAME = [
  "sub_frame",
  "image",
  "media",
  "xmlhttprequest",
  "script",
  "stylesheet",
  "font",
  "object",
  "ping",
  "websocket",
  "other",
  "csp_report",
];

// Chrome limits a compiled regex to 2 KB of *memory*, not 2 KB of text, and the
// memory grows with the length of the alternation. A long list of domains went
// over that limit in Edge 159: the whole updateDynamicRules call failed and no
// dynamic rule was added at all, so the curated list, the categories and safe
// search were off while the page still looked protected.
//
// Measured in Edge 159.0.4402.55 with our own 150 domain list
// (tools/regex_probe.py): 6 domains per rule (a 133 character pattern) are
// accepted, 8 domains (165 characters) are refused with
// "memoryLimitExceeded". MAX_REGEX_CHARS caps the whole pattern and keeps a
// margin below 133. Only lists that need the site name on the block page use
// a regex; the bigger lists use requestDomains, which has no such limit.
export const MAX_REGEX_DOMAINS = 5;
export const MAX_REGEX_CHARS = 120;
export const MAX_REQUEST_DOMAINS = 1000;
// Above this count a list switches to requestDomains and a fixed block page.
// A regex rule needs one rule per small group; a long list would hit the
// browser limit of 5000 dynamic rules. The curated list (150) keeps the site
// name; a large merged list keeps blocking without the name.
export const MAX_NAMED_DOMAINS = 200;

export const SAFE_SEARCH = [
  {
    name: "Google",
    param: "safe",
    value: "active",
    filter: "/search",
    domains: [
      "google.com", "google.co.uk", "google.de", "google.fr", "google.co.in",
      "google.ca", "google.com.au", "google.es", "google.it", "google.nl",
      "google.com.br", "google.co.jp", "google.ru", "google.pl", "google.com.mx",
    ],
  },
  { name: "Bing", param: "adlt", value: "strict", filter: "/search", domains: ["bing.com"] },
  { name: "DuckDuckGo", param: "kp", value: "1", filter: "?q=", domains: ["duckduckgo.com"] },
];

function escapeRe(text) {
  return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function cleanList(list) {
  const items = Array.isArray(list)
    ? list
    : list && typeof list === "object"
      ? Object.values(list).flat()
      : [];
  const out = [];
  const seen = new Set();
  for (const item of items) {
    const value = (item && typeof item === "object" && !Array.isArray(item))
      ? (item.hostname ?? item.domain ?? item.host ?? "")
      : item;
    const text = normalizeDomain(value);
    if (!text || seen.has(text)) continue;
    seen.add(text);
    out.push(text);
  }
  return out;
}

// Domains from the remote JSON file. A bad line is dropped, not trusted: the
// file comes from the network. The shape is checked, and the length is capped
// so one broken file cannot fill the disk or the rule limit.
export function cleanRemoteDomains(list, limit = 20000) {
  return cleanDomainList(list, limit);
}

function chunk(list, size = MAX_REQUEST_DOMAINS) {
  const out = [];
  for (let i = 0; i < list.length; i += size) out.push(list.slice(i, i + size));
  return out;
}

// "chrome-extension://<id>/blocked.html" -> "/blocked.html". A redirect rule
// with extensionPath sends the page to our block screen with no site name.
function extensionPath(blockedPageUrl) {
  const text = String(blockedPageUrl || "");
  const cut = text.replace(/^[a-z-]+:\/\/[^/]+/i, "");
  return cut.startsWith("/") ? cut : `/${cut}`;
}

// Groups by the length of the real pattern, so the cap and the test agree.
function groupDomains(domains, maxChars = MAX_REGEX_CHARS, maxItems = MAX_REGEX_DOMAINS, regexFn = regexFor) {
  const groups = [];
  let current = [];
  for (const domain of domains) {
    const trial = [...current, domain];
    if (current.length && (trial.length > maxItems || regexFn(trial).length > maxChars)) {
      groups.push(current);
      current = [domain];
    } else {
      current = trial;
    }
  }
  if (current.length) groups.push(current);
  return groups;
}

// Matches only the exact host (no subdomain prefix).
export function exactRegexFor(domains) {
  const body = (Array.isArray(domains) ? domains : [domains]).map(escapeRe).join("|");
  return `^https?://(${body})(:\\d+)?(?:/.*)?$`;
}

// One regular expression for all the adult words. Chrome DNR wants a valid
// RE2 pattern, so the words are plain ASCII tokens, de-duplicated after
// normalization (upper case and accented input is folded first).
export function keywordRegex(words) {
  const list = asciiKeywords(words);
  if (!list.length) return "";
  const body = list.map(escapeRe).join("|");
  // The word must stand between two non-letters, so "pornfree" and
  // "pornography" stay open.
  return `^https?://(.*[^a-z0-9])?(${body})([^a-z0-9]|$)`;
}

// Matches the whole URL of one of the domains, with any subdomain.
export function regexFor(domains) {
  const body = domains.map(escapeRe).join("|");
  return `^https?://([^/]+\\.)?(${body})(:\\d+)?(?:/.*)?$`;
}

// Where a blocked page goes: the user's link, or our own block page.
export function redirectTarget(settings, blockedPageUrl) {
  const url = String((settings && settings.redirectUrl) || "").trim();
  if (/^https?:\/\/[^\s]+$/i.test(url)) return { url };
  return { blockedPageUrl };
}

function mainFrameAction(target, plain) {
  // The plain fallback blocks the page with no block screen. It is used when the
  // browser refuses the redirect to our own page.
  if (plain) return { type: "block" };
  if (target.url) return { type: "redirect", redirect: { url: target.url } };
  // `\0` is the matched URL, so the block page can name the site.
  return {
    type: "redirect",
    redirect: { regexSubstitution: target.blockedPageUrl + "?u=\\0" },
  };
}

export function buildRules({
  settings = {},
  adultDomains = [],
  categoryDomains = {},
  blockedPageUrl = "blocked.html",
  keywords = [],
  customKeywords = [],
  limit = 5000,
  plain = false,
} = {}) {
  const rules = [];
  let nextId = 1;
  const push = (rule) => {
    if (rules.length < limit) rules.push({ id: nextId++, ...rule });
  };

  // 1. Whitelist. It also stops the AI scan in content.js.
  // Split entries by scope: subdomain-inclusive uses requestDomains (which
  // covers the host and its subdomains); exact-host uses a regex so only the
  // named host is allowed.
  const allowEntries = (settings.allowList || []).filter(websiteEntryEnabled);
  const allowSubdomainHosts = cleanDomainList(allowEntries.filter(websiteEntryIncludesSubdomains).map(websiteEntryHostname));
  const allowExactHosts = cleanDomainList(allowEntries.filter((e) => !websiteEntryIncludesSubdomains(e)).map(websiteEntryHostname));
  for (const group of groupDomains(allowSubdomainHosts)) {
    push({
      priority: PRIORITY.allow,
      action: { type: "allow" },
      condition: { requestDomains: group, resourceTypes: [...MAIN_FRAME, ...SUB_FRAME] },
    });
  }
  for (const group of groupDomains(allowExactHosts, MAX_REGEX_CHARS, MAX_REGEX_DOMAINS, exactRegexFor)) {
    push({
      priority: PRIORITY.allow,
      action: { type: "allow" },
      condition: { regexFilter: exactRegexFor(group), resourceTypes: [...MAIN_FRAME, ...SUB_FRAME] },
    });
  }

  // 2. Safe search. The redirect adds the parameter, so the next request has
  //    the same URL and Chrome drops the rule (no redirect loop).
  if (settings.safeSearch) {
    for (const engine of SAFE_SEARCH) {
      push({
        priority: PRIORITY.safeSearch,
        action: {
          type: "redirect",
          redirect: {
            transform: {
              queryTransform: {
                addOrReplaceParams: [{ key: engine.param, value: engine.value }],
              },
            },
          },
        },
        condition: {
          requestDomains: engine.domains,
          ...(engine.filter ? { urlFilter: engine.filter } : {}),
          resourceTypes: MAIN_FRAME,
        },
      });
    }
  }

  // 3. Block rules. A page goes to the block screen; a subresource is blocked.
  const target = redirectTarget(settings, blockedPageUrl);
  // `withName`: the block page names the site, which needs a regex so the rule
  // can pass the matched address. Costs rules, so it is used only for the short
  // lists. A long list uses requestDomains and a fixed block page.
  const addBlockSubdomain = (domains, priority, withName = true) => {
    const clean = cleanList(domains);
    if (!withName) {
      const page = plain
        ? { type: "block" }
        : target.url
          ? { type: "redirect", redirect: { url: target.url } }
          : { type: "redirect", redirect: { extensionPath: extensionPath(blockedPageUrl) } };
      for (const group of chunk(clean)) {
        push({ priority, action: page, condition: { requestDomains: group, resourceTypes: MAIN_FRAME } });
        push({
          priority,
          action: { type: "block" },
          condition: { requestDomains: group, resourceTypes: SUB_FRAME },
        });
      }
      return;
    }
    for (const group of groupDomains(clean.slice(0, MAX_NAMED_DOMAINS))) {
      const regexFilter = regexFor(group);
      push({
        priority,
        action: mainFrameAction(target, plain),
        condition: { regexFilter, resourceTypes: MAIN_FRAME },
      });
      push({
        priority,
        action: { type: "block" },
        condition: { regexFilter, resourceTypes: SUB_FRAME },
      });
    }
    const rest = clean.slice(MAX_NAMED_DOMAINS);
    if (rest.length) addBlockSubdomain(rest, priority, false);
  };
  const addBlockExact = (domains, priority) => {
    const clean = cleanList(domains);
    for (const group of groupDomains(clean, MAX_REGEX_CHARS, MAX_REGEX_DOMAINS, exactRegexFor)) {
      const regexFilter = exactRegexFor(group);
      push({
        priority,
        action: mainFrameAction(target, plain),
        condition: { regexFilter, resourceTypes: MAIN_FRAME },
      });
      push({
        priority,
        action: { type: "block" },
        condition: { regexFilter, resourceTypes: SUB_FRAME },
      });
    }
  };

  const splitByScope = (list) => {
    const sub = [];
    const exact = [];
    for (const item of Array.isArray(list) ? list : []) {
      if (!websiteEntryEnabled(item)) continue;
      const host = websiteEntryHostname(item);
      if (!host) continue;
      if (websiteEntryIncludesSubdomains(item)) sub.push(host);
      else exact.push(host);
    }
    return { sub, exact };
  };

  const customSplit = splitByScope(settings.customBlock);
  addBlockSubdomain(customSplit.sub, PRIORITY.customBlock);
  addBlockExact(customSplit.exact, PRIORITY.customBlock);

  // category and adult lists are always subdomain-inclusive strings.
  addBlockSubdomain(categoryDomains, PRIORITY.category, false);
  addBlockSubdomain(adultDomains, PRIORITY.adult);

  // 4. Adult words in the address. One page rule. A subresource block is too
  //    broad for a word, so only main frames are matched.
  const adultWords = Array.isArray(keywords) ? keywords : [];
  const adultFilter = keywordRegex(adultWords);
  if (adultFilter) {
    push({
      priority: PRIORITY.keyword,
      action: mainFrameAction(target, plain),
      condition: { regexFilter: adultFilter, resourceTypes: MAIN_FRAME },
    });
  }

  // 4b. Custom URL keywords (ASCII single tokens) in the address. They are
  //    grouped into small rules so one large or memory-heavy alternation
  //    cannot drop the adult-word rule or every custom keyword at once.
  //    Entries beyond the 40-token cap and non-ASCII/phrases are checked by
  //    the content script after the page loads.
  const customAscii = customUrlAsciiKeywords(customKeywords);
  const CHUNK = 8;
  for (let i = 0; i < customAscii.length; i += CHUNK) {
    const group = customAscii.slice(i, i + CHUNK);
    const filter = keywordRegex(group);
    if (filter) {
      push({
        priority: PRIORITY.keyword,
        action: mainFrameAction(target, plain),
        condition: { regexFilter: filter, resourceTypes: MAIN_FRAME },
      });
    }
  }

  return rules;
}

// The domains of the categories the user switched on.
export function categoryList(settings, allCategories) {
  const out = [];
  const chosen = (settings && settings.categories) || {};
  for (const [name, domains] of Object.entries(allCategories || {})) {
    if (!chosen[name]) continue;
    for (const domain of domains) out.push(domain);
  }
  return out;
}
