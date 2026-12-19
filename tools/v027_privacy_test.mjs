// V027 timeout/recovery privacy and trust-boundary checks.
// Uses the real extension background.js and offscreen.js through the V025
// pipeline harness with a test provider and a shortened deadline (250 ms) in
// the temporary copy. Verifies that timeout errors stay generic and do not
// expose page URLs, image bytes, scores or diagnostics; no stale cache write;
// no duplicate inference; no extra network requests; no telemetry markers.

import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createPipelineHarness } from "./v025_pipeline_harness.mjs";

const BASE = join(dirname(fileURLToPath(import.meta.url)), "..");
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
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const TEXT_FIELDS = new Set(["error", "reason", "verdict", "provider", "model", "modelVersion", "evidenceSchema"]);

const h = await createPipelineHarness({ timeoutMs: 250 });
try {
  console.log("v027 privacy: timeout errors are generic and leak no page or image data");
  {
    const secretUrl = "https://example.test/late-private-page/should-not-leak?token=SECRET123";
    h.pipeline.lateMs = 500;
    const callsBefore = h.pipeline.calls;
    const fetchBefore = h.state.fetchCount;
    const timedOut = await h.classifyUrl(secretUrl);
    const serialized = JSON.stringify(timedOut);
    check("URL timeout returns inference-timeout", timedOut && timedOut.error === "inference-timeout", serialized);
    check("URL timeout has no verdict", timedOut.verdict === undefined, serialized);
    check("timeout response does not contain the page URL or token", !serialized.includes("example.test") && !serialized.includes("SECRET123") && !serialized.includes("private-page"), serialized);
    check("timeout response contains only generic error field", JSON.stringify(Object.keys(timedOut).sort()) === JSON.stringify(["error"]), serialized);
    check("timeout does not write cache or media memory", (() => {
      const dump = JSON.stringify(h.storage);
      return !dump.includes("SECRET123") && !dump.includes("late-private-page");
    })(), JSON.stringify(h.storage).slice(0, 300));
    check("URL timeout adds no extra network request", h.state.fetchCount === fetchBefore + 1, `${fetchBefore} -> ${h.state.fetchCount}`);
    check("URL timeout runs only one provider call", h.pipeline.calls === callsBefore + 1, `${callsBefore} -> ${h.pipeline.calls}`);

    const stalled = await h.classifyUrl(secretUrl + "-late-second");
    const stalledText = JSON.stringify(stalled);
    check("stalled refusal returns generic inference-timeout/provider-stalled", stalled && stalled.error === "inference-timeout" && stalled.reason === "provider-stalled", stalledText);
    check("stalled refusal does not leak page URL or token", !stalledText.includes("example.test") && !stalledText.includes("SECRET123"), stalledText);
    check("stalled refusal does not leak image/evidence fields", !("evidence" in stalled) && !("verdict" in stalled) && !("explicit_score" in stalled) && !("suggestive_score" in stalled), stalledText);
    const after = await h.send({ type: "cachedVerdicts", urls: [secretUrl], sensitivity: "medium" });
    check("timed-out URL is not present in cached verdicts", after && Object.keys(after.verdicts || {}).length === 0, JSON.stringify(after));
    await sleep(400);
  }

  console.log("v027 privacy: bytes path timeout leaks no image bytes or scores");
  {
    h.pipeline.lateMs = 500;
    const marker = "PG_SECRET_IMAGE_MARKER_98765";
    const markerBytes = new TextEncoder().encode(marker);
    // First byte 11 = provider path that resolves late (after the deadline).
    const bytes = new Uint8Array([11, ...markerBytes]);
    const bytes64 = Buffer.from(bytes).toString("base64");
    const fetchBefore = h.state.fetchCount;
    const r = await h.send({ target: "offscreen", type: "classifyBytes", bytes64, mime: "image/jpeg", sensitivity: "medium" });
    const text = JSON.stringify(r);
    check("bytes timeout returns inference-timeout", r && r.error === "inference-timeout", text);
    check("bytes timeout has no verdict or evidence", r.verdict === undefined && r.evidence === undefined && r.explicit_score === undefined, text);
    check("bytes timeout does not echo bytes or base64", !text.includes("PG_SECRET") && !text.includes(bytes64), text);
    check("bytes timeout makes no background network request", h.state.fetchCount === fetchBefore, `${fetchBefore} -> ${h.state.fetchCount}`);
    await sleep(400);
  }

  console.log("v027 privacy: status has no scores, evidence or URLs after timeout");
  {
    const status = await h.send({ target: "offscreen", type: "status" });
    const text = JSON.stringify(status);
    check("offscreen status excludes score/evidence/url fields", !("explicit_score" in status) && !("suggestive_score" in status) && !("evidence" in status) && !("url" in status), text);
    check("offscreen status has no page URL or bytes", !text.includes("example.test") && !text.includes("SECRET123") && !text.includes("PG_SECRET") && !text.includes("bytes"), text);
    const engine = await h.send({ type: "engineStatus" });
    const engineText = JSON.stringify(engine);
    check("engine status excludes score/evidence/url fields", !("explicit_score" in engine) && !("suggestive_score" in engine) && !("evidence" in engine) && !("url" in engine), engineText);
    check("engine status has no page URL or token", !engineText.includes("example.test") && !engineText.includes("SECRET123"), engineText);
  }

  console.log("v027 privacy: timeout code has no network, storage or telemetry surface");
  {
    const offscreen = readFileSync(join(BASE, "extension", "offscreen.js"), "utf8");
    const factory = readFileSync(join(BASE, "extension", "provider_factory.js"), "utf8");
    for (const [name, text] of [["offscreen.js", offscreen], ["provider_factory.js", factory]]) {
      check(`${name} has no fetch/XHR/WebSocket/sendBeacon`, !/\bfetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon/.test(text), name);
      check(`${name} has no console logging or telemetry markers`, !/console\.|telemetry|analytics|gtag|segment|mixpanel|posthog/i.test(text), name);
      check(`${name} has no remote URLs`, !/https?:\/\//.test(text), name);
    }
    check("offscreen.js contains no page URL or image data in timeout strings", !/inference-timeout.*(http|url|bytes|score)/i.test(offscreen), "timeout string");
    check("timeout responses use only generic error codes", /reason: "provider-stalled"/.test(offscreen) && /error: "inference-timeout"/.test(offscreen), "codes");
  }
} finally {
  h.cleanup();
}

console.log(`\nV027 timeout privacy: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
