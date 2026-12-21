import { buildDiagnostic, redactDiagnostics } from "../extension/diagnostics.js";

let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }

const d = buildDiagnostic({ settings: { enabled: true }, engine: { runtime: { executionProvider: "wasm" } }, aiAvailable: false, extensionVersion: "test" });
check("buildDiagnostic returns object", typeof d === "object" && d !== null, d);
check("version present", d.extensionVersion === "test", d.extensionVersion);
check("redact works", redactDiagnostics({ url: "x" }).url === "[redacted]", "redact");

console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
