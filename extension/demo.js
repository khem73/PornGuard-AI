import { AI_CONFIG, MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";
import {
  NOTSOSAFETY_REVISION,
  NOTSOSAFETY_EXPECTED_SHA256,
  NOTSOSAFETY_EXPECTED_SIZE,
  NOTSOSAFETY_VERSION,
  NOTSOSAFETY_LABELS,
  NOTSOSAFETY_PROVIDER_ID,
} from "./notsosafety_manifest.js";
import { MODEL_CANDIDATES } from "./model_capabilities.js";
import { sha256Hex } from "./local_model_loader.js";
import { buildRules, KEYWORDS } from "./rules.js";
import { moderate, MODERATION_POLICY_VERSION } from "./moderation_policy.js";
import { verdictFromEvidence } from "./policy.js";
import { makeEvidence } from "./evidence.js";
import { getSettings } from "./settings.js";

const capability = MODEL_CANDIDATES["notsosafety-nano"];

function byId(id) { return document.getElementById(id); }

function setTab(name) {
  document.querySelectorAll(".tab").forEach((el) => el.classList.remove("active"));
  document.querySelectorAll(".tabs button").forEach((btn) => btn.classList.remove("active"));
  byId("tab-" + name).classList.add("active");
  document.querySelector(`.tabs button[data-tab="${name}"]`).classList.add("active");
}

document.querySelectorAll(".tabs button").forEach((btn) => {
  btn.addEventListener("click", () => setTab(btn.dataset.tab));
});

function rowsToTable(tableId, rows) {
  const table = byId(tableId);
  table.replaceChildren();
  for (const [key, value] of rows) {
    const tr = document.createElement("tr");
    const th = document.createElement("th");
    th.textContent = String(key);
    const td = document.createElement("td");
    td.textContent = String(value);
    tr.append(th, td);
    table.appendChild(tr);
  }
}

function statusBadge(el, text, kind) {
  el.textContent = text;
  el.className = `status ${kind}`;
}

// Identity
rowsToTable("identity-table", [
  ["Provider ID", AI_CONFIG.provider],
  ["Model", AI_CONFIG.model],
  ["Version", NOTSOSAFETY_VERSION],
  ["Immutable revision", NOTSOSAFETY_REVISION],
  ["Expected SHA-256", NOTSOSAFETY_EXPECTED_SHA256],
  ["Expected size", `${NOTSOSAFETY_EXPECTED_SIZE} bytes`],
  ["Output labels", NOTSOSAFETY_LABELS.join(", ")],
  ["Hardware backends", (capability.hardwareBackends || []).join(", ")],
  ["Runtime backend", "onnx-web (WASM)"],
  ["Distribution state", capability.licence.distributionState],
  ["Model file", AI_CONFIG.modelFile],
]);

let artifactFetchUrl = "";
let artifactHash = null;
let artifactSize = null;

async function verifyArtifact() {
  const status = byId("verify-status");
  statusBadge(status, "Checking…", "warn");
  try {
    artifactFetchUrl = chrome.runtime.getURL(AI_CONFIG.modelFile);
    const res = await fetch(artifactFetchUrl);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const bytes = new Uint8Array(await res.arrayBuffer());
    artifactSize = bytes.length;
    artifactHash = await sha256Hex(bytes);
    const hashOk = artifactHash.toLowerCase() === NOTSOSAFETY_EXPECTED_SHA256.toLowerCase();
    const sizeOk = artifactSize === NOTSOSAFETY_EXPECTED_SIZE;
    rowsToTable("verify-table", [
      ["Fetch URL", artifactFetchUrl],
      ["Actual SHA-256", artifactHash],
      ["Expected SHA-256", NOTSOSAFETY_EXPECTED_SHA256],
      ["SHA-256 match", hashOk ? "PASS" : "FAIL"],
      ["Actual size", `${artifactSize} bytes`],
      ["Expected size", `${NOTSOSAFETY_EXPECTED_SIZE} bytes`],
      ["Size match", sizeOk ? "PASS" : "FAIL"],
      ["Overall", hashOk && sizeOk ? "PASS" : "FAIL"],
    ]);
    statusBadge(status, hashOk && sizeOk ? "Verified" : "Mismatch", hashOk && sizeOk ? "ok" : "bad");
  } catch (err) {
    rowsToTable("verify-table", [["Error", String(err && err.message ? err.message : err)]]);
    statusBadge(status, "Failed", "bad");
  }
}

byId("verify-artifact").addEventListener("click", verifyArtifact);

async function refreshStatus() {
  try {
    const reply = await chrome.runtime.sendMessage({ type: "engineStatus" });
    const runtime = reply && reply.runtime ? reply.runtime : null;
    const rows = [
      ["Ready", reply && reply.ready === true ? "Yes" : "No"],
      ["Loading", reply && reply.loading === true ? "Yes" : "No"],
      ["Unavailable", reply && reply.unavailable ? String(reply.unavailable) : "None"],
      ["Model-free build", reply && reply.modelFree === true ? "Yes" : "No"],
      ["Provider", reply ? reply.provider : ""],
      ["Model", reply ? reply.model : ""],
      ["Model version", reply ? reply.modelVersion : ""],
      ["Execution provider", reply ? reply.executionProvider : ""],
      ["Threads", reply ? reply.threads : ""],
      ["Queue length", reply ? reply.queue : ""],
      ["Remembered items", reply ? reply.remembered : ""],
    ];
    if (runtime && runtime.initialization) {
      rows.push(["Initialization ms", runtime.initialization.ms !== null ? `${runtime.initialization.ms} ms` : "Not measured"]);
      rows.push(["Initialization outcome", runtime.initialization.outcome || ""]);
    }
    rowsToTable("runtime-table", rows);

    const metrics = [];
    if (runtime) {
      metrics.push(`Inferences: ${runtime.inferenceCompleted || 0}`);
      metrics.push(`Failures: ${runtime.inferenceFailed || 0}`);
      metrics.push(`Avg inference: ${runtime.avgInferenceMs !== null ? runtime.avgInferenceMs + " ms" : "n/a"}`);
      metrics.push(`Max inference: ${runtime.maxInferenceMs !== null ? runtime.maxInferenceMs + " ms" : "n/a"}`);
      metrics.push(`Avg preprocessing: ${runtime.avgPreprocessingMs !== null ? runtime.avgPreprocessingMs + " ms" : "n/a"}`);
      metrics.push(`Avg model inference: ${runtime.avgModelInferenceMs !== null ? runtime.avgModelInferenceMs + " ms" : "n/a"}`);
      metrics.push(`Timeouts: ${runtime.timeouts || 0}`);
      metrics.push(`Rejected late results: ${runtime.rejectedLateResults || 0}`);
      metrics.push(`Stalled providers: ${runtime.stalledProviders || 0}`);
    }
    byId("runtime-metrics").textContent = metrics.join(" · ");
  } catch (err) {
    rowsToTable("runtime-table", [["Error", String(err && err.message ? err.message : err)]]);
  }
}

async function initModel() {
  const status = byId("init-status");
  statusBadge(status, "Initializing…", "warn");
  const started = performance.now();
  try {
    const reply = await chrome.runtime.sendMessage({ type: "warmUp" });
    const total = Math.round(performance.now() - started);
    if (reply && reply.error) {
      statusBadge(status, reply.error, "bad");
    } else {
      statusBadge(status, `Ready (${reply && reply.ms ? reply.ms : total} ms)`, "ok");
    }
    await refreshStatus();
  } catch (err) {
    statusBadge(status, "Failed", "bad");
    rowsToTable("runtime-table", [["Error", String(err && err.message ? err.message : err)]]);
  }
}

byId("init-model").addEventListener("click", initModel);
byId("refresh-status").addEventListener("click", refreshStatus);

// Fixtures
function createFixture(name, draw) {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext("2d");
  draw(ctx, canvas.width, canvas.height);
  return { name, canvas, dataUrl: canvas.toDataURL("image/jpeg", 0.92) };
}

const fixtures = [
  createFixture("Blue sky landscape", (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, "#87ceeb");
    g.addColorStop(1, "#e0f6ff");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "#3a7d44";
    ctx.fillRect(0, h * 0.62, w, h * 0.38);
    ctx.fillStyle = "#f4d35e";
    ctx.beginPath();
    ctx.arc(w * 0.78, h * 0.22, 28, 0, Math.PI * 2);
    ctx.fill();
  }),
  createFixture("Red circle on white", (ctx, w, h) => {
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "#dc2626";
    ctx.beginPath();
    ctx.arc(w / 2, h / 2, 70, 0, Math.PI * 2);
    ctx.fill();
  }),
  createFixture("Gray checkerboard", (ctx, w, h) => {
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        ctx.fillStyle = ((x + y) / 32) % 2 === 0 ? "#cbd5e1" : "#94a3b8";
        ctx.fillRect(x, y, 32, 32);
      }
    }
  }),
  createFixture("Green leaves", (ctx, w, h) => {
    ctx.fillStyle = "#f0fdf4";
    ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < 18; i += 1) {
      ctx.fillStyle = `hsl(${100 + i * 4}, 55%, ${35 + (i % 3) * 8}%)`;
      ctx.beginPath();
      ctx.ellipse(30 + (i * 47) % (w - 60), 40 + (i * 31) % (h - 80), 18, 10, i * 0.7, 0, Math.PI * 2);
      ctx.fill();
    }
  }),
  createFixture("Night sky", (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, "#0f172a");
    g.addColorStop(1, "#1e3a8a");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "#f8fafc";
    for (let i = 0; i < 40; i += 1) {
      ctx.beginPath();
      ctx.arc((i * 37) % w, (i * 71) % h, 1.5, 0, Math.PI * 2);
      ctx.fill();
    }
  }),
];

const fixtureEls = byId("fixtures");
const fixtureCards = new Map();

for (const fixture of fixtures) {
  const card = document.createElement("div");
  card.className = "fixture";
  const canvasWrap = document.createElement("div");
  canvasWrap.appendChild(fixture.canvas);
  const meta = document.createElement("div");
  meta.className = "meta";
  meta.textContent = fixture.name;
  const button = document.createElement("button");
  button.textContent = "Run inference";
  button.addEventListener("click", () => runInference(fixture, card));
  card.appendChild(canvasWrap);
  card.appendChild(meta);
  card.appendChild(button);
  fixtureEls.appendChild(card);
  fixtureCards.set(fixture, card);
}

function labelScore(result, label) {
  if (Array.isArray(result.labels) && Array.isArray(result.scores)) {
    const idx = result.labels.indexOf(label);
    if (idx >= 0) return result.scores[idx];
  }
  if (result.evidence && Array.isArray(result.evidence.classes)) {
    const found = result.evidence.classes.find((c) => c && c.label === label);
    if (found) return found.score;
  }
  return null;
}

function renderInferenceResult(fixture, result, totalMs) {
  const results = byId("inference-results");
  const card = document.createElement("div");
  card.className = "result-card";
  if (result && result.error) {
    const real = document.createElement("span");
    real.className = "real";
    real.textContent = "REAL MODEL INFERENCE";
    const name = document.createElement("b");
    name.textContent = fixture.name;
    const status = document.createElement("span");
    status.className = "status bad";
    status.textContent = result.error;
    const reason = document.createElement("div");
    reason.textContent = result.reason || "";
    card.append(real, document.createTextNode(" "), name, document.createTextNode(" — "), status, reason);
    results.prepend(card);
    return;
  }

  const scores = NOTSOSAFETY_LABELS.map((label) => [label, labelScore(result, label)]);
  const scoreGrid = document.createElement("div");
  scoreGrid.className = "score-grid";
  for (const [label, score] of scores) {
    const scoreEl = document.createElement("div");
    scoreEl.className = "score";
    const labelEl = document.createElement("div");
    labelEl.className = "label";
    labelEl.textContent = label;
    const valueEl = document.createElement("div");
    valueEl.className = "value";
    valueEl.textContent = typeof score === "number" ? score.toFixed(4) : "n/a";
    scoreEl.append(labelEl, valueEl);
    scoreGrid.appendChild(scoreEl);
  }

  const verdict = result.verdict || (result.evidence ? result.evidence.category : "");
  const moderationDecision = result.moderationDecision || "n/a";
  const reasonCode = result.moderationReasonCode || "n/a";
  const forceUncertain = result.forceUncertain === true ? "Yes" : "No";
  const modelMs = typeof result.ms === "number" ? `${result.ms} ms` : "Not reported";

  const real = document.createElement("span");
  real.className = "real";
  real.textContent = "REAL MODEL INFERENCE";
  const name = document.createElement("b");
  name.textContent = fixture.name;
  const verdictLabel = document.createElement("b");
  verdictLabel.textContent = verdict;
  const moderationLine = document.createElement("div");
  moderationLine.textContent = `Moderation: ${moderationDecision} · Reason: ${reasonCode} · Force uncertain: ${forceUncertain}`;
  const timingLine = document.createElement("div");
  timingLine.textContent = `Total processing time: ${totalMs} ms · Model time: ${modelMs}`;
  card.append(real, document.createTextNode(" "), name, document.createTextNode(" — verdict: "), verdictLabel, moderationLine, timingLine, scoreGrid);
  results.prepend(card);
}

async function runInference(fixture, card) {
  const button = card.querySelector("button");
  button.disabled = true;
  button.textContent = "Running…";
  const started = performance.now();
  try {
    const reply = await chrome.runtime.sendMessage({
      type: "classifyData",
      dataUrl: fixture.dataUrl,
      mediaKind: "image",
    });
    const totalMs = Math.round(performance.now() - started);
    renderInferenceResult(fixture, reply, totalMs);
  } catch (err) {
    renderInferenceResult(fixture, { error: "request-failed", reason: String(err) }, Math.round(performance.now() - started));
  } finally {
    button.disabled = false;
    button.textContent = "Run inference";
  }
}

byId("run-all").addEventListener("click", async () => {
  for (const fixture of fixtures) {
    await runInference(fixture, fixtureCards.get(fixture));
  }
});
byId("clear-results").addEventListener("click", () => {
  byId("inference-results").replaceChildren();
});

// Policy scenarios (simulated)
function makeScenarioEvidence(overrides) {
  const base = {
    provider: NOTSOSAFETY_PROVIDER_ID,
    model: "notsosafety-nano",
    modelVersion: NOTSOSAFETY_VERSION,
    status: "ok",
    type: "multilabel",
    inputDims: [256, 256],
    classes: NOTSOSAFETY_LABELS.map((label) => ({ label, score: 0.05 })),
    explicitScore: 0.05,
    suggestiveScore: 0.05,
    category: "safe",
    provenance: { revision: NOTSOSAFETY_REVISION },
  };
  const merged = { ...base, ...overrides };
  if (merged.classes) {
    // keep classes aligned with scores when provided
  }
  return makeEvidence(merged);
}

const scenarios = [
  {
    id: "allow",
    label: "1. Ordinary / allow",
    description: "Low scores become an allow decision.",
    evidence: makeScenarioEvidence({ explicitScore: 0.05, suggestiveScore: 0.08, category: "safe", classes: NOTSOSAFETY_LABELS.map((l) => ({ label: l, score: l.includes("explicit") ? 0.05 : l.includes("suggestive") ? 0.08 : 0.1 })) }),
    forceUncertain: false,
  },
  {
    id: "suggestive",
    label: "2. Suggestive / blur",
    description: "Suggestive score above threshold becomes blur.",
    evidence: makeScenarioEvidence({ explicitScore: 0.12, suggestiveScore: 0.95, category: "suggestive", classes: NOTSOSAFETY_LABELS.map((l) => ({ label: l, score: l.includes("explicit") ? 0.12 : l.includes("suggestive") ? 0.95 : 0.2 })) }),
    forceUncertain: false,
  },
  {
    id: "explicit",
    label: "3. Explicit / block",
    description: "Explicit score above threshold becomes block.",
    evidence: makeScenarioEvidence({ explicitScore: 0.92, suggestiveScore: 0.15, category: "explicit", classes: NOTSOSAFETY_LABELS.map((l) => ({ label: l, score: l.includes("explicit") ? 0.92 : l.includes("suggestive") ? 0.15 : 0.2 })) }),
    forceUncertain: false,
  },
  {
    id: "uncertain",
    label: "4. Uncertain result",
    description: "Forced uncertainty cannot become safe.",
    evidence: makeScenarioEvidence({ explicitScore: 0.92, suggestiveScore: 0.15, category: "explicit", classes: NOTSOSAFETY_LABELS.map((l) => ({ label: l, score: l.includes("explicit") ? 0.92 : l.includes("suggestive") ? 0.15 : 0.2 })) }),
    forceUncertain: true,
  },
  {
    id: "invalid",
    label: "5. Invalid model output",
    description: "Bad evidence stays uncertain.",
    evidence: makeScenarioEvidence({ explicitScore: null, suggestiveScore: 0.15, category: "safe", status: "ok" }),
    forceUncertain: false,
  },
  {
    id: "unavailable",
    label: "6. Model unavailable / timeout",
    description: "Error evidence does not become safe.",
    evidence: makeEvidence({
      provider: NOTSOSAFETY_PROVIDER_ID,
      model: "notsosafety-nano",
      modelVersion: NOTSOSAFETY_VERSION,
      status: "error",
      error: "inference-timeout",
      category: null,
      explicitScore: null,
      suggestiveScore: null,
      classes: [],
      provenance: { revision: NOTSOSAFETY_REVISION },
    }),
    forceUncertain: false,
  },
];

const scenarioList = byId("scenarios");
for (const scenario of scenarios) {
  const button = document.createElement("button");
  button.textContent = scenario.label;
  button.addEventListener("click", () => runScenario(scenario));
  scenarioList.appendChild(button);
}

function runScenario(scenario) {
  const results = byId("policy-results");
  const options = {
    moderationProfile: "balanced",
    moderationSuggestiveAction: "blur",
    moderationUncertainAction: "uncertain",
    forceUncertain: scenario.forceUncertain,
  };
  let moderation;
  let verdict;
  try {
    moderation = moderate(scenario.evidence, options);
  } catch (err) {
    moderation = { decision: "error", reasonCode: String(err) };
  }
  try {
    verdict = verdictFromEvidence(scenario.evidence, "medium", options);
  } catch (err) {
    verdict = { error: String(err) };
  }
  const card = document.createElement("div");
  card.className = "result-card";
  const label = document.createElement("b");
  label.textContent = scenario.label;
  const simulated = document.createElement("span");
  simulated.className = "simulated";
  simulated.textContent = "(SIMULATED)";
  const description = document.createElement("div");
  description.textContent = scenario.description;
  const decision = document.createElement("div");
  const decisionValue = document.createElement("b");
  decisionValue.textContent = moderation.decision || "n/a";
  decision.append(document.createTextNode("Moderation decision: "), decisionValue);
  const category = document.createElement("div");
  category.textContent = `Moderation category: ${moderation.category || "n/a"}`;
  const reason = document.createElement("div");
  reason.textContent = `Reason code: ${moderation.reasonCode || "n/a"}`;
  const policy = document.createElement("div");
  policy.textContent = `Policy version: ${moderation.moderationPolicyVersion || MODERATION_POLICY_VERSION}`;
  const legacy = document.createElement("div");
  legacy.textContent = `Legacy verdict: ${verdict && verdict.verdict ? verdict.verdict : (verdict && verdict.error ? verdict.error : "n/a")}`;
  const uncertain = document.createElement("div");
  uncertain.textContent = `Force uncertain input: ${scenario.forceUncertain ? "Yes" : "No"}`;
  card.append(label, document.createTextNode(" "), simulated, description, decision, category, reason, policy, legacy, uncertain);
  results.prepend(card);
}

// Website rules
let adultDomains = [];
let rules = [];

async function loadRules() {
  try {
    const res = await fetch(chrome.runtime.getURL("blocklist.txt"));
    const text = await res.text();
    adultDomains = text
      .split(/\r?\n/)
      .map((line) => line.trim().toLowerCase())
      .filter((line) => line && !line.startsWith("#") && line.includes("."));
    const settings = await getSettings();
    const demoCustom = [
      ...(Array.isArray(settings.customBlock) ? settings.customBlock : []),
      { id: "demo-test-rule", hostname: "example.test", enabled: true, includeSubdomains: true, createdAt: Date.now() },
    ];
    rules = buildRules({
      settings: { ...settings, safeSearch: true, customBlock: demoCustom },
      adultDomains,
      keywords: KEYWORDS,
      blockedPageUrl: chrome.runtime.getURL("blocked.html"),
    });
    byId("rule-status").textContent = `Rules ready: ${rules.length} rules.`;
  } catch (err) {
    byId("rule-status").textContent = `Rules failed: ${String(err && err.message ? err.message : err)}`;
  }
  const rs = await chrome.runtime.sendMessage({ type: "ruleStatus" }).catch(() => null);
  const activeText = rs ? `Rule engine status: mode=${rs.ruleMode}, error=${rs.ruleError || "none"}` : "Rule engine status unavailable.";
  byId("engine-active").textContent = activeText;
}

const SAMPLE_URLS = [
  "https://example.test/",
  "https://sub.example.test/page",
  "https://pornhub.com/view",
  "https://example.com/nude-pics",
  "https://www.google.com/search?q=test",
  "https://www.essex.gov.uk/",
];

const samples = byId("rule-samples");
for (const url of SAMPLE_URLS) {
  const button = document.createElement("button");
  button.textContent = url.replace(/^https:\/\//, "");
  button.addEventListener("click", () => {
    byId("rule-url").value = url;
    testUrl();
  });
  samples.appendChild(button);
}

function ruleName(rule) {
  const priority = rule.priority;
  if (priority === 300) return "Your whitelist";
  if (priority === 260) return "Safe search";
  if (priority === 200) return "Your block list (custom)";
  if (priority === 150) return "Block category";
  if (priority === 100) return "Adult domain list";
  if (priority === 90) return "Adult word rule";
  return `Rule ${rule.id}`;
}

function testUrl() {
  const url = byId("rule-url").value.trim();
  const state = byId("rule-status");
  const table = byId("rule-table");
  const body = byId("rule-body");
  if (!rules.length) {
    state.textContent = "The rules are still loading…";
    return;
  }
  if (!/^https?:\/\//i.test(url)) {
    state.textContent = "Type an address that starts with http:// or https://";
    table.hidden = true;
    return;
  }
  const hits = [];
  for (const rule of rules) {
    const condition = rule.condition || {};
    if (!(condition.resourceTypes || []).includes("main_frame")) continue;
    if (condition.requestDomains) {
      const host = new URL(url).hostname.toLowerCase();
      const match = condition.requestDomains.some((d) => host === d || host.endsWith("." + d));
      if (!match) continue;
      if (condition.urlFilter && !url.toLowerCase().includes(condition.urlFilter)) continue;
    }
    if (condition.regexFilter) {
      let re;
      try { re = new RegExp(condition.regexFilter); } catch (err) { continue; }
      if (!re.test(url)) continue;
    }
    hits.push(rule);
  }
  hits.sort((a, b) => b.priority - a.priority);
  body.replaceChildren();
  for (const rule of hits) {
    const action =
      rule.action.type === "allow" ? "Let it open" :
      rule.action.type === "block" ? "Block, no page" :
      rule.action.redirect && rule.action.redirect.transform ? "Add the safe search parameter" :
      "Open the block screen";
    const tr = document.createElement("tr");
    const nameCell = document.createElement("td");
    nameCell.textContent = ruleName(rule);
    const priorityCell = document.createElement("td");
    priorityCell.textContent = String(rule.priority);
    const actionCell = document.createElement("td");
    actionCell.textContent = action;
    tr.append(nameCell, priorityCell, actionCell);
    body.appendChild(tr);
  }
  table.hidden = hits.length === 0;
  const winner = hits[0];
  if (!winner) {
    state.textContent = "No rule catches this address. It opens.";
  } else if (winner.action.type === "allow") {
    state.textContent = `The whitelist wins with power ${winner.priority}. It opens.`;
  } else if (winner.action.redirect && winner.action.redirect.transform) {
    state.textContent = `Safe search rule wins with power ${winner.priority}. The address gets the safe parameter.`;
  } else {
    state.textContent = `${ruleName(winner)} wins with power ${winner.priority}. This page is blocked.`;
  }
}

byId("test-url").addEventListener("click", testUrl);
byId("rule-url").addEventListener("keydown", (event) => {
  if (event.key === "Enter") testUrl();
});

// Product UI
const base = chrome.runtime.getURL("");
byId("link-popup").href = chrome.runtime.getURL("popup.html");
byId("link-options").href = chrome.runtime.getURL("options.html");
byId("link-blocked").href = chrome.runtime.getURL("blocked.html?u=https%3A%2F%2Fexample.test%2F");
byId("link-dashboard").href = chrome.runtime.getURL("dashboard.html");

async function loadSettingsSummary() {
  const settings = await getSettings();
  rowsToTable("settings-table", [
    ["Protection enabled", settings.enabled ? "Yes" : "No"],
    ["Block adult sites", settings.blockAdult ? "Yes" : "No"],
    ["Sensitivity", settings.sensitivity],
    ["Safe search", settings.safeSearch ? "Yes" : "No"],
    ["Moderation profile", settings.moderationProfile],
    ["Suggestive action", settings.moderationSuggestiveAction],
    ["Uncertain action", settings.moderationUncertainAction],
  ]);
}

// Privacy
rowsToTable("privacy-table", [
  ["Model executes locally", "Yes, inside the offscreen document using WebAssembly."],
  ["External inference API", "No. No image bytes are sent for classification."],
  ["Current runtime backend", "WASM (WebAssembly). WebGPU is not reported for this model."],
  ["Data processed", "Image bytes decoded to a 256x256 tensor in memory."],
  ["Data stored", "Verdict memory may store URL, scores, verdict and timestamp in chrome.storage.local."],
  ["Model location", AI_CONFIG.modelFile],
  ["Artifact fetch URL", chrome.runtime.getURL(AI_CONFIG.modelFile)],
  ["Remote blocklist", "Only if the user configures remoteBlocklistUrl; demo uses the packaged file."],
]);
byId("network-result").textContent = `Network inspection summary: model bytes load from ${chrome.runtime.getURL(AI_CONFIG.modelFile)}. Classification messages stay inside the extension runtime. No external classification request is made by the demo.`;
byId("limitations").textContent = `Known limitations: ${(capability.knownLimitations || []).join(", ")}.`;

// Init
loadRules();
loadSettingsSummary();
refreshStatus();
verifyArtifact();

// Optional browser harness mode: ?autotest=1 runs warm-up and status automatically.
if (new URLSearchParams(location.search).get("autotest") === "1") {
  window.__BROWSER_TEST_RESULT = { started: Date.now() };
  (async () => {
    try {
      await initModel();
      await refreshStatus();
      window.__BROWSER_TEST_RESULT = {
        ok: true,
        engineStatusText: (document.getElementById("runtime-table") || {}).innerText || "",
        finished: Date.now(),
      };
    } catch (err) {
      window.__BROWSER_TEST_RESULT = { ok: false, error: String(err && err.message ? err.message : err), finished: Date.now() };
    }
  })();
}
