// Phase 2C Shorts/Reels settings, master switch and backup tests.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/shorts_settings_test.mjs

import {
  SHORTS_PLATFORMS,
  SHORTS_PLATFORM_DEFAULTS,
  normalizeShortsPlatforms,
  shortsPlatformActive,
  shortsSummary,
} from "../extension/shorts_settings.js";
import { DEFAULTS } from "../extension/settings.js";
import { validateBackup } from "../extension/backup.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

console.log("shorts: platform definitions");
{
  const ids = SHORTS_PLATFORMS.map((p) => p.id);
  check("three independent platforms", ids.join(",") === "youtube,instagram,facebook", ids.join(","));
  check("youtube host listed", SHORTS_PLATFORMS.find((p) => p.id === "youtube").hosts.includes("youtube.com"));
  check("instagram host listed", SHORTS_PLATFORMS.find((p) => p.id === "instagram").hosts.includes("instagram.com"));
  check("facebook host listed", SHORTS_PLATFORMS.find((p) => p.id === "facebook").hosts.includes("facebook.com"));
  check("each platform has its own verification text",
    new Set(SHORTS_PLATFORMS.map((p) => p.verificationText)).size === 3);
  check("verification is not marked full", SHORTS_PLATFORMS.every((p) => p.verification === "partial"));
  check("defaults are separate booleans", Object.values(SHORTS_PLATFORM_DEFAULTS).every((v) => v === true));
}

console.log("shorts: master and platform semantics");
{
  const prefs = { youtube: true, instagram: false, facebook: true };
  check("master on keeps active platform on", shortsPlatformActive(true, prefs, "youtube") === true);
  check("master on keeps disabled platform off", shortsPlatformActive(true, prefs, "instagram") === false);
  check("master off disables an enabled platform", shortsPlatformActive(false, prefs, "youtube") === false);
  const summary = shortsSummary(false, prefs);
  check("master off keeps saved preferences", summary.find((p) => p.id === "youtube").saved === true
    && summary.every((p) => p.active === false));
  const backOn = shortsSummary(true, prefs);
  check("master back on restores previous preference", backOn.find((p) => p.id === "youtube").active === true
    && backOn.find((p) => p.id === "instagram").active === false
    && backOn.find((p) => p.id === "facebook").active === true);
  check("master does not change stored preferences", JSON.stringify(summary.map((p) => p.saved)) === JSON.stringify([true, false, true]));
}

console.log("shorts: normalization and migration");
{
  const empty = normalizeShortsPlatforms(undefined);
  check("missing object uses defaults", empty.youtube && empty.instagram && empty.facebook);
  const partial = normalizeShortsPlatforms({ facebook: false });
  check("partial object fills missing defaults", partial.youtube === true && partial.facebook === false);
  const bad = normalizeShortsPlatforms({ youtube: "no", instagram: 0, facebook: null, extra: true });
  check("non-boolean values fall back to defaults", bad.youtube === true && bad.instagram === true && bad.facebook === true);
  check("unknown platform key is dropped", !("extra" in bad));
  check("legacy settings without shortsPlatforms get defaults", DEFAULTS.shortsPlatforms.youtube === true);
}

console.log("shorts: backup validation");
{
  const ok = validateBackup({
    schemaVersion: 2,
    settings: { ...DEFAULTS, shortsPlatforms: { youtube: true, instagram: false, facebook: true } },
  });
  check("backup accepts per-platform choices", ok.ok && ok.settings.shortsPlatforms.instagram === false, JSON.stringify(ok.errors));
  const nonObject = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, shortsPlatforms: "on" } });
  check("non-object shortsPlatforms rejected", !nonObject.ok);
  const badValue = validateBackup({
    schemaVersion: 2,
    settings: { ...DEFAULTS, shortsPlatforms: { youtube: "yes" } },
  });
  check("non-boolean platform choice rejected", !badValue.ok);
  const unknown = validateBackup({
    schemaVersion: 2,
    settings: { ...DEFAULTS, shortsPlatforms: { tiktok: true } },
  });
  check("unknown platform rejected", !unknown.ok);
  const missing = validateBackup({ schemaVersion: 2, settings: { ...DEFAULTS, shortsPlatforms: { facebook: false } } });
  check("missing platform defaults to true", missing.ok && missing.settings.shortsPlatforms.youtube === true
    && missing.settings.shortsPlatforms.facebook === false);
  const legacyBackup = validateBackup({ schemaVersion: 2, settings: { enabled: true, shorts: false } });
  check("backup without shortsPlatforms gets defaults", legacyBackup.ok && legacyBackup.settings.shortsPlatforms.youtube === true);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
