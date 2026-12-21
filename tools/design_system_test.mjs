import fs from "node:fs";
const files = ["popup.html","onboarding.html","dashboard.html"];
let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }
for (const f of files) {
  const s = fs.readFileSync("extension/"+f,"utf8");
  check(f+" references design_system.css", s.includes("design_system.css"), f);
}
check("design_system.css exists", fs.existsSync("extension/design_system.css"), "missing");
console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
