import { normalizeSettings, DEFAULTS, SETTINGS_VERSION } from "../extension/settings.js";

let passed=0, failed=0, failures=[];
function check(n,c,d){ if(c) passed++; else {failed++; failures.push({n,d});} }

const n = normalizeSettings({ enabled: false, categories: { gaming: true } });
check("version set", n.settingsVersion === SETTINGS_VERSION, n.settingsVersion);
check("enabled preserved", n.enabled === false, n.enabled);
check("categories merged", n.categories.gaming === true && n.categories.gambling === false, JSON.stringify(n.categories));
check("defaults filled", n.mode === DEFAULTS.mode, n.mode);
check("site-exit default matches the protective default", n.aiSiteExitMode === "explicit_and_suggestive", n.aiSiteExitMode);
check("explicit-only setting preserved", normalizeSettings({aiSiteExitMode:"explicit_only"}).aiSiteExitMode === "explicit_only", "explicit_only");
check("unknown site-exit value falls back safely", normalizeSettings({aiSiteExitMode:"arbitrary"}).aiSiteExitMode === DEFAULTS.aiSiteExitMode, "arbitrary");
check("null input", normalizeSettings(null).enabled === true, "null");

console.log(`passed=${passed} failed=${failed}`);
if (failed){ console.log(JSON.stringify(failures)); process.exit(1);}
