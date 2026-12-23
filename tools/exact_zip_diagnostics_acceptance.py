#!/usr/bin/env python3
"""Exact-ZIP diagnostics UI and privacy acceptance in Chrome and Edge.

Loads ONLY the extracted exact verified ZIP in a clean temporary browser
profile, sets harmless diagnostic canaries in that temporary profile, then
uses the real settings-page buttons to preview and download the diagnostic
report. It verifies the downloaded JSON equals the preview and that no canary
value appears in either report.

This is a technical acceptance test. It is not an AI accuracy test.

Run:
    python tools/exact_zip_diagnostics_acceptance.py --browser chrome \
        --zip dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip \
        --out evidence/sprint32_3/diagnostics_chrome.json
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb"
EXPECTED_ZIP_SIZE = 27438442
EXPECTED_ZIP_FILES = 90
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256
MODEL_PATH = "models/notsosafety-nano.onnx"
EXTENSION_NAME = "PornGuard AI - Content Blocker"
EXPECTED_EXTENSION_VERSION = "0.14.2"
EXPECTED_MANIFEST_VERSION = 3

# Test-only canary values. They exist only inside the disposable temporary
# browser profile and are never written into the acceptance report.
CANARY_BLOCK = "diagnostics-secret-block.invalid"
CANARY_ALLOW = "diagnostics-secret-allow.invalid"
CANARY_MESSAGE = "DIAGNOSTICS_PRIVATE_MESSAGE_CANARY"
CANARY_URL_SUBSTR = "DIAGNOSTICS_PRIVATE_URL_CANARY"
CANARY_URL = "https://diagnostics-secret-redirect.invalid/" + CANARY_URL_SUBSTR

ALLOWED_TOP_LEVEL_KEYS = {
    "generatedAt",
    "extensionVersion",
    "buildType",
    "runtimeState",
    "protectionEnabled",
    "blockAdult",
    "ruleEngineAvailable",
    "activeRuleCount",
    "customBlockedCount",
    "allowlistedCount",
    "aiAvailable",
    "capabilities",
    "shorts",
    "activity",
    "engineRuntime",
    "featureAvailability",
    "errorCategories",
}

REQUIRED_TOP_LEVEL_KEYS = ALLOWED_TOP_LEVEL_KEYS

FORBIDDEN_KEYS = {
    "url",
    "imageurl",
    "pagetext",
    "pixels",
    "frame",
    "frames",
    "framedata",
    "title",
    "hostname",
    "path",
    "host",
    "email",
    "custommessage",
    "redirecturl",
    "customblock",
    "allowlist",
    "customkeywords",
    "partneremail",
    "browsinghistory",
    "history",
    "keywords",
    "domains",
    "rawtext",
    "mediadata",
    "useremail",
}

CAPABILITY_KEYS = {
    "websiteFiltering",
    "urlKeywordBlocking",
    "pageTextMatching",
    "imageScanning",
    "videoPosterScanning",
    "videoFrameSampling",
}

ACTIVITY_NUMERIC_KEYS = (
    "imagesScanned",
    "imagesFlagged",
    "videoFramesScanned",
    "videoFramesFlagged",
    "failedInference",
    "unavailableCaptures",
    "notScanned",
    "unavailableBuild",
    "queueFailures",
    "timeouts",
)

STATUS_JS = (
    '(async () => { try { const r = await Promise.race(['
    'chrome.runtime.sendMessage({type:"engineStatus"}).catch(e=>({error:String(e)})), '
    'new Promise(res=>setTimeout(()=>res({error:"status-timeout"}), 15000))]); '
    'return JSON.stringify(r === undefined ? {error:"no-response"} : r); } '
    'catch (e) { return JSON.stringify({error:String(e)}); } })()'
)

ERROR_COLLECTOR_JS = """
(() => {
  window.__diagErrors = [];
  try {
    const original = console.error.bind(console);
    console.error = (...args) => {
      try { window.__diagErrors.push(args.map((a) => String(a)).join(" ").slice(0, 300)); } catch (e) {}
      original(...args);
    };
    window.addEventListener("error", (ev) => {
      try { window.__diagErrors.push("error: " + String(ev.message || ev.error || "").slice(0, 300)); } catch (e) {}
    });
    window.addEventListener("unhandledrejection", (ev) => {
      try {
        const r = ev.reason;
        window.__diagErrors.push("unhandledrejection: " + String(r && r.message ? r.message : r).slice(0, 300));
      } catch (e) {}
    });
  } catch (e) {}
})();
"""


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


async def send_msg(browser, session, msg: dict, timeout_ms: int = 60000) -> dict:
    raw = (
        "(async () => { const r = await Promise.race(["
        f"chrome.runtime.sendMessage({json.dumps(msg)}).catch(e => ({{error: String(e)}})), "
        f"new Promise(res => setTimeout(() => res({{error: 'eval-timeout'}}), {timeout_ms}))]); "
        "return JSON.stringify(r === undefined ? {error: 'no-response'} : r); })()"
    )
    out = await browser.evaluate(raw, session, await_promise=True, timeout=timeout_ms / 1000 + 10)
    if isinstance(out, str):
        try:
            return json.loads(out)
        except Exception:
            return {"error": "bad-json", "raw": out[:200]}
    if isinstance(out, dict):
        return out
    return {"error": "bad-type", "raw": str(out)[:200]}


async def wait_js(browser, session, expression: str, timeout: float = 20.0, interval: float = 0.25):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            value = await browser.evaluate(expression, session, await_promise=False, timeout=10.0)
            last = value
            if value:
                return True, value
        except Exception as exc:  # noqa: BLE001
            last = f"{type(exc).__name__}: {exc}"
        await asyncio.sleep(interval)
    return False, last


def collect_keys(value, out=None):
    if out is None:
        out = set()
    if isinstance(value, dict):
        for key, item in value.items():
            out.add(str(key))
            collect_keys(item, out)
    elif isinstance(value, list):
        for item in value:
            collect_keys(item, out)
    return out


async def run(args) -> int:
    started = time.time()
    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out_path = os.path.abspath(args.out)
    out_dir = os.path.dirname(out_path)
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(out_path)[0]
    preview_evidence_path = stem + "_preview.json"
    downloaded_evidence_path = stem + "_downloaded.json"
    browser_log_path = stem + "_browser.log"

    report = {
        "test": "exact_zip_diagnostics_acceptance",
        "purpose": "Diagnostics UI and privacy acceptance on the exact verified ZIP. Not an AI accuracy test.",
        "started_at": started_at,
        "browser": args.browser,
        "browser_version": "",
        "zip": {
            "path": args.zip,
            "expected_sha256": args.expected_zip_sha,
            "expected_size_bytes": EXPECTED_ZIP_SIZE,
            "expected_file_count": EXPECTED_ZIP_FILES,
            "expected_model_sha256": EXPECTED_MODEL_SHA,
            "expected_model_size_bytes": EXPECTED_MODEL_SIZE,
        },
        "checks": [],
        "errors": [],
        "console_errors": [],
        "canary_values_published": False,
        "preview_evidence": os.path.relpath(preview_evidence_path, BASE).replace(os.sep, "/")
        if preview_evidence_path.startswith(BASE)
        else preview_evidence_path,
        "downloaded_evidence": os.path.relpath(downloaded_evidence_path, BASE).replace(os.sep, "/")
        if downloaded_evidence_path.startswith(BASE)
        else downloaded_evidence_path,
    }

    def record(name: str, ok: bool, detail="") -> None:
        text = str(detail)[:300] if detail is not None else ""
        report["checks"].append({"name": name, "ok": bool(ok), "detail": text})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f"  ({text})" if text else ""), flush=True)

    tmp = tempfile.mkdtemp(prefix="pgdiagaccept-")
    browser = None
    preflight_ok = False
    stored_counts = {"customBlockCount": 0, "allowListCount": 0}
    try:
        # ------------------------------------------------------- preflight
        print("[stage] preflight package verification", flush=True)
        zip_path = os.path.abspath(args.zip)
        if not os.path.isfile(zip_path):
            raise RuntimeError(f"ZIP not found: {zip_path}")
        zip_sha = sha256_file(zip_path)
        zip_size = os.path.getsize(zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
        report["zip"].update(
            {
                "sha256": zip_sha,
                "size_bytes": zip_size,
                "file_count": len(names),
                "sha_matches_expected": zip_sha == args.expected_zip_sha,
                "size_matches_expected": zip_size == EXPECTED_ZIP_SIZE,
                "file_count_matches_expected": len(names) == EXPECTED_ZIP_FILES,
            }
        )
        print(
            f"zip sha256={zip_sha} size={zip_size} files={len(names)} "
            f"match={zip_sha == args.expected_zip_sha and zip_size == EXPECTED_ZIP_SIZE and len(names) == EXPECTED_ZIP_FILES}",
            flush=True,
        )
        if (
            zip_sha != args.expected_zip_sha
            or zip_size != EXPECTED_ZIP_SIZE
            or len(names) != EXPECTED_ZIP_FILES
        ):
            raise RuntimeError(
                "ZIP identity mismatch: "
                f"sha={zip_sha} size={zip_size} files={len(names)} "
                f"expected_sha={args.expected_zip_sha} expected_size={EXPECTED_ZIP_SIZE} expected_files={EXPECTED_ZIP_FILES}"
            )

        ext_dir = os.path.join(tmp, "extension")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(ext_dir)
        model_path = os.path.join(ext_dir, MODEL_PATH.replace("/", os.sep))
        if not os.path.isfile(model_path):
            raise RuntimeError(f"model missing from extracted ZIP: {MODEL_PATH}")
        model_sha = sha256_file(model_path)
        model_size = os.path.getsize(model_path)
        model_matches = model_sha == EXPECTED_MODEL_SHA and model_size == EXPECTED_MODEL_SIZE
        report["model"] = {
            "path": MODEL_PATH,
            "sha256": model_sha,
            "size_bytes": model_size,
            "expected_sha256": EXPECTED_MODEL_SHA,
            "expected_size_bytes": EXPECTED_MODEL_SIZE,
            "matches_expected": model_matches,
        }
        print(f"model sha256={model_sha} size={model_size} match={model_matches}", flush=True)
        if not model_matches:
            raise RuntimeError(
                f"model identity mismatch: sha={model_sha} size={model_size} "
                f"expected_sha={EXPECTED_MODEL_SHA} expected_size={EXPECTED_MODEL_SIZE}"
            )

        manifest_path = os.path.join(ext_dir, "manifest.json")
        if not os.path.isfile(manifest_path):
            raise RuntimeError("manifest.json missing from extracted ZIP")
        with open(manifest_path, encoding="utf-8") as fh:
            extracted_manifest = json.load(fh)
        manifest_sha = sha256_file(manifest_path)
        report["manifest"] = {
            "path": "manifest.json",
            "sha256": manifest_sha,
            "name": extracted_manifest.get("name"),
            "version": extracted_manifest.get("version"),
            "manifest_version": extracted_manifest.get("manifest_version"),
            "permissions": extracted_manifest.get("permissions"),
            "expected_name": EXTENSION_NAME,
            "expected_version": EXPECTED_EXTENSION_VERSION,
            "expected_manifest_version": EXPECTED_MANIFEST_VERSION,
        }
        if (
            extracted_manifest.get("name") != EXTENSION_NAME
            or extracted_manifest.get("version") != EXPECTED_EXTENSION_VERSION
            or extracted_manifest.get("manifest_version") != EXPECTED_MANIFEST_VERSION
        ):
            raise RuntimeError(
                "extension manifest identity mismatch: "
                f"name={extracted_manifest.get('name')!r} version={extracted_manifest.get('version')!r} "
                f"manifest_version={extracted_manifest.get('manifest_version')!r}"
            )
        preflight_ok = True
        report["preflight_ok"] = True

        # --------------------------------------------------------- browser
        print("[stage] browser launch and exact-ZIP extension load", flush=True)
        os.makedirs(os.path.join(tmp, "browser"), exist_ok=True)
        bs.set_browser(args.browser)
        exe = bs.browser_path(args.browser)
        version_proc = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False)
        report["browser_version"] = (version_proc.stdout or version_proc.stderr or "").strip()
        print(f"browser: {report['browser_version']}", flush=True)
        browser = bs.new_browser(os.path.join(tmp, "browser"), ext_dir, True, True)
        await browser.connect(wait=60)
        ext_id, options_target, session = await browser.find_extension_by_origin_page(
            EXTENSION_NAME, timeout=60.0
        )
        report["extension_id"] = ext_id
        report["options_page"] = f"chrome-extension://{ext_id}/options.html"
        await browser.send("Page.enable", {}, session, timeout=10.0)
        await browser.send("Runtime.enable", {}, session, timeout=10.0)
        await browser.send("Log.enable", {}, session, timeout=10.0)
        try:
            await browser.send(
                "Page.addScriptToEvaluateOnNewDocument", {"source": ERROR_COLLECTOR_JS}, session, timeout=10.0
            )
        except Exception as exc:  # noqa: BLE001
            record("error collector installed on options page", False, f"{type(exc).__name__}: {exc}")
        await browser.send("Page.navigate", {"url": report["options_page"]}, session, timeout=15.0)
        ready, detail = await wait_js(
            browser,
            session,
            "document.readyState === 'complete' && Boolean(document.getElementById('diagPreview')) "
            "&& Boolean(document.getElementById('diagDownload')) && Boolean(document.getElementById('fEnabled'))",
            timeout=20.0,
        )
        if not ready:
            raise RuntimeError(f"options page did not become ready: {detail}")
        await asyncio.sleep(0.6)

        page_manifest = await browser.evaluate(
            """(() => {
              const m = chrome.runtime.getManifest();
              return {
                id: chrome.runtime.id,
                name: m.name,
                version: m.version,
                manifest_version: m.manifest_version,
                permissions: m.permissions,
              };
            })()""",
            session,
            await_promise=False,
            timeout=10.0,
        )
        report["loaded_manifest"] = page_manifest
        record(
            "extension loaded from extracted exact ZIP in clean temporary profile",
            bool(ext_id) and isinstance(page_manifest, dict) and page_manifest.get("id") == ext_id,
            ext_id,
        )
        record(
            "loaded extension manifest matches extracted ZIP manifest",
            isinstance(page_manifest, dict)
            and page_manifest.get("name") == extracted_manifest.get("name")
            and page_manifest.get("version") == extracted_manifest.get("version")
            and page_manifest.get("manifest_version") == extracted_manifest.get("manifest_version"),
            {
                "loaded": {
                    "name": (page_manifest or {}).get("name"),
                    "version": (page_manifest or {}).get("version"),
                    "manifest_version": (page_manifest or {}).get("manifest_version"),
                }
                if isinstance(page_manifest, dict)
                else None
            },
        )
        report["extension_source"] = "extracted exact verified ZIP (not the repository extension folder); no modifications"

        # ------------------------------------------------- UI structure check
        print("[stage] Advanced tools diagnostics controls", flush=True)
        ui = await browser.evaluate(
            """(() => {
              const details = document.querySelector('details.advanced');
              const summary = details ? details.querySelector('summary') : null;
              const preview = document.getElementById('diagPreview');
              const download = document.getElementById('diagDownload');
              return {
                detailsPresent: Boolean(details),
                summaryText: summary ? summary.textContent.trim() : '',
                summaryHasAdvancedTools: summary ? summary.textContent.includes('Advanced tools') : false,
                previewInsideAdvanced: Boolean(details && details.contains(preview)),
                downloadInsideAdvanced: Boolean(details && details.contains(download)),
                previewText: preview ? preview.textContent.trim() : '',
                downloadText: download ? download.textContent.trim() : '',
                downloadDisabledInitially: download ? Boolean(download.disabled) : null,
              };
            })()""",
            session,
            await_promise=False,
            timeout=10.0,
        )
        report["ui_controls"] = ui
        record("Advanced tools section exists", bool(ui.get("detailsPresent") and ui.get("summaryHasAdvancedTools")), ui.get("summaryText"))
        record(
            "diagnostics preview and download controls sit in Advanced tools",
            bool(ui.get("previewInsideAdvanced") and ui.get("downloadInsideAdvanced")),
        )
        record(
            "diagnostics controls have the expected labels",
            ui.get("previewText") == "Preview diagnostic report"
            and ui.get("downloadText") == "Download diagnostic report",
            f"preview={ui.get('previewText')!r} download={ui.get('downloadText')!r}",
        )
        record("diagnostic download is disabled before preview", ui.get("downloadDisabledInitially") is True)
        await browser.evaluate("(document.querySelector('details.advanced') || {}).open = true; true", session, await_promise=False, timeout=10.0)

        # ---------------------------------------------- canaries in temp profile
        print("[stage] set test canaries in temporary profile only", flush=True)
        set_canaries_js = f"""(async () => {{
          const cur = await chrome.storage.local.get({{ settings: {{}} }});
          const s = Object.assign({{}}, cur.settings || {{}});
          s.customBlock = Array.isArray(s.customBlock) ? s.customBlock.slice() : [];
          s.allowList = Array.isArray(s.allowList) ? s.allowList.slice() : [];
          s.customBlock.push({{ id: 'diag-block-canary-1', hostname: {json.dumps(CANARY_BLOCK)}, enabled: true, includeSubdomains: true, createdAt: Date.now() }});
          s.allowList.push({{ id: 'diag-allow-canary-1', hostname: {json.dumps(CANARY_ALLOW)}, enabled: true, includeSubdomains: true, createdAt: Date.now() }});
          s.customMessage = {json.dumps(CANARY_MESSAGE)};
          s.redirectUrl = {json.dumps(CANARY_URL)};
          await chrome.storage.local.set({{ settings: s }});
          return 'stored';
        }})()"""
        await browser.evaluate(set_canaries_js, session, await_promise=True, timeout=15.0)
        await browser.send("Page.reload", {}, session, timeout=15.0)
        ready, detail = await wait_js(
            browser,
            session,
            "document.readyState === 'complete' && Boolean(document.getElementById('diagPreview')) "
            "&& Boolean(document.getElementById('fEnabled'))",
            timeout=20.0,
        )
        if not ready:
            raise RuntimeError(f"options page did not reload after canary setup: {detail}")
        await asyncio.sleep(0.6)

        stored_check_js = f"""(async () => {{
          const r = await chrome.storage.local.get('settings');
          const s = r.settings || {{}};
          const cb = Array.isArray(s.customBlock) ? s.customBlock : [];
          const al = Array.isArray(s.allowList) ? s.allowList : [];
          return {{
            storedSettingsPresent: Boolean(r.settings),
            customBlockCount: cb.length,
            allowListCount: al.length,
            hasBlockCanary: cb.some((e) => e && e.hostname === {json.dumps(CANARY_BLOCK)}),
            hasAllowCanary: al.some((e) => e && e.hostname === {json.dumps(CANARY_ALLOW)}),
            messageMatches: s.customMessage === {json.dumps(CANARY_MESSAGE)},
            redirectContainsCanary: typeof s.redirectUrl === 'string' && s.redirectUrl.includes({json.dumps(CANARY_URL_SUBSTR)}),
          }};
        }})()"""
        stored = await browser.evaluate(stored_check_js, session, await_promise=True, timeout=10.0)
        stored_counts = {
            "customBlockCount": int(stored.get("customBlockCount", 0)),
            "allowListCount": int(stored.get("allowListCount", 0)),
        }
        report["canaries"] = {
            "stored_in_temporary_profile_only": bool(
                stored.get("hasBlockCanary")
                and stored.get("hasAllowCanary")
                and stored.get("messageMatches")
                and stored.get("redirectContainsCanary")
            ),
            "custom_block_entry_present": bool(stored.get("hasBlockCanary")),
            "allowlist_entry_present": bool(stored.get("hasAllowCanary")),
            "custom_message_present": bool(stored.get("messageMatches")),
            "redirect_url_canary_present": bool(stored.get("redirectContainsCanary")),
            "custom_blocked_count": stored_counts["customBlockCount"],
            "allowlisted_count": stored_counts["allowListCount"],
            "values_published": False,
        }
        record(
            "all four diagnostic canaries stored in temporary profile settings",
            report["canaries"]["stored_in_temporary_profile_only"],
        )

        # Grant privacy consent through the real onboarding UI before warmup.
        onb_created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/onboarding.html"}, timeout=20.0)
        onb_target = onb_created.get("targetId")
        onb_session = await browser.attach(onb_target, timeout=15.0)
        await browser.send("Page.enable", {}, onb_session, timeout=10.0)
        for _ in range(50):
            await asyncio.sleep(0.2)
            try:
                ready = await browser.evaluate("document.readyState === 'complete' && !!document.getElementById('privacyReadCheck')", onb_session, await_promise=False, timeout=5.0)
                if ready:
                    break
            except Exception:
                pass
        await browser.evaluate("const c=document.getElementById('privacyReadCheck'); if(c){c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}));}", onb_session, await_promise=False, timeout=10.0)
        await asyncio.sleep(0.3)
        await browser.evaluate("const b=document.getElementById('enableProtectionBtn'); if(b) b.click();", onb_session, await_promise=False, timeout=10.0)
        await asyncio.sleep(2.0)
        try:
            await browser.send("Target.closeTarget", {"targetId": onb_target}, timeout=10.0)
        except Exception:
            pass

        # ------------------------------------------------ engine readiness
        print("[stage] warm up packaged engine before preview", flush=True)
        warm_started = time.time()
        warmup_response = await send_msg(browser, session, {"type": "warmUp"}, timeout_ms=60000)
        engine_status = None
        deadline = time.time() + 60.0
        attempts = 0
        while time.time() < deadline:
            attempts += 1
            raw = await browser.evaluate(STATUS_JS, session, await_promise=True, timeout=20.0)
            try:
                engine_status = json.loads(raw) if isinstance(raw, str) else raw
            except Exception:
                engine_status = None
            if isinstance(engine_status, dict) and engine_status.get("ready") is True:
                break
            await asyncio.sleep(0.5)
        report["warmup"] = {
            "response": warmup_response,
            "elapsed_ms": round((time.time() - warm_started) * 1000),
            "ready_poll_attempts": attempts,
            "engine_ready": bool(isinstance(engine_status, dict) and engine_status.get("ready") is True),
            "provider": (engine_status or {}).get("provider"),
            "model_version": (engine_status or {}).get("modelVersion"),
            "model_sha256": (engine_status or {}).get("modelSha256"),
            "execution_provider": (engine_status or {}).get("executionProvider"),
            "initialization": ((engine_status or {}).get("runtime") or {}).get("initialization"),
        }
        init_info = ((engine_status or {}).get("runtime") or {}).get("initialization") or {}
        record(
            "packaged AI engine initializes successfully with pinned model identity",
            isinstance(engine_status, dict)
            and engine_status.get("ready") is True
            and init_info.get("outcome") == "success"
            and engine_status.get("modelSha256") == EXPECTED_MODEL_SHA,
            f"ready={engine_status.get('ready') if isinstance(engine_status, dict) else None} "
            f"init={init_info.get('outcome')} ms={init_info.get('ms')}",
        )

        # Wait briefly for the rule mode to settle so status fields are populated.
        for _ in range(40):
            rule_state = await browser.evaluate(
                "chrome.storage.local.get({ruleMode:'', ruleError:'', activity:null}).then((r) => JSON.stringify({ruleMode:r.ruleMode||'', ruleError:r.ruleError||''}))",
                session,
                await_promise=True,
                timeout=10.0,
            )
            try:
                rule_parsed = json.loads(rule_state) if isinstance(rule_state, str) else rule_state
            except Exception:
                rule_parsed = {}
            if isinstance(rule_parsed, dict) and rule_parsed.get("ruleMode") in ("redirect", "block"):
                break
            await asyncio.sleep(0.4)
        report["rule_state"] = rule_parsed if isinstance(rule_parsed, dict) else {}
        record(
            "site rule engine reports an active block mode",
            isinstance(report["rule_state"], dict)
            and report["rule_state"].get("ruleMode") in ("redirect", "block")
            and not report["rule_state"].get("ruleError"),
            report["rule_state"],
        )

        # ------------------------------------------------- preview via UI button
        print("[stage] click Preview diagnostic report", flush=True)
        await browser.evaluate(
            "(document.querySelector('details.advanced') || {}).open = true; "
            "(document.getElementById('diagPreview') || {}).click(); true",
            session,
            await_promise=False,
            timeout=10.0,
        )
        preview_text = None
        deadline = time.time() + 25.0
        while time.time() < deadline:
            text = await browser.evaluate(
                "(document.getElementById('diagOut') || {}).textContent || ''",
                session,
                await_promise=False,
                timeout=10.0,
            )
            if isinstance(text, str) and text.strip().startswith("{") and text.strip().endswith("}"):
                preview_text = text
                break
            await asyncio.sleep(0.25)
        record("diagnostic preview generated by the real UI button", preview_text is not None)
        if preview_text is None:
            raise RuntimeError("diagnostic preview did not appear")
        with open(preview_evidence_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(preview_text)
        report["preview"] = {
            "evidence_path": report["preview_evidence"],
            "sha256": hashlib.sha256(preview_text.encode("utf-8")).hexdigest(),
            "bytes": len(preview_text.encode("utf-8")),
        }
        try:
            preview_report = json.loads(preview_text)
            preview_json_ok = isinstance(preview_report, dict)
        except Exception as exc:  # noqa: BLE001
            preview_report = None
            preview_json_ok = False
            record("diagnostic preview parses as JSON", False, f"{type(exc).__name__}: {exc}")
        if preview_json_ok:
            record("diagnostic preview parses as a JSON object", True)
        download_enabled = await browser.evaluate(
            "Boolean(document.getElementById('diagDownload') && !document.getElementById('diagDownload').disabled)",
            session,
            await_promise=False,
            timeout=10.0,
        )
        record("diagnostic download button is enabled after preview", download_enabled is True)

        # ------------------------------------------------ download via UI button
        print("[stage] click Download diagnostic report", flush=True)
        download_dir = os.path.join(tmp, "downloads")
        os.makedirs(download_dir, exist_ok=True)
        for method, params, use_session in (
            ("Browser.setDownloadBehavior", {"behavior": "allow", "downloadPath": download_dir, "eventsEnabled": False}, False),
            ("Page.setDownloadBehavior", {"behavior": "allow", "downloadPath": download_dir}, True),
        ):
            try:
                await browser.send(method, params, session=session if use_session else None, timeout=10.0)
            except Exception:
                pass
        await browser.evaluate(
            "(document.getElementById('diagDownload') || {}).click(); true",
            session,
            await_promise=False,
            timeout=10.0,
        )
        downloaded_path = None
        downloaded_text = None
        deadline = time.time() + 25.0
        while time.time() < deadline:
            for name in os.listdir(download_dir):
                if name.endswith(".crdownload") or (name.startswith(".") and not name.endswith(".json")):
                    continue
                if not name.endswith(".json"):
                    continue
                candidate = os.path.join(download_dir, name)
                try:
                    if not os.path.isfile(candidate) or os.path.getsize(candidate) <= 0:
                        continue
                    text = open(candidate, encoding="utf-8").read()
                    parsed = json.loads(text)
                    if isinstance(parsed, dict):
                        downloaded_path = candidate
                        downloaded_text = text
                        break
                except Exception:
                    continue
            if downloaded_text is not None:
                break
            await asyncio.sleep(0.25)
        record(
            "diagnostic report downloaded by the real Download button",
            downloaded_text is not None,
            os.path.basename(downloaded_path) if downloaded_path else "no JSON download found",
        )
        if downloaded_text is None:
            raise RuntimeError("diagnostic report download did not complete")

        with open(downloaded_evidence_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(downloaded_text)
        downloaded_report = json.loads(downloaded_text)
        report["downloaded"] = {
            "evidence_path": report["downloaded_evidence"],
            "filename": os.path.basename(downloaded_path),
            "sha256": hashlib.sha256(downloaded_text.encode("utf-8")).hexdigest(),
            "bytes": len(downloaded_text.encode("utf-8")),
        }
        record("downloaded diagnostic report parses as a JSON object", isinstance(downloaded_report, dict))
        record(
            "downloaded JSON matches preview JSON",
            preview_report is not None and downloaded_report == preview_report,
            "parsed object equality",
        )
        record(
            "downloaded JSON text matches preview text",
            preview_text.strip() == downloaded_text.strip(),
            f"preview_bytes={len(preview_text.encode('utf-8'))} downloaded_bytes={len(downloaded_text.encode('utf-8'))}",
        )

        # ------------------------------------------------ schema and privacy checks
        print("[stage] report schema and privacy validation", flush=True)

        def validate_report(label: str, obj, serialized: str) -> None:
            if not isinstance(obj, dict):
                record(f"{label}: report is a JSON object", False)
                return
            record(f"{label}: report is a JSON object", True)
            keys = set(obj.keys())
            missing = sorted(REQUIRED_TOP_LEVEL_KEYS - keys)
            extra = sorted(keys - ALLOWED_TOP_LEVEL_KEYS)
            record(f"{label}: report contains all intended top-level fields", not missing, f"missing={missing}")
            record(f"{label}: report has no unexpected top-level fields", not extra, f"extra={extra}")
            record(f"{label}: extension version is reported", obj.get("extensionVersion") == EXPECTED_EXTENSION_VERSION, obj.get("extensionVersion"))
            record(f"{label}: build type is model-backed", obj.get("buildType") == "model-backed", obj.get("buildType"))
            record(
                f"{label}: runtime state is reported",
                isinstance(obj.get("runtimeState"), str) and len(obj.get("runtimeState", "")) > 0,
                obj.get("runtimeState"),
            )
            record(
                f"{label}: protection and adult blocking are enabled and reported",
                obj.get("protectionEnabled") is True and obj.get("blockAdult") is True,
                f"enabled={obj.get('protectionEnabled')} blockAdult={obj.get('blockAdult')}",
            )
            record(
                f"{label}: rule engine status and rule count are reported",
                isinstance(obj.get("ruleEngineAvailable"), bool)
                and isinstance(obj.get("activeRuleCount"), (int, float))
                and obj.get("activeRuleCount") >= 0,
                f"available={obj.get('ruleEngineAvailable')} count={obj.get('activeRuleCount')}",
            )
            record(
                f"{label}: custom-blocked and allowlisted counts are reported and match stored counts",
                obj.get("customBlockedCount") == stored_counts["customBlockCount"]
                and obj.get("allowlistedCount") == stored_counts["allowListCount"],
                f"customBlockedCount={obj.get('customBlockedCount')} allowlistedCount={obj.get('allowlistedCount')}",
            )
            record(f"{label}: AI availability is reported as a boolean", isinstance(obj.get("aiAvailable"), bool), obj.get("aiAvailable"))
            caps = obj.get("capabilities")
            record(
                f"{label}: AI capability status flags are present and boolean",
                isinstance(caps, dict)
                and set(caps.keys()) == CAPABILITY_KEYS
                and all(isinstance(v, bool) for v in caps.values()),
                f"keys={sorted(caps.keys()) if isinstance(caps, dict) else None}",
            )
            shorts = obj.get("shorts")
            record(
                f"{label}: shorts status fields remain available",
                isinstance(shorts, dict)
                and isinstance(shorts.get("masterEnabled"), bool)
                and isinstance(shorts.get("platforms"), dict)
                and all(isinstance(v, bool) for v in shorts.get("platforms", {}).values()),
            )
            activity = obj.get("activity")
            activity_ok = (
                isinstance(activity, dict)
                and all(isinstance(activity.get(k), (int, float)) and activity.get(k) >= 0 for k in ACTIVITY_NUMERIC_KEYS)
                and isinstance(activity.get("failureCodes"), dict)
                and isinstance(activity.get("accuracy"), str)
                and (activity.get("averageLatencyMs") is None or isinstance(activity.get("averageLatencyMs"), (int, float)))
                and (
                    activity.get("successfulScanRatePercent") is None
                    or isinstance(activity.get("successfulScanRatePercent"), (int, float))
                )
            )
            record(f"{label}: aggregate activity counters and failure categories are reported", activity_ok)
            record(
                f"{label}: accuracy is explicitly NOT MEASURED",
                isinstance(activity, dict) and activity.get("accuracy") == "NOT MEASURED",
                activity.get("accuracy") if isinstance(activity, dict) else None,
            )
            runtime = obj.get("engineRuntime")
            runtime_ok = (
                isinstance(runtime, dict)
                and isinstance(runtime.get("executionProvider"), str)
                and len(runtime.get("executionProvider", "")) > 0
                and runtime.get("initializationOutcome") == "success"
                and isinstance(runtime.get("initializationMs"), (int, float))
                and runtime.get("initializationMs") >= 0
                and isinstance(runtime.get("inferenceCompleted"), (int, float))
                and isinstance(runtime.get("inferenceFailed"), (int, float))
                and (runtime.get("averageInferenceMs") is None or isinstance(runtime.get("averageInferenceMs"), (int, float)))
                and (runtime.get("maxInferenceMs") is None or isinstance(runtime.get("maxInferenceMs"), (int, float)))
                and isinstance(runtime.get("timeouts"), (int, float))
                and isinstance(runtime.get("queueFailures"), (int, float))
            )
            record(f"{label}: model initialization and inference performance counters are reported", runtime_ok, runtime)
            record(
                f"{label}: feature availability is reported",
                isinstance(obj.get("featureAvailability"), dict)
                and all(isinstance(v, bool) for v in obj.get("featureAvailability", {}).values()),
            )
            record(
                f"{label}: error categories is a list",
                isinstance(obj.get("errorCategories"), list)
                and all(isinstance(x, str) for x in obj.get("errorCategories", [])),
            )

            all_keys = collect_keys(obj)
            bad_keys = sorted(k for k in all_keys if k.lower() in FORBIDDEN_KEYS)
            record(f"{label}: no sensitive or browsing-data field names present", not bad_keys, f"bad_keys={bad_keys}")
            record(
                f"{label}: no URL-like strings present",
                re.search(r"https?://", serialized) is None,
                "URL scheme found" if re.search(r"https?://", serialized) else "",
            )
            record(
                f"{label}: no email-like strings present",
                re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", serialized) is None,
                "email-like string found" if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", serialized) else "",
            )
            for label_canary, value in (
                ("custom-block domain", CANARY_BLOCK),
                ("allowlisted domain", CANARY_ALLOW),
                ("custom message", CANARY_MESSAGE),
                ("redirect URL canary", CANARY_URL_SUBSTR),
                ("full redirect URL", CANARY_URL),
            ):
                record(
                    f"{label}: {label_canary} canary absent",
                    value not in serialized,
                    "" if value not in serialized else "canary found in report",
                )

        validate_report("preview", preview_report, preview_text)
        validate_report("downloaded", downloaded_report, downloaded_text)

        # ------------------------------------------------- console errors
        page_errors = await browser.evaluate(
            "Array.isArray(window.__diagErrors) ? window.__diagErrors.slice(0, 20) : []",
            session,
            await_promise=False,
            timeout=10.0,
        )
        console_errors = []
        if isinstance(page_errors, list):
            console_errors.extend(str(x)[:200] for x in page_errors)
        for message in browser.console_messages:
            method = message.get("method", "")
            if method == "Runtime.exceptionThrown":
                text = str((message.get("params", {}).get("exceptionDetails") or {}).get("text", "exception"))[:200]
                console_errors.append(text)
            elif method == "Log.entryAdded":
                entry = message.get("params", {}).get("entry", {})
                if entry.get("level") == "error":
                    console_errors.append(str(entry.get("text", ""))[:200])
            elif method == "Runtime.consoleAPICalled":
                if message.get("params", {}).get("type") == "error":
                    args_text = " ".join(
                        str(a.get("value", a.get("description", ""))) for a in message.get("params", {}).get("args", [])
                    )
                    console_errors.append(args_text[:200])
        # Keep only unique non-empty entries.
        seen = set()
        deduped = []
        for item in console_errors:
            if item and item not in seen:
                seen.add(item)
                deduped.append(item)
        report["console_errors"] = deduped
        record("no browser console errors on the diagnostics page", len(deduped) == 0, deduped[:5])

    except Exception as exc:  # noqa: BLE001
        report["errors"].append(f"{type(exc).__name__}: {str(exc)[:500]}")
        print(f"ERROR: {type(exc).__name__}: {exc}", flush=True)
    finally:
        if browser is not None:
            try:
                log_path = getattr(browser, "log_path", None)
                if log_path and os.path.exists(log_path):
                    shutil.copyfile(log_path, browser_log_path)
                    report["browser_log"] = (
                        os.path.relpath(browser_log_path, BASE).replace(os.sep, "/")
                        if browser_log_path.startswith(BASE)
                        else browser_log_path
                    )
            except Exception as exc:  # noqa: BLE001
                report["errors"].append(f"browser log copy failed: {exc}")
            try:
                bs.stop(browser)
            except Exception:
                pass
        if args.keep_temp:
            print(f"temp kept: {tmp}", flush=True)
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    report["preflight_ok"] = preflight_ok
    report["elapsed_s"] = round(time.time() - started, 2)
    passed = sum(1 for c in report["checks"] if c["ok"])
    total = len(report["checks"])
    report["summary"] = {
        "passed": passed,
        "total": total,
        "all_pass": bool(total > 0 and passed == total and not report["errors"] and preflight_ok),
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"summary: {passed}/{total} passed; errors={len(report['errors'])}", flush=True)
    print(f"Report: {os.path.relpath(out_path, BASE).replace(os.sep, '/')}", flush=True)
    return 0 if report["summary"]["all_pass"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Exact-ZIP diagnostics UI and privacy acceptance")
    parser.add_argument(
        "--zip",
        default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip"),
    )
    parser.add_argument("--browser", default="chrome", choices=["chrome", "edge"])
    parser.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    parser.add_argument("--out", default=os.path.join(HERE, "exact_zip_diagnostics_report.json"))
    parser.add_argument("--keep-temp", action="store_true")
    args = parser.parse_args()
    return asyncio.run(run(args))


if __name__ == "__main__":
    sys.exit(main())
