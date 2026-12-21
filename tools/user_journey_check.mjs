import "../extension/diagnostics.js";
import "../extension/onboarding.js";
import "../extension/settings.js";
import "../extension/message_validation.js";
import { PROTECTION_PROFILES, applyProtectionProfile, normalizeSettings, validateProtectionProfile } from "../extension/settings.js";
import { MODERATION_PROFILES_NAMES, canonicalProtectionProfile } from "../extension/moderation_policy.js";

let failed = 0;
function check(name, condition) {
  if (!condition) {
    failed++;
    console.error(`FAIL ${name}`);
  }
}

check("balanced profile exists", !!PROTECTION_PROFILES.balanced);
check("more_protective profile exists", !!PROTECTION_PROFILES.more_protective);
check("more_protective maps to block", PROTECTION_PROFILES.more_protective.moderationSuggestiveAction === "block");
check("apply unknown null", applyProtectionProfile("not-a-profile") === null);
check("validate more_protective", validateProtectionProfile("more_protective"));
check("canonical more_protective", canonicalProtectionProfile("more_protective") === "more_protective");
check("strong aliases to more_protective", canonicalProtectionProfile("strong") === "more_protective");
check("normalize settings version", normalizeSettings({}).settingsVersion === 1);
check("policy accepts more_protective", MODERATION_PROFILES_NAMES.includes("more_protective"));

if (failed) process.exit(1);
console.log("profile-user-journey-module-checks-ok");
