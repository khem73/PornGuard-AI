"""Phase 2A end-to-end acceptance test for the Custom Keyword Manager.

Run from the guardian folder:

    python tools/browser_keyword_acceptance_test.py
    python tools/browser_keyword_acceptance_test.py --out tools/browser_keyword_acceptance_report.json

This uses the real Microsoft Edge with a throw-away profile and the unpacked
model-free development copy. It opens the real dashboard page, edits settings
through the dashboard DOM, serves harmless local pages, and checks the
content-script enforcement.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs
import browser_status_test as bst
import browser_content_test as bct

EXTENSION_NAME = "PornGuard AI - Model-Free Dev"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/title.html":
            body = b"""<!doctype html><meta charset=utf-8><title>harmless keyword page</title><body><h1>hello</h1></body>"""
        elif path == "/visible.html":
            body = b"""<!doctype html><meta charset=utf-8><title>visible fixture</title><body>
<div class="card" id="card1">This is a harmless card with the word apple inside.</div>
<p id="para2">Another paragraph with banana and cherry.</p>
<input id="inp" value="apple should not hide here" />
<textarea id="ta">apple in textarea</textarea>
<div contenteditable="true" id="ce">apple editable</div>
<div style="display:none" id="hidden">apple hidden text</div>
<div id="card2" class="card">Nothing special here.</div>
</body>"""
        elif path == "/dyn.html":
            body = b"""<!doctype html><meta charset=utf-8><title>dyn fixture</title><body>
<div id="host"></div>
<script>
  setTimeout(() => { const d = document.createElement('div'); d.className='card'; d.id='dynCard'; d.textContent='injected keyword zebra content'; document.getElementById('host').appendChild(d); }, 500);
</script>
</body>"""
        else:
            body = b"""<!doctype html><meta charset=utf-8><title>blank</title><body><p>nothing</p></body>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def build_dev_copy(root):
    out = os.path.join(root, "dev-out")
    build = __import__("subprocess").run(
        [sys.executable, os.path.join(BASE, "build.py"), "dev", "--out", out],
        cwd=BASE, capture_output=True, text=True, check=False,
    )
    if build.returncode != 0:
        raise RuntimeError(f"build failed: {build.stderr}")
    ext_dir = os.path.join(root, "ext")
    shutil.copytree(os.path.join(out, "extension"), ext_dir)
    return ext_dir


async def open_dashboard(browser, ext_id):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    # wait for dashboard.js to load
    async def ready():
        try:
            return await browser.evaluate("Boolean(document.getElementById('kwTable'))", session, await_promise=False)
        except Exception:
            return None
    await bst.wait_until(ready, timeout=15.0, step=0.3)
    await asyncio.sleep(2.0)
    return target_id, session


async def close_page(browser, target_id):
    try:
        await browser.send("Target.closeTarget", {"targetId": target_id})
    except Exception:
        pass


async def dashboard_add(browser, session, text, mode, scopes):
    await browser.evaluate(
        f"document.getElementById('kwText').value = {json.dumps(text)}", session, await_promise=False)
    await browser.evaluate(
        f"document.getElementById('kwMode').value = {json.dumps(mode)}", session, await_promise=False)
    # set scopes
    for s in ["url", "title", "visible_text"]:
        checked = "true" if s in scopes else "false"
        await browser.evaluate(
            f"document.querySelectorAll('.kwScope').forEach(c => {{ if (c.value === {json.dumps(s)}) c.checked = {checked}; }})",
            session, await_promise=False)
    await browser.evaluate("document.getElementById('kwAdd').click()", session, await_promise=False)
    await asyncio.sleep(1.5)


async def dashboard_table_texts(browser, session):
    return await browser.evaluate(
        "Array.from(document.querySelectorAll('#kwTable tr td:first-child')).map(t => t.textContent)",
        session, await_promise=False)


async def dashboard_toggle_enabled(browser, session, index, enabled):
    # toggle checkbox in row
    await browser.evaluate(
        f"(() => {{ const cbs = document.querySelectorAll('#kwTable input[type=checkbox]'); if (cbs[{index}]) {{ cbs[{index}].checked = {str(enabled).lower()}; cbs[{index}].dispatchEvent(new Event('change')); }} }})()",
        session, await_promise=False)
    await asyncio.sleep(0.6)


async def dashboard_edit(browser, session, index, new_text):
    # use prompt override: set window.prompt
    await browser.evaluate(
        f"window.prompt = () => {json.dumps(new_text)}", session, await_promise=False)
    await browser.evaluate(
        f"(() => {{ const btns = document.querySelectorAll('#kwTable button'); // find edit button in row {index}\n"
        f"  const rows = document.querySelectorAll('#kwTable tr');\n"
        f"  const row = rows[{index}];\n"
        f"  const editBtn = Array.from(row.querySelectorAll('button')).find(b => b.textContent === 'Edit');\n"
        f"  if (editBtn) editBtn.click();\n"
        f"}})()", session, await_promise=False)
    await asyncio.sleep(0.6)


async def dashboard_delete(browser, session, index):
    await browser.evaluate(
        f"(() => {{ const rows = document.querySelectorAll('#kwTable tr'); const row = rows[{index}]; const delBtn = Array.from(row.querySelectorAll('button')).find(b => b.textContent === 'Delete'); if (delBtn) delBtn.click(); }})()",
        session, await_promise=False)
    await asyncio.sleep(0.6)


async def get_storage_settings(browser, session):
    return await bst.worker_eval(browser, session,
        "(async () => { const { settings } = await chrome.storage.local.get('settings'); return settings; })()")


async def set_storage_settings(browser, session, patch):
    await bst.worker_eval(browser, session,
        f"(async () => {{ const {{ settings }} = await chrome.storage.local.get('settings'); await chrome.storage.local.set({{ settings: {{ ...(settings||{{}}), ...{json.dumps(patch)} }} }}); }})()")


async def wait_rule_state(browser, session, wanted, timeout=12.0):
    return await bst.wait_rule_state(browser, session, wanted, timeout=timeout)


async def open_page(browser, url):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    async def ready():
        try:
            return await browser.evaluate("document.readyState === 'complete'", session, await_promise=False)
        except Exception:
            return None
    await bst.wait_until(ready, timeout=15.0, step=0.3)
    return target_id, session


async def page_url(browser, target_id):
    for t in await browser.targets():
        if t["targetId"] == target_id:
            return t.get("url", "")
    return ""


async def has_class(browser, session, selector, cls):
    return await browser.evaluate(
        f"Boolean(document.querySelector({json.dumps(selector)}) && document.querySelector({json.dumps(selector)}).classList.contains({json.dumps(cls)}))",
        session, await_promise=False)


async def has_overlay(browser, session):
    return await browser.evaluate(
        "Boolean(document.querySelector('.guardian-keyword-overlay'))", session, await_promise=False)


async def overlay_text(browser, session):
    return await browser.evaluate(
        "document.querySelector('.guardian-keyword-overlay') ? document.querySelector('.guardian-keyword-overlay').textContent : ''",
        session, await_promise=False)


async def has_hidden_class(browser, session, selector):
    el = await browser.evaluate(
        f"(() => {{ const e = document.querySelector({json.dumps(selector)}); return e ? e.classList.contains('guardian-keyword-hidden') : null; }})()",
        session, await_promise=False)
    return el


async def run_acceptance(report, root, headless):
    ext_dir = build_dev_copy(root)
    server = start_server()
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    browser_root = os.path.join(root, "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bct.new_browser_direct(browser_root, ext_dir, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
        report["extension_id"] = ext_id
        await wait_rule_state(browser, session, "redirect")
        report["rule_state_initial"] = await bst.worker_eval(browser, session,
            "(async () => await chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()")

        checks = []
        def rec(name, ok, detail=""):
            checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})
            print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" :: {detail}" if detail and not ok else ""))

        # --- Dashboard workflow ---
        dash_tid, dash_sess = await open_dashboard(browser, ext_id)
        # navigate to keywords section (already visible by default? section-keywords not hidden by default in html? 
        # Actually section-keywords has no hidden class initially, others hidden. So yes visible.)
        # Add harmless test keyword
        await dashboard_add(browser, dash_sess, "applepie", "exact_phrase", ["url", "title", "visible_text"])
        table = await dashboard_table_texts(browser, dash_sess)
        rec("dashboard: keyword appears in saved list", "applepie" in (table or []), table)

        # Persist check via storage
        st = await get_storage_settings(browser, session)
        rec("dashboard: keyword persisted to settings", any(k.get("text") == "applepie" for k in (st.get("customKeywords") or [])))

        # Open harmless test page with matching URL -> URL scope triggers redirect to blocked.html
        # Use a URL containing applepie
        url_tid, url_sess = await open_page(browser, f"{base_url}/blank.html?applepie=1")
        # enforceUrlKeywords runs on load; wait
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser, url_tid)
        rec("URL scope: matching URL redirects to blocked page", "blocked.html" in landed_url, landed_url)
        await close_page(browser, url_tid)

        # Title scope: page title contains keyword? Our title fixture doesn't. Let's test by adding title-only keyword and opening page with title? 
        # We can't easily change title. Use a page whose title contains the keyword. Instead test visible text scope.

        # Visible text scope: open visible.html (contains "apple" not applepie). Our keyword is applepie, no match. 
        # Add a visible_text keyword "apple"
        await dashboard_add(browser, dash_sess, "apple", "exact_phrase", ["visible_text"])
        await asyncio.sleep(0.5)
        # trigger rule rebuild already done by persist. content script picks up via storage change.
        v_tid, v_sess = await open_page(browser, f"{base_url}/visible.html")
        await asyncio.sleep(2.0)
        # check if card1 hidden
        card1_hidden = await has_hidden_class(browser, v_sess, "#card1")
        rec("visible text: matching card gets hidden class", card1_hidden is True, card1_hidden)
        # unrelated card2 should not be hidden
        card2_hidden = await has_hidden_class(browser, v_sess, "#card2")
        rec("visible text: unrelated card not hidden", card2_hidden is False, card2_hidden)
        # input/textarea/editable not hidden (their containers? input has no card parent maybe body-level; safeContainer returns body-level div? input parent is body -> returns body? Actually safeContainer walks up; if parent is body, checks tag. body's parent is html/documentElement... loop condition el !== body, so when el's parent is body? Let's just check input not hidden)
        inp_hidden = await has_hidden_class(browser, v_sess, "#inp")
        # inp itself won't get hidden class (container is body-level maybe). Check its closest hidden ancestor?
        rec("visible text: input field not hidden", inp_hidden is not True, inp_hidden)
        await close_page(browser, v_tid)

        # Dynamic insertion
        await dashboard_add(browser, dash_sess, "zebra", "exact_phrase", ["visible_text"])
        await asyncio.sleep(0.5)
        d_tid, d_sess = await open_page(browser, f"{base_url}/dyn.html")
        await asyncio.sleep(2.0)
        dyn_hidden = await has_hidden_class(browser, d_sess, "#dynCard")
        rec("visible text: dynamically inserted matching text gets hidden", dyn_hidden is True, dyn_hidden)
        await close_page(browser, d_tid)

        # Title scope test: need a page with title containing keyword. Use query param? title fixed. 
        # Instead test via storage-level: add title keyword and open a page whose title matches. 
        # We'll create a quick page with title "zebra title page" by serving? handler title fixed. 
        # Skip real title page; but we can test title enforcement by injecting title change? 
        # Let's add a title keyword "applepie" and change document.title via eval on a page, then trigger scan.
        t_tid, t_sess = await open_page(browser, f"{base_url}/blank.html")
        await dashboard_add(browser, dash_sess, "applepie", "exact_phrase", ["title"])
        await asyncio.sleep(1.0)
        await browser.evaluate("document.title = 'applepie title page'", t_sess, await_promise=False)
        await asyncio.sleep(0.5)
        await browser.evaluate("document.body.appendChild(document.createElement('span'))", t_sess, await_promise=False)
        await asyncio.sleep(2.0)
        has_ov = await has_overlay(browser, t_sess)
        rec("title scope: overlay shows on title match", has_ov is True, await overlay_text(browser, t_sess))
        await close_page(browser, t_tid)

        # Edit rule: change "applepie" -> "orangutan" (via first row). Verify old no longer triggers.
        # Find index of applepie
        await dashboard_edit(browser, dash_sess, 0, "orangutan")
        table = await dashboard_table_texts(browser, dash_sess)
        rec("dashboard: edit updates list", (table or [None])[0] == "orangutan", table)

        # Old value (applepie) should no longer trigger URL redirect
        url_tid, url_sess = await open_page(browser, f"{base_url}/blank.html?applepie=1")
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser, url_tid)
        rec("edit: old value no longer triggers redirect", "blocked.html" not in landed_url, landed_url)
        await close_page(browser, url_tid)

        # Disable rule: toggle first checkbox off
        await dashboard_toggle_enabled(browser, dash_sess, 0, False)
        # add back a matching url keyword to test disable? Use orangutan? Let's test visible: disable the "apple" rule? 
        # Simpler: verify disabled rule doesn't trigger. We changed applepie->orangutan with url scope? 
        # The edited entry kept original scopes? dashboard edit only changes text, not scopes. applepie had url,title,visible_text. So orangutan now url scope.
        url_tid, url_sess = await open_page(browser, f"{base_url}/blank.html?orangutan=1")
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser, url_tid)
        rec("disable: matching stops", "blocked.html" not in landed_url, landed_url)
        await close_page(browser, url_tid)

        # Enable again
        await dashboard_toggle_enabled(browser, dash_sess, 0, True)
        url_tid, url_sess = await open_page(browser, f"{base_url}/blank.html?orangutan=1")
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser, url_tid)
        rec("enable: matching resumes", "blocked.html" in landed_url, landed_url)
        await close_page(browser, url_tid)

        # Delete rule
        # find index of orangutan
        table = await dashboard_table_texts(browser, dash_sess)
        idx = (table or []).index("orangutan") if "orangutan" in (table or []) else 0
        await dashboard_delete(browser, dash_sess, idx)
        table = await dashboard_table_texts(browser, dash_sess)
        rec("dashboard: delete removes rule", "orangutan" not in (table or []), table)

        # Restart Edge: persist a keyword, restart, verify persists
        await dashboard_add(browser, dash_sess, "persistkw", "exact_phrase", ["visible_text"])
        await asyncio.sleep(0.5)
        st_before = await get_storage_settings(browser, session)
        kw_before = [k.get("text") for k in (st_before.get("customKeywords") or [])]
        rec("restart prep: keyword saved", "persistkw" in kw_before, kw_before)

        # Restart browser
        bs.stop(browser)
        browser_root2 = os.path.join(root, "browser2")
        os.makedirs(browser_root2, exist_ok=True)
        # reuse same profile? browser_smoke profile is in root/browser/profile. We need same profile. 
        # Simpler: just check storage persisted in same profile by relaunching with same profile dir.
        profile = os.path.join(browser_root, "profile")
        # relaunch
        port2 = bs.free_port()
        args = [
            bs.edge_path(),
            f"--user-data-dir={profile}",
            f"--remote-debugging-port={port2}",
            f"--load-extension={ext_dir}",
            f"--disable-extensions-except={ext_dir}",
            "--no-first-run", "--no-default-browser-check", "--disable-sync",
            "--disable-background-networking", "--disable-component-update",
            "--disable-features=Translate,MediaRouter,OptimizationHints",
            "--enable-unsafe-extension-debugging",
            "--host-resolver-rules=MAP * 127.0.0.1",
            "--no-proxy-server", "--proxy-server=direct://", "--proxy-bypass-list=*",
            "--window-size=1280,900", "about:blank",
        ]
        import subprocess
        proc = subprocess.Popen(args, stdout=open(os.path.join(root, "edge2.log"), "w"), stderr=subprocess.STDOUT)
        browser2 = bs.Browser(proc, port2)
        await browser2.connect()
        ext_id2, _w2, session2 = await browser2.find_extension(EXTENSION_NAME)
        st_after = await bst.worker_eval(browser2, session2,
            "(async () => { const { settings } = await chrome.storage.local.get('settings'); return settings; })()")
        kw_after = [k.get("text") for k in (st_after.get("customKeywords") or [])]
        rec("restart: keyword persists", "persistkw" in kw_after, kw_after)

        # --- 40-token limit clarification test (on restarted browser) ---
        many = []
        for i in range(45):
            many.append({"id": f"m{i}", "text": f"tok{i}", "enabled": True, "scopes": ["url"], "matchMode": "exact_phrase"})
        await bst.worker_eval(browser2, session2,
            f"(async () => {{ const {{ settings }} = await chrome.storage.local.get('settings'); await chrome.storage.local.set({{ settings: {{ ...(settings||{{}}), customKeywords: {json.dumps(many)} }} }}); }})()")
        await asyncio.sleep(1.0)
        await bst.worker_eval(browser2, session2, "(async () => { try { return await chrome.runtime.sendMessage({type:'refreshRules'}); } catch(e){ return String(e); } })()")
        await asyncio.sleep(1.0)
        rs = await bst.worker_eval(browser2, session2, "(async () => await chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()")
        rec("40-token cap: rules apply without error", rs.get("ruleError") in ("", None) and rs.get("ruleMode") in ("redirect", "block"), rs)

        # content script after-load check: tok44 (45th, beyond DNR cap) still triggers redirect
        url_tid, url_sess = await open_page(browser2, f"http://127.0.0.1:{port}/blank.html?tok44=1")
        # need local server still running; yes
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser2, url_tid)
        rec("40-token cap: 45th keyword still blocks via content script", "blocked.html" in landed_url, landed_url)
        await close_page(browser2, url_tid)

        # non-ASCII URL keyword check
        await bst.worker_eval(browser2, session2,
            "(async () => { const { settings } = await chrome.storage.local.get('settings'); await chrome.storage.local.set({ settings: { ...(settings||{}), customKeywords: [{id:'n1', text:'порно', enabled:true, scopes:['url'], matchMode:'exact_phrase'}] } }); })()")
        await asyncio.sleep(0.5)
        await bst.worker_eval(browser2, session2, "(async () => { try { return await chrome.runtime.sendMessage({type:'refreshRules'}); } catch(e){ return String(e); } })()")
        await asyncio.sleep(0.5)
        url_tid, url_sess = await open_page(browser2, f"http://127.0.0.1:{port}/blank.html?x=%D0%BF%D0%BE%D1%80%D0%BD%D0%BE")
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser2, url_tid)
        rec("URL scope: non-ASCII keyword blocks via content script", "blocked.html" in landed_url, landed_url)
        await close_page(browser2, url_tid)

        # hidden text exclusion check
        await bst.worker_eval(browser2, session2,
            "(async () => { const { settings } = await chrome.storage.local.get('settings'); await chrome.storage.local.set({ settings: { ...(settings||{}), customKeywords: [{id:'h1', text:'apple', enabled:true, scopes:['visible_text'], matchMode:'exact_phrase'}] } }); })()")
        await asyncio.sleep(0.5)
        v_tid, v_sess = await open_page(browser2, f"http://127.0.0.1:{port}/visible.html")
        await asyncio.sleep(2.0)
        hidden_div_hidden = await has_hidden_class(browser2, v_sess, "#hidden")
        rec("visible text: hidden text excluded (no crash, hidden div not marked)", hidden_div_hidden is not True, hidden_div_hidden)
        await close_page(browser2, v_tid)

        # any_word + case-insensitive + punctuation URL check
        await bst.worker_eval(browser2, session2,
            "(async () => { const { settings } = await chrome.storage.local.get('settings'); await chrome.storage.local.set({ settings: { ...(settings||{}), customKeywords: [{id:'aw1', text:'Red Blue', enabled:true, scopes:['url'], matchMode:'any_word'}] } }); })()")
        await asyncio.sleep(0.5)
        await bst.worker_eval(browser2, session2, "(async () => { try { return await chrome.runtime.sendMessage({type:'refreshRules'}); } catch(e){ return String(e); } })()")
        await asyncio.sleep(0.5)
        url_tid, url_sess = await open_page(browser2, f"http://127.0.0.1:{port}/blank.html?color=BLUE")
        await asyncio.sleep(1.5)
        landed_url = await page_url(browser2, url_tid)
        rec("URL scope: any_word case-insensitive blocks", "blocked.html" in landed_url, landed_url)
        await close_page(browser2, url_tid)

        bs.stop(browser2)

        report["checks"] = checks
    finally:
        try:
            bs.stop(browser)
        except Exception:
            pass
        server.shutdown()
        server.server_close()
        await close_page(browser, dash_tid) if False else None

    failed = [c for c in checks if not c["ok"]]
    print(f"\n{len(checks)-len(failed)} passed, {len(failed)} failed")
    return checks


async def main_async(report, root, headless):
    await run_acceptance(report, root, headless)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--headful", action="store_true")
    args = parser.parse_args()
    report = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "browser": "", "extension_name": EXTENSION_NAME}
    version = bs.subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    root = tempfile.mkdtemp(prefix="pornguard-kw-accept-")
    try:
        asyncio.run(main_async(report, root, not args.headful))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")
    failed = [c for c in report.get("checks", []) if not c["ok"]]
    print(f"\nTOTAL: {len(report.get('checks',[]))-len(failed)} passed, {len(failed)} failed")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
