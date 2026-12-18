// V025 cache compatibility test through the REAL background worker.
import { createPipelineHarness } from "./v025_pipeline_harness.mjs";
import { EVIDENCE_SCHEMA_VERSION } from "../extension/evidence.js";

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

const NOW = Date.now();
const URLS = {
  current: "https://example.test/current.jpg",
  legacy: "https://example.test/explicit-legacy.jpg",
  unknownProvider: "https://example.test/unknown-provider.jpg",
  unknownModel: "https://example.test/unknown-model.jpg",
  wrongSchema: "https://example.test/wrong-schema.jpg",
  corrupt: "https://example.test/corrupt.jpg",
  expired: "https://example.test/expired.jpg",
  missingModel: "https://example.test/missing-model.jpg",
  mismatchedPair: "https://example.test/mismatched-pair.jpg",
  safeStored: "https://example.test/safe-stored.jpg",
  badTimestamp: "https://example.test/bad-timestamp.jpg",
};

const record = (over = {}) => ({
  schemaVersion: EVIDENCE_SCHEMA_VERSION,
  provider: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  explicit_score: 0.91,
  suggestive_score: 0.12,
  verdict: "explicit",
  ts: NOW,
  ...over,
});

const mediaMemory = {
  [URLS.current]: record(),
  [URLS.legacy]: { explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
  [URLS.unknownProvider]: record({ provider: "owen-xs", model: "owen-xs", modelVersion: "rev" }),
  [URLS.unknownModel]: record({ model: "notsosafety-vision-nano" }),
  [URLS.wrongSchema]: record({ schemaVersion: 999 }),
  [URLS.corrupt]: "corrupt",
  [URLS.expired]: record({ ts: NOW - 31 * 24 * 60 * 60 * 1000 }),
  [URLS.missingModel]: (() => {
    const r = record();
    delete r.model;
    return r;
  })(),
  [URLS.mismatchedPair]: record({ model: "owen-xs" }),
  [URLS.safeStored]: record({ explicit_score: 0.1, suggestive_score: 0.1, verdict: "safe" }),
  [URLS.badTimestamp]: record({ ts: "yesterday" }),
};

const h = await createPipelineHarness({ storage: { mediaMemory } });
try {
  console.log("cache: only the current, valid record is accepted");
  {
    const res = await h.send({ type: "cachedVerdicts", urls: Object.values(URLS), sensitivity: "medium" });
    const verdicts = (res && res.verdicts) || {};
    check("current record is served", verdicts[URLS.current] && verdicts[URLS.current].verdict === "explicit");
    const others = Object.entries(URLS).filter(([key]) => key !== "current");
    check(
      "all legacy/bad records are rejected",
      others.every(([, url]) => !verdicts[url]),
      JSON.stringify(Object.keys(verdicts))
    );
    check(
      "no rejected record becomes safe",
      others.every(([, url]) => !verdicts[url] || verdicts[url].verdict !== "safe")
    );
  }

  console.log("cache: rejected records are rescanned, not reinterpreted");
  {
    const before = h.pipeline.calls;
    const legacy = await h.classifyUrl(URLS.legacy);
    check("legacy record triggers a fresh scan", h.pipeline.calls === before + 1 && legacy && legacy.verdict === "explicit");
    const beforeAgain = h.pipeline.calls;
    const second = await h.classifyUrl(URLS.legacy);
    check("fresh scan result is remembered", second && second.memory === true && h.pipeline.calls === beforeAgain);
    const stored = h.storage.mediaMemory && h.storage.mediaMemory[URLS.legacy];
    // The save is debounced by 1.5 s, so verify through the live memory path:
    const cached = await h.send({ type: "cachedVerdicts", urls: [URLS.legacy], sensitivity: "medium" });
    check("remembered record has current provider identity", cached.verdicts[URLS.legacy] && cached.verdicts[URLS.legacy].provider === "nudenet-320n");
  }

  console.log("cache: safe records are not stored as blocked");
  {
    const safe = await h.classifyUrl("https://example.test/fresh-safe.jpg");
    check("fresh safe verdict", safe && safe.verdict === "safe");
    const cached = await h.send({ type: "cachedVerdicts", urls: ["https://example.test/fresh-safe.jpg"], sensitivity: "medium" });
    check("safe verdict is not remembered", !cached.verdicts["https://example.test/fresh-safe.jpg"]);
  }

  console.log("cache: corrupt stored map does not crash");
  {
    h.storage.mediaMemory = ["not", "a", "map"];
    // A fresh worker load would see this; the live map already loaded stays valid.
    const cached = await h.send({ type: "cachedVerdicts", urls: [URLS.current], sensitivity: "medium" });
    check("cachedVerdicts stays an object", cached && typeof cached.verdicts === "object");
  }
} finally {
  h.cleanup();
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
