import fs from "node:fs";
const files = ["popup.html","options.html","dashboard.html","onboarding.html"];
let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }
for (const f of files) {
  const s = fs.readFileSync("extension/"+f,"utf8");
  check(f+" has lang", /<html[^>]*lang=/.test(s), f);
  check(f+" no inline onclick", !/onclick=/.test(s), f);
}
console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
