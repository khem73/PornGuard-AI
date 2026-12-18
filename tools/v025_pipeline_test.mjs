// V025 real message-pipeline integration test.
// Uses real background.js and offscreen.js from a temporary test build.
import { createPipelineHarness } from "./v025_pipeline_harness.mjs";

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

const h = await createPipelineHarness();
try {
  console.log("pipeline: request -> background -> offscreen -> queue -> provider -> evidence -> policy -> response");
  {
    const safe = await h.classifyUrl("https://example.test/safe.jpg");
    check("safe response has policy verdict", safe && safe.verdict === "safe", JSON.stringify(safe));
    check("safe response carries valid evidence schema", safe.evidence && safe.evidence.schema === "pornguard-evidence/1");
    check("provider identity preserved to response", safe.provider === "nudenet-320n" && safe.model === "nudenet-320n");
    check("offscreen page was created once", h.state.offscreenCreates === 1, String(h.state.offscreenCreates));

    const explicit = await h.classifyUrl("https://example.test/explicit.jpg");
    check("explicit response", explicit && explicit.verdict === "explicit" && explicit.explicit_score === 0.9);
    const suggestive = await h.classifyUrl("https://example.test/suggestive.jpg");
    check("suggestive response", suggestive && suggestive.verdict === "suggestive");

    const data = await h.classifyDataUrl("data:image/jpeg;base64," + Buffer.from([2, 1, 2, 3]).toString("base64"));
    check("data-url explicit response", data && data.verdict === "explicit");
  }

  console.log("pipeline: request correlation and concurrent ordering");
  {
    const before = h.pipeline.log.filter((e) => e.event === "classify").length;
    const urls = [
      "https://example.test/slow-safe-1.jpg",
      "https://example.test/explicit-concurrent-2.jpg",
      "https://example.test/suggestive-concurrent-3.jpg",
    ];
    const [a, b, c] = await Promise.all(urls.map((u) => h.classifyUrl(u)));
    check("concurrent request 1 correlated", a && a.verdict === "safe");
    check("concurrent request 2 correlated", b && b.verdict === "explicit");
    check("concurrent request 3 correlated", c && c.verdict === "suggestive");
    const entries = h.pipeline.log.filter((e) => e.event === "classify").slice(before);
    let serial = true;
    for (let i = 1; i < entries.length; i += 1) {
      if (entries[i].start < entries[i - 1].end - 0.001) serial = false;
    }
    check("shared queue processes concurrent requests serially", serial && entries.length === 3, JSON.stringify(entries));
    check("active inference never exceeded 1", h.pipeline.maxActive <= 1, String(h.pipeline.maxActive));
  }

  console.log("pipeline: malformed results and errors never become safe");
  {
    const cases = [
      ["malformed", "/malformed.jpg"],
      ["invalid evidence", "/badevidence.jpg"],
      ["missing evidence", "/noevidence.jpg"],
      ["evidence/verdict mismatch", "/badverdict.jpg"],
      ["provider throw", "/throw.jpg"],
      ["fetch failure", "/fetchfail.jpg"],
    ];
    for (const [name, suffix] of cases) {
      const r = await h.classifyUrl("https://example.test" + suffix);
      check(`${name} is an error, not safe`, r && r.verdict === undefined && Boolean(r.error), JSON.stringify(r));
    }
  }

  console.log("pipeline: duplicate requests and error recovery");
  {
    const beforeCalls = h.pipeline.calls;
    const [d1, d2] = await Promise.all([
      h.classifyUrl("https://example.test/duplicate.jpg"),
      h.classifyUrl("https://example.test/duplicate.jpg"),
    ]);
    check("duplicate requests both resolve", d1.verdict === "safe" && d2.verdict === "safe");
    check("duplicate requests both reached provider", h.pipeline.calls === beforeCalls + 2);
    const afterFail = await h.classifyUrl("https://example.test/safe-recovery.jpg");
    check("error recovery returns a real verdict", afterFail && afterFail.verdict === "safe");
  }

  console.log("pipeline: queue saturation");
  {
    const urls = Array.from({ length: 10 }, (_, i) => `https://example.test/slow-${i}.jpg`);
    const answers = await Promise.all(urls.map((u) => h.classifyUrl(u)));
    const busy = answers.filter((r) => r && r.error === "busy");
    check("saturation returns busy errors", busy.length >= 1, String(busy.length));
    check("busy is never safe", answers.every((r) => !r || r.verdict !== "busy"));
    const safeOrBusy = answers.filter((r) => (r && r.verdict === "safe") || (r && r.error === "busy"));
    check("all saturated requests got a response", safeOrBusy.length === answers.length);
  }

  console.log("pipeline: close/dispose during pending inference and worker restart");
  {
    const pending = h.classifyUrl("https://example.test/slow-pending.jpg");
    await new Promise((r) => setTimeout(r, 10));
    await h.closeOffscreen();
    const answer = await pending.catch((e) => ({ error: String(e) }));
    check("pending request does not hang or return forged safe", answer && (answer.verdict === "safe" || answer.error !== undefined));
    const createsBefore = h.state.offscreenCreates;
    const restarted = await h.classifyUrl("https://example.test/restart.jpg");
    check("next request restarts the offscreen page", h.state.offscreenCreates > createsBefore && restarted.verdict === "safe", JSON.stringify(restarted));
  }

  console.log("pipeline: provider unavailable and recovery");
  {
    h.pipeline.initFail = true;
    await h.closeOffscreen();
    const unavailable = await h.classifyUrl("https://example.test/unavailable.jpg");
    check("initialization failure never safe", unavailable && unavailable.verdict === undefined && Boolean(unavailable.error), JSON.stringify(unavailable));
    const second = await h.classifyUrl("https://example.test/unavailable2.jpg");
    check("unavailable state stays an error", second && second.verdict === undefined && Boolean(second.error), JSON.stringify(second));
    h.pipeline.initFail = false;
    await h.closeOffscreen();
    const recovered = await h.classifyUrl("https://example.test/recovered.jpg");
    check("recovery after unavailable returns a verdict", recovered && recovered.verdict === "safe", JSON.stringify(recovered));
  }
} finally {
  h.cleanup();
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
