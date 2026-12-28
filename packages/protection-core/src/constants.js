/** Stable, platform-neutral values shared by PornGuard AI clients. */
export const SCAN_STATUSES = Object.freeze([
  "completed",
  "unavailable",
  "error",
]);

export const SCAN_VERDICTS = Object.freeze([
  "safe",
  "flagged",
  "uncertain",
]);

export const SCAN_SOURCES = Object.freeze([
  "web-upload",
  "extension-media",
  "android-picker",
]);

export const SUPPORTED_IMAGE_TYPES = Object.freeze([
  "image/jpeg",
  "image/png",
  "image/webp",
]);

export const MAX_IMAGE_BYTES = 20 * 1024 * 1024;

export const DEFAULT_PREFERENCES = Object.freeze({
  protectionEnabled: false,
  sensitivity: "medium",
  blockStyle: "blur",
  clickToReveal: true,
  localOnly: true,
});

export const SENSITIVITY_LEVELS = Object.freeze(["low", "medium", "high"]);
export const BLOCK_STYLES = Object.freeze(["blur", "hide"]);
