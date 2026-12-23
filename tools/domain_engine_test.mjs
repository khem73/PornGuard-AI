import { normalizeDomain, domainMatches, cleanDomainList } from "../extension/domains.js";

let pass=0, fail=0, failures=[];
function check(name, actual, expected) {
  if (actual === expected) { pass++; }
  else { fail++; failures.push({name, actual, expected}); }
}

// normalizeDomain table
const normCases = [
  ["Example.COM", "example.com"],
  ["  example.com  ", "example.com"],
  ["http://example.com/path", "example.com"],
  ["https://user@example.com:8080/", "example.com"],
  ["example.com.", "example.com"],
  ["*.example.com", "example.com"],
  ["WWW.EXAMPLE.COM", "example.com"],
  ["", ""],
  ["not-a-domain", ""],
  ["example", ""],
];
for (const [input, expected] of normCases) {
  check(`normalize(${JSON.stringify(input)})`, normalizeDomain(input), expected);
}

// domainMatches table
const matchCases = [
  ["sub.example.com", "example.com", true],
  ["example.com", "example.com", true],
  ["evil-example.com", "example.com", false],
  ["example.com.evil.com", "example.com", false],
  ["EXAMPLE.COM", "example.com", true],
  ["", "example.com", false],
  ["example.com", "", false],
];
for (const [host, domain, expected] of matchCases) {
  check(`domainMatches(${host}, ${domain})`, domainMatches(host, domain), expected);
}

// cleanDomainList dedup
check("cleanDomainList dedup", JSON.stringify(cleanDomainList(["a.com","A.COM","b.com"])), JSON.stringify(["a.com","b.com"]));

console.log(`passed=${pass} failed=${fail}`);
if (fail) { console.log(JSON.stringify(failures, null, 2)); process.exit(1); }