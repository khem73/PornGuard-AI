"""V027 real NudeNet inference test in Edge through the production pipeline.

Run from guardian/:

    python tools/browser_real_nudenet_pipeline_test.py

No provider or model file is replaced in the main test. A throw-away copy of
the full extension (including models/ and vendor/) runs in a temporary Edge
profile. Only probe.html is added for extension-page messaging. Harmless
synthetic JPEG/PNG fixtures are used.

Path exercised:
  content/probe request -> background listener -> offscreen runtime ->
  provider_factory.js -> model_nudenet.js -> ONNX Runtime Web (local WASM) ->
  bundled models/nudenet-320n.onnx -> NudeNet output -> engine.js evidence ->
  shared evidence validation/policy -> background validation -> response.

A separate broken-build phase removes the model file from another throw-away
copy to check that ENOENT/fetch failure during initialization is reported as an
error and never as SAFE. No weights are downloaded. No production file changes.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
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
MODEL_PATH = os.path.join(EXT, "models", "nudenet-320n.onnx")
MODEL_SHA256 = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
# Harmless synthetic sizes. bs.synthetic_jpeg draws gradients and shapes only.
SIZES = [(640, 480), (320, 240), (1280, 720), (300, 500), (512, 512), (1024, 768), (200, 150), (800, 600)]

PAGE_HTML = """<!doctype html>
<meta charset="utf-8"><title>v027 real nudenet fixtures</title>
<body style="margin:0">
<img id="real0" src="/img/real-0.jpg" style="display:block;width:160px;height:120px" alt="synthetic">
<img id="real1" src="/img/real-1.jpg" style="display:block;width:160px;height:120px" alt="synthetic">
<img id="real2" src="/img/real-2.jpg" style="display:block;width:160px;height:120px" alt="synthetic">
</body>
"""

FIXTURES: list[bytes] = []
for _w, _h in SIZES:
    FIXTURES.append(bs.synthetic_jpeg(_w, _h))
FIXTURES.append(bct.PNG_BYTES)  # 1x1 transparent PNG


def data_url(index: int, mime: str = "image/jpeg") -> str:
    raw = FIXTURES[index % len(FIXTURES)]
    if index % len(FIXTURES) == len(SIZES):
        mime = "image/png"
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        self.server.requests.append((self.headers.get("Host"), path))
        if path.startswith("/img/real-"):
            try:
                idx = int(path[len("/img/real-"):].split(".")[0])
            except ValueError:
                idx = 0
            body = FIXTURES[idx % len(FIXTURES)]
            kind = "image/png" if idx % len(FIXTURES) == len(SIZES) else "image/jpeg"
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


def prepare_copy(root: str, tag: str, remove_model: bool = False) -> str:
    ext_dir = os.path.join(root, tag, "extension")
    shutil.copytree(EXT, ext_dir)
    with open(os.path.join(ext_dir, "probe.html"), "w", encoding="utf-8") as fh:
        fh.write('<!doctype html><meta charset="utf-8"><title>probe</title><body>probe</body>\n')
    if remove_model:
        model = os.path.join(ext_dir, "models", "nudenet-320n.onnx")
        if os.path.exists(model):
            os.remove(model)
    return ext_dir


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


async def close_browser(browser) -> None:
    try:
        await browser.send("Browser.close")
    except Exception:  # noqa: BLE001
        pass
    try:
        browser.process.wait(timeout=15)
    except Exception:  # noqa: BLE001
        bs.stop(browser)


BATCH_JS = r"""
(async () => {
  const fixtures = __FIXTURES__;
  const THRESH = { low: [0.45, 0.75], medium: [0.3, 0.6], high: [0.18, 0.45] };
  function expectedVerdict(e, s, sens) {
    const t = THRESH[sens] || THRESH.medium;
    if (e >= t[0]) return 'explicit';
    if (s >= t[1]) return 'suggestive';
    return 'safe';
  }
  const out = {
    total: 0, successes: 0, errors: 0, malformed: 0, validEvidence: 0,
    unknown: 0, unsupported: 0, policyOk: 0, verdicts: {}, records: [], samples: {},
  };
  let firstOk = null;
  for (let i = 0; i < 100; i += 1) {
    const index = i % fixtures.length;
    const t0 = performance.now();
    let r;
    try {
      r = await chrome.runtime.sendMessage({ type: 'classifyData', dataUrl: fixtures[index].dataUrl });
    } catch (err) {
      r = { error: 'send-failed', reason: String(err) };
    }
    const ms = performance.now() - t0;
    out.total += 1;
    const rec = { i, fixture: index, ms: Math.round(ms * 10) / 10, msProvider: r && typeof r.ms === 'number' ? r.ms : null };
    if (!r || typeof r !== 'object' || Array.isArray(r)) {
      out.malformed += 1;
      rec.kind = 'malformed';
      out.records.push(rec);
      continue;
    }
    if (r.error) {
      out.errors += 1;
      rec.kind = 'error';
      rec.error = r.error;
      rec.reason = String(r.reason || '').slice(0, 120);
      out.records.push(rec);
      continue;
    }
    const v = r.verdict;
    const ev = r.evidence;
    if (v === 'unknown') out.unknown += 1;
    if (ev && ev.status === 'unknown') out.unknown += 1;
    if (ev && ev.status === 'unsupported') out.unsupported += 1;
    const validEvidence =
      Boolean(ev) &&
      ev.schema === 'pornguard-evidence/1' &&
      ev.provider === 'nudenet-320n' &&
      ev.model === 'nudenet-320n' &&
      ev.modelVersion === 'v0.14.1' &&
      ev.status === 'ok' &&
      ['safe', 'explicit', 'suggestive'].includes(v) &&
      typeof r.explicit_score === 'number' && Number.isFinite(r.explicit_score) &&
      typeof r.suggestive_score === 'number' && Number.isFinite(r.suggestive_score) &&
      r.explicit_score >= 0 && r.explicit_score <= 1 &&
      r.suggestive_score >= 0 && r.suggestive_score <= 1 &&
      ev.explicitScore === r.explicit_score &&
      ev.suggestiveScore === r.suggestive_score &&
      ev.category === v;
    if (!validEvidence) {
      out.malformed += 1;
      rec.kind = 'malformed';
      rec.verdict = v;
      out.records.push(rec);
      continue;
    }
    out.successes += 1;
    out.validEvidence += 1;
    rec.kind = 'ok';
    rec.verdict = v;
    rec.explicit = r.explicit_score;
    rec.suggestive = r.suggestive_score;
    rec.status = ev.status;
    rec.msProvider = typeof r.ms === 'number' ? r.ms : null;
    rec.signature = `${v}|${r.explicit_score}|${r.suggestive_score}|${ev.category}|${ev.score}`;
    out.verdicts[v] = (out.verdicts[v] || 0) + 1;
    const exp = expectedVerdict(r.explicit_score, r.suggestive_score, r.sensitivity || 'medium');
    if (exp === v && ev.category === v) out.policyOk += 1;
    if (!firstOk) {
      firstOk = {
        verdict: v, score: r.score, explicit_score: r.explicit_score,
        suggestive_score: r.suggestive_score, sensitivity: r.sensitivity,
        provider: r.provider, model: r.model, modelVersion: r.modelVersion,
        evidence: {
          schema: ev.schema, provider: ev.provider, model: ev.model,
          modelVersion: ev.modelVersion, status: ev.status, type: ev.type,
          category: ev.category, explicitScore: ev.explicitScore,
          suggestiveScore: ev.suggestiveScore, score: ev.score,
          inputDims: ev.inputDims, regions: Array.isArray(ev.regions) ? ev.regions.length : null,
          classes: Array.isArray(ev.classes) ? ev.classes.length : null,
        },
      };
    }
    out.records.push(rec);
  }
  out.samples.first_valid_response = firstOk;
  return out;
})()
"""


def summarize_batch(batch: dict) -> dict:
    records = batch.get("records") or []
    by_fixture: dict[int, set[str]] = {}
    for rec in records:
        if rec.get("kind") == "ok":
            by_fixture.setdefault(rec["fixture"], set()).add(rec.get("signature", ""))
    repeated = {idx: len(sigs) for idx, sigs in by_fixture.items() if len(sigs) >= 1}
    sample_ms = [r["ms"] for r in records if isinstance(r.get("ms"), (int, float))]
    provider_ms = [r["msProvider"] for r in records if isinstance(r.get("msProvider"), (int, float))]
    return {
        "total": batch.get("total"),
        "successes": batch.get("successes"),
        "errors": batch.get("errors"),
        "malformed": batch.get("malformed"),
        "valid_evidence": batch.get("validEvidence"),
        "unknown": batch.get("unknown"),
        "unsupported": batch.get("unsupported"),
        "policy_boundary_ok": batch.get("policyOk"),
        "verdicts": batch.get("verdicts"),
        "repeated_runs_per_fixture": len(by_fixture),
        "fixture_signature_counts": repeated,
        "all_repeated_runs_stable": all(count == 1 for count in repeated.values()),
        "sample_response": (batch.get("samples") or {}).get("first_valid_response"),
        "wall_ms_median": round(sorted(sample_ms)[len(sample_ms) // 2], 1) if sample_ms else None,
        "provider_ms_median": round(sorted(provider_ms)[len(provider_ms) // 2], 1) if provider_ms else None,
        "provider_ms_max": max(provider_ms) if provider_ms else None,
        "error_samples": [r for r in records if r.get("kind") == "error"][:5],
        "malformed_samples": [r for r in records if r.get("kind") == "malformed"][:5],
    }


def host_model_checks(check) -> None:
    with open(MODEL_PATH, "rb") as fh:
        raw = fh.read()
    digest = hashlib.sha256(raw).hexdigest()
    check("bundled model SHA-256 matches frozen hash", digest == MODEL_SHA256, digest)
    try:
        import onnxruntime as ort

        sess = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
        inputs = [(i.name, i.type, list(i.shape)) for i in sess.get_inputs()]
        outputs = [(o.name, o.type, list(o.shape)) for o in sess.get_outputs()]
        meta = sess.get_modelmeta().custom_metadata_map
        check(
            "ONNX model input metadata is correct",
            len(inputs) == 1 and inputs[0][0] == "images" and inputs[0][1] == "tensor(float)" and list(inputs[0][2]) == ["batch", 3, "height", "width"],
            json.dumps(inputs),
        )
        check(
            "ONNX model output metadata is correct",
            len(outputs) == 1 and outputs[0][0] == "output0" and outputs[0][1] == "tensor(float)" and len(outputs[0][2]) == 3,
            json.dumps(outputs),
        )
        check(
            "ONNX model labels metadata has 18 classes and AGPL-3.0 note",
            "FEMALE_GENITALIA_COVERED" in meta.get("names", "")
            and meta.get("names", "").count(":") == 18
            and "AGPL-3.0" in meta.get("license", ""),
            json.dumps({k: meta.get(k) for k in ("author", "version", "license", "imgsz")}),
        )
    except Exception as exc:  # noqa: BLE001
        check("ONNX model metadata readable on host", False, str(exc)[:300])


STATE_SCRIPT = """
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
  return { real0: read('real0'), real1: read('real1'), real2: read('real2') };
})()
"""


async def run_main_phase(report: dict, root: str, headless: bool) -> None:
    report["checks"] = []
    checks = report["checks"]

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + (f" -- {str(detail)[:200]}" if detail and not ok else ""), flush=True)

    host_model_checks(check)

    ext_dir = prepare_copy(root, "main")
    server = start_server()
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    browser_root = os.path.join(root, "main", "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bct.new_browser_direct(browser_root, ext_dir, headless)
    try:
        await browser.connect()
        ext_id, _worker, worker_session = await browser.find_extension(EXTENSION_NAME)
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, worker_session, "redirect")
        await bct.set_settings(
            browser,
            worker_session,
            {"enabled": True, "blockAdult": True, "sensitivity": "medium", "mode": "blur", "revealSuggestive": True, "shorts": False, "allowList": []},
        )
        await asyncio.sleep(0.3)
        probe_target, probe = await open_probe(browser, ext_id)

        async def send(message: dict):
            return await browser.evaluate(f"chrome.runtime.sendMessage({json.dumps(message)})", probe)

        print("v027 real nudenet: extension and model initialization", flush=True)
        warm = await send({"type": "warmUp"})
        report["warmup"] = warm
        check("warmUp loads the real provider and model", bool(warm and warm.get("ready")), json.dumps(warm))
        status = await send({"type": "engineStatus"})
        report["status"] = status
        check("status ready after real model load", bool(status and status.get("ready") is True), json.dumps(status))
        check("status reports configured provider metadata", bool(status and status.get("provider") == "nudenet-320n" and status.get("model") == "nudenet-320n" and status.get("modelVersion") == "v0.14.1" and status.get("evidenceSchema") == "pornguard-evidence/1"), json.dumps(status))
        check("status reports provider is runtime-allowlisted", bool(status and status.get("providerAllowlisted") is True), json.dumps(status))
        check("status reports model-free false and 18 labels", bool(status and status.get("modelFree") is False and status.get("labels") == 18 and status.get("threads") == 1), json.dumps(status))

        print("v027 real nudenet: harmless fixture inference (100 requests)", flush=True)
        fixtures_payload = [{"dataUrl": data_url(i)} for i in range(len(FIXTURES))]
        js = BATCH_JS.replace("__FIXTURES__", json.dumps(fixtures_payload))
        batch = await browser.evaluate(js, probe)
        summary = summarize_batch(batch)
        report["batch"] = summary
        check("100 inference requests completed", summary["total"] == 100, str(summary["total"]))
        check("all 100 requests returned a verdict", summary["successes"] == 100, json.dumps({k: summary[k] for k in ("successes", "errors", "malformed")}))
        check("no malformed or invalid provider result", summary["malformed"] == 0, json.dumps(summary["malformed_samples"]))
        check("no inference errors", summary["errors"] == 0, json.dumps(summary["error_samples"]))
        check("all results carry valid normalized evidence", summary["valid_evidence"] == 100, str(summary["valid_evidence"]))
        check("every valid result agrees with the shared policy boundary", summary["policy_boundary_ok"] == 100, str(summary["policy_boundary_ok"]))
        check("repeated runs on each fixture are stable", bool(summary["all_repeated_runs_stable"]), json.dumps(summary["fixture_signature_counts"]))
        check("valid response evidence identifies provider/model/version/schema", bool((summary.get("sample_response") or {}).get("evidence", {}).get("schema") == "pornguard-evidence/1" and (summary.get("sample_response") or {}).get("modelVersion") == "v0.14.1"), json.dumps(summary.get("sample_response")))

        print("v027 real nudenet: URL fetch path and invalid input", flush=True)
        url_result = await send({"type": "classify", "url": base_url + "/img/real-1.jpg"})
        report["url_result"] = {k: url_result.get(k) for k in ("verdict", "score", "explicit_score", "suggestive_score", "provider", "modelVersion") if isinstance(url_result, dict)}
        check("background URL fetch path reaches the real provider", bool(isinstance(url_result, dict) and url_result.get("verdict") in ("safe", "explicit", "suggestive") and (url_result.get("evidence") or {}).get("provider") == "nudenet-320n"), json.dumps(url_result)[:300])
        junk = "data:image/png;base64," + base64.b64encode(b"not a png").decode("ascii")
        junk_result = await send({"type": "classifyData", "dataUrl": junk})
        report["junk_result"] = junk_result
        check("undecodable image returns an error, never safe", bool(isinstance(junk_result, dict) and junk_result.get("verdict") is None and junk_result.get("error")), json.dumps(junk_result)[:300])

        print("v027 real nudenet: content script request and response", flush=True)
        target, page = await bct.open_page(browser, base_url + "/page.html")
        try:
            async def stats_scanned():
                stored = await bct.get_storage(browser, worker_session, ["stats"])
                st = stored.get("stats") or {}
                return st if st.get("scanned", 0) >= 3 else None

            stats = await bst.wait_until(stats_scanned, timeout=20.0, step=0.3)
            report["content_stats"] = stats
            check("content script scanned all local fixture images", bool(stats and stats.get("scanned", 0) >= 3), json.dumps(stats))

            async def content_consistent():
                state = await browser.evaluate(STATE_SCRIPT, page, await_promise=False)
                verdicts = {}
                for idx in range(3):
                    r = await send({"type": "classify", "url": f"{base_url}/img/real-{idx}.jpg"})
                    verdicts[f"real{idx}"] = (r or {}).get("verdict")
                ok = True
                for key, verdict in verdicts.items():
                    item = state.get(key) if state else None
                    if not item:
                        ok = False
                        break
                    if verdict == "explicit":
                        ok = ok and item["explicit"] and item["marked"] == "explicit"
                    elif verdict == "suggestive":
                        ok = ok and item["suggestive"] and item["marked"] == "suggestive"
                    elif verdict == "safe":
                        ok = ok and not item["explicit"] and not item["suggestive"] and item["marked"] == ""
                    else:
                        ok = False
                return {"state": state, "verdicts": verdicts, "ok": ok} if ok else None

            content = await bct.wait_for(content_consistent, timeout=15.0, step=0.4)
            report["content"] = content
            check("content image marks agree with the shared-policy verdict", bool(content and content.get("ok")), json.dumps(content)[:400])
            check("local fixture requests came from the content page", any(p == "/img/real-0.jpg" for _, p in server.requests), str(server.requests[-5:]))
        finally:
            await bct.close_page(browser, target)

        print("v027 real nudenet: offscreen disposal, reinit and worker recovery", flush=True)
        await send({"target": "offscreen", "type": "close"})

        async def offscreen_closed():
            count = await bst.worker_eval(
                browser,
                worker_session,
                "(async () => (await chrome.runtime.getContexts({ contextTypes: ['OFFSCREEN_DOCUMENT'] })).length)()",
            )
            return count == 0

        closed = await bst.wait_until(offscreen_closed, timeout=10.0, step=0.3)
        check("offscreen closes and disposes the provider", bool(closed), str(closed))
        status_closed = await send({"type": "engineStatus"})
        report["status_closed"] = status_closed
        check("status after close is not ready and not safe-marked", bool(status_closed and status_closed.get("ready") is False), json.dumps(status_closed))
        after_close = await send({"type": "classifyData", "dataUrl": data_url(0)})
        report["after_close"] = {k: after_close.get(k) for k in ("verdict", "error", "provider", "modelVersion") if isinstance(after_close, dict)}
        check("next request reinitializes the real provider", bool(isinstance(after_close, dict) and after_close.get("verdict") in ("safe", "explicit", "suggestive") and (after_close.get("evidence") or {}).get("provider") == "nudenet-320n"), json.dumps(after_close)[:300])
        status_reopen = await send({"type": "engineStatus"})
        report["status_reopen"] = status_reopen
        check("provider becomes ready again after reinitialization", bool(status_reopen and status_reopen.get("ready") is True), json.dumps(status_reopen))

        # Extension reload: new background worker and new offscreen runtime.
        worker_restart_ok = False
        worker_detail = ""
        old_target = probe_target
        try:
            try:
                await browser.evaluate("chrome.runtime.reload()", probe, await_promise=False)
            except Exception:  # noqa: BLE001
                pass
            await asyncio.sleep(2.5)
            ext2, _worker2, worker_session2 = await browser.find_extension(EXTENSION_NAME, timeout=60.0)
            await bst.wait_rule_state(browser, worker_session2, "redirect")
            new_target, new_probe = await open_probe(browser, ext2)
            woke = await browser.evaluate(
                f"chrome.runtime.sendMessage({json.dumps({'type': 'classifyData', 'dataUrl': data_url(1)})})",
                new_probe,
            )
            worker_restart_ok = bool(isinstance(woke, dict) and woke.get("verdict") in ("safe", "explicit", "suggestive") and (woke.get("evidence") or {}).get("provider") == "nudenet-320n")
            worker_detail = json.dumps({k: woke.get(k) for k in ("verdict", "error", "modelVersion")} if isinstance(woke, dict) else woke)
            probe_target, probe = new_target, new_probe
            try:
                await browser.send("Target.closeTarget", {"targetId": old_target})
            except Exception:  # noqa: BLE001
                pass
        except Exception as exc:  # noqa: BLE001
            worker_detail = str(exc)[:200]
        report["worker_restart"] = {"ok": worker_restart_ok, "detail": worker_detail}
        check("background worker and offscreen recover after extension reload", worker_restart_ok, worker_detail)

        report["server_requests"] = list(server.requests)
        report["pipeline"] = {
            "provider": "real model_nudenet.js (unchanged)",
            "model_weights": "real bundled models/nudenet-320n.onnx (unchanged)",
            "onnx_runtime": "real bundled ONNX Runtime Web 1.31.1 WASM",
            "provider_factory": "real",
            "offscreen_runtime": "real",
            "background_listener": "real",
            "shared_evidence_policy": "real",
            "content_script": "real",
            "fixtures": "harmless synthetic JPEG/PNG only",
            "browser": "real Edge with temporary profile",
        }
        try:
            await browser.send("Target.closeTarget", {"targetId": probe_target})
        except Exception:  # noqa: BLE001
            pass
    finally:
        await close_browser(browser)
        server.shutdown()
        server.server_close()


async def run_broken_phase(report: dict, root: str, headless: bool) -> None:
    checks = report["checks"]

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + (f" -- {str(detail)[:200]}" if detail and not ok else ""), flush=True)

    print("v027 real nudenet: initialization failure (model file absent)", flush=True)
    ext_dir = prepare_copy(root, "broken", remove_model=True)
    browser_root = os.path.join(root, "broken", "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bct.new_browser_direct(browser_root, ext_dir, headless)
    try:
        await browser.connect()
        ext_id, _worker, worker_session = await browser.find_extension(EXTENSION_NAME)
        await bst.wait_rule_state(browser, worker_session, "redirect")
        await bct.set_settings(
            browser,
            worker_session,
            {"enabled": True, "blockAdult": True, "sensitivity": "medium", "mode": "blur", "revealSuggestive": True, "shorts": False, "allowList": []},
        )
        probe_target, probe = await open_probe(browser, ext_id)
        try:
            failed = await browser.evaluate(
                f"chrome.runtime.sendMessage({json.dumps({'type': 'classifyData', 'dataUrl': data_url(0)})})",
                probe,
            )
            report["init_failure"] = failed
            check("missing model initialization returns an error, never safe", bool(isinstance(failed, dict) and failed.get("verdict") is None and failed.get("error")), json.dumps(failed)[:300])
            status = await browser.evaluate("chrome.runtime.sendMessage({ type: 'engineStatus' })", probe)
            report["init_failure_status"] = status
            check("status reports unavailable after failed initialization", bool(status and status.get("ready") is False and status.get("unavailable")), json.dumps(status)[:300])
            check("failed initialization does not claim safe or model-free", bool(status and status.get("provider") == "nudenet-320n" and status.get("modelFree") is False), json.dumps(status)[:300])
        finally:
            try:
                await browser.send("Target.closeTarget", {"targetId": probe_target})
            except Exception:  # noqa: BLE001
                pass
    finally:
        await close_browser(browser)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--out-dir", default="")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    report = {"extension_name": EXTENSION_NAME, "tests": "v027_browser_real_nudenet_pipeline", "checks": []}
    root = args.out_dir or tempfile.mkdtemp(prefix="pornguard-v027-real-nudenet-")
    try:
        asyncio.run(run_main_phase(report, root, not args.headful))
        asyncio.run(run_broken_phase(report, root, not args.headful))
    finally:
        failed_early = [c["name"] for c in report["checks"] if not c["ok"]]
        report["passed"] = len(report["checks"]) - len(failed_early)
        report["failed"] = len(failed_early)
        out = args.out or os.path.join(BASE, "tools", "browser_real_nudenet_report.json")
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
        print(f"\n{report['passed']} passed, {report['failed']} failed")
        if not args.keep and not args.out_dir:
            shutil.rmtree(root, ignore_errors=True)
    failed = [c["name"] for c in report["checks"] if not c["ok"]]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
