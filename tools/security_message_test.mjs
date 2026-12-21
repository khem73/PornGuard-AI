import { validateExtensionMessage, ALLOWED_MESSAGE_TYPES } from "../extension/message_validation.js";

let passed = 0, failed = 0, failures = [];
function check(name, cond, detail) { if (cond) passed++; else { failed++; failures.push({ name, detail }); } }

const validSender = { tab: { id: 1 }, url: "https://example.com/" };
check("valid message accepted", validateExtensionMessage({ type: "classify", url: "https://x.com" }, validSender).ok);
check("unknown type rejected", !validateExtensionMessage({ type: "eval", code: "1" }, validSender).ok);
check("missing type rejected", !validateExtensionMessage({}, validSender).ok);
check("invalid sender rejected", !validateExtensionMessage({ type: "classify", url: "https://x.com" }, { url: "https://evil.com" }).ok);
check("oversized payload rejected", !validateExtensionMessage({ type: "classify", url: "a".repeat(25 * 1024 * 1024) }, validSender).ok);
check("null message rejected", !validateExtensionMessage(null, validSender).ok);
check("array message rejected", !validateExtensionMessage([], validSender).ok);

console.log(`passed=${passed} failed=${failed}`);
if (failed) { console.log(JSON.stringify(failures)); process.exit(1); }
