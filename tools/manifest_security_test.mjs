import fs from "node:fs";
const manifest = JSON.parse(fs.readFileSync("extension/manifest.json", "utf8"));

let passed = 0, failed = 0, failures = [];
function check(name, cond, detail) { if (cond) passed++; else { failed++; failures.push({ name, detail }); } }

check("manifest v3", manifest.manifest_version === 3, manifest.manifest_version);
check("no externally_connectable", !manifest.externally_connectable, manifest.externally_connectable);
check("CSP present", !!manifest.content_security_policy && !!manifest.content_security_policy.extension_pages, manifest.content_security_policy);
check("no standalone unsafe-eval in CSP", !/(^|\s)'unsafe-eval'/.test(manifest.content_security_policy.extension_pages), manifest.content_security_policy.extension_pages);
check("permissions array", Array.isArray(manifest.permissions), manifest.permissions);
check("no management permission", !manifest.permissions.includes("management"), manifest.permissions);
check("no tabs permission", !manifest.permissions.includes("tabs"), manifest.permissions);
check("host_permissions declared", Array.isArray(manifest.host_permissions), manifest.host_permissions);

console.log(`passed=${passed} failed=${failed}`);
if (failed) { console.log(JSON.stringify(failures)); process.exit(1); }
