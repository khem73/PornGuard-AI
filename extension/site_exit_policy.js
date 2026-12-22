// Pure policy for automatic site exit after a valid moderation verdict.
// No URL, media bytes, or browser API is accepted by this helper.

export const AI_SITE_EXIT_MODES = Object.freeze([
  "off",
  "explicit_only",
  "explicit_and_suggestive",
]);

export function siteExitEnabled(mode, category) {
  if (!AI_SITE_EXIT_MODES.includes(mode)) return false;
  if (category === "explicit") {
    return mode === "explicit_only" || mode === "explicit_and_suggestive";
  }
  if (category === "suggestive") {
    return mode === "explicit_and_suggestive";
  }
  return false;
}

export function shouldRequestSiteExit(settings, category) {
  if (!settings || settings.enabled !== true || settings.blockAdult !== true) return false;
  return siteExitEnabled(settings.aiSiteExitMode || "off", category);
}
