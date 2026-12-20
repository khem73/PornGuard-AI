import { notsosafetyVerdict, notsosafetyPhotoScoreFromEvidence } from "../extension/notsosafety_policy.js";

let pass = 0, fail = 0;
function check(name, cond) { if (cond) { pass++; console.log("PASS", name); } else { fail++; console.log("FAIL", name); } }

// missing/invalid inputs -> error
check("missing explicit", notsosafetyVerdict(null, 0.5, 0.5, "medium").error);
check("missing suggestive", notsosafetyVerdict(0.5, null, 0.5, "medium").error);
check("missing photo", notsosafetyVerdict(0.5, 0.5, null, "medium").error);
check("invalid explicit", notsosafetyVerdict(2, 0.5, 0.5, "medium").error);
check("invalid suggestive", notsosafetyVerdict(0.5, -1, 0.5, "medium").error);
check("invalid photo", notsosafetyVerdict(0.5, 0.5, 2, "medium").error);

// evidence photo score missing
const ev = { provider: "notsosafety-nano-experimental", explicitScore: 0.5, suggestiveScore: 0.5 };
check("photo score from missing evidence is null", notsosafetyPhotoScoreFromEvidence(ev) === null);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);