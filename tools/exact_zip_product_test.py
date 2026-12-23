"""Exact-ZIP product acceptance test: website rules, settings UI, screenshots.

Loads the exact model-backed ZIP extracted without changes in a clean browser
profile and checks:
  * the packaged adult static ruleset is enabled in the browser;
  * dynamic rules are active and stored rule health is truthful;
  * DNR match results for xhamster root, www, subdomain, clean domain and
    look-alike (uses a COPY of the ZIP with only the test-only
    declarativeNetRequestFeedback permission added);
  * the settings page has no obsolete upload controls or disabled placeholders;
  * automatic site-exit settings save, persist and reload;
  * Blur and Hide options exist; Advanced tools hold diagnostics and backup;
  * no horizontal overflow and no console errors on the settings page;
  * captures settings, AI engine, narrow and block-page screenshots.

Every long-running CDP step has a timeout. Each stage is logged. If a stage
fails or times out, a partial JSON report is written with the last completed
stage, the elapsed time, the exception, and a copy of the browser log.

Run:
    python tools/exact_zip_product_test.py --zip dist/pornguard-ai-0.14.2-model-backed.zip --browser edge
"""
import argparse
import asyncio
import base64
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "e085487686f8296eccc47fe2822510ce495ede7ce843fa389209b748a1c7db6b"
EXTENSION_NAME = "PornGuard AI - Content Blocker"

STATUS_JS = (
    '(async () => { try { const r = await Promise.race(['
    'chrome.runtime.sendMessage({type:"engineStatus"}).catch(e=>({error:String(e)})), '
    'new Promise(res=>setTimeout(()=>res({error:"status-timeout"}), 15000))'
    ']); return JSON.stringify(r||null); } catch (e) { return JSON.stringify({error:String(e)}); } })()'
)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


async def attach_page(browser, url, ready_js="document.readyState === 'complete'", timeout=30.0):
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    tid = created["targetId"]
    session = await browser.attach(tid)
    await browser.send("Page.enable", {}, session)
    await browser.send("Runtime.enable", {}, session)
    await browser.send("Log.enable", {}, session)
    await browser.send("Page.navigate", {"url": url}, session)
    deadline = time.time() + timeout
    ready = False
    last_err = None
    while time.time() < deadline:
        await asyncio.sleep(0.25)
        try:
            if await browser.evaluate(ready_js, session, await_promise=False, timeout=10.0):
                ready = True
                break
        except Exception as exc:
            last_err = exc
    if not ready:
        raise TimeoutError(f"page did not become ready within {timeout:.1f}s: {url} ({last_err})")
    return tid, session


async def shot(browser, session, path, full=False, clip=None):
    params = {"format": "png", "fromSurface": True}
    if clip is not None:
        params["captureBeyondViewport"] = True
        params["clip"] = clip
    elif full:
        metrics = await browser.send("Page.getLayoutMetrics", {}, session, timeout=20.0)
        size = metrics.get("cssContentSize") or metrics.get("contentSize")
        params["captureBeyondViewport"] = True
        params["clip"] = {"x": 0, "y": 0, "width": max(1, size["width"]), "height": max(1, size["height"]), "scale": 1}
    data = base64.b64decode((await browser.send("Page.captureScreenshot", params, session, timeout=30.0))["data"])
    with open(path, "wb") as fh:
        fh.write(data)
    return os.path.relpath(path, BASE).replace(os.sep, "/")


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.zip"))
    ap.add_argument("--out", default=os.path.join(HERE, "exact_zip_product_report.json"))
    ap.add_argument("--screenshots", default=os.path.join(BASE, "evidence", "sprint32_1", "screenshots"))
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    args = ap.parse_args()

    os.makedirs(args.screenshots, exist_ok=True)
    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.out))[0]

    started_all = time.time()
    report = {
        "steps": [],
        "screenshots": {},
        "browser": args.browser,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "partial": False,
        "timeline": [],
        "last_completed_stage": None,
        "failed_stage": None,
    }
    state = {"stage": None, "t0": time.time()}

    def step(name, ok, detail=""):
        report["steps"].append({"name": name, "ok": bool(ok), "detail": str(detail)[:500]})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f"  ({str(detail)[:250]})" if detail else ""), flush=True)

    def begin(name):
        state["stage"] = name
        state["t0"] = time.time()
        report["current_stage"] = name
        print(f"[stage] {name} ...", flush=True)

    def end(detail=""):
        if state["stage"]:
            entry = {"stage": state["stage"], "ok": True, "elapsed_s": round(time.time() - state["t0"], 2)}
            if detail:
                entry["detail"] = str(detail)[:300]
            report["timeline"].append(entry)
            report["last_completed_stage"] = state["stage"]
            print(f"[stage] done {state['stage']} ({entry['elapsed_s']}s)", flush=True)
            state["stage"] = None
            report["current_stage"] = None

    def fail(exc):
        if state["stage"]:
            entry = {
                "stage": state["stage"],
                "ok": False,
                "elapsed_s": round(time.time() - state["t0"], 2),
                "error": f"{type(exc).__name__}: {str(exc)[:400]}",
            }
            report["timeline"].append(entry)
            report["failed_stage"] = state["stage"]
            print(f"[stage] FAILED {state['stage']} ({entry['elapsed_s']}s): {entry['error']}", flush=True)
            state["stage"] = None
            report["current_stage"] = None

    browsers = {}
    report["browser_logs"] = {}

    def preserve_logs():
        for label, b in browsers.items():
            lp = getattr(b, "log_path", None)
            if lp and os.path.exists(lp):
                dst = os.path.join(out_dir, f"{stem}_{label}_browser.log")
                try:
                    shutil.copyfile(lp, dst)
                    report["browser_logs"][label] = os.path.relpath(dst, BASE).replace(os.sep, "/")
                except Exception as exc:  # noqa: BLE001
                    report["browser_logs"][label] = f"copy failed: {exc}"

    def save_report(partial=False, error=None):
        report["partial"] = partial
        report["last_completed_stage"] = report.get("last_completed_stage")
        if error:
            report["error"] = error
        report["elapsed_s"] = round(time.time() - started_all, 2)
        report["browser_logs"] = dict(report["browser_logs"])
        passed = sum(1 for s in report["steps"] if s["ok"])
        total = len(report["steps"])
        report["summary"] = {"passed": passed, "total": total, "all_pass": passed == total and not partial}
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")

    root = tempfile.mkdtemp(prefix="exactzipproduct-")
    ext_dir = os.path.join(root, "extension")
    try:
        begin("zip verify and extract")
        zip_sha = sha256_file(args.zip)
        step("zip sha256 matches expected", zip_sha == args.expected_zip_sha, zip_sha)
        report["zip_sha256"] = zip_sha
        report["zip_size"] = os.path.getsize(args.zip)
        with zipfile.ZipFile(args.zip) as zf:
            report["zip_file_count"] = len(zf.namelist())
            zf.extractall(ext_dir)
        bs.set_browser(args.browser)
        end()

        # ---------------- exact ZIP as-is: UI, engine status, screenshots ----------------
        os.makedirs(os.path.join(root, "exact"), exist_ok=True)
        begin("browser connection (exact ZIP)")
        browser = bs.new_browser(os.path.join(root, "exact"), ext_dir, True, True)
        browsers["exact"] = browser
        await browser.connect(wait=30)
        report["connect_stage_exact"] = browser.connect_stage
        end()

        begin("extension identification (exact ZIP)")
        ext_id, options_target, session = await browser.find_extension_by_origin_page(EXTENSION_NAME, timeout=30.0)
        step("exact ZIP extension loaded in clean profile", bool(ext_id), ext_id)
        report["browser_version"] = (await browser.send("Browser.getVersion", timeout=10.0)).get("product", "")
        end(ext_id)

        begin("options page loading")
        tid = options_target.get("targetId")
        sess = session
        await browser.send("Page.enable", {}, sess, timeout=10.0)
        await browser.send("Runtime.enable", {}, sess, timeout=10.0)
        await browser.send("Log.enable", {}, sess, timeout=10.0)
        ready_js = "document.readyState === 'complete' && Boolean(document.getElementById('fAiSiteExit'))"
        page_ready = False
        page_last_err = None
        page_deadline = time.time() + 30.0
        while time.time() < page_deadline:
            await asyncio.sleep(0.25)
            try:
                if await browser.evaluate(ready_js, sess, await_promise=False, timeout=10.0):
                    page_ready = True
                    break
            except Exception as exc:
                page_last_err = exc
        if not page_ready:
            raise TimeoutError(f"options page did not become ready in 30s: {page_last_err}")
        await asyncio.sleep(1.0)
        end()

        begin("settings UI checks")
        # DOM structure checks
        dom = json.loads(await browser.evaluate("""JSON.stringify({
          uploadControls: ['modelFileInput','modelInstallBtn','modelClearBtn'].filter((id) => document.getElementById(id)),
          modelFreeCopy: /No model is bundled|Model not installed\\./.test(document.body.innerText),
          placeholders: ['Browsing Filter by VPN','Block Guest Mode','Block Phone Emulators','Block all Unsupported Browsers','Block Adding User Profiles','Uninstall Notification','Email Partner Protection'].filter((t) => document.body.innerText.includes(t)),
          siteExitOptions: Array.from(document.querySelectorAll('#fAiSiteExit option')).map((o) => o.value),
          siteExitValue: document.getElementById('fAiSiteExit').value,
          modeOptions: Array.from(document.querySelectorAll('#fMode option')).map((o) => o.value),
          advancedHasDiagnostics: Boolean(document.querySelector('details.advanced #diagPreview') && document.querySelector('details.advanced #diagDownload')),
          advancedHasBackup: Boolean(document.querySelector('details.advanced #backupExport') && document.querySelector('details.advanced #backupApply')),
          stateText: (document.getElementById('stateText') || {}).textContent || '',
          ruleBannerHidden: (document.getElementById('ruleBanner') || {}).hidden !== false,
          overflowDesktop: document.documentElement.scrollWidth > window.innerWidth,
          engineHeading: (document.getElementById('aiEngineHeading') || {}).textContent || '',
        })""", sess, await_promise=False, timeout=20.0))
        report["ui_dom"] = dom
        step("obsolete model upload/install controls are absent", dom["uploadControls"] == [], dom["uploadControls"])
        step("misleading no-model copy is absent", dom["modelFreeCopy"] is False)
        step("disabled desktop/partner placeholders are absent", dom["placeholders"] == [], dom["placeholders"])
        step("automatic site-exit offers off, explicit_only and explicit_and_suggestive",
             sorted(dom["siteExitOptions"]) == ["explicit_and_suggestive", "explicit_only", "off"], dom["siteExitOptions"])
        step("Blur and Hide options still exist", sorted(dom["modeOptions"]) == ["blur", "hide"], dom["modeOptions"])
        step("diagnostics and settings backup sit under Advanced tools",
             dom["advancedHasDiagnostics"] and dom["advancedHasBackup"], dom["advancedHasDiagnostics"])
        step("no horizontal overflow on desktop settings page", dom["overflowDesktop"] is False)
        end()

        begin("engine status before initialization")
        # Ask the background worker through the extension message router, with a
        # JS-side timeout, so a missing or suspended worker cannot hang the run.
        status_before_raw = await browser.evaluate(STATUS_JS, sess, await_promise=True, timeout=25.0)
        status_before = json.loads(status_before_raw) if isinstance(status_before_raw, str) else status_before_raw
        report["engine_status_before"] = status_before
        step("settings engine status is not a missing-model state",
             isinstance(status_before, dict) and not status_before.get("error")
             and status_before.get("modelFree") is False and not status_before.get("unavailable"),
             json.dumps(status_before)[:250] if status_before else "no status")
        end()

        begin("engine warm-up")
        warm_clicked = await browser.evaluate("document.getElementById('modelWarmBtn').click(); true", sess, await_promise=False, timeout=10.0)
        report["warm_button_clicked"] = bool(warm_clicked)
        end()

        begin("engine ready-state polling")
        ready = False
        last_txt = ""
        last_poll_err = None
        deadline = time.time() + 100.0
        attempts = 0
        while time.time() < deadline:
            attempts += 1
            await asyncio.sleep(0.5)
            try:
                last_txt = await browser.evaluate("(document.getElementById('modelStatus')||{}).textContent||''", sess, await_promise=False, timeout=10.0)
                if "AI engine ready" in last_txt:
                    ready = True
                    break
            except Exception as exc:
                last_poll_err = f"{type(exc).__name__}: {str(exc)[:200]}"
        report["ready_poll"] = {"attempts": attempts, "ready": ready, "last_text": last_txt[:300], "last_error": last_poll_err}
        end(f"attempts={attempts}")

        begin("engine status after initialization")
        status_after_raw = await browser.evaluate(STATUS_JS, sess, await_promise=True, timeout=25.0)
        status_after = json.loads(status_after_raw) if isinstance(status_after_raw, str) else status_after_raw
        report["engine_status_after"] = status_after
        diagnostics_text = await browser.evaluate("(document.getElementById('modelDiagnostics')||{}).textContent||''", sess, await_promise=False, timeout=10.0)
        step("packaged AI engine initializes and the settings page reports ready", ready, diagnostics_text[:300])
        step("engine reports pinned model revision and SHA",
             bool(isinstance(status_after, dict) and status_after.get("modelVersion") == "v0.10-preview"
                  and status_after.get("modelSha256") == "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"),
             json.dumps({k: status_after.get(k) for k in ("modelVersion", "modelSha256", "ready")}) if isinstance(status_after, dict) else "")
        report["ui_diagnostics_text"] = diagnostics_text
        end()

        begin("screenshots and layout checks")
        await browser.evaluate("window.scrollTo(0,0)", sess, await_promise=False, timeout=10.0)
        await browser.send("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False}, sess, timeout=10.0)
        await asyncio.sleep(0.5)
        report["screenshots"]["settings_desktop"] = await shot(browser, sess, os.path.join(args.screenshots, f"settings_desktop_{args.browser}.png"), full=True)
        rect = json.loads(await browser.evaluate("""(() => {
          const h = document.getElementById('aiEngineHeading');
          const sec = h.closest('section');
          const r = sec.getBoundingClientRect();
          return JSON.stringify({x: Math.round(r.left + window.scrollX), y: Math.round(r.top + window.scrollY), width: Math.round(r.width), height: Math.round(r.height)});
        })()""", sess, await_promise=False, timeout=10.0))
        report["screenshots"]["ai_engine"] = await shot(
            browser, sess, os.path.join(args.screenshots, f"ai_engine_{args.browser}.png"),
            clip={"x": max(0, rect["x"] - 8), "y": max(0, rect["y"] - 8), "width": rect["width"] + 16, "height": rect["height"] + 16, "scale": 1})

        await browser.send("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": True}, sess, timeout=10.0)
        await asyncio.sleep(0.5)
        narrow_overflow = await browser.evaluate("document.documentElement.scrollWidth > window.innerWidth", sess, await_promise=False, timeout=10.0)
        report["screenshots"]["settings_narrow"] = await shot(browser, sess, os.path.join(args.screenshots, f"settings_narrow_{args.browser}.png"), full=True)
        step("no horizontal overflow on a narrow viewport", narrow_overflow is False, narrow_overflow)
        await browser.send("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False}, sess, timeout=10.0)
        end()

        begin("site-exit setting persistence")
        # Automatic site-exit setting saves, persists and reloads.
        saved = await browser.evaluate("""(async () => {
          const el = document.getElementById('fAiSiteExit');
          el.value = 'explicit_only';
          el.dispatchEvent(new Event('change', {bubbles: true}));
          for (let i = 0; i < 30; i++) {
            await new Promise((r) => setTimeout(r, 100));
            const cur = await chrome.storage.local.get({settings:{}});
            if ((cur.settings || {}).aiSiteExitMode === 'explicit_only') return 'saved';
          }
          return 'not-saved';
        })()""", sess, await_promise=True, timeout=20.0)
        step("automatic site-exit setting saves explicit_only", saved == "saved", saved)
        await browser.send("Page.reload", {}, sess, timeout=10.0)
        reloaded = None
        reload_deadline = time.time() + 6.0
        while time.time() < reload_deadline:
            await asyncio.sleep(0.4)
            try:
                reloaded = await browser.evaluate("document.getElementById('fAiSiteExit').value", sess, await_promise=False, timeout=10.0)
                if reloaded:
                    break
            except Exception:
                pass
        step("automatic site-exit setting persists after reload", reloaded == "explicit_only", reloaded)
        await browser.evaluate("""(async () => {
          const el = document.getElementById('fAiSiteExit');
          el.value = 'explicit_and_suggestive';
          el.dispatchEvent(new Event('change', {bubbles: true}));
          await new Promise((r) => setTimeout(r, 600));
        })()""", sess, await_promise=True, timeout=15.0)
        end()

        begin("console error check")
        errors = []
        for m in browser.console_messages:
            method = m.get("method", "")
            if method == "Runtime.exceptionThrown":
                errors.append(str((m.get("params", {}).get("exceptionDetails") or {}).get("text", "exception"))[:120])
            elif method == "Log.entryAdded":
                entry = m.get("params", {}).get("entry", {})
                if entry.get("level") == "error":
                    errors.append(str(entry.get("text", ""))[:120])
        report["console_errors"] = errors
        step("no console errors on the settings page", len(errors) == 0, errors)
        try:
            await browser.send("Target.closeTarget", {"targetId": tid}, timeout=10.0)
        except Exception:
            pass
        end()

        begin("AI block page check")
        # AI block page screenshot
        btid, bsess = await attach_page(browser, f"chrome-extension://{ext_id}/blocked.html?reason=ai-explicit",
                                       "document.readyState === 'complete' && Boolean(document.getElementById('blockTitle'))",
                                       timeout=30.0)
        await asyncio.sleep(1.2)
        await browser.send("Emulation.setDeviceMetricsOverride", {"width": 1000, "height": 760, "deviceScaleFactor": 1, "mobile": False}, bsess, timeout=10.0)
        await asyncio.sleep(0.4)
        btext = await browser.evaluate("(document.body.innerText || '')", bsess, await_promise=False, timeout=10.0)
        report["block_page_text"] = btext[:800]
        step("AI block page explains the AI redirect",
             "detected content matching your protection settings" in btext and "Close this tab" in btext, btext[:200])
        report["screenshots"]["block_page"] = await shot(browser, bsess, os.path.join(args.screenshots, f"block_page_{args.browser}.png"), full=True)
        end()
        bs.stop(browser)

        # ---------------- test copy with test-only feedback permission: DNR rules ----------------
        begin("browser connection (rules copy)")
        copy_dir = os.path.join(root, "rule-copy")
        shutil.copytree(ext_dir, copy_dir)
        manifest_path = os.path.join(copy_dir, "manifest.json")
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
        if "declarativeNetRequestFeedback" not in manifest["permissions"]:
            manifest["permissions"].append("declarativeNetRequestFeedback")
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(manifest, fh, indent=2)
            fh.write("\n")

        os.makedirs(os.path.join(root, "rules"), exist_ok=True)
        browser2 = bs.new_browser(os.path.join(root, "rules"), copy_dir, True, True)
        browsers["rules"] = browser2
        await browser2.connect(wait=30)
        report["connect_stage_rules"] = browser2.connect_stage
        end()

        begin("extension identification (rules copy)")
        ext_id2, _target2, worker = await browser2.find_extension_by_origin_page(EXTENSION_NAME, timeout=30.0)
        report["rules_copy_extension_id"] = ext_id2
        end(ext_id2)

        begin("DNR checks")
        await asyncio.sleep(1.5)
        rules = json.loads(await browser2.evaluate("""(async () => {
          const dm = chrome.declarativeNetRequest;
          const stored = await chrome.storage.local.get(['ruleMode','ruleError','adultRulesetStatus','ruleCount']);
          const enabledRulesets = await dm.getEnabledRulesets();
          const dyn = await dm.getDynamicRules();
          const urls = ['https://xhamster.com/','https://www.xhamster.com/','https://media.xhamster.com/','https://example.org/','https://xhamster.com.evil.test/','https://pornhub.com/','https://hotmaals.art/','https://www.hotmaals.art/','https://hotmaals.art.evil.test/'];
          const matches = {};
          for (const url of urls) {
            const r = await dm.testMatchOutcome({url, type: 'main_frame'});
            matches[url] = (r.matchedRules || []).map((x) => ({id: x.ruleId, ruleset: x.rulesetId, priority: x.priority || null}));
          }
          return JSON.stringify({stored, enabledRulesets, dynamicRuleCount: dyn.length, matches});
        })()""", worker, await_promise=True, timeout=60.0))
        report["dnr"] = rules
        step("adult static ruleset is enabled in the browser", "adult" in rules.get("enabledRulesets", []), rules.get("enabledRulesets"))
        step("stored adult ruleset health is enabled with no error",
             bool(rules["stored"].get("adultRulesetStatus", {}).get("enabled") is True and not rules["stored"].get("adultRulesetStatus", {}).get("error")),
             rules["stored"].get("adultRulesetStatus"))
        step("dynamic rules are active in redirect mode with no rule error",
             rules["stored"].get("ruleMode") == "redirect" and not rules["stored"].get("ruleError") and rules.get("dynamicRuleCount", 0) > 0,
             {"ruleMode": rules["stored"].get("ruleMode"), "ruleError": rules["stored"].get("ruleError"), "dynamic": rules.get("dynamicRuleCount")})
        m = rules["matches"]
        root_rules = {(x["id"], x["ruleset"]) for x in m["https://xhamster.com/"]}
        step("xhamster.com root matches a block rule", bool(root_rules), m["https://xhamster.com/"])
        step("www.xhamster.com matches the same block rule",
             bool(root_rules & {(x["id"], x["ruleset"]) for x in m["https://www.xhamster.com/"]}), m["https://www.xhamster.com/"])
        step("media.xhamster.com subdomain matches the same block rule",
             bool(root_rules & {(x["id"], x["ruleset"]) for x in m["https://media.xhamster.com/"]}), m["https://media.xhamster.com/"])
        step("clean domain example.org has no match", m["https://example.org/"] == [], m["https://example.org/"])
        step("look-alike xhamster.com.evil.test does not match the adult domain-list rule",
             not (root_rules & {(x["id"], x["ruleset"]) for x in m["https://xhamster.com.evil.test/"]}), m["https://xhamster.com.evil.test/"])
        hot_root = m["https://hotmaals.art/"]
        hot_www = m["https://www.hotmaals.art/"]
        step("hotmaals.art root matches a packaged block rule", bool(hot_root), hot_root)
        step("www.hotmaals.art matches the same packaged block rule",
             bool(hot_root) and bool({(x["id"], x["ruleset"]) for x in hot_root} & {(x["id"], x["ruleset"]) for x in hot_www}),
             {"root": hot_root, "www": hot_www})
        step("look-alike hotmaals.art.evil.test does not match the adult domain-list rule",
             not ({(x["id"], x["ruleset"]) for x in hot_root} & {(x["id"], x["ruleset"]) for x in m["https://hotmaals.art.evil.test/"]}),
             m["https://hotmaals.art.evil.test/"])
        end()

        begin("allowlist check")
        # Verified options-page session from extension identification is used as sender context.
        asess = worker
        allow = json.loads(await browser2.evaluate("""(async () => {
          const cur = await chrome.storage.local.get({settings:{}});
          const next = Object.assign({}, cur.settings || {}, {allowList: [{id:'allow-1', hostname:'allow-check.test', enabled:true, includeSubdomains:true, createdAt: Date.now()}]});
          await chrome.storage.local.set({settings: next});
          await chrome.runtime.sendMessage({type:'refreshRules'}).catch(() => null);
          const dm = chrome.declarativeNetRequest;
          for (let i = 0; i < 40; i++) {
            await new Promise((r) => setTimeout(r, 250));
            const dyn = await dm.getDynamicRules();
            const allowRule = dyn.find((r) => r.priority === 300 && JSON.stringify(r.condition || {}).includes('allow-check.test'));
            if (!allowRule) continue;
            const r = await dm.testMatchOutcome({url:'https://allow-check.test/', type:'main_frame'});
            const top = (r.matchedRules || []).find((x) => x.ruleId === allowRule.id && x.rulesetId === '_dynamic');
            if (top) return JSON.stringify({matched: r.matchedRules || [], top, allowRuleId: allowRule.id});
          }
          return JSON.stringify({matched: [], top: null});
        })()""", asess, await_promise=True, timeout=60.0))
        report["allowlist_match"] = allow
        step("allowlisted website is allowed by a priority-300 allow rule", allow.get("top") is not None, allow)
        end()
        bs.stop(browser2)

        end()
        save_report(partial=False)
    except BaseException as exc:  # noqa: BLE001
        fail(exc)
        preserve_logs()
        error = f"{type(exc).__name__}: {str(exc)[:600]}"
        report["last_completed_stage"] = report.get("last_completed_stage")
        report["failed_stage"] = report.get("failed_stage") or state["stage"]
        print(f"\nERROR at stage {report['failed_stage']!r}: {error}", flush=True)
        save_report(partial=True, error=error)
        print(f"Partial report: {args.out}", flush=True)
        return 1
    finally:
        for b in list(browsers.values()):
            try:
                bs.stop(b)
            except Exception:
                pass
        time.sleep(0.3)
        preserve_logs()
        shutil.rmtree(root, ignore_errors=True)

    passed = sum(1 for s in report["steps"] if s["ok"])
    total = len(report["steps"])
    print(f"\nTOTAL: {passed}/{total} passed")
    print(f"Report: {args.out}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
