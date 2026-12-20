// Regression tests for content.js, with a fake DOM and fake answers.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/content_test.mjs
//
// These tests exist for one rule: an unknown, busy, failed or timed-out check
// must never look like a clean picture. They also pin the retry budget, so a
// broken site cannot loop the engine forever.

import { createEnv, loadContentScript, flush } from "./fake_dom.mjs";

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const code = readFileSync(join(dirname(fileURLToPath(import.meta.url)), "..", "extension", "content.js"), "utf8");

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

// content.js runs one sweep by itself when the settings are ready, and then one
// sweep every 2.5 s. start() waits for the first sweep only. Every later sweep
// is a runInterval() call, so the counts stay exact.
async function start(envOptions, handler) {
  const env = createEnv(envOptions);
  if (handler) env.setMessageHandler(handler);
  loadContentScript(code, env);
  await flush(60);
  return env;
}

function marked(env) {
  return env.elements.filter((el) => el.attributes["data-guardian"] || el.classList.contains("guardian-explicit"));
}

function stats(env) {
  return env.storage.stats || { scanned: 0, blocked: 0 };
}

console.log("content.js: a picture the AI clears");
{
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/a.jpg" }] }, async () => ({
    verdict: "safe",
    score: 0.01,
  }));
  check("the picture keeps no mark", marked(env).length === 0);
  check("nothing is counted as blocked", stats(env).blocked === 0);
  check("the scan is counted", stats(env).scanned === 1, JSON.stringify(stats(env)));
  check("one request was sent", env.messages.length === 1, String(env.messages.length));

  env.runInterval();
  await flush(40);
  check("a clean picture is not asked again", env.messages.length === 1, String(env.messages.length));
}

console.log("content.js: a picture the AI flags");
{
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/b.jpg" }] }, async () => ({
    verdict: "explicit",
    score: 0.9,
  }));
  const el = env.elements[0];
  check("the explicit class is added", el.classList.contains("guardian-explicit"));
  check("the mark is written", el.attributes["data-guardian"] === "explicit");
  check("one item is counted as blocked", stats(env).blocked === 1);
  check("the chip tells the user", Boolean(env.chip()), "no chip");
  check("the chip text counts the item", (env.chip()?.textContent || "").includes("blocked 1"));
}

console.log("content.js: an error is not a safe answer");
{
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/c.jpg" }] }, async () => ({
    error: "fetch-failed",
  }));
  const el = env.elements[0];
  check("an error adds no explicit class", !el.classList.contains("guardian-explicit"));
  check("an error adds no suggestive class", !el.classList.contains("guardian-suggestive"));
  check("an error writes no verdict mark", el.attributes["data-guardian"] === undefined);
  check("an error is not counted as blocked", stats(env).blocked === 0);
  check("the item is asked again on the next sweep", el.dataset.guardianRetry === "1", el.dataset.guardianRetry);
}

console.log("content.js: retry budget is one try plus two retries");
{
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/d.jpg" }] }, async () => ({
    error: "ai-unavailable",
  }));
  const el = env.elements[0];
  check("first try happened", env.messages.length === 1, String(env.messages.length));

  env.runInterval();
  await flush(40);
  check("second try happened", env.messages.length === 2, String(env.messages.length));

  env.runInterval();
  await flush(40);
  check("third try happened", env.messages.length === 3, String(env.messages.length));

  for (let i = 0; i < 5; i += 1) {
    env.runInterval();
    await flush(30);
  }
  check("no fourth try", env.messages.length === 3, String(env.messages.length));
  check("no verdict was invented", marked(env).length === 0);
  check("nothing was counted as blocked", stats(env).blocked === 0);
}

console.log("content.js: a busy queue is a failure, not a clean picture");
{
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/e.jpg" }] }, async () => ({
    error: "busy",
  }));
  const el = env.elements[0];
  check("busy leaves the picture unmarked", !el.classList.contains("guardian-explicit"));
  check("busy is not counted as blocked", stats(env).blocked === 0);
  check("busy gives the scan back without consuming a retry token", el.dataset.guardianRetry === undefined);
}

console.log("content.js: a thrown request is a failure");
{
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/f.jpg" }] }, async () => {
    throw new Error("message port closed");
  });
  const el = env.elements[0];
  check("a throw adds no mark", !el.classList.contains("guardian-explicit"));
  check("a throw is retried", el.dataset.guardianRetry === "1", el.dataset.guardianRetry);
  check("a throw is not counted as blocked", stats(env).blocked === 0);
}

console.log("content.js: three failures tell the user protection is weak");
{
  const media = [1, 2, 3].map((i) => ({ tag: "IMG", url: `https://example.com/g${i}.jpg` }));
  const env = await start({ media }, async () => ({ error: "ai-unavailable" }));
  const chip = env.chip();
  check("a chip shows", Boolean(chip), "no chip");
  check("the chip says the AI did not start", (chip?.textContent || "").includes("did not start"), chip?.textContent);
  check("no picture is marked", marked(env).length === 0);
}

console.log("content.js: unknown shapes of answer are failures");
{
  const answers = [
    null,
    undefined,
    {},
    { verdict: "" },
    { error: "ai-failed", reason: "bad tensor" },
    { labels: [] },
  ];
  let index = 0;
  const env = await start({ media: [{ tag: "IMG", url: "https://example.com/h.jpg" }] }, async () => answers[index]);
  const el = env.elements[0];
  check("a null answer is not safe", el.dataset.guardianRetry === "1" && marked(env).length === 0);
  for (index = 1; index < answers.length; index += 1) {
    env.elements[0].dataset.guardianRetry = "0";
    const fresh = await start({ media: [{ tag: "IMG", url: "https://example.com/h.jpg" }] }, async () => answers[index]);
    const item = fresh.elements[0];
    const ok = marked(fresh).length === 0 && item.dataset.guardianRetry !== undefined;
    check(`answer ${index} (${JSON.stringify(answers[index])}) counts as a failure`, ok);
  }
}

console.log("content.js: settings off clears marks and stops work");
{
  const env = await start(
    { media: [{ tag: "IMG", url: "https://example.com/i.jpg" }], storage: { settings: { enabled: false } } },
    async () => ({ verdict: "explicit" })
  );
  check("no request when protection is off", env.messages.length === 0, String(env.messages.length));
  check("no mark when protection is off", marked(env).length === 0);
}

console.log("content.js: a video poster is checked once");
{
  const env = await start(
    {
      media: [
        {
          tag: "VIDEO",
          url: "https://example.com/v.mp4",
          poster: "https://example.com/p.jpg",
          paused: false,
        },
      ],
    },
    async () => ({ verdict: "safe" })
  );
  const posterAsked = env.messages.filter((m) => m.url === "https://example.com/p.jpg").length;
  check("the poster is asked once", posterAsked === 1, String(posterAsked));
  env.runInterval();
  await flush(40);
  const again = env.messages.filter((m) => m.url === "https://example.com/p.jpg").length;
  check("the poster is not asked twice", again === 1, String(again));
}

console.log("content.js: a video with a poster does not stop the sweep");
{
  // The bug this pins: WeakSet.add(string) throws, and the throw escaped
  // sweep(), so every picture after the first video was never checked.
  const env = await start(
    {
      media: [
        { tag: "VIDEO", url: "https://example.com/one.mp4", poster: "https://example.com/one.jpg", paused: true },
        { tag: "IMG", url: "https://example.com/after.jpg" },
      ],
    },
    async () => ({ verdict: "safe" })
  );
  const asked = env.messages.map((m) => m.url);
  check("the video poster is scanned", asked.includes("https://example.com/one.jpg"), asked.join());
  check("the picture after the video is scanned", asked.includes("https://example.com/after.jpg"), asked.join());
  check("both items are scanned", asked.filter((u) => typeof u === "string" && u.endsWith(".jpg")).length === 2, asked.join());
  // A video is counted when it gets a verdict, not when its poster is scanned.
  check("the picture is counted", stats(env).scanned === 1, JSON.stringify(stats(env)));
}

console.log("content.js: a flagged video poster stops the frame samples");
{
  const env = await start(
    {
      media: [
        {
          tag: "VIDEO",
          url: "https://example.com/w.mp4",
          poster: "https://example.com/q.jpg",
          paused: false,
        },
      ],
    },
    async (message) =>
      message.url === "https://example.com/q.jpg" ? { verdict: "explicit", score: 0.9 } : { verdict: "safe" }
  );
  const el = env.elements[0];
  check("the video is marked from its poster", el.classList.contains("guardian-explicit"));
}

console.log("content.js: a known-bad media URL is blocked with no scan");
{
  const env = await start(
    { media: [{ tag: "VIDEO", url: "https://example.com/x.mp4", poster: "" }] },
    async (message) => {
      if (message.type === "cachedVerdicts") {
        return { verdicts: { "https://example.com/x.mp4": { verdict: "explicit", score: 0.9 } } };
      }
      return { verdict: "safe" };
    }
  );
  await flush(40);
  const el = env.elements[0];
  check("memory marks the video", el.classList.contains("guardian-explicit"));
  check("no picture was sent for a known video", !env.messages.some((m) => m.type === "classifyData"));
}

console.log("content.js: model-free build never pretends a picture is safe");
{
  const media = [1, 2, 3].map((i) => ({ tag: "IMG", url: `https://example.com/m${i}.jpg` }));
  const env = await start({ media }, async () => ({
    error: "ai-unavailable",
    reason: "model-not-bundled",
    modelFree: true,
  }));
  check("no picture is marked", marked(env).length === 0);
  check("nothing is counted as blocked", stats(env).blocked === 0);
  check("nothing is counted as scanned", stats(env).scanned === 0, JSON.stringify(stats(env)));
  const chip = env.chip();
  check(
    "the chip says site and keyword blocking work",
    (chip?.textContent || "").includes("Site and keyword blocking work."),
    chip?.textContent
  );
  check(
    "the chip says image and video checks are unavailable",
    /image and video checks are unavailable/i.test(chip?.textContent || ""),
    chip?.textContent
  );
  const scanMessages = () => env.messages.filter((m) => m.type === "classify" || m.type === "classifyData");
  const before = scanMessages().length;
  for (let i = 0; i < 3; i += 1) {
    env.runInterval();
    await flush(30);
  }
  check(
    "model-free stops scanning after the unavailable answer",
    scanMessages().length === before,
    `${scanMessages().length} vs ${before}`
  );
  const notScannedEvents = env.messages.filter((m) => m.type === "activityEvent" && m.event === "notScanned");
  check(
    "unscanned pictures are reported once per element as not scanned",
    notScannedEvents.reduce((sum, m) => sum + (m.count || 0), 0) === 3,
    JSON.stringify(notScannedEvents)
  );
  check("activity events contain no URL or image data", notScannedEvents.every((m) => Object.keys(m).sort().join(",") === "count,event,type"));
}

console.log("content.js: a known model-free mode sends no scan requests");
{
  const media = [1, 2].map((i) => ({ tag: "IMG", url: `https://example.com/n${i}.jpg` }));
  const env = await start({ media, storage: { aiMode: "none" } }, async () => ({ verdict: "safe" }));
  const pictureRequests = env.messages.filter((m) => m.type === "classify" || m.type === "classifyData");
  check("no picture request is sent", pictureRequests.length === 0, JSON.stringify(env.messages));
  const notScannedEvents = env.messages.filter((m) => m.type === "activityEvent" && m.event === "notScanned");
  check("two unscanned pictures are reported as not scanned", notScannedEvents.reduce((sum, m) => sum + (m.count || 0), 0) === 2, JSON.stringify(env.messages));
  check("no picture is marked", marked(env).length === 0);
  const chip = env.chip();
  check(
    "the chip tells the user image and video checks are unavailable",
    (chip?.textContent || "").includes("Image and video checks are unavailable."),
    chip?.textContent
  );
}

console.log("content.js: the same image URL is checked once");
{
  const url = "https://example.com/same.jpg";
  const env = await start({ media: [{ tag: "IMG", url }, { tag: "IMG", url }] }, async () => ({
    verdict: "explicit",
    score: 0.9,
  }));
  const asked = env.messages.filter((m) => m.type === "classify" && m.url === url).length;
  check("one request for two elements", asked === 1, String(asked));
  check("both elements are blocked", env.elements.every((el) => el.classList.contains("guardian-explicit")));
  check("two items are counted as blocked", stats(env).blocked === 2, JSON.stringify(stats(env)));
}

console.log("content.js: disable clears marks, stops the timer, enable checks again");
{
  const url = "https://example.com/loop.jpg";
  const env = await start({ media: [{ tag: "IMG", url }] }, async () => ({
    verdict: "explicit",
    score: 0.9,
  }));
  check("blocked while enabled", env.elements[0].classList.contains("guardian-explicit"));
  env.changeSettings({ enabled: false });
  await flush(20);
  check(
    "marks clear when disabled",
    !env.elements[0].classList.contains("guardian-explicit") && !env.elements[0].attributes["data-guardian"]
  );
  const before = env.messages.length;
  env.runInterval();
  await flush(30);
  check("the disabled timer does not scan", env.messages.length === before, `${env.messages.length} vs ${before}`);
  env.changeSettings({ enabled: true });
  await flush(60);
  check("enable checks again", env.messages.length > before, `${env.messages.length} vs ${before}`);
  check("enable blocks the picture again", env.elements[0].classList.contains("guardian-explicit"));
}

console.log("content.js: video frame unavailable stops sampling and shows the warning");
{
  const env = await start(
    { media: [{ tag: "VIDEO", url: "https://example.com/video.mp4", poster: "", paused: false }] },
    async (message) => {
      if (message.type === "cachedVerdicts") return { verdicts: {} };
      if (message.type === "classifyData") {
        return { error: "ai-unavailable", reason: "model-not-bundled", modelFree: true };
      }
      return { verdict: "safe" };
    }
  );
  check("video sampling timer starts", env.intervalCount() === 2, String(env.intervalCount()));
  env.runInterval();
  await flush(40);
  const calls = env.messages.filter((m) => m.type === "classifyData").length;
  check("one video frame was sent", calls === 1, String(calls));
  check("video timer is removed after unavailable", env.intervalCount() === 1, String(env.intervalCount()));
  check(
    "video page shows the AI unavailable warning",
    (env.chip()?.textContent || "").includes("Image and video checks are unavailable."),
    env.chip()?.textContent
  );
  check("video is not marked after unavailable", marked(env).length === 0);
  for (let i = 0; i < 3; i += 1) {
    env.runInterval();
    await flush(20);
  }
  check(
    "no more video frames are sent after unavailable",
    env.messages.filter((m) => m.type === "classifyData").length === 1
  );
}

console.log("content.js: video timer cleanup at maximum samples and video end");
{
  const env = await start(
    { media: [{ tag: "VIDEO", url: "https://example.com/max.mp4", poster: "", paused: false }] },
    async (message) => {
      if (message.type === "cachedVerdicts") return { verdicts: {} };
      return { verdict: "safe" };
    }
  );
  for (let i = 0; i < 20; i += 1) {
    env.runInterval();
    await flush(10);
  }
  check("maximum sample count sends 20 frames", env.messages.filter((m) => m.type === "classifyData").length === 20);
  check("video timer is removed at maximum samples", env.intervalCount() === 1, String(env.intervalCount()));

  const ended = await start(
    { media: [{ tag: "VIDEO", url: "https://example.com/ended.mp4", poster: "", paused: false }] },
    async (message) => {
      if (message.type === "cachedVerdicts") return { verdicts: {} };
      return { verdict: "safe" };
    }
  );
  ended.elements[0].ended = true;
  ended.runInterval();
  await flush(30);
  check("an ended video sends no frame", ended.messages.filter((m) => m.type === "classifyData").length === 0);
  check("an ended video removes its timer", ended.intervalCount() === 1, String(ended.intervalCount()));
}

console.log("content.js: disabling protection stops video timers and ignores in-flight results");
{
  const env = await start(
    { media: [{ tag: "VIDEO", url: "https://example.com/stop.mp4", poster: "", paused: false }] },
    async (message) => {
      if (message.type === "cachedVerdicts") return { verdicts: {} };
      return { verdict: "safe" };
    }
  );
  check("video timer is active before disable", env.intervalCount() === 2, String(env.intervalCount()));
  env.changeSettings({ enabled: false });
  await flush(20);
  check("disable removes all timers", env.intervalCount() === 0, String(env.intervalCount()));
  env.runInterval();
  await flush(20);
  check("disabled video sends no frame", env.messages.filter((m) => m.type === "classifyData").length === 0);
}

console.log("content.js: in-flight image result after disable adds no mark");
{
  let resolveScan;
  const pending = new Promise((resolve) => {
    resolveScan = resolve;
  });
  const env = await start(
    { media: [{ tag: "IMG", url: "https://example.com/inflight.jpg" }] },
    async () => pending
  );
  check("image request is in flight", env.messages.filter((m) => m.type === "classify").length === 1);
  env.changeSettings({ enabled: false });
  await flush(20);
  resolveScan({ verdict: "explicit", score: 0.9 });
  await flush(40);
  check("late image result adds no mark", marked(env).length === 0);
  check("late image result adds no blocked count", stats(env).blocked === 0, JSON.stringify(stats(env)));
  check("late image result leaves chip hidden", !(env.chip()?.classList.contains("guardian-chip-visible")));
}

console.log("content.js: in-flight video result after disable adds no mark");
{
  let resolveFrame;
  const pending = new Promise((resolve) => {
    resolveFrame = resolve;
  });
  const env = await start(
    { media: [{ tag: "VIDEO", url: "https://example.com/inflight.mp4", poster: "", paused: false }] },
    async (message) => {
      if (message.type === "cachedVerdicts") return { verdicts: {} };
      if (message.type === "classifyData") return pending;
      return { verdict: "safe" };
    }
  );
  env.runInterval();
  await flush(20);
  check("video frame request is in flight", env.messages.filter((m) => m.type === "classifyData").length === 1);
  env.changeSettings({ enabled: false });
  await flush(20);
  resolveFrame({ verdict: "explicit", score: 0.9 });
  await flush(40);
  check("late video result adds no mark", marked(env).length === 0);
  check("late video result adds no blocked count", stats(env).blocked === 0, JSON.stringify(stats(env)));
  check("late video result sends no memory write", !env.messages.some((m) => m.type === "rememberMedia"));
}

console.log("content.js: model-free disable and enable restores the warning");
{
  const env = await start(
    { media: [{ tag: "IMG", url: "https://example.com/mode.jpg" }], storage: { aiMode: "none" } },
    async () => ({ verdict: "safe" })
  );
  check("model-free warning is visible on load", env.chip()?.classList.contains("guardian-chip-visible"));
  env.changeSettings({ enabled: false });
  await flush(20);
  check("model-free warning hides when disabled", !env.chip()?.classList.contains("guardian-chip-visible"));
  env.changeSettings({ enabled: true });
  await flush(40);
  check("model-free warning returns after enable", env.chip()?.classList.contains("guardian-chip-visible"));
  check("model-free enable sends no scan request", env.messages.filter((m) => m.type === "classify").length === 0);
}

console.log("content.js: allowlist add and remove transitions");
{
  const env = await start(
    { hostname: "safe.example", media: [{ tag: "IMG", url: "https://safe.example/a.jpg" }], storage: { aiMode: "none" } },
    async () => ({ verdict: "safe" })
  );
  check("warning shows before allowlist", env.chip()?.classList.contains("guardian-chip-visible"));
  env.changeSettings({ enabled: true, allowList: ["safe.example"] });
  await flush(30);
  check("normalized allowlist hides warning", !env.chip()?.classList.contains("guardian-chip-visible"));
  env.changeSettings({ enabled: true, allowList: [] });
  await flush(30);
  check("removing allowlist restores warning", env.chip()?.classList.contains("guardian-chip-visible"));

  const suffix = await start(
    { hostname: "bad.co.uk", media: [{ tag: "IMG", url: "https://bad.co.uk/a.jpg" }], storage: { aiMode: "none" } },
    async () => ({ verdict: "safe" })
  );
  suffix.changeSettings({ enabled: true, allowList: ["www.co.uk"] });
  await flush(30);
  check("www.co.uk allowlist does not hide warning on bad.co.uk", suffix.chip()?.classList.contains("guardian-chip-visible"));
  const own = await start(
    { hostname: "www.co.uk", media: [{ tag: "IMG", url: "https://www.co.uk/a.jpg" }], storage: { aiMode: "none" } },
    async () => ({ verdict: "safe" })
  );
  own.changeSettings({ enabled: true, allowList: ["www.co.uk"] });
  await flush(30);
  check("www.co.uk allowlist hides warning on www.co.uk", !own.chip()?.classList.contains("guardian-chip-visible"));
}

console.log("content.js: aiMode none to model and back");
{
  const env = await start(
    { media: [{ tag: "IMG", url: "https://example.com/ai-mode.jpg" }], storage: { aiMode: "none" } },
    async (message) => (message.type === "classify" ? { verdict: "safe" } : { verdicts: {} })
  );
  check("none mode sends no scan", env.messages.filter((m) => m.type === "classify").length === 0);
  env.changeStorage({ aiMode: "model" });
  await flush(60);
  check("model mode starts scanning", env.messages.filter((m) => m.type === "classify").length === 1);
  check("model mode hides the warning", !env.chip()?.classList.contains("guardian-chip-visible"));
  env.changeStorage({ aiMode: "none" });
  await flush(30);
  check("returning to none shows the warning", env.chip()?.classList.contains("guardian-chip-visible"));
  const before = env.messages.filter((m) => m.type === "classify").length;
  env.runInterval();
  await flush(30);
  check("returning to none stops new scans", env.messages.filter((m) => m.type === "classify").length === before);
}

console.log("content.js: only explicit safe follows the clean path");
{
  const cases = [
    { name: "unknown", result: { verdict: "unknown" }, retry: true },
    { name: "missing verdict", result: {}, retry: true },
    { name: "empty verdict", result: { verdict: "" }, retry: true },
    { name: "malformed result", result: "bad", retry: true },
    { name: "explicit", result: { verdict: "explicit", score: 0.9 }, explicit: true },
    { name: "suggestive", result: { verdict: "suggestive", score: 0.6 }, suggestive: true },
    { name: "safe", result: { verdict: "safe", score: 0 }, safe: true },
  ];
  for (const item of cases) {
    const env = await start(
      { media: [{ tag: "IMG", url: `https://example.com/${item.name.replace(/ /g, "-")}.jpg` }] },
      async () => item.result
    );
    const el = env.elements[0];
    if (item.explicit) check(`${item.name} is marked explicit`, el.classList.contains("guardian-explicit"));
    else check(`${item.name} is not marked explicit`, !el.classList.contains("guardian-explicit"));
    if (item.suggestive) check(`${item.name} is marked suggestive`, el.classList.contains("guardian-suggestive"));
    else check(`${item.name} is not marked suggestive`, !el.classList.contains("guardian-suggestive"));
    if (item.retry) {
      check(`${item.name} is retried`, el.dataset.guardianRetry === "1", el.dataset.guardianRetry);
      check(`${item.name} is not counted as scanned`, stats(env).scanned === 0, JSON.stringify(stats(env)));
    } else {
      check(`${item.name} is not retried`, el.dataset.guardianRetry === undefined, el.dataset.guardianRetry);
      check(`${item.name} is counted as scanned`, stats(env).scanned === 1, JSON.stringify(stats(env)));
    }
    if (item.explicit) check("explicit is blocked", stats(env).blocked === 1 && el.attributes["data-guardian"] === "explicit");
    if (item.suggestive) check("suggestive is marked", stats(env).blocked === 1 && el.attributes["data-guardian"] === "suggestive");
    if (item.safe) check("safe is not blocked", stats(env).blocked === 0 && marked(env).length === 0);
  }

  let calls = 0;
  const env = await start(
    { media: [{ tag: "IMG", url: "https://example.com/retry-unknown.jpg" }] },
    async () => (calls++ === 0 ? { verdict: "unknown" } : { verdict: "safe" })
  );
  check("unknown verdict is not cached as clean", env.elements[0].dataset.guardianRetry === "1");
  env.runInterval();
  await flush(40);
  check("unknown verdict is asked again", calls === 2, String(calls));
  check("second safe answer clears retry", env.elements[0].dataset.guardianRetry === undefined);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
