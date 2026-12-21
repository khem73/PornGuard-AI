import { PROTECTION_PROFILES, applyProtectionProfile } from "../extension/settings.js";

let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }

check("balanced exists", !!PROTECTION_PROFILES.balanced, "balanced");
check("more_protective stricter", PROTECTION_PROFILES.more_protective.moderationSuggestiveAction === "block", "mp");
check("apply unknown null", applyProtectionProfile("nope") === null, "unknown");
check("apply balanced", applyProtectionProfile("balanced").moderationProfile === "balanced", "balanced");

console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
