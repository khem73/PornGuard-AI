// V026 provider factory privacy and security checks.
// Uses the real offscreen/background modules through the pipeline harness and
// static checks on production files. Harmless synthetic data only.

import { readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createPipelineHarness } from "./v025_pipeline_harness.mjs";
import { listAllowlistedProviders } from "../extension/provider_factory.js";

const HERE = dirname(fileURLToPath(import.meta.url));
const EXT = join(HERE, "..", "extension");
let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log("  ok   " + name);
  } else {
    fail += 1;
    console.log("  FAIL " + name + (extra ? " -> " + extra : ""));
  }
}

const factory = readFileSync(join(EXT, "provider_factory.js"), "utf8");
const offscreen = readFileSync(join(EXT, "offscreen.js"), "utf8");
const model = readFileSync(join(EXT, "model_nudenet.js"), "utf8");
const background = readFileSync(join(EXT, "background.js"), "utf8");
const manifest = JSON.parse(readFileSync(join(EXT, "manifest.json"), "utf8"));

console.log("v026 security: provider selection and module loading");
check("only NudeNet is runtime-allowlisted", JSON.stringify(listAllowlistedProviders()) === JSON.stringify(["nudenet-320n"]));
check("factory contains one static module import", factory.includes('import("./model_nudenet.js")') && !/import\s*\(\s*(msg|message|config|provider|url)/.test(factory));
check("factory has no network APIs", !/\b(fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(/.test(factory));
check("factory has no telemetry or analytics markers", !/(analytics|telemetry|sentry|posthog|mixpanel)/i.test(factory));
check("offscreen imports factory statically", offscreen.includes('from "./provider_factory.js"'));
check("offscreen passes only AI_CONFIG to factory", offscreen.includes("createRuntimeProvider({ config: AI_CONFIG })") && !offscreen.includes("loaders:"));
check("offscreen never reads provider id from a message", !/msg\.(provider|model|modelFile|module|loader)/.test(offscreen));
check("offscreen has no dynamic import", !/\bimport\s*\(/.test(offscreen));
check("offscreen has no network APIs", !/\b(fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(/.test(offscreen));
check("model adapter only fetches its local model file", !/https?:\/\//.test(model) && !/XMLHttpRequest|WebSocket|sendBeacon/.test(model) && model.includes("chrome.runtime.getURL(AI_CONFIG.modelFile)"));
check("background keeps configured provider only", !/(msg\.provider|msg\.modelFile)/.test(background));
const perms = manifest.permissions || [];
check("manifest permissions unchanged set", JSON.stringify([...perms].sort()) === JSON.stringify(["alarms", "declarativeNetRequest", "offscreen", "storage"]), JSON.stringify(perms));
check("manifest has no externally_connectable", !("externally_connectable" in manifest));
check(
  "manifest web_accessible_resources unchanged",
  JSON.stringify(manifest.web_accessible_resources) === JSON.stringify([{ resources: ["blocked.html"], matches: ["<all_urls>"] }]),
  JSON.stringify(manifest.web_accessible_resources)
);
for (const path of ["extension/provider_factory.js", "extension/offscreen.js", "extension/model_nudenet.js", "extension/evidence.js", "extension/policy.js", "extension/queue.js"]) {
  const text = readFileSync(join(HERE, "..", path), "utf8");
  check(`${path} has no remote URL`, !/https?:\/\//.test(text));
}

console.log("v026 security: message trust boundary and data minimization");
const h = await createPipelineHarness();
try {
  await h.classifyUrl("https://example.test/open.jpg");
  const offscreenListeners = h.state.listeners.filter((e) => e.owner !== "background");
  check("offscreen listener registered", offscreenListeners.length >= 1);
  const listener = offscreenListeners[offscreenListeners.length - 1].fn;
  let called = false;
  const reply = () => {
    called = true;
  };
  const tabBlocked = listener({ target: "offscreen", type: "classifyBytes", bytes64: "AQ==" }, { tab: { id: 1 } }, reply);
  check("content-script sender is rejected", tabBlocked === false && called === false);
  const webBlocked = listener(
    { target: "offscreen", type: "classifyBytes", bytes64: "AQ==", provider: "owen-xs" },
    { url: "https://evil.example/page" },
    reply
  );
  check("web-origin sender is rejected", webBlocked === false && called === false);
  let externalReply = null;
  listener({ target: "offscreen", type: "setProvider", provider: "owen-xs" }, { url: "https://evil.example/" }, (v) => (externalReply = v));
  check("external message cannot initialize provider", externalReply === null);

  const injected = await h.send({
    target: "offscreen",
    type: "classifyBytes",
    bytes: new Uint8Array([1, 2, 3, 4]),
    provider: "owen-xs",
    model: "owen-xs",
  });
  check("message provider fields do not change identity", injected && injected.verdict === "safe" && injected.provider === "nudenet-320n", JSON.stringify(injected));

  const thrown = await h.classifyUrl("https://example.test/throw.jpg");
  check("provider error never safe", thrown && thrown.verdict === undefined && Boolean(thrown.error));
  check("error response contains no page URL", !JSON.stringify(thrown).includes("example.test"), JSON.stringify(thrown));
  check("response contains no raw image bytes", !/bytes64|"bytes"/.test(JSON.stringify(injected)));

  const status = await h.send({ type: "engineStatus" });
  const statusText = JSON.stringify(status);
  check("status has no image scores or evidence payload", !/explicit_score|suggestive_score|"evidence"\s*:|bytes64|provenance/.test(statusText), statusText);
  check("status reports no page URL", !statusText.includes("example.test"));
  check("offscreen errors contain no page URL", !JSON.stringify(await h.send({ target: "offscreen", type: "status" })).includes("example.test"));

  // The production extension has no diagnostics that include scores.
  for (const name of ["background.js", "offscreen.js", "popup.js", "options.js", "settings.js", "rules.js"]) {
    const path = join(EXT, name);
    if (!existsSync(path)) continue;
    const text = readFileSync(path, "utf8");
    if (name === "background.js") {
      check("diagnostic export has no provider scores", !/diagnostic[\s\S]{0,400}(explicit_score|suggestive_score)/i.test(text));
    }
  }
} finally {
  h.cleanup();
}

console.log(`\nV026 security: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
