// Shorts and Reels platform settings helpers. Pure functions only.
//
// The master switch is the existing `shorts` setting. Platform preferences
// live in `shortsPlatforms`. Turning the master switch off disables every
// platform without deleting the saved per-platform choices.

export const SHORTS_PLATFORM_DEFAULTS = Object.freeze({
  youtube: true,
  instagram: true,
  facebook: true,
});

export const SHORTS_PLATFORMS = Object.freeze([
  Object.freeze({
    id: "youtube",
    label: "YouTube Shorts",
    hosts: Object.freeze(["youtube.com"]),
    hostText: "youtube.com",
    verification: "partial",
    verificationText:
      "Implemented. Behavior verified in Edge with synthetic DOM fixtures. Live YouTube page structure is NOT TESTED.",
  }),
  Object.freeze({
    id: "instagram",
    label: "Instagram Reels",
    hosts: Object.freeze(["instagram.com"]),
    hostText: "instagram.com",
    verification: "partial",
    verificationText:
      "Implemented. Behavior verified in Edge with synthetic DOM fixtures. Live Instagram page structure is NOT TESTED (login required).",
  }),
  Object.freeze({
    id: "facebook",
    label: "Facebook Reels",
    hosts: Object.freeze(["facebook.com"]),
    hostText: "facebook.com",
    verification: "partial",
    verificationText:
      "Implemented. Behavior verified in Edge with synthetic DOM fixtures. Live Facebook page structure is NOT TESTED (login required).",
  }),
]);

export function normalizeShortsPlatforms(value) {
  const input = value && typeof value === "object" && !Array.isArray(value) ? value : {};
  const out = {};
  for (const id of Object.keys(SHORTS_PLATFORM_DEFAULTS)) {
    out[id] = typeof input[id] === "boolean" ? input[id] : SHORTS_PLATFORM_DEFAULTS[id];
  }
  return out;
}

// True when the platform should hide short-form content right now.
export function shortsPlatformActive(masterOn, platforms, id) {
  if (!masterOn) return false;
  const normalized = normalizeShortsPlatforms(platforms);
  return normalized[id] !== false;
}

export function shortsSummary(masterOn, platforms) {
  const normalized = normalizeShortsPlatforms(platforms);
  return Object.keys(normalized).map((id) => ({
    id,
    saved: normalized[id],
    active: Boolean(masterOn) && normalized[id],
  }));
}
