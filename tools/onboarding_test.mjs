import { defaultOnboardingState, normalizeOnboardingState, ONBOARDING_VERSION } from "../extension/onboarding.js";

let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }

const d = defaultOnboardingState();
check("default version", d.version === ONBOARDING_VERSION, d.version);
check("default not completed", d.completed === false, d.completed);
check("normalize null", normalizeOnboardingState(null).completed === false, "null");
check("normalize bad version resets", normalizeOnboardingState({version:0,completed:true}).completed === false, "v0");
check("normalize valid keeps completed", normalizeOnboardingState({version:1,completed:true,step:3}).completed === true, "v1");
check("normalize clamps step", normalizeOnboardingState({version:1,step:-5}).step === 0, "step");

console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
