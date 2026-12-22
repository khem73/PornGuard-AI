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


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


async def attach_page(browser, url, ready_js="document.readyState === 'complete'"):
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    tid = created["targetId"]
    session = await browser.attach(tid)
    await browser.send("Page.enable", {}, session)
    await browser.send("Runtime.enable", {}, session)
    await browser.send("Log.enable", {}, session)
    await browser.send("Page.navigate", {"url": url}, session)
    for _ in range(80):
        await asyncio.sleep(0.25)
        try:
            if await browser.evaluate(ready_js, session, await_promise=False):
                break
        except Exception:
            pass
    return tid, session


async def shot(browser, session, path, full=False, clip=None):
    params = {"format": "png", "fromSurface": True}
    if clip is not None:
        params["captureBeyondViewport"] = True
        params["clip"] = clip
    elif full:
        metrics = await browser.send("Page.getLayoutMetrics", {}, session)
        size = metrics.get("cssContentSize") or metrics.get("contentSize")
        params["captureBeyondViewport"] = True
        params["clip"] = {"x": 0, "y": 0, "width": max(1, size["width"]), "height": max(1, size["height"]), "scale": 1}
    data = base64.b64decode((await browser.send("Page.captureScreenshot", params, session))["data"])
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
    report = {"steps": [], "screenshots": {}, "browser": args.browser}

    def step(name, ok, detail=""):
        report["steps"].append({"name": name, "ok": bool(ok), "detail": str(detail)[:500]})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f"  ({str(detail)[:250]})" if detail else ""))

    zip_sha = sha256_file(args.zip)
    step("zip sha256 matches expected", zip_sha == args.expected_zip_sha, zip_sha)
    report["zip_sha256"] = zip_sha
    report["zip_size"] = os.path.getsize(args.zip)
    with zipfile.ZipFile(args.zip) as zf:
        report["zip_file_count"] = len(zf.namelist())

    root = tempfile.mkdtemp(prefix="exactzipproduct-")
    ext_dir = os.path.join(root, "extension")
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(ext_dir)

    bs.set_browser(args.browser)

    # ---------------- exact ZIP as-is: UI, engine status, screenshots ----------------
    os.makedirs(os.path.join(root, "exact"), exist_ok=True)
    browser = bs.new_browser(os.path.join(root, "exact"), ext_dir, True, False)
    for attempt in range(3):
        try:
            await browser.connect(wait=90)
            break
        except Exception as exc:
            print(f"  connect attempt {attempt+1} failed: {exc}")
            try:
                await bs.stop(browser)
            except Exception:
                pass
    ext_id, _target, _worker = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
    step("exact ZIP extension loaded in clean profile", bool(ext_id), ext_id)
    report["browser_version"] = (await browser.send("Browser.getVersion")).get("product", "")

    tid, sess = await attach_page(browser, f"chrome-extension://{ext_id}/options.html",
                                  "document.readyState === 'complete' && Boolean(document.getElementById('fAiSiteExit'))")
    await asyncio.sleep(1.5)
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
    })""", sess, await_promise=False))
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

    # Engine status before initialization must not claim the model is missing.
    status_before = json.loads(await browser.evaluate(
        'chrome.runtime.sendMessage({type:"engineStatus"}).then(r=>JSON.stringify(r||null))', sess, await_promise=True))
    report["engine_status_before"] = status_before
    step("settings engine status is not a missing-model state",
         status_before is not None and status_before.get("modelFree") is False and not status_before.get("unavailable"),
         json.dumps(status_before)[:250] if status_before else "no status")

    # Initialize the engine through the UI button and wait for the ready text.
    await browser.evaluate("document.getElementById('modelWarmBtn').click()", sess, await_promise=False)
    ready = False
    for _ in range(80):
        await asyncio.sleep(0.5)
        txt = await browser.evaluate("(document.getElementById('modelStatus')||{}).textContent||''", sess, await_promise=False)
        if "AI engine ready" in txt:
            ready = True
            break
    status_after = json.loads(await browser.evaluate(
        'chrome.runtime.sendMessage({type:"engineStatus"}).then(r=>JSON.stringify(r||null))', sess, await_promise=True))
    report["engine_status_after"] = status_after
    diagnostics_text = await browser.evaluate("(document.getElementById('modelDiagnostics')||{}).textContent||''", sess, await_promise=False)
    step("packaged AI engine initializes and the settings page reports ready", ready, diagnostics_text[:300])
    step("engine reports pinned model revision and SHA",
         bool(status_after and status_after.get("modelVersion") == "v0.10-preview"
              and status_after.get("modelSha256") == "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"),
         json.dumps({k: status_after.get(k) for k in ("modelVersion", "modelSha256", "ready")}) if status_after else "")
    report["ui_diagnostics_text"] = diagnostics_text

    await browser.evaluate("window.scrollTo(0,0)", sess, await_promise=False)
    await browser.send("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False}, sess)
    await asyncio.sleep(0.5)
    report["screenshots"]["settings_desktop"] = await shot(browser, sess, os.path.join(args.screenshots, f"settings_desktop_{args.browser}.png"), full=True)
    rect = json.loads(await browser.evaluate("""(() => {
      const h = document.getElementById('aiEngineHeading');
      const sec = h.closest('section');
      const r = sec.getBoundingClientRect();
      return JSON.stringify({x: Math.round(r.left + window.scrollX), y: Math.round(r.top + window.scrollY), width: Math.round(r.width), height: Math.round(r.height)});
    })()""", sess, await_promise=False))
    report["screenshots"]["ai_engine"] = await shot(
        browser, sess, os.path.join(args.screenshots, f"ai_engine_{args.browser}.png"),
        clip={"x": max(0, rect["x"] - 8), "y": max(0, rect["y"] - 8), "width": rect["width"] + 16, "height": rect["height"] + 16, "scale": 1})

    await browser.send("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": True}, sess)
    await asyncio.sleep(0.5)
    narrow_overflow = await browser.evaluate("document.documentElement.scrollWidth > window.innerWidth", sess, await_promise=False)
    report["screenshots"]["settings_narrow"] = await shot(browser, sess, os.path.join(args.screenshots, f"settings_narrow_{args.browser}.png"), full=True)
    step("no horizontal overflow on a narrow viewport", narrow_overflow is False, narrow_overflow)
    await browser.send("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False}, sess)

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
    })()""", sess, await_promise=True)
    step("automatic site-exit setting saves explicit_only", saved == "saved", saved)
    await browser.send("Page.reload", {}, sess)
    await asyncio.sleep(2.5)
    reloaded = await browser.evaluate("document.getElementById('fAiSiteExit').value", sess, await_promise=False)
    step("automatic site-exit setting persists after reload", reloaded == "explicit_only", reloaded)
    await browser.evaluate("""(async () => {
      const el = document.getElementById('fAiSiteExit');
      el.value = 'explicit_and_suggestive';
      el.dispatchEvent(new Event('change', {bubbles: true}));
      await new Promise((r) => setTimeout(r, 600));
    })()""", sess, await_promise=True)

    # Console errors on the settings page.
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
    await browser.send("Target.closeTarget", {"targetId": tid})

    # AI block page screenshot
    btid, bsess = await attach_page(browser, f"chrome-extension://{ext_id}/blocked.html?reason=ai-explicit",
                                   "document.readyState === 'complete' && Boolean(document.getElementById('blockTitle'))")
    await asyncio.sleep(1.2)
    await browser.send("Emulation.setDeviceMetricsOverride", {"width": 1000, "height": 760, "deviceScaleFactor": 1, "mobile": False}, bsess)
    await asyncio.sleep(0.4)
    btext = await browser.evaluate("(document.body.innerText || '')", bsess, await_promise=False)
    report["block_page_text"] = btext[:800]
    step("AI block page explains the AI redirect",
         "detected content matching your protection settings" in btext and "Close this tab" in btext, btext[:200])
    report["screenshots"]["block_page"] = await shot(browser, bsess, os.path.join(args.screenshots, f"block_page_{args.browser}.png"), full=True)
    bs.stop(browser)

    # ---------------- test copy with test-only feedback permission: DNR rules ----------------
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
    browser = bs.new_browser(os.path.join(root, "rules"), copy_dir, True, False)
    await browser.connect(wait=90)
    ext_id, _target, worker = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
    await asyncio.sleep(2.0)
    rules = json.loads(await browser.evaluate("""(async () => {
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
    })()""", worker, await_promise=True))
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

    # Allowlist respected in the exact copy (use an extension page as sender context)
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
    asess = await browser.attach(created["targetId"])
    for _ in range(40):
        await asyncio.sleep(0.3)
        try:
            if await browser.evaluate("typeof chrome !== 'undefined' && !!chrome.storage", asess, await_promise=False):
                break
        except Exception:
            pass
    allow = json.loads(await browser.evaluate("""(async () => {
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
    })()""", asess, await_promise=True))
    report["allowlist_match"] = allow
    step("allowlisted website is allowed by a priority-300 allow rule", allow.get("top") is not None, allow)
    bs.stop(browser)

    shutil.rmtree(root, ignore_errors=True)

    passed = sum(1 for s in report["steps"] if s["ok"])
    total = len(report["steps"])
    report["summary"] = {"passed": passed, "total": total, "all_pass": passed == total}
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"\nTOTAL: {passed}/{total} passed")
    print(f"Report: {args.out}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
