"""V026 real Edge provider message-pipeline test.

Run from guardian/:

    python tools/browser_provider_pipeline_test.py
    python tools/browser_provider_pipeline_test.py --out tools/browser_provider_pipeline_report.json

This starts a real temporary Edge profile with a throw-away copy of the
extension. In that copy only, extension/model_nudenet.js is replaced by a
deterministic test provider (the test provider lives in this file and never
ships). All other production files run unchanged:

  content script request -> background listener -> offscreen runtime ->
  provider_factory.js -> shared queue -> test provider -> normalized evidence
  -> shared validation/policy -> background response -> content response handling

Local synthetic images and data URLs carry harmless marker bytes; no adult
content, no model weights and no external network are used.

Still simulated or narrowed in this test:
  * The test provider returns deterministic evidence; the real ONNX NudeNet
    inference is not run here (covered by browser_smoke/test fixtures).
  * The "timeout" case is a provider that rejects with a timeout error; the
    production runtime has no independent inference timer.
  * Worker restart itself is covered by browser_lifecycle_test.py.
  * Images are synthetic PNG bytes with marker suffixes.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import shutil
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402
import browser_content_test as bct  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Content Blocker"

TEST_PROVIDER_SOURCE = r'''
// V026 Edge test provider. Present only in temporary test builds.
import { makeEvidence, EVIDENCE_SCHEMA } from "./evidence.js";
import { verdictFromScores } from "./policy.js";

const PROVIDER_ID = "nudenet-320n";
const MODEL = "nudenet-320n";
const MODEL_VERSION = "v0.14.1";
const INSTANCE_ID = `${Date.now()}-${Math.floor(Math.random() * 1e9)}`;
let initCount = 0;

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export function createProvider() {
  let session = null;
  let loading = null;
  let localInit = 0;

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      let fail = false;
      try {
        if (chrome && chrome.storage && chrome.storage.local) {
          const stored = await chrome.storage.local.get({ __v026InitFail: false });
          fail = Boolean(stored.__v026InitFail);
        }
      } catch (err) {
        fail = false;
      }
      if (!fail) {
        try {
          fail = Boolean(globalThis.localStorage && globalThis.localStorage.getItem("__v026InitFail") === "1");
        } catch (err) {
          fail = false;
        }
      }
      if (fail) throw new Error("v026-init-fail");
      initCount += 1;
      localInit = initCount;
      session = { id: PROVIDER_ID, instanceId: INSTANCE_ID, initCount };
      return session;
    })();
    try {
      return await loading;
    } catch (err) {
      session = null;
      throw err;
    } finally {
      loading = null;
    }
  }

  function bytesOf(message) {
    if (message && message.bytes instanceof Uint8Array) return message.bytes;
    const binary = atob(String((message && message.bytes64) || ""));
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }

  function scenarioOf(bytes) {
    const text = new TextDecoder("latin1").decode(bytes);
    const match = /PG:[a-z]+/.exec(text);
    return match ? match[0].slice(3) : "safe";
  }

  function baseEvidence(sensitivity) {
    return {
      provider: PROVIDER_ID,
      model: MODEL,
      modelVersion: MODEL_VERSION,
      type: "detection",
      inputDims: [64, 64],
      provenance: { adapter: "v026-edge-test-provider", instanceId: INSTANCE_ID, initCount: localInit },
      sensitivity,
    };
  }

  function build(scenario, sensitivity) {
    const common = baseEvidence(sensitivity);
    delete common.sensitivity;
    if (scenario === "safe") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "safe",
        score: 0,
        explicitScore: 0,
        suggestiveScore: 0,
      });
      return { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0, sensitivity, provider: PROVIDER_ID, model: MODEL, modelVersion: MODEL_VERSION, evidence };
    }
    if (scenario === "explicit") {
      const decision = verdictFromScores(0.9, 0, sensitivity);
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: decision.verdict,
        score: decision.score,
        explicitScore: 0.9,
        suggestiveScore: 0,
      });
      return { verdict: decision.verdict, score: decision.score, explicit_score: 0.9, suggestive_score: 0, sensitivity, provider: PROVIDER_ID, model: MODEL, modelVersion: MODEL_VERSION, evidence };
    }
    if (scenario === "suggestive") {
      const decision = verdictFromScores(0.05, 0.8, sensitivity);
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: decision.verdict,
        score: decision.score,
        explicitScore: 0.05,
        suggestiveScore: 0.8,
      });
      return { verdict: decision.verdict, score: decision.score, explicit_score: 0.05, suggestive_score: 0.8, sensitivity, provider: PROVIDER_ID, model: MODEL, modelVersion: MODEL_VERSION, evidence };
    }
    if (scenario === "unknown") {
      const evidence = makeEvidence({ ...common, status: "unknown", error: "insufficient-information" });
      return { verdict: "unknown", provider: PROVIDER_ID, evidence };
    }
    if (scenario === "malformed") return { foo: "bar" };
    if (scenario === "noevidence") {
      return { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0, provider: PROVIDER_ID };
    }
    if (scenario === "badverdict") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "explicit",
        score: 0.9,
        explicitScore: 0.9,
        suggestiveScore: 0,
      });
      return { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0, provider: PROVIDER_ID, model: MODEL, modelVersion: MODEL_VERSION, evidence };
    }
    if (scenario === "badevidence") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "explicit",
        score: 0.9,
        explicitScore: NaN,
        suggestiveScore: 0,
      });
      return { verdict: "explicit", score: 0.9, explicit_score: NaN, suggestive_score: 0, evidence };
    }
    if (scenario === "invaliddims") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "safe",
        score: 0,
        explicitScore: 0,
        suggestiveScore: 0,
        inputDims: [0, -1],
      });
      return { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0, evidence };
    }
    return null;
  }

  async function classify(message = {}) {
    if (!session) throw new Error("v026-not-loaded");
    const scenario = scenarioOf(bytesOf(message));
    const sensitivity = typeof message.sensitivity === "string" ? message.sensitivity : "medium";
    if (scenario === "throw") throw new Error("v026-infer-failed");
    if (scenario === "timeout") throw new Error("v026-timeout");
    if (scenario === "slow") await sleep(350);
    if (scenario === "init") return build("safe", sensitivity);
    return build(scenario, sensitivity);
  }

  async function dispose() {
    session = null;
  }

  return {
    id: PROVIDER_ID,
    displayName: "V026 Edge test provider",
    model: MODEL,
    modelVersion: MODEL_VERSION,
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: { input: "image-bytes", output: "detection", regions: true, wholeImage: false },
    labelCount: 18,
    load,
    classify,
    dispose,
    isReady: () => Boolean(session),
    isLoading: () => Boolean(loading),
  };
}
'''

PAGE_HTML = """<!doctype html>
<meta charset="utf-8"><title>v026 provider pipeline fixtures</title>
<body style="margin:0">
<img id="safe" src="/img/safe.png" style="display:block;width:160px;height:120px" alt="safe">
<img id="explicit" src="/img/explicit.png" style="display:block;width:160px;height:120px" alt="explicit">
<img id="suggestive" src="/img/suggestive.png" style="display:block;width:160px;height:120px" alt="suggestive">
<img id="malformed" src="/img/malformed.png" style="display:block;width:160px;height:120px" alt="malformed">
</body>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        self.server.requests.append((self.headers.get("Host"), path))
        if path == "/img/safe.png":
            body, kind = bct.PNG_BYTES + b"PG:safe", "image/png"
        elif path == "/img/explicit.png":
            body, kind = bct.PNG_BYTES + b"PG:explicit", "image/png"
        elif path == "/img/suggestive.png":
            body, kind = bct.PNG_BYTES + b"PG:suggestive", "image/png"
        elif path == "/img/malformed.png":
            body, kind = bct.PNG_BYTES + b"PG:malformed", "image/png"
        else:
            body, kind = PAGE_HTML.encode("utf-8"), "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.requests = []
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def data_url(scenario: str) -> str:
    raw = bct.PNG_BYTES + ("PG:" + scenario).encode("utf-8")
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


async def open_probe(browser, ext_id: str):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/probe.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def loaded():
        try:
            return await browser.evaluate(
                "Boolean(globalThis.chrome && chrome.runtime && chrome.runtime.sendMessage && location.href.startsWith('chrome-extension://'))",
                session,
                await_promise=False,
            )
        except Exception:  # noqa: BLE001
            return None

    await bst.wait_until(loaded, timeout=15.0, step=0.2)
    return target_id, session


async def run_checks(report: dict, root: str, headless: bool, first_party_untrained: bool = False) -> None:
    ext_dir = os.path.join(root, "extension")
    # First-party integration keeps the real ONNX Runtime module but excludes
    # all model weights. The normal pipeline test uses its isolated test provider.
    ignored = shutil.ignore_patterns("models") if first_party_untrained else shutil.ignore_patterns("models", "vendor")
    shutil.copytree(EXT, ext_dir, ignore=ignored)
    if first_party_untrained:
        # Add a test-only earliest listener to distinguish worker startup from
        # production message validation/routing failures.
        background_path = os.path.join(ext_dir, "background.js")
        with open(background_path, encoding="utf-8") as fh:
            background_source = fh.read()
        diagnostic_listener = """
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg && msg.type === "__pgBackgroundPing") {
    sendResponse({ ok: true, senderUrl: sender && sender.url ? sender.url : null });
    return false;
  }
  return false;
});
"""
        with open(background_path, "w", encoding="utf-8", newline="\\n") as fh:
            fh.write(diagnostic_listener + "\\n" + background_source)
        with open(os.path.join(ext_dir, "ai_config.js"), "w", encoding="utf-8") as fh:
            fh.write("\\n".join([
                'export const AI_CONFIG = { provider: "pornguard-first-party-cnn", model: "pornguard-first-party-cnn", modelFile: "models/pornguard-first-party-cnn.onnx", runtimeDir: "vendor/ort/", labelCount: 2 };',
                'export const MODEL_FREE = false;',
                'export const MODEL_FREE_REASON = "model-not-bundled";',
            ]) + "\\n")
    else:
        with open(os.path.join(ext_dir, "model_nudenet.js"), "w", encoding="utf-8") as fh:
            fh.write(TEST_PROVIDER_SOURCE)
    with open(os.path.join(ext_dir, "probe.html"), "w", encoding="utf-8") as fh:
        fh.write('<!doctype html><meta charset="utf-8"><title>probe</title><body>probe</body>\n')

    server = start_server()
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    browser_root = os.path.join(root, "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bct.new_browser_direct(browser_root, ext_dir, headless)
    report["checks"] = []
    checks = report["checks"]

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail[:400]})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + (f" -- {detail[:200]}" if detail and not ok else ""), flush=True)

    try:
        print("browser integration: connecting to Edge", flush=True)
        await browser.connect(wait=45.0)
        print("browser integration: Edge connected, resolving extension", flush=True)
        ext_id, _worker, worker_session = await browser.find_extension(EXTENSION_NAME, timeout=45.0)
        report["extension_id"] = ext_id
        print("browser integration: extension resolved, waiting for rules", flush=True)
        await bst.wait_rule_state(browser, worker_session, "redirect")
        print("browser integration: rules ready", flush=True)
        await bct.set_settings(
            browser,
            worker_session,
            {"enabled": True, "blockAdult": True, "sensitivity": "medium", "mode": "blur", "revealSuggestive": True, "shorts": False, "allowList": []},
        )
        if first_party_untrained:
            # Test-only fixture: represent a user who explicitly reviewed and
            # accepted the current privacy disclosure. This does not ship.
            await bst.worker_eval(
                browser,
                worker_session,
                """(async () => {
                  const now = Date.now();
                  await chrome.storage.local.set({ onboarding: {
                    version: 1, completed: true, step: 6, profile: "balanced", updatedAt: now,
                    privacyDisclosure: { version: 2, accepted: true, acceptedAt: now, reviewedAt: now }
                  }});
                })()""",
            )
        await asyncio.sleep(0.3)

        print("browser integration: opening extension probe", flush=True)
        probe_target, probe = await open_probe(browser, ext_id)
        print("browser integration: probe ready, inspecting targets", flush=True)
        targets = await browser.send("Target.getTargets")
        extension_targets = [
            {"type": item.get("type"), "url": item.get("url"), "title": item.get("title")}
            for item in targets.get("targetInfos", [])
            if f"chrome-extension://{ext_id}/" in str(item.get("url", ""))
        ]
        report["extension_targets_before_messages"] = extension_targets
        print("extension targets: " + json.dumps(extension_targets), flush=True)

        async def send(message: dict):
            encoded = json.dumps(message)
            message_type = json.dumps(message.get("type", "unknown"))
            expression = (
                "new Promise(resolve => {"
                + f"const timer = setTimeout(() => resolve({{ error: 'test-message-timeout', type: {message_type} }}), 8000);"
                + f"chrome.runtime.sendMessage({encoded}, response => {{"
                + "clearTimeout(timer);"
                + "resolve(response || (chrome.runtime.lastError ? { error: chrome.runtime.lastError.message } : { error: 'empty-message-response' }));"
                + "});"
                + "})"
            )
            return await browser.evaluate(expression, probe)

        if first_party_untrained:
            print("first-party browser integration: untrained model must fail closed", flush=True)
            worker_ping = await send({"type": "__pgBackgroundPing"})
            report["background_worker_ping"] = worker_ping
            check("background service worker starts and receives a test ping", bool(worker_ping and worker_ping.get("ok") is True), json.dumps(worker_ping))
            ping = await send({"type": "signedUpdateStatus"})
            report["background_ping"] = ping
            check("production message listener responds", bool(ping and "enabled" in ping), json.dumps(ping))
            consent_status = await send({"type": "engineStatus"})
            report["pre_warmup_status"] = consent_status
            check("browser fixture has explicit privacy consent", bool(consent_status and consent_status.get("privacyConsent") is True), json.dumps(consent_status))
            warm = await send({"type": "warmUp"})
            report["warmup"] = warm
            check("first-party warmUp rejects untrained artifact", bool(warm and warm.get("error") == "ai-unavailable" and "first-party-artifact-not-evaluated-or-pinned" in str(warm.get("reason"))), json.dumps(warm))
            status = await send({"type": "engineStatus"})
            report["status"] = status
            check("first-party provider is selected but never ready", bool(status and status.get("provider") == "pornguard-first-party-cnn" and status.get("model") == "pornguard-first-party-cnn" and status.get("modelVersion") == "research-0.1" and status.get("providerAllowlisted") is True and status.get("ready") is False and status.get("privacyConsent") is True), json.dumps(status))
            direct = await send({
                "target": "offscreen", "type": "classifyBytes",
                "bytes64": base64.b64encode(bct.PNG_BYTES).decode("ascii"),
                "mime": "image/png", "sensitivity": "medium",
            })
            report["direct_offscreen_classify"] = direct
            check("offscreen refuses inference without an evaluated model", bool(direct and direct.get("error") == "ai-unavailable" and direct.get("verdict") is None), json.dumps(direct))
            result = await send({"type": "classifyData", "dataUrl": data_url("safe")})
            report["classify"] = result
            check("first-party classify never returns a safe/blocked verdict", bool(result and result.get("verdict") is None and result.get("error") and result.get("error") != "test-message-timeout"), json.dumps(result))
            report["pipeline"] = {"background_listener": "real", "offscreen_runtime": "real", "provider_factory": "real", "first_party_provider": "real adapter, untrained manifest", "onnx_inference": "intentionally not run", "browser_apis": "real Edge with temporary profile"}
            return

        print("v026 edge pipeline: initialization and metadata", flush=True)
        warm = await send({"type": "warmUp"})
        report["warmup"] = warm
        check("warmUp succeeds through real messaging", bool(warm and warm.get("ready")), json.dumps(warm))
        status = await send({"type": "engineStatus"})
        report["status"] = status
        check("status ready", status and status.get("ready") is True, json.dumps(status))
        check("status reports configured provider", status and status.get("provider") == "nudenet-320n", json.dumps(status))
        check("status reports allowlisted provider metadata", status and status.get("providerAllowlisted") is True and status.get("modelVersion") == "v0.14.1" and status.get("evidenceSchema") == "pornguard-evidence/1", json.dumps(status))

        print("v026 edge pipeline: successful inference and repeated requests", flush=True)
        safe = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        explicit = await send({"type": "classifyData", "dataUrl": data_url("explicit")})
        suggestive = await send({"type": "classifyData", "dataUrl": data_url("suggestive")})
        report["safe"] = safe
        report["explicit"] = explicit
        report["suggestive"] = suggestive
        check("safe data URL response", bool(safe and safe.get("verdict") == "safe"), json.dumps(safe))
        check("explicit data URL response", bool(explicit and explicit.get("verdict") == "explicit" and explicit.get("explicit_score") == 0.9), json.dumps(explicit))
        check("suggestive data URL response", bool(suggestive and suggestive.get("verdict") == "suggestive"), json.dumps(suggestive))
        evidence = (safe or {}).get("evidence") or {}
        instance = ((evidence.get("provenance") or {}).get("instanceId"))
        init_count = ((evidence.get("provenance") or {}).get("initCount"))
        check("normalized evidence reached the response", evidence.get("schema") == "pornguard-evidence/1" and evidence.get("provider") == "nudenet-320n" and evidence.get("modelVersion") == "v0.14.1", json.dumps(evidence)[:300])
        check("provider created once for the runtime instance", isinstance(instance, str) and init_count == 1, f"{instance}/{init_count}")

        repeated = []
        for _ in range(4):
            repeated.append(await send({"type": "classifyData", "dataUrl": data_url("safe")}))
        same_instance = all(
            r and r.get("verdict") == "safe" and ((r.get("evidence") or {}).get("provenance") or {}).get("instanceId") == instance
            for r in repeated
        )
        check("repeated requests reuse one provider instance", same_instance, json.dumps([((r or {}).get("evidence") or {}).get("provenance") for r in repeated]))

        url_result = await send({"type": "classify", "url": base_url + "/img/explicit.png"})
        report["url_result"] = url_result
        check("URL fetch path reaches provider", bool(url_result and url_result.get("verdict") == "explicit"), json.dumps(url_result))

        print("v026 edge pipeline: invalid provider responses never safe", flush=True)
        for scenario in ("malformed", "noevidence", "badverdict", "badevidence", "invaliddims", "unknown", "throw", "timeout"):
            r = await send({"type": "classifyData", "dataUrl": data_url(scenario)})
            ok = bool(r) and r.get("verdict") not in ("safe", "explicit", "suggestive") and (bool(r.get("error")) or r.get("verdict") == "unknown")
            check(f"{scenario} is rejected (never safe/explicit/suggestive)", ok, json.dumps(r)[:300])
            report.setdefault("invalid_cases", {})[scenario] = r

        print("v026 edge pipeline: queue saturation", flush=True)
        slow_url = data_url("slow")
        saturated = await browser.evaluate(
            f"""
            (async () => {{
              const dataUrl = {json.dumps(slow_url)};
              const jobs = [];
              for (let i = 0; i < 10; i += 1) jobs.push(chrome.runtime.sendMessage({{ type: 'classifyData', dataUrl }}).catch((e) => ({{ error: 'send-failed' }})));
              return await Promise.all(jobs);
            }})()
            """,
            probe,
        )
        report["saturation"] = saturated
        busy = [r for r in (saturated or []) if isinstance(r, dict) and r.get("error") == "busy"]
        check("saturation returns busy", len(busy) >= 1, json.dumps(saturated)[:300])
        check("all saturated requests answered with safe/busy/error", bool(saturated) and len(saturated) == 10 and all(isinstance(r, dict) and (r.get("verdict") == "safe" or r.get("error")) for r in saturated), json.dumps(saturated)[:300])
        check("busy is never a verdict", all(not isinstance(r, dict) or r.get("verdict") != "busy" for r in (saturated or [])))

        print("v026 edge pipeline: offscreen disposal during pending work", flush=True)
        pending = await browser.evaluate(
            f"""
            (async () => {{
              const dataUrl = {json.dumps(slow_url)};
              const pending = chrome.runtime.sendMessage({{ type: 'classifyData', dataUrl }}).catch((e) => ({{ error: 'send-failed' }}));
              await new Promise((r) => setTimeout(r, 80));
              const closeReply = await chrome.runtime.sendMessage({{ target: 'offscreen', type: 'close' }}).catch((e) => {{ error: 'close-sent' }});
              const result = await pending;
              return {{ result, closeReply }};
            }})()
            """,
            probe,
        )
        report["pending_dispose"] = pending
        result = (pending or {}).get("result") or {}
        safe_from_new = result.get("verdict") == "safe" and ((result.get("evidence") or {}).get("provenance") or {}).get("instanceId") != instance
        rejected = bool(result.get("error")) and result.get("verdict") is None
        check("pending work never returns an old-provider result as safe", safe_from_new or rejected, json.dumps(pending)[:400])
        if result.get("verdict") in ("explicit", "suggestive"):
            check("pending disposal did not return stale explicit/suggestive", False, json.dumps(result)[:300])

        print("v026 edge pipeline: offscreen recovery after disposal", flush=True)
        async def ready_status():
            st = await send({"type": "engineStatus"})
            return st if st and st.get("ready") is True else None

        status_after = await bst.wait_until(ready_status, timeout=15.0, step=0.4)
        if not status_after:
            await send({"type": "warmUp"})
            status_after = await bst.wait_until(ready_status, timeout=15.0, step=0.4)
        report["status_after_dispose"] = status_after
        check("offscreen reopens and provider becomes ready", bool(status_after), json.dumps(status_after))
        after = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        report["after_dispose"] = after
        after_ok = bool(
            after
            and after.get("verdict") == "safe"
            and ((after.get("evidence") or {}).get("provenance") or {}).get("instanceId") != instance
        )
        check("request after disposal succeeds", after_ok, json.dumps(after)[:300])

        print("v026 edge pipeline: AI unavailable and recovery", flush=True)
        await browser.evaluate("localStorage.setItem('__v026InitFail', '1')", probe, await_promise=False)

        async def close_offscreen():
            await send({"target": "offscreen", "type": "close"})
            async def gone():
                count = await bst.worker_eval(
                    browser,
                    worker_session,
                    "(async () => (await chrome.runtime.getContexts({ contextTypes: ['OFFSCREEN_DOCUMENT'] })).length)()",
                )
                return count == 0
            await bst.wait_until(gone, timeout=10.0, step=0.3)

        await close_offscreen()
        unavailable = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        report["unavailable"] = unavailable
        check("failed initialization returns error, not safe", bool(unavailable and unavailable.get("verdict") is None and unavailable.get("error")), json.dumps(unavailable)[:300])
        await browser.evaluate("localStorage.removeItem('__v026InitFail')", probe, await_promise=False)
        await send({"target": "offscreen", "type": "close"})
        await asyncio.sleep(0.4)
        recovered = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        report["recovered"] = recovered
        check("recovery after unavailable returns safe", bool(recovered and recovered.get("verdict") == "safe"), json.dumps(recovered)[:300])

        print("v026 edge pipeline: real content request and content response handling", flush=True)
        target, page = await bct.open_page(browser, base_url + "/page.html")
        try:
            state_script = """
            (() => {
              const read = (id) => {
                const el = document.getElementById(id);
                if (!el) return null;
                return {
                  marked: el.getAttribute('data-guardian') || '',
                  explicit: el.classList.contains('guardian-explicit'),
                  suggestive: el.classList.contains('guardian-suggestive'),
                  hide: el.classList.contains('guardian-hide'),
                  retry: el.dataset.guardianRetry || '',
                };
              };
              return { safe: read('safe'), explicit: read('explicit'), suggestive: read('suggestive'), malformed: read('malformed') };
            })()
            """
            async def content_done():
                st = await browser.evaluate(state_script, page, await_promise=False)
                if st and st.get("explicit") and st["explicit"]["explicit"] and st.get("suggestive") and st["suggestive"]["suggestive"]:
                    return st
                return None

            state = await bct.wait_for(content_done, timeout=15.0, step=0.3)
            await asyncio.sleep(1.5)
            final_state = await browser.evaluate(state_script, page, await_promise=False)
            report["content_state"] = final_state
            check("content explicit image is marked", bool(final_state and final_state["explicit"]["explicit"]), json.dumps(final_state))
            check("content suggestive image is marked", bool(final_state and final_state["suggestive"]["suggestive"]), json.dumps(final_state))
            check("content safe image stays unmarked", bool(final_state and not final_state["safe"]["explicit"] and not final_state["safe"]["suggestive"] and not final_state["safe"]["marked"]), json.dumps(final_state))
            check("content error result (malformed) is never safe-marked", bool(final_state and not final_state["malformed"]["explicit"] and not final_state["malformed"]["suggestive"] and not final_state["malformed"]["marked"]), json.dumps(final_state))
            check("local fixture requests came from the page and background", any(p == "/img/explicit.png" for _, p in server.requests), str(server.requests))
        finally:
            await bct.close_page(browser, target)

        report["server_requests"] = list(server.requests)
        report["pipeline"] = {
            "content_script_messaging": "real",
            "background_listener": "real",
            "offscreen_runtime": "real",
            "provider_factory": "real",
            "shared_queue": "real",
            "test_provider": "deterministic test provider injected in temp build only",
            "evidence_validation_and_policy": "real",
            "content_response_handling": "real",
            "onnx_inference": "not run in this test",
            "browser_apis": "real Edge with temporary profile",
        }
        try:
            await browser.send("Target.closeTarget", {"targetId": probe_target})
        except Exception:  # noqa: BLE001
            pass
    finally:
        try:
            await browser.send("Browser.close")
        except Exception:  # noqa: BLE001
            pass
        try:
            browser.process.wait(timeout=15)
        except Exception:  # noqa: BLE001
            bs.stop(browser)
        server.shutdown()
        server.server_close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--out-dir", default="")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--first-party-untrained", action="store_true", help="Exercise the real first-party provider through background/offscreen messaging; expect fail-closed without model weights.")
    args = parser.parse_args()
    report = {"extension_name": EXTENSION_NAME, "tests": "v026_browser_provider_pipeline", "checks": []}
    root = args.out_dir or tempfile.mkdtemp(prefix="pornguard-v026-edge-pipeline-")
    asyncio.run(run_checks(report, root, not args.headful, args.first_party_untrained))
    edge_log = os.path.join(root, "browser", "edge.log")
    if os.path.isfile(edge_log):
        try:
            with open(edge_log, encoding="utf-8", errors="replace") as fh:
                report["browser_log_tail"] = fh.read()[-12000:]
        except OSError:
            pass
    failed = [c["name"] for c in report["checks"] if not c["ok"]]
    report["passed"] = len(report["checks"]) - len(failed)
    report["failed"] = len(failed)
    out = args.out or os.path.join(BASE, "tools", "browser_provider_pipeline_report.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"\n{report['passed']} passed, {report['failed']} failed")
    if not args.keep and not args.out_dir:
        shutil.rmtree(root, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
