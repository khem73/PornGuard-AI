// Sprint 25: release candidate tests.
// Run: "$FREEBUFF_BUN" tools/sprint25_release_candidate_test.mjs

import { readFileSync } from "node:fs";
let pass=0,fail=0;
function check(n,ok,e=""){ if(ok){pass++;console.log("  ok   "+n);}else{fail++;console.log("  FAIL "+n+(e?" -> "+e:""));} }

const pkgTest = readFileSync("tools/licensing_package_test.py","utf8");
check("licensing package test present", pkgTest.includes("model-backed"));
const manifest = readFileSync("extension/manifest.json","utf8");
check("manifest version 0.14.1", manifest.includes('"version": "0.14.1"'));
const provenance = readFileSync("extension/model_provenance.json","utf8");
check("provenance present", provenance.includes("2b91a4a71e722fd2029d9a6d06f63022a8750fe5"));
check("no remote executable fetch in background", !readFileSync("extension/background.js","utf8").includes("eval("));
console.log(`\nSprint 25 release tests: ${pass} passed, ${fail} failed`);
process.exit(fail?1:0);
