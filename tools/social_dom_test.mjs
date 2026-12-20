import { createEnv, loadContentScript, flush } from "./fake_dom.mjs";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const code = readFileSync(join(dirname(fileURLToPath(import.meta.url)), "..", "extension", "content.js"), "utf8");

let pass = 0, fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`); }
}

async function start(envOptions, handler) {
  const env = createEnv(envOptions);
  if (handler) env.setMessageHandler(handler);
  loadContentScript(code, env);
  await flush(60);
  return env;
}

// CSS background image on a social host is scanned.
{
  const bgEl = { dataset: {}, attributes: {}, style: { backgroundImage: 'url("https://example.com/bg.jpg")' }, classList: { add() {}, remove() {}, contains() { return false; } }, getBoundingClientRect() { return { width: 200, height: 200, top: 10, bottom: 210, left: 0, right: 200 }; } };
  const env = await start({ hostname: "instagram.com", backgrounds: [bgEl] }, async () => ({ verdict: "safe" }));
  const asked = env.messages.filter((m) => m.type === "classify" && m.url === "https://example.com/bg.jpg").length;
  check("social host scans CSS background", asked === 1, String(asked));
}

// Non-social host does not scan backgrounds.
{
  const bgEl = { dataset: {}, attributes: {}, style: { backgroundImage: 'url("https://example.com/bg2.jpg")' }, classList: { add() {}, remove() {}, contains() { return false; } }, getBoundingClientRect() { return { width: 200, height: 200, top: 10, bottom: 210, left: 0, right: 200 }; } };
  const env = await start({ hostname: "example.com", backgrounds: [bgEl] }, async () => ({ verdict: "safe" }));
  const asked = env.messages.filter((m) => m.type === "classify" && m.url === "https://example.com/bg2.jpg").length;
  check("non-social host skips backgrounds", asked === 0, String(asked));
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);