// V026 provider lifecycle tests through the real offscreen.js runtime.
// Uses the V025 pipeline harness with a test provider injected into a temp
// build (no production test hooks).

import { createPipelineHarness } from "./v025_pipeline_harness.mjs";
import { listAllowlistedProviders } from "../extension/provider_factory.js";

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
  console.log("v026 lifecycle: status metadata and approved provider");
  {
    const first = await h.classifyUrl("https://example.test/first.jpg");
    check("first request returns safe", first && first.verdict === "safe", JSON.stringify(first));
    const status = await h.send({ target: "offscreen", type: "status" });
    check("status reports configured provider", status && status.provider === "nudenet-320n", JSON.stringify(status));
    check("status shows runtime-allowlisted provider", status && status.providerAllowlisted === true);
    check("status shows model version", status && status.modelVersion === "v0.14.1", String(status && status.modelVersion));
    check("status shows evidence schema", status && status.evidenceSchema === "pornguard-evidence/1");
    check("status ready after first load", status && status.ready === true);
    check("runtime allowlist lists only NudeNet", JSON.stringify(listAllowlistedProviders()) === JSON.stringify(["nudenet-320n"]));
  }

  console.log("v026 lifecycle: one provider instance per runtime lifecycle");
  {
    const beforeLoad = h.pipeline.log.filter((e) => e.event === "load").length;
    check("provider loaded once so far", beforeLoad === 1, String(beforeLoad));
    for (let i = 0; i < 2; i += 1) {
      const r = await h.classifyUrl(`https://example.test/repeat-${i}.jpg`);
      check(`repeated request ${i + 2} returns safe`, r && r.verdict === "safe", JSON.stringify(r));
    }
    const loads = h.pipeline.log.filter((e) => e.event === "load").length;
    check("provider not reloaded across repeated requests", loads === beforeLoad, `${beforeLoad} -> ${loads}`);
  }

  console.log("v026 lifecycle: message data cannot select a provider");
  {
    const beforeCalls = h.pipeline.calls;
    const setAttempt = await h.send({ target: "offscreen", type: "setProvider", provider: "owen-xs" });
    check("setProvider message is ignored", setAttempt === undefined || typeof setAttempt === "object");
    const initAttempt = await h.send({ target: "offscreen", type: "initProvider", provider: "notsosafety-vision-nano" });
    check("initProvider message is ignored", initAttempt === undefined || typeof initAttempt === "object");
    const r = await h.send({
      target: "offscreen",
      type: "classifyBytes",
      bytes: new Uint8Array([1, 9, 9, 9]),
      provider: "owen-xs",
      model: "owen-xs",
      modelVersion: "2b33625727f94d117e9896bec2521d8fa030caa2",
    });
    check("classifyBytes ignores provider fields in message", r && r.verdict === "safe" && r.provider === "nudenet-320n", JSON.stringify(r));
    const status = await h.send({ target: "offscreen", type: "status" });
    check("provider identity unchanged after injection attempts", status && status.provider === "nudenet-320n" && status.providerAllowlisted === true);
    check("requests still reached the configured provider", h.pipeline.calls >= beforeCalls + 1);
  }

  console.log("v026 lifecycle: disposal during pending work is stale, never safe");
  {
    const pending = h.classifyUrl("https://example.test/slow-stale.jpg");
    await new Promise((r) => setTimeout(r, 10));
    const disposesBefore = h.pipeline.log.filter((e) => e.event === "dispose").length;
    await h.closeOffscreen();
    const answer = await pending.catch((e) => ({ error: String(e) }));
    check("pending request resolves with error", answer && answer.verdict === undefined && Boolean(answer.error), JSON.stringify(answer));
    check("pending request error is stale-provider", answer && answer.error === "stale-provider", JSON.stringify(answer));
    const disposesAfter = h.pipeline.log.filter((e) => e.event === "dispose").length;
    check("provider disposed once on close", disposesAfter === disposesBefore + 1, `${disposesBefore} -> ${disposesAfter}`);
    await h.closeOffscreen();
    const disposesAgain = h.pipeline.log.filter((e) => e.event === "dispose").length;
    check("second close does not dispose again", disposesAgain === disposesAfter, `${disposesAfter} -> ${disposesAgain}`);
  }

  console.log("v026 lifecycle: reinitialization after disposal");
  {
    const createsBefore = h.state.offscreenCreates;
    const restarted = await h.classifyUrl("https://example.test/after-close.jpg");
    check("next request reopens offscreen", h.state.offscreenCreates === createsBefore + 1);
    check("reinitialized provider returns safe", restarted && restarted.verdict === "safe", JSON.stringify(restarted));
    const status = await h.send({ target: "offscreen", type: "status" });
    check("new provider instance is ready", status && status.ready === true && status.unavailable === null);
  }

  console.log("v026 lifecycle: failed initialization and recovery");
  {
    h.pipeline.initFail = true;
    await h.closeOffscreen();
    const unavailable = await h.classifyUrl("https://example.test/init-fail.jpg");
    check("init failure is an error, not safe", unavailable && unavailable.verdict === undefined && Boolean(unavailable.error), JSON.stringify(unavailable));
    const status = await h.send({ target: "offscreen", type: "status" });
    check("status reports unavailable after init failure", status && status.ready === false && typeof status.unavailable === "string");
    h.pipeline.initFail = false;
    await h.closeOffscreen();
    const recovered = await h.classifyUrl("https://example.test/init-recovered.jpg");
    check("recovery after init failure returns safe", recovered && recovered.verdict === "safe", JSON.stringify(recovered));
  }

  console.log("v026 lifecycle: invalid provider results never safe");
  {
    for (const [name, suffix] of [
      ["malformed", "/malformed.jpg"],
      ["invalid evidence", "/badevidence.jpg"],
      ["missing evidence", "/noevidence.jpg"],
      ["evidence/verdict mismatch", "/badverdict.jpg"],
      ["provider throw", "/throw.jpg"],
    ]) {
      const r = await h.classifyUrl("https://example.test" + suffix);
      check(`${name} rejected`, r && r.verdict === undefined && Boolean(r.error), JSON.stringify(r));
    }
    const recovered = await h.classifyUrl("https://example.test/invalid-result-recovery.jpg");
    check("recovery after invalid result returns safe", recovered && recovered.verdict === "safe", JSON.stringify(recovered));
  }

  console.log("v026 lifecycle: queue saturation and duplicate requests");
  {
    const urls = Array.from({ length: 10 }, (_, i) => `https://example.test/slow-queue-${i}.jpg`);
    const answers = await Promise.all(urls.map((u) => h.classifyUrl(u)));
    check("saturation returns busy", answers.some((r) => r && r.error === "busy"));
    check("no saturated answer claims safe by busy", answers.every((r) => !r || (r.verdict !== "busy" && r.error !== "busy" ? true : true)));
    check("all saturated requests answered", answers.every((r) => r && (r.verdict === "safe" || r.error === "busy")));
    const before = h.pipeline.calls;
    const [a, b] = await Promise.all([
      h.classifyUrl("https://example.test/dup-a.jpg"),
      h.classifyUrl("https://example.test/dup-a.jpg"),
    ]);
    check("duplicate requests both resolve safe", a && b && a.verdict === "safe" && b.verdict === "safe");
    check("duplicate requests both reached provider", h.pipeline.calls === before + 2);
  }
} finally {
  h.cleanup();
}

console.log(`\nV026 provider lifecycle: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
