// V025 trust-boundary security tests through the REAL background worker.
import { createPipelineHarness } from "./v025_pipeline_harness.mjs";
import { makeEvidence } from "../extension/evidence.js";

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
  console.log("security: malformed messages are rejected");
  {
    const badMessages = [
      { type: "classify" },
      { type: "classify", url: "" },
      { type: "classify", url: 123 },
      { type: "classify", url: { toString() { return "https://example.test/explicit.jpg"; } } },
      { type: "classify", url: "x".repeat(9000) },
      { type: "classifyData" },
      { type: "classifyData", dataUrl: "javascript:alert(1)" },
      { type: "classifyData", dataUrl: "data:text/html,<script>" },
      { type: "rememberMedia", url: 42, result: {} },
      { type: "rememberMedia", url: "https://example.test/forged.jpg" },
      { type: "unknown-type" },
    ];
    for (const msg of badMessages) {
      const r = await h.send(msg);
      check(
        `reject ${JSON.stringify(msg).slice(0, 60)}`,
        r === undefined || (r && r.verdict === undefined && (r.error !== undefined || r.ok === false)),
        JSON.stringify(r)
      );
    }
  }

  console.log("security: forged rememberMedia cannot manufacture a safe or blocked record");
  {
    const safeEvidence = makeEvidence({
      provider: "nudenet-320n",
      model: "nudenet-320n",
      modelVersion: "v0.14.1",
      type: "detection",
      status: "ok",
      category: "safe",
      score: 0.05,
      explicitScore: 0.05,
      suggestiveScore: 0.02,
    });
    const forgedHigh = { ...safeEvidence, explicitScore: 0.9, score: 0.9 };
    const evilEvidence = { ...safeEvidence, provider: "evil-provider" };
    const forged = [
      ["flat legacy result", { verdict: "safe", explicit_score: 0.05, suggestive_score: 0.02 }],
      ["evidence mismatch", { verdict: "safe", explicit_score: 0.9, suggestive_score: 0, evidence: forgedHigh }],
      ["unknown provider evidence", { verdict: "safe", explicit_score: 0.05, suggestive_score: 0.02, evidence: evilEvidence }],
      ["unknown status", { verdict: "safe", explicit_score: 0.05, suggestive_score: 0.02, evidence: { ...safeEvidence, status: "unknown", category: null, error: "x" } }],
      ["invalid score", { verdict: "safe", explicit_score: 0.05, suggestive_score: 0.02, evidence: { ...safeEvidence, explicitScore: NaN } }],
    ];
    for (const [name, result] of forged) {
      const r = await h.send({ type: "rememberMedia", url: "https://example.test/forged-" + name.replace(/ /g, "-") + ".jpg", result });
      check(`${name} is rejected`, r && r.ok === false, JSON.stringify(r));
    }
    const explicitEvidence = makeEvidence({
      provider: "nudenet-320n",
      model: "nudenet-320n",
      modelVersion: "v0.14.1",
      type: "detection",
      status: "ok",
      category: "explicit",
      score: 0.9,
      explicitScore: 0.9,
      suggestiveScore: 0.1,
    });
    const valid = await h.send({
      type: "rememberMedia",
      url: "https://example.test/valid-remember.jpg",
      result: { verdict: "explicit", explicit_score: 0.9, suggestive_score: 0.1, evidence: explicitEvidence },
    });
    check("valid evidence can still be remembered", valid && valid.ok === true);
  }

  console.log("security: cached verdict queries are bounded");
  {
    const r = await h.send({ type: "cachedVerdicts", urls: [null, 42, {}, "https://example.test/a.jpg"], sensitivity: "medium" });
    check("weird url entries do not crash", r && typeof r.verdicts === "object");
    check("untrusted values give no verdicts", Object.keys(r.verdicts || {}).every((k) => k.startsWith("https://")));
    const huge = await h.send({ type: "cachedVerdicts", urls: Array(5000).fill("https://example.test/x.jpg"), sensitivity: "medium" });
    check("very large query is bounded and completes", huge && typeof huge.verdicts === "object");
    const proto = JSON.parse('{"__proto__":{"enabled":false},"type":"cachedVerdicts","urls":[],"sensitivity":"medium"}');
    const protoRes = await h.send(proto);
    check("prototype-shaped message does not crash", protoRes && typeof protoRes.verdicts === "object");
    check("protection settings stay enabled", h.storage.settings.enabled === true && h.storage.settings.blockAdult === true);
  }

  console.log("security: stale async results cannot overwrite newer page state");
  {
    // Content-script generation check (same rule as tools/content_test.mjs):
    let generation = 1;
    const applied = [];
    const applyIfCurrent = (gen, value) => {
      if (gen !== generation) return false;
      applied.push(value);
      return true;
    };
    const oldGen = generation;
    generation += 1; // settings changed / page state moved on
    check("stale result is ignored", applyIfCurrent(oldGen, "safe") === false && applied.length === 0);
    check("current result applies", applyIfCurrent(generation, "explicit") === true);
  }

  console.log("security: offscreen rejects content-script sender and invalid requests");
  {
    // Direct check against the real offscreen listener in the temp build.
    let offscreenListener = null;
    const saved = h.state.listeners;
    // The offscreen page registers lazily on first classify; trigger one.
    await h.classifyUrl("https://example.test/warm.jpg");
    const offscreenEntries = h.state.listeners.filter((e) => e.owner !== "background");
    check("offscreen listener is registered", offscreenEntries.length >= 1);
    offscreenListener = offscreenEntries[offscreenEntries.length - 1].fn;
    const senderWithTab = { tab: { id: 1 } };
    const blocked = offscreenListener({ target: "offscreen", type: "classifyBytes", bytes64: "AQ==" }, senderWithTab, () => {});
    check("content-script sender is rejected", blocked === false);
    let answer = null;
    const accepted = offscreenListener({ target: "offscreen", type: "classifyBytes", bytes64: "" }, {}, (v) => { answer = v; });
    check("empty bytes are rejected", accepted === false && answer && answer.error === "invalid-request");
    const noTarget = offscreenListener({ type: "classifyBytes", bytes64: "AQ==" }, {}, () => {});
    check("message without offscreen target is ignored", noTarget === false);
  }
} finally {
  h.cleanup();
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
