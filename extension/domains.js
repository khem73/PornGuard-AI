// PornGuard AI domain rules: pure functions only, no browser API.
//
// One place for domain cleanup, matching, source merging and remote update
// validation. A domain is never called "safe" here: the best answer for a
// domain that matches no list is "unknown".

import { URL_KEYWORDS, urlSignal } from "./keywords.js";

// Multi-label public suffixes used to stop an allow/block entry from matching
// an entire public registry. This is a curated subset of the public suffix
// rules published at https://publicsuffix.org/list/ (Mozilla Public Suffix
// List, MPL-2.0). No external list file is copied into the extension. The set
// covers common country-code registry suffixes and large private suffixes;
// single-label suffixes (for example "com" and "uk") are always public
// suffixes. When a suffix is not in this set, the last label is used.
export const PUBLIC_SUFFIXES = new Set(
  `
  co.uk org.uk me.uk ltd.uk plc.uk net.uk ac.uk gov.uk mod.uk nhs.uk police.uk sch.uk
  com.au net.au org.au edu.au gov.au asn.au id.au
  co.jp ne.jp or.jp go.jp ac.jp ed.jp gr.jp lg.jp
  co.nz net.nz org.nz govt.nz ac.nz school.nz geek.nz gen.nz kiwi.nz maori.nz
  com.br net.br org.br gov.br edu.br mil.br art.br blog.br
  co.in net.in org.in gov.in ac.in edu.in res.in
  com.cn net.cn org.cn gov.cn edu.cn ac.cn
  com.mx org.mx gob.mx edu.mx net.mx
  co.za org.za gov.za ac.za net.za
  com.sg edu.sg gov.sg org.sg net.sg
  com.hk edu.hk gov.hk org.hk net.hk idv.hk
  com.tw edu.tw gov.tw org.tw net.tw
  com.tr gov.tr edu.tr org.tr net.tr
  com.ar gob.ar org.ar net.ar
  com.co gov.co edu.co org.co net.co
  com.pe gob.pe org.pe edu.pe net.pe
  com.my gov.my edu.my org.my net.my
  com.ph gov.ph edu.ph org.ph net.ph
  com.vn gov.vn edu.vn org.vn net.vn
  co.id go.id ac.id or.id web.id
  com.pk gov.pk edu.pk org.pk net.pk
  com.eg gov.eg edu.eg org.eg net.eg
  co.ke go.ke ac.ke or.ke
  com.ng gov.ng edu.ng org.ng
  co.il gov.il ac.il org.il
  com.ua gov.ua edu.ua org.ua net.ua
  co.kr or.kr go.kr ac.kr ne.kr
  com.ru org.ru net.ru
  com.pl net.pl org.pl info.pl
  co.th or.th ac.th go.th in.th
  com.sa gov.sa edu.sa org.sa net.sa
  com.qa gov.qa edu.qa org.qa net.qa
  com.kw gov.kw edu.kw org.kw net.kw
  com.ec gov.ec edu.ec org.ec net.ec
  com.uy gub.uy org.uy net.uy
  com.py gov.py org.py net.py
  com.bo gob.bo org.bo net.bo
  com.do gob.do org.do net.do
  com.gt gob.gt org.gt net.gt
  com.sv gob.sv org.sv net.sv
  com.hn gob.hn org.hn net.hn
  com.ni gob.ni org.ni net.ni
  com.pa gob.pa org.pa net.pa
  com.ve gob.ve org.ve net.ve
  co.zw gov.zw ac.zw org.zw
  com.gh gov.gh edu.gh org.gh
  com.et gov.et edu.et org.et
  com.tz go.tz ac.tz or.tz
  com.ug go.ug ac.ug or.ug
  com.bd gov.bd edu.bd org.bd net.bd
  com.np gov.np edu.np org.np net.np
  com.lk gov.lk edu.lk org.lk net.lk
  com.mm gov.mm edu.mm org.mm net.mm
  com.kh gov.kh edu.kh org.kh net.kh
  com.la gov.la edu.la org.la net.la
  com.mo gov.mo edu.mo org.mo net.mo
  blogspot.com github.io pages.dev netlify.app vercel.app herokuapp.com appspot.com
  `.trim().split(/\s+/)
);

function baseDomain(text) {
  const labels = text.split(".");
  for (let i = 0; i < labels.length; i += 1) {
    const candidate = labels.slice(i).join(".");
    if (PUBLIC_SUFFIXES.has(candidate)) return candidate;
  }
  return labels[labels.length - 1];
}

// True when the name is a public suffix on its own, for example "co.uk",
// "com.au" or "com". It is not a website that can be put on a list.
export function isPublicSuffix(value) {
  let text = String(value == null ? "" : value).trim().toLowerCase();
  text = text.replace(/^\.+|\.+$/g, "");
  if (!text) return false;
  const labels = text.split(".");
  if (labels.length === 1) return true;
  return baseDomain(text) === text;
}

// Validate the label shape, label length, total length and public-suffix
// boundary. Empty string means invalid.
function validDomain(text) {
  if (!text || text.length > 253) return "";
  const labels = text.split(".");
  if (labels.length < 2) return "";
  for (const label of labels) {
    if (!label || label.length > 63) return "";
    if (!/^[a-z0-9-]+$/.test(label)) return "";
    if (label.startsWith("-") || label.endsWith("-")) return "";
  }
  const suffix = baseDomain(text);
  if (!suffix || suffix === text) return "";
  return text;
}

// Lower case, strip a scheme, path, port, wildcard prefix, leading dots and a
// leading "www.", strip a trailing dot, and validate the label shape. "www."
// is removed only when the rest is a valid registrable domain, so "www.co.uk"
// stays "www.co.uk" instead of becoming the public suffix "co.uk".
export function normalizeDomain(value) {
  let text = String(value == null ? "" : value).trim().toLowerCase();
  if (!text) return "";
  text = text.replace(/^[a-z][a-z0-9+.-]*:\/\//, "");
  text = text.replace(/^[^@/]*@/, "");
  text = text.split(/[/?#\\]/)[0];
  text = text.replace(/:\d+$/, "");
  text = text.replace(/^\*?\.+/, "").replace(/\.+$/, "");
  if (!text) return "";
  if (text.startsWith("www.")) {
    const withoutWww = validDomain(text.slice(4));
    if (withoutWww) text = withoutWww;
  }
  return validDomain(text);
}

export function cleanDomainList(list, limit = 20000) {
  const seen = new Set();
  const out = [];
  for (const item of Array.isArray(list) ? list : []) {
    const text = normalizeDomain(item);
    if (!text || seen.has(text)) continue;
    seen.add(text);
    out.push(text);
    if (out.length >= limit) break;
  }
  return out;
}

// True when host is the domain itself or a subdomain of it. Both sides are
// normalized first, so "WWW.Example.com." matches "example.com".
export function domainMatches(host, domain) {
  const h = normalizeDomain(host);
  const d = normalizeDomain(domain);
  if (!h || !d) return false;
  return h === d || h.endsWith(`.${d}`);
}

export function hostInList(host, list) {
  return (Array.isArray(list) ? list : []).some((domain) => domainMatches(host, domain));
}

// Merge several source lists in priority order (first list wins position) and
// remove duplicates after normalization.
export function mergeDomainLists(...lists) {
  const seen = new Set();
  const out = [];
  for (const list of lists) {
    for (const domain of cleanDomainList(list, 50000)) {
      if (seen.has(domain)) continue;
      seen.add(domain);
      out.push(domain);
    }
  }
  return out;
}

// Decide the state of one URL or host. The possible states are "allowed",
// "blocked" or "unknown"; there is no "safe" state.
export function classifyHost(
  host,
  { allowList = [], customBlock = [], adultDomains = [], href = "" } = {}
) {
  const cleanHost = normalizeDomain(host);
  if (!cleanHost) {
    return { state: "unknown", reason: "invalid-host", matched: "" };
  }
  if (hostInList(cleanHost, allowList)) {
    return { state: "allowed", reason: "allow-list", matched: cleanHost };
  }
  if (hostInList(cleanHost, customBlock)) {
    return { state: "blocked", reason: "custom-block", matched: cleanHost };
  }
  if (hostInList(cleanHost, adultDomains)) {
    return { state: "blocked", reason: "adult-list", matched: cleanHost };
  }
  const signal = urlSignal(href || `https://${cleanHost}`, URL_KEYWORDS);
  if (signal.state === "matched") {
    return { state: "blocked", reason: "keyword", matched: signal.matches[0] };
  }
  return { state: "unknown", reason: "not-on-list", matched: "" };
}

// Validate a remote list update before it replaces the stored list.
// Rules:
//   - the answer must be a list or {domains: [...]}
//   - at least `min` valid domains must remain
//   - fewer than half of the lines may be invalid
//   - a list must not fall below half its previous size when the old list was
//     at least twice `min` (keeps a broken download from wiping the list)
export function validateRemoteUpdate(raw, { max = 20000, min = 50, previous = [] } = {}) {
  const input = Array.isArray(raw)
    ? raw
    : raw && typeof raw === "object" && Array.isArray(raw.domains)
      ? raw.domains
      : null;
  if (!input) return { ok: false, reason: "not-a-list", domains: [] };
  // Check quality on the full cleaned list, then apply the size cap. Otherwise
  // a valid list that is only cut to `max` would look full of bad lines.
  const all = cleanDomainList(input, 50000);
  const domains = all.slice(0, max);
  if (all.length === 0) return { ok: false, reason: "too-small", domains: [] };
  if (all.length < min) return { ok: false, reason: "too-small", domains: [] };
  if (input.length > 0 && all.length * 2 < input.length) {
    return { ok: false, reason: "too-many-invalid", domains: [] };
  }
  const old = cleanDomainList(previous, max);
  if (old.length >= min * 2 && all.length * 2 < old.length) {
    return { ok: false, reason: "sudden-shrink", domains: [] };
  }
  return { ok: true, reason: "ok", domains };
}
