import { defaultOnboardingState, normalizeOnboardingState, acceptPrivacyDisclosure, declinePrivacyDisclosure, resetPrivacyDisclosure, isPrivacyConsentGranted, PRIVACY_DISCLOSURE_VERSION, ONBOARDING_VERSION } from "../extension/onboarding.js";

// Note: onboarding.js uses chrome storage; this test only checks pure normalize logic.
let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }

// A: default consent false
const d = defaultOnboardingState();
check("default consent false", d.privacyDisclosure.accepted === false, d.privacyDisclosure);
check("default version 0", d.privacyDisclosure.version === 0 || d.privacyDisclosure.version === PRIVACY_DISCLOSURE_VERSION, d.privacyDisclosure.version);

// B: completed without disclosure does not grant consent (no grandfather)
const legacy = normalizeOnboardingState({ version: 1, completed: true, step: 3 });
check("legacy completed not consented", legacy.privacyDisclosure.accepted === false, legacy.privacyDisclosure);

// C: missing disclosure -> default (not accepted)
const missing = normalizeOnboardingState({ version: 1, completed: true, privacyDisclosure: null });
check("missing disclosure not accepted", missing.privacyDisclosure.accepted === false, missing.privacyDisclosure);

// D: wrong version -> not accepted
const wrongVer = normalizeOnboardingState({ version: 1, completed: true, privacyDisclosure: { version: 0, accepted: true, acceptedAt: 1, reviewedAt: 1 } });
check("wrong version not accepted", wrongVer.privacyDisclosure.accepted === false, wrongVer.privacyDisclosure);

// E: correct version accepted preserved
const ok = normalizeOnboardingState({ version: 1, completed: true, privacyDisclosure: { version: PRIVACY_DISCLOSURE_VERSION, accepted: true, acceptedAt: 1, reviewedAt: 1 } });
check("valid consent preserved", ok.privacyDisclosure.accepted === true, ok.privacyDisclosure);

// F: completed=true alone does not infer acceptance
check("completed alone no accept", normalizeOnboardingState({version:1,completed:true}).privacyDisclosure.accepted === false, "completed");

console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1); }