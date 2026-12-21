import { redactDiagnostics } from "../extension/diagnostics.js";

let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }

const r = redactDiagnostics({ version: "1.0", url: "https://secret", nested: { pageText: "hello", ok: 5 } });
check("url redacted", r.url === "[redacted]", r.url);
check("pageText redacted", r.nested.pageText === "[redacted]", r.nested.pageText);
check("safe kept", r.nested.ok === 5, r.nested.ok);
check("version kept", r.version === "1.0", r.version);

console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
