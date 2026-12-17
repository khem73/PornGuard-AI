import { validateBackup, approvedKeys, BACKUP_SCHEMA_VERSION } from "../extension/backup.js";
import { parseBulkText } from "../extension/bulk_import.js";
import { DEFAULTS } from "../extension/settings.js";

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("backup: schema");
{
  const v = validateBackup(null);
  check("null backup rejected", !v.ok);
  const v2 = validateBackup("x");
  check("string rejected", !v2.ok);
  const v3 = validateBackup({ schemaVersion: 99, settings: {} });
  check("future schema rejected", !v3.ok);
  const v4 = validateBackup({ schemaVersion: 1, settings: "x" });
  check("non-object settings rejected", !v4.ok);
}

console.log("backup: approved keys only");
{
  const good = { schemaVersion: 1, settings: { ...DEFAULTS } };
  const r = validateBackup(good);
  check("valid backup accepted", r.ok, JSON.stringify(r.errors));
  const bad = { schemaVersion: 1, settings: { ...DEFAULTS, secretToken: "x" } };
  const r2 = validateBackup(bad);
  check("unknown field rejected", !r2.ok && r2.errors.some(e => e.includes("Unknown")));
}

console.log("backup: domain validation");
{
  const withSuffix = { schemaVersion: 1, settings: { ...DEFAULTS, allowList: ["co.uk"] } };
  const r = validateBackup(withSuffix);
  check("public suffix in allowlist rejected", !r.ok);
  const withBad = { schemaVersion: 1, settings: { ...DEFAULTS, customBlock: ["bad_domain"] } };
  const r2 = validateBackup(withBad);
  check("invalid domain rejected", !r2.ok);
  const dup = { schemaVersion: 1, settings: { ...DEFAULTS, customBlock: ["Example.com", "example.com"] } };
  const r3 = validateBackup(dup);
  check("duplicates removed", r3.ok && r3.settings.customBlock.length === 1);
}

console.log("backup: 200 cap");
{
  const big = Array.from({ length: 201 }, (_, i) => `site${i}.example`);
  const r = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS, customBlock: big } });
  check("over 200 customBlock rejected", !r.ok && r.errors.some(e => e.includes("200-entry")));
  const r2 = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS, allowList: big } });
  check("over 200 allowList rejected", !r2.ok);
  const ok200 = Array.from({ length: 200 }, (_, i) => `site${i}.example`);
  const r3 = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS, customBlock: ok200 } });
  check("exactly 200 accepted", r3.ok);
}

console.log("backup: non-domain fields");
{
  const r = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS, enabled: "yes" } });
  check("boolean type checked", !r.ok);
  const r2 = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS, sensitivity: 5 } });
  check("string type checked", !r2.ok);
  const r3 = validateBackup({ schemaVersion: 1, settings: { ...DEFAULTS, categories: { gaming: true } } });
  check("object merged", r3.ok && r3.settings.categories.gaming === true && r3.settings.categories.gambling === false);
}

console.log("bulk import: parsing");
{
  const existing = ["a.com"];
  const info = parseBulkText("a.com\nb.com\n# comment\n\nbad_domain\nco.uk\nhttps://www.c.com/x\ndup.com\ndup.com", false, existing);
  check("total lines counted", info.total === 9);
  check("valid new entries", info.valid.join() === "b.com,c.com,dup.com", info.valid.join());
  check("already present", info.already.join() === "a.com");
  check("duplicates counted", info.duplicates.length === 1);
  check("invalid counted", info.invalid.length >= 2);
  check("public suffix counted", info.publicSuffixRejects === 1);
}

console.log("bulk import: allowlist cross-contamination");
{
  const info = parseBulkText("evil.example", true, []);
  check("single valid entry", info.valid.length === 1);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);