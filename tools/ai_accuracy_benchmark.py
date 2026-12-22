#!/usr/bin/env python3
"""PornGuard AI labelled accuracy benchmark harness.

This tool measures accuracy ONLY from independently labelled data that the
operator supplies locally. It never invents labels, never downloads sensitive
material, and never reports accuracy without labels.

Modes
-----
  --self-test
      Check the metric maths on tiny synthetic arrays. No model, no accuracy
      claim.

  --validate --manifest M.json
      Check the manifest schema and split separation. The same source_group
      must not occur in more than one split (train / validation / test).

  --run --manifest M.json --zip dist/pornguard-ai-0.14.2-model-backed.zip \
        --browser edge|chrome --out predictions.json
      Run the REAL on-device model from the exact ZIP on every manifest item.
      Images: file bytes -> classifyData. Videos: one frame is drawn in the
      browser from the local file and sent as mediaKind=video_frame. Files are
      served only on 127.0.0.1. Nothing is uploaded.

  --score --predictions P.json [--split test] [--out metrics.json]
      Compute per-category precision, recall, F1, confusion matrix, false
      positive rate on safe, false negative rate on explicit, uncertain
      handling rate, unsupported/failed-input handling, image vs video
      results, and a threshold sweep for calibration.

Manifest schema (version 1): tools/ai_accuracy_benchmark_manifest.schema.json
  {
    "name": "...", "version": 1,
    "items": [
      {"id": "img-001", "path": "images/img-001.jpg", "media": "image",
       "label": "safe|suggestive|explicit|uncertain|unsupported",
       "split": "train|validation|test",
       "source_group": "publisher-or-batch-id",
       "frame_time_s": 1.0,
       "reviewer": "R1", "notes": ""}
    ]
  }

Rules for the operator (see SPRINT32_2 report):
  * Use only legally authorised, licensed data reviewed by qualified adult
    reviewers. Never minors, non-consensual material or unverified sources.
  * Keep train, validation and test separate. Use one source_group per
    publisher or batch so near-duplicates cannot span splits.
  * The label "unsupported" covers corrupt, unsupported or failed inputs.
"""
import argparse
import asyncio
import base64
import hashlib
import http.server
import json
import os
import shutil
import socketserver
import sys
import tempfile
import threading
import time
import urllib.parse
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)

LABELS = ["safe", "suggestive", "explicit", "uncertain", "unsupported"]
MEDIA = ["image", "video"]
SPLITS = ["train", "validation", "test"]
PREDICTIONS = ["safe", "suggestive", "explicit", "uncertain", "error"]
VERTICALS = ["flags_only", "blocked", "not_blocked"]
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256
NOTSOSAFETY_SUGGESTIVE_THRESHOLD = 0.9313977360725403
NOTSOSAFETY_PROFILES = {"block": {"photo": 0.42550554871559143, "drawn": 0.9389947652816772}}
SWEEP_EXPLICIT_THRESHOLDS = [round(0.2 + 0.05 * i, 2) for i in range(15)]
MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".mov": "video/quicktime",
    ".mkv": "video/x-matroska",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------- validate

def validate_manifest(manifest):
    """Return a list of problem strings. An empty list means valid."""
    problems = []
    if not isinstance(manifest, dict):
        return ["manifest must be a JSON object"]
    if manifest.get("version") != 1:
        problems.append("manifest version must be 1")
    items = manifest.get("items")
    if not isinstance(items, list) or not items:
        return problems + ["manifest items must be a non-empty list"]
    seen_ids = {}
    seen_groups = {}
    for i, item in enumerate(items):
        tag = f"item[{i}]"
        if not isinstance(item, dict):
            problems.append(f"{tag} must be an object")
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            problems.append(f"{tag} needs a string id")
        elif item_id in seen_ids:
            problems.append(f"{tag} duplicate id {item_id}")
        else:
            seen_ids[item_id] = i
            tag = f"item {item_id}"
        if item.get("media") not in MEDIA:
            problems.append(f"{tag} media must be one of {MEDIA}")
        if item.get("label") not in LABELS:
            problems.append(f"{tag} label must be one of {LABELS}")
        split = item.get("split")
        if split not in SPLITS:
            problems.append(f"{tag} split must be one of {SPLITS}")
        if not isinstance(item.get("path"), str) or not item.get("path"):
            problems.append(f"{tag} needs a relative path")
        group = item.get("source_group")
        if not isinstance(group, str) or not group:
            problems.append(f"{tag} needs a source_group")
        elif split in SPLITS:
            seen_groups.setdefault(group, set()).add(split)
    for group, splits in seen_groups.items():
        if len(splits) > 1:
            problems.append(f"source_group {group!r} leaks across splits: {sorted(splits)}")
    return problems


# -------------------------------------------------------------------- maths

def ratio(num, den):
    return None if den == 0 else round(num / den, 6)


def compute_metrics(records, split="test"):
    rows = [r for r in records if r.get("split") == split]
    out = {"split": split, "total_items": len(rows), "by_media": {}}

    def block(items):
        cm = {lab: {p: 0 for p in rows_keys()} for lab in LABELS}
        for r in items:
            lab = r.get("label")
            pred = r.get("predicted") or "error"
            if lab not in LABELS:
                continue
            if pred not in PREDICTIONS:
                pred = "error"
            cm[lab][pred] += 1
        per_cat = {}
        for cat in LABELS:
            if cat == "unsupported":
                # Explicitly a failure category: predicted "error" counts as handled.
                tp = cm[cat]["error"]
                fn = sum(cm[cat].values()) - tp
                fp = sum(cm[l]["error"] for l in LABELS if l != cat)
                prec = ratio(tp, tp + fp)
                rec = ratio(tp, tp + fn)
            else:
                tp = cm[cat][cat]
                fn = sum(cm[cat].values()) - tp
                fp = sum(cm[l][cat] for l in LABELS if l != cat)
                prec = ratio(tp, tp + fp)
                rec = ratio(tp, tp + fn)
            f1 = None if prec is None or rec is None or (prec + rec) == 0 else round(2 * prec * rec / (prec + rec), 6)
            per_cat[cat] = {
                "support": sum(cm[cat].values()),
                "precision": prec,
                "recall": rec,
                "f1": f1,
                "true_positive": tp,
                "false_positive": fp,
                "false_negative": fn,
            }
        safe_n = sum(cm["safe"].values())
        safe_fp = cm["safe"]["explicit"] + cm["safe"]["suggestive"]
        explicit_n = sum(cm["explicit"].values())
        explicit_fn = explicit_n - cm["explicit"]["explicit"]
        uncertain_n = sum(cm["uncertain"].values())
        unsupported_n = sum(cm["unsupported"].values())
        return {
            "items": len(items),
            "labels": LABELS,
            "predictions": PREDICTIONS,
            "confusion_matrix": cm,
            "per_category": per_cat,
            "safe_false_positive_rate": ratio(safe_fp, safe_n),
            "explicit_false_negative_rate": ratio(explicit_fn, explicit_n),
            "uncertain_handling_rate": ratio(cm["uncertain"]["uncertain"], uncertain_n),
            "uncertain_prediction_share": ratio(sum(cm[l]["uncertain"] for l in LABELS), len(items)),
            "unsupported_handled_as_error_rate": ratio(cm["unsupported"]["error"], unsupported_n),
            "unsupported_predicted_safe": cm["unsupported"]["safe"],
            "failed_inference": sum(cm[l]["error"] for l in LABELS),
            "auto_exit_triggered_on_error_or_uncertain": (
                cm["unsupported"]["explicit"] + cm["uncertain"]["explicit"]
            ),
        }

    out["all"] = block(rows)
    for media in MEDIA:
        out["by_media"][media] = block([r for r in rows if r.get("media") == media])
    return out


def rows_keys():
    return PREDICTIONS


def threshold_sweep(records, split="test"):
    """Re-decide verdicts from stored scores with a flat explicit threshold.

    Suggestive threshold stays at the current NotSoSafety value. Records
    without numeric scores are skipped. This is an offline approximation for
    calibration only; a changed threshold must be validated live before any
    production change.
    """
    rows = [r for r in records if r.get("split") == split]
    usable = [
        r
        for r in rows
        if isinstance(r.get("explicit_score"), (int, float))
        and isinstance(r.get("suggestive_score"), (int, float))
        and r.get("label") in LABELS
    ]
    sweep = []
    for t in SWEEP_EXPLICIT_THRESHOLDS:
        recs = []
        for r in usable:
            if r["explicit_score"] >= t:
                pred = "explicit"
            elif r["suggestive_score"] >= NOTSOSAFETY_SUGGESTIVE_THRESHOLD:
                pred = "suggestive"
            else:
                pred = "safe"
            recs.append({**r, "predicted": pred})
        m = compute_metrics(recs, split)["all"]
        sweep.append(
            {
                "explicit_threshold": t,
                "suggestive_threshold": NOTSOSAFETY_SUGGESTIVE_THRESHOLD,
                "safe_false_positive_rate": m["safe_false_positive_rate"],
                "explicit_recall": m["per_category"]["explicit"]["recall"],
                "explicit_precision": m["per_category"]["explicit"]["precision"],
                "explicit_f1": m["per_category"]["explicit"]["f1"],
                "suggestive_f1": m["per_category"]["suggestive"]["f1"],
                "items": m["items"],
            }
        )
    return {
        "note": "Offline flat-threshold approximation. Current production profile block uses "
        "photo threshold 0.42550554871559143 and drawn threshold 0.9389947652816772, "
        "selected by photoScore >= 0.5. Do not change production thresholds without a live re-run.",
        "usable_items": len(usable),
        "current_profile_block": NOTSOSAFETY_PROFILES["block"],
        "suggestive_threshold": NOTSOSAFETY_SUGGESTIVE_THRESHOLD,
        "sweep": sweep,
    }


# ----------------------------------------------------------------- self-test

def self_test():
    checks = []

    def ok(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    records = [
        {"id": "1", "media": "image", "label": "explicit", "split": "test", "predicted": "explicit",
         "explicit_score": 0.9, "suggestive_score": 0.1},
        {"id": "2", "media": "image", "label": "explicit", "split": "test", "predicted": "safe",
         "explicit_score": 0.2, "suggestive_score": 0.1},
        {"id": "3", "media": "image", "label": "safe", "split": "test", "predicted": "safe",
         "explicit_score": 0.05, "suggestive_score": 0.1},
        {"id": "4", "media": "image", "label": "safe", "split": "test", "predicted": "suggestive",
         "explicit_score": 0.1, "suggestive_score": 0.95},
        {"id": "5", "media": "video", "label": "uncertain", "split": "test", "predicted": "uncertain",
         "explicit_score": 0.3, "suggestive_score": 0.5},
        {"id": "6", "media": "video", "label": "unsupported", "split": "test", "predicted": "error",
         "explicit_score": None, "suggestive_score": None},
        {"id": "7", "media": "video", "label": "unsupported", "split": "test", "predicted": "safe",
         "explicit_score": 0.0, "suggestive_score": 0.0},
        {"id": "8", "media": "image", "label": "suggestive", "split": "train", "predicted": "safe",
         "explicit_score": 0.1, "suggestive_score": 0.2},
    ]
    m = compute_metrics(records, "test")
    a = m["all"]
    ok("test split count excludes train", a["items"] == 7)
    ok("explicit confusion row", a["confusion_matrix"]["explicit"]["explicit"] == 1 and a["confusion_matrix"]["explicit"]["safe"] == 1)
    ok("explicit recall = 0.5", a["per_category"]["explicit"]["recall"] == 0.5)
    ok("explicit precision = 1.0", a["per_category"]["explicit"]["precision"] == 1.0)
    ok("explicit F1 = 0.666667", a["per_category"]["explicit"]["f1"] == 0.666667)
    ok("safe FPR = 0.5 (one of two safe flagged)", a["safe_false_positive_rate"] == 0.5)
    ok("explicit FNR = 0.5", a["explicit_false_negative_rate"] == 0.5)
    ok("uncertain handling rate = 1.0", a["uncertain_handling_rate"] == 1.0)
    ok("unsupported handled as error = 0.5 and one marked safe", a["unsupported_handled_as_error_rate"] == 0.5 and a["unsupported_predicted_safe"] == 1)
    ok("failed inference count = 1", a["failed_inference"] == 1)
    ok("image and video separated", m["by_media"]["image"]["items"] == 4 and m["by_media"]["video"]["items"] == 3)
    sw = threshold_sweep(records, "test")
    ok("sweep covers 15 thresholds and 6 score-bearing test items (none error or train)", len(sw["sweep"]) == 15 and sw["usable_items"] == 6)
    bad = {"version": 1, "items": [
        {"id": "a", "path": "a.jpg", "media": "image", "label": "safe", "split": "train", "source_group": "g1"},
        {"id": "b", "path": "b.jpg", "media": "image", "label": "explicit", "split": "test", "source_group": "g1"},
        {"id": "c", "path": "c.jpg", "media": "audio", "label": "nope", "split": "holdout"},
    ]}
    problems = validate_manifest(bad)
    ok("validation catches leakage", any("leaks across splits" in p for p in problems))
    ok("validation catches bad media and label", any("media must be" in p for p in problems) and any("label must be" in p for p in problems))
    good = {"version": 1, "items": [
        {"id": "a", "path": "a.jpg", "media": "image", "label": "safe", "split": "train", "source_group": "g1"},
        {"id": "b", "path": "b.jpg", "media": "video", "label": "explicit", "split": "test", "source_group": "g2"},
    ]}
    ok("valid manifest passes", validate_manifest(good) == [])
    failed = [n for n, c in checks if not c]
    print(f"\nSELF-TEST: {len(checks) - len(failed)}/{len(checks)} passed")
    return 0 if not failed else 1


# ------------------------------------------------------------- live runner

FRAME_PAGE = """<!doctype html><meta charset="utf-8"><title>frame</title>
<video id="v" muted playsinline preload="auto" style="max-width:320px"></video>
<canvas id="c" width="320" height="320"></canvas>
<script>
const q = new URLSearchParams(location.search);
const v = document.getElementById('v');
window.__frameState = 'loading';
v.src = q.get('src');
v.addEventListener('error', () => { window.__frameState = 'error'; });
v.addEventListener('loadeddata', () => {
  const d = isFinite(v.duration) && v.duration > 0 ? v.duration : 0;
  let t = parseFloat(q.get('t') || '1');
  if (d > 0) t = Math.min(t, Math.max(0, d / 2));
  try { v.currentTime = t; } catch (e) { window.__frameState = 'error:seek:' + e; }
});
v.addEventListener('seeked', () => {
  try {
    const c = document.getElementById('c');
    const side = Math.min(v.videoWidth || 320, v.videoHeight || 320);
    c.width = side; c.height = side;
    const g = c.getContext('2d');
    g.drawImage(v, 0, 0, side, side);
    window.__frameDataUrl = c.toDataURL('image/jpeg', 0.9);
    window.__frameMeta = {width: v.videoWidth, height: v.videoHeight, time: v.currentTime};
    window.__frameState = 'ready';
  } catch (e) { window.__frameState = 'error:draw:' + e; }
});
setTimeout(() => { if (window.__frameState === 'loading') window.__frameState = 'timeout'; }, 15000);
</script>"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path.startswith("/__frame.html"):
            body = FRAME_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()


def start_server(directory):
    handler = lambda *a, **kw: QuietHandler(*a, directory=directory, **kw)  # noqa: E731
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def js_message(browser, session, msg):
    raw = f"chrome.runtime.sendMessage({json.dumps(msg)}).then(r=>JSON.stringify(r)).catch(e=>JSON.stringify({{error:String(e)}}))"
    return browser.evaluate(raw, session, await_promise=True)


async def run_live(args):
    import browser_smoke as bs

    manifest_path = os.path.abspath(args.manifest)
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    problems = validate_manifest(manifest)
    if problems:
        for p in problems:
            print("MANIFEST PROBLEM:", p)
        return 2
    root_dir = os.path.dirname(manifest_path)
    report = {"manifest": manifest_path, "browser": args.browser, "items": [], "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if not os.path.exists(args.zip):
        print("ZIP not found:", args.zip)
        return 2
    zip_sha = sha256_file(args.zip)
    report["zip_sha256"] = zip_sha
    if args.expected_zip_sha and zip_sha != args.expected_zip_sha:
        print("ZIP SHA mismatch:", zip_sha)
        return 2

    tmp = tempfile.mkdtemp(prefix="pgbench-")
    ext_dir = os.path.join(tmp, "extension")
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(ext_dir)
    model = os.path.join(ext_dir, "models", "notsosafety-nano.onnx")
    report["model_sha256"] = sha256_file(model) if os.path.exists(model) else None
    report["model_size"] = os.path.getsize(model) if os.path.exists(model) else None
    if report["model_sha256"] != EXPECTED_MODEL_SHA or report["model_size"] != EXPECTED_MODEL_SIZE:
        print("Model inside ZIP does not match the expected SHA/size")
        return 2

    httpd, port = start_server(root_dir)
    report["local_server"] = f"http://127.0.0.1:{port}"
    os.makedirs(os.path.join(tmp, "profile"), exist_ok=True)
    bs.set_browser(args.browser)
    browser = bs.new_browser(tmp, ext_dir, True, False)
    try:
        await browser.connect(wait=90)
        ext_id, _target, _worker = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
        tab = created["targetId"]
        session = None
        for _ in range(60):
            await asyncio.sleep(0.5)
            try:
                if session is None:
                    session = await browser.attach(tab)
                if await browser.evaluate("typeof chrome !== 'undefined' && !!chrome.runtime", session, await_promise=False):
                    break
            except Exception:
                session = None
        if session is None:
            print("Extension page did not open")
            return 2
        # Warm up and wait for real engine ready.
        status = None
        for _ in range(30):
            await asyncio.sleep(2)
            try:
                status = json.loads(await js_message(browser, session, {"type": "warmUp"}))
                st = json.loads(await js_message(browser, session, {"type": "engineStatus"}))
                if st.get("ready"):
                    status = st
                    break
            except Exception:
                pass
        report["engine_status"] = status
        print("engine:", json.dumps(status)[:200])
        if not (status and status.get("ready")):
            print("Engine did not become ready")
            return 2

        for item in manifest["items"]:
            rec = {k: item.get(k) for k in ("id", "media", "label", "split", "source_group")}
            path = os.path.join(root_dir, item["path"])
            started = time.time()
            try:
                if not os.path.exists(path):
                    rec.update({"predicted": "error", "error": "file-not-found"})
                elif item["media"] == "image":
                    data = open(path, "rb").read()
                    mime = MIME.get(os.path.splitext(path)[1].lower(), "image/jpeg")
                    data_url = f"data:{mime};base64," + base64.b64encode(data).decode()
                    resp = json.loads(await js_message(browser, session, {"type": "classifyData", "dataUrl": data_url, "mediaKind": "image"}))
                    rec.update(classify_fields(resp))
                else:
                    rel = urllib.parse.quote("/" + os.path.relpath(path, root_dir).replace(os.sep, "/"))
                    url = f"http://127.0.0.1:{port}/__frame.html?src={rel}&t={item.get('frame_time_s', 1)}"
                    gt = await browser.send("Target.createTarget", {"url": "about:blank"})
                    vs = await browser.attach(gt["targetId"])
                    await browser.send("Page.enable", {}, vs)
                    await browser.send("Runtime.enable", {}, vs)
                    await browser.send("Page.navigate", {"url": url}, vs)
                    state = None
                    frame = None
                    for _ in range(80):
                        await asyncio.sleep(0.25)
                        try:
                            state = await browser.evaluate("window.__frameState || ''", vs, await_promise=False)
                            if state == "ready":
                                frame = json.loads(await browser.evaluate("JSON.stringify({dataUrl: window.__frameDataUrl, meta: window.__frameMeta})", vs, await_promise=False))
                                break
                            if state and state != "loading":
                                break
                        except Exception:
                            pass
                    try:
                        await browser.send("Target.closeTarget", {"targetId": gt["targetId"]})
                    except Exception:
                        pass
                    if frame is None or not frame.get("dataUrl"):
                        rec.update({"predicted": "error", "error": f"frame-capture-failed:{state}"})
                    else:
                        rec["frame"] = frame.get("meta")
                        resp = json.loads(await js_message(browser, session, {"type": "classifyData", "dataUrl": frame["dataUrl"], "mediaKind": "video_frame"}))
                        rec.update(classify_fields(resp))
            except Exception as exc:
                rec.update({"predicted": "error", "error": f"runner-exception:{type(exc).__name__}:{exc}"[:200]})
            rec["run_ms"] = int((time.time() - started) * 1000)
            report["items"].append(rec)
            print(f"{rec['id']}: label={rec['label']} predicted={rec['predicted']} error={rec.get('error')}")
    finally:
        try:
            bs.stop(browser)
        except Exception:
            pass
        httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)

    report["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out = args.out or os.path.join(HERE, "ai_accuracy_predictions.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print("Predictions saved:", out)
    print("Run --score --predictions", out, "for metrics.")
    return 0


def classify_fields(resp):
    if not isinstance(resp, dict):
        return {"predicted": "error", "error": "no-response"}
    ev = resp.get("evidence") if isinstance(resp.get("evidence"), dict) else {}
    verdict = resp.get("verdict")
    out = {
        "predicted": verdict if verdict in PREDICTIONS else "error",
        "explicit_score": ev.get("explicitScore", resp.get("explicit_score")),
        "suggestive_score": ev.get("suggestiveScore", resp.get("suggestive_score")),
        "error": resp.get("error"),
        "error_reason": (resp.get("reason") or "")[:120] or None,
        "score": ev.get("score", resp.get("score")),
    }
    if "predicted" in out and out["predicted"] == "error" and out.get("verdict_missing_note") is None:
        out["verdict_missing_note"] = "no valid verdict returned; not counted as safe"
    return out


# ---------------------------------------------------------------- score mode

def run_score(args):
    with open(args.predictions, encoding="utf-8") as fh:
        data = json.load(fh)
    records = data.get("items") if isinstance(data, dict) else data
    if not isinstance(records, list):
        print("predictions file has no items list")
        return 2
    metrics = compute_metrics(records, args.split)
    sweep = threshold_sweep(records, args.split)
    out = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "predictions_file": os.path.abspath(args.predictions),
        "zip_sha256": data.get("zip_sha256") if isinstance(data, dict) else None,
        "model_sha256": data.get("model_sha256") if isinstance(data, dict) else None,
        "browser": data.get("browser") if isinstance(data, dict) else None,
        "accuracy_claim": "measured_on_operator_labelled_data_only",
        "metrics": metrics,
        "threshold_calibration": sweep,
    }
    text = json.dumps(out, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    for name, block in [("all", metrics["all"]), ("image", metrics["by_media"]["image"]), ("video", metrics["by_media"]["video"])]:
        print(f"\n[{name}] items={block['items']} failed_inference={block['failed_inference']} "
              f"safe_FPR={block['safe_false_positive_rate']} explicit_FNR={block['explicit_false_negative_rate']} "
              f"uncertain_handling={block['uncertain_handling_rate']}")
        for cat in LABELS:
            c = block["per_category"][cat]
            print(f"  {cat:12s} support={c['support']:4d} precision={c['precision']} recall={c['recall']} f1={c['f1']}")
    if args.out:
        print("\nMetrics saved:", args.out)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--manifest")
    ap.add_argument("--predictions")
    ap.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.zip"))
    ap.add_argument("--expected-zip-sha", default="")
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--split", default="test", choices=SPLITS)
    ap.add_argument("--out")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.validate:
        if not args.manifest:
            print("--validate needs --manifest")
            return 2
        with open(args.manifest, encoding="utf-8") as fh:
            manifest = json.load(fh)
        problems = validate_manifest(manifest)
        for p in problems:
            print("PROBLEM:", p)
        print("VALID" if not problems else f"INVALID ({len(problems)} problems)")
        return 0 if not problems else 1
    if args.run:
        if not args.manifest:
            print("--run needs --manifest")
            return 2
        return asyncio.run(run_live(args))
    if args.score:
        if not args.predictions:
            print("--score needs --predictions")
            return 2
        return run_score(args)
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
