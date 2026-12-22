import { siteExitEnabled, shouldRequestSiteExit } from "../extension/site_exit_policy.js";

let passed = 0;
let failed = 0;
function check(name, condition) {
  if (condition) passed++;
  else {
    failed++;
    console.error("FAIL", name);
  }
}

check("off mode never exits for explicit", !siteExitEnabled("off", "explicit"));
check("off mode never exits for suggestive", !siteExitEnabled("off", "suggestive"));
check("explicit-only mode exits for explicit", siteExitEnabled("explicit_only", "explicit"));
check("explicit-only mode does not exit for suggestive", !siteExitEnabled("explicit_only", "suggestive"));
check("both mode exits for explicit", siteExitEnabled("explicit_and_suggestive", "explicit"));
check("both mode exits for suggestive", siteExitEnabled("explicit_and_suggestive", "suggestive"));
check("unknown category never exits", !siteExitEnabled("explicit_and_suggestive", "uncertain"));
check("unknown mode never exits", !siteExitEnabled("permissive", "explicit"));
check("disabled protection never exits", !shouldRequestSiteExit({enabled:false,blockAdult:true,aiSiteExitMode:"explicit_and_suggestive"},"explicit"));
check("disabled AI blocking never exits", !shouldRequestSiteExit({enabled:true,blockAdult:false,aiSiteExitMode:"explicit_and_suggestive"},"explicit"));
check("legacy settings default to off for the helper", !shouldRequestSiteExit({enabled:true,blockAdult:true},"explicit"));
check("enabled explicit+suggestive setting exits for suggestive", shouldRequestSiteExit({enabled:true,blockAdult:true,aiSiteExitMode:"explicit_and_suggestive"},"suggestive"));

console.log(`passed=${passed} failed=${failed}`);
if (failed) process.exit(1);
