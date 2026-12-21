// Centralised message validation for PornGuard AI extension trust boundaries.
// All privileged messages must pass through validateExtensionMessage.

export const ALLOWED_MESSAGE_TYPES = Object.freeze([
  "classify",
  "classifyData",
  "cachedVerdicts",
  "rememberMedia",
  "activityEvent",
  "status",
  "warmUp",
  "engineStatus",
  "getSettings",
  "setSettings",
  "resetActivity",
  "refreshBlocklist",
  "refreshRules",
  "ruleStatus",
  "forgetMemory",
  "signedUpdateStatus",
  "applySignedUpdate",
]);

export const MAX_PAYLOAD_BYTES = 20 * 1024 * 1024;

export function isExtensionSender(sender) {
  if (!sender) return false;
  if (typeof sender.url === "string" && sender.url.startsWith("chrome-extension://")) return true;
  // Content scripts have a tab and an http(s) url.
  if (sender.tab && typeof sender.url === "string" && /^https?:\/\//.test(sender.url)) return true;
  return false;
}

export function validateMessage(msg, sender) {
  if (!msg || typeof msg !== "object" || Array.isArray(msg)) return { ok: false, reason: "invalid-message" };
  if (typeof msg.type !== "string" || !ALLOWED_MESSAGE_TYPES.includes(msg.type)) return { ok: false, reason: "unknown-type" };
  if (!isExtensionSender(sender)) return { ok: false, reason: "invalid-sender" };
  // payload size guard
  try {
    if (JSON.stringify(msg).length > MAX_PAYLOAD_BYTES) return { ok: false, reason: "payload-too-large" };
  } catch (e) {
    return { ok: false, reason: "unserializable-payload" };
  }
  return { ok: true };
}

export { validateMessage as validateExtensionMessage };
