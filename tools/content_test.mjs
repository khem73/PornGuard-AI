// Regression tests for content.js, with a fake DOM and fake answers.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/content_test.mjs
//
// These tests exist for one rule: an unknown, busy, failed or timed-out check
// must never look like a clean picture. They also pin the retry budget, so a
// broken site cannot loop the engine forever.

import { createEnv, loadContentScript, flush } from "./fake_dom.mjs";

const code = await Bun.file(new URL("../extension/content.js", import.meta.url)).text();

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
  check("busy gives the scan back", el.dataset.guardianRetry === "1");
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
    "the chip says AI image detection is unavailable",
    (chip?.textContent || "").includes("AI image detection is unavailable"),
    chip?.textContent
  );
  check(
    "the chip says site and keyword blocking still works",
    /site and keyword blocking still works/i.test(chip?.textContent || ""),
    chip?.textContent
  );
  const before = env.messages.length;
  for (let i = 0; i < 3; i += 1) {
    env.runInterval();
    await flush(30);
  }
  check(
    "model-free stops scanning after the unavailable answer",
    env.messages.length === before,
    `${env.messages.length} vs ${before}`
  );
}

console.log("content.js: a known model-free mode sends no scan requests");
{
  const media = [1, 2].map((i) => ({ tag: "IMG", url: `https://example.com/n${i}.jpg` }));
  const env = await start({ media, storage: { aiMode: "none" } }, async () => ({ verdict: "safe" }));
  check("no picture request is sent", env.messages.length === 0, String(env.messages.length));
  check("no picture is marked", marked(env).length === 0);
  const chip = env.chip();
  check(
    "the chip tells the user AI image detection is unavailable",
    (chip?.textContent || "").includes("AI image detection is unavailable"),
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

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
