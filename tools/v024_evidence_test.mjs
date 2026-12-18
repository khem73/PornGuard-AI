import { validateEvidence, makeEvidence, EVIDENCE_STATUSES } from "../extension/evidence.js";

let pass = 0, fail = 0;
function check(name, ok) { if (ok) { pass++; console.log("  ok   " + name); } else { fail++; console.log("  FAIL " + name); } }

{
  const e = makeEvidence({ provider: "mock", status: "ok", type: "classification", category: "explicit", score: 0.9 });
  check("valid evidence", validateEvidence(e) === null);
}
{
  const e = makeEvidence({ provider: "mock", status: "error", error: "timeout" });
  check("error evidence", validateEvidence(e) === null);
}
{
  const e = makeEvidence({ provider: "mock", status: "ok", category: "explicit", score: 2.0 });
  check("invalid score rejected", validateEvidence(e) !== null);
}
{
  const e = makeEvidence({ provider: "", status: "ok", category: "x", score: 0.5 });
  check("empty provider rejected", validateEvidence(e) !== null);
}
{
  const e = makeEvidence({ provider: "mock", status: "bogus", category: "x", score: 0.5 });
  check("unknown status rejected", validateEvidence(e) !== null);
}
{
  check("statuses set size", EVIDENCE_STATUSES.size === 4);
}

console.log(pass + " passed, " + fail + " failed");
process.exit(fail > 0 ? 1 : 0);
