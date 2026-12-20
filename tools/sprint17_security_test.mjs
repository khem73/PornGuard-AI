// Sprint 17 security smoke tests.
// Run: "$FREEBUFF_BUN" tools/sprint17_security_test.mjs

import { readFileSync } from "node:fs";
import { join } from "node:path";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const manifest = JSON.parse(readFileSync(join(process.cwd(), "extension", "manifest.json"), "utf8"));
check("manifest v3", manifest.manifest_version === 3);
check("no tabs permission", !manifest.permissions.includes("tabs"));
check("no webRequest permission", !manifest.permissions.includes("webRequest"));
check("csp present", Boolean(manifest.content_security_policy));
check("csp no unsafe-inline", !manifest.content_security_policy.extension_pages.includes("unsafe-inline"));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
