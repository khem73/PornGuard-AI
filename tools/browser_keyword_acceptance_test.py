"""Phase 2A end-to-end acceptance test for the Custom Keyword Manager.

Run from the guardian folder:

    python tools/browser_keyword_acceptance_test.py
    python tools/browser_keyword_acceptance_test.py --out tools/browser_keyword_acceptance_report.json

This uses the real Microsoft Edge with a throw-away profile and the unpacked
model-free development copy. It opens the real dashboard page, edits settings
through the dashboard DOM, serves harmless local pages, and checks the
content-script enforcement.

Every step waits for observable state (dashboard DOM, stored settings, dynamic
DNR rules, or the page itself) instead of a fixed delay. The previous version
used fixed 1.5-2.0 s sleeps, which raced rule rebuilds and content-script scans
and gave 18-20/20 across repeated runs.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
import subprocess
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
    build = subprocess.run(
        [sys.executable, os.path.join(BASE, "build.py"), "dev", "--out", out],
        cwd=BASE, capture_output=True, text=True, check=False,
    )
    if build.returncode != 0:
        raise RuntimeError(f"build failed: {build.stderr}")
    ext_dir = os.path.join(root, "ext")
    shutil.copytree(os.path.join(out, "extension"), ext_dir)
    return ext_dir


# --------------------------------------------------------------- waits/helpers

async def wait_true(fn, timeout=10.0, step=0.15):
    return await bst.wait_until(fn, timeout=timeout, step=step)


def launch(profile, ext_dir, headless, log_path, port=None):
    port = port or bs.free_port()
    args = [
        bs.edge_path(),
        f"--user-data-dir={profile}",
        f"--remote-debugging-port={port}",
        "--no-first-run", "--no-default-browser-check", "--disable-sync",
        "--disable-background-networking", "--disable-component-update",
        "--disable-features=Translate,MediaRouter,OptimizationHints",
        "--enable-unsafe-extension-debugging",
        "--host-resolver-rules=MAP * 127.0.0.1",
        "--no-proxy-server", "--proxy-server=direct://", "--proxy-bypass-list=*",
        "--window-size=1280,900", "about:blank",
    ]
    if headless:
        args.insert(1, "--headless=new")
    out = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    return bs.Browser(proc, port, ext_dir=ext_dir)


async def get_settings(browser, session):
    return await bst.worker_eval(
        browser, session,
        "(async () => { const { settings } = await chrome.storage.local.get('settings'); return settings || {}; })()",
    )


async def get_rules(browser, session):
    return await bst.worker_eval(
        browser, session,
        "(async () => await chrome.declarativeNetRequest.getDynamicRules())()",
    )


def rule_has_keyword(rules, token):
    low = token.lower()
    return any(low in (r.get("condition", {}).get("regexFilter", "") or "").lower() for r in rules)


async def wait_stored_keyword(browser, session, text, present=True, timeout=10.0):
    async def check():
        st = await get_settings(browser, session)
        texts = [k.get("text") for k in (st.get("customKeywords") or []) if isinstance(k, dict)]
        return (text in texts) if present else (text not in texts)

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def wait_rule_keyword(browser, session, token, present=True, timeout=10.0):
    async def check():
        rules = await get_rules(browser, session)
        found = rule_has_keyword(rules, token)
        return found if present else (not found)

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def target_url(browser, target_id):
    for t in await browser.targets():
        if t["targetId"] == target_id:
            return t.get("url", "")
    return ""


async def navigate_result(browser, url, expect_blocked, timeout=12.0):
    """Open url and wait for observable end state (blocked page or loaded page)."""
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        await browser.send("Page.enable", {}, session)
        await browser.send("Page.navigate", {"url": url}, session)
        deadline = time.time() + timeout
        last = ""
        while time.time() < deadline:
            u = await target_url(browser, target_id)
            if u:
                last = u
            try:
                st = await browser.evaluate(
                    "({ href: location.href, ready: document.readyState, title: document.title })",
                    session, await_promise=False,
                )
            except Exception:
                st = None
            if st:
                href = st.get("href", "")
                if "blocked.html" in href:
                    last = href
                    if expect_blocked:
                        return last
                    # blocked when it must not be: let caller fail fast
                    return last
                if expect_blocked:
                    pass
                elif st.get("ready") == "complete" and href.startswith("http"):
                    # settle briefly so a late content-script redirect is seen
                    await asyncio.sleep(0.4)
                    final = await target_url(browser, target_id)
                    if "blocked.html" not in final:
                        return href
            await asyncio.sleep(0.1)
        return last
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass


async def open_page(browser, url):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def ready():
        try:
            return await browser.evaluate("document.readyState === 'complete'", session, await_promise=False)
        except Exception:
            return None

    await bst.wait_until(ready, timeout=15.0, step=0.2)
    return target_id, session


async def close_page(browser, target_id):
    try:
        await browser.send("Target.closeTarget", {"targetId": target_id})
    except Exception:
        pass


async def has_class(browser, session, selector, cls):
    return await browser.evaluate(
        f"Boolean(document.querySelector({json.dumps(selector)}) && document.querySelector({json.dumps(selector)}).classList.contains({json.dumps(cls)}))",
        session, await_promise=False,
    )


async def wait_class(browser, session, selector, cls, present=True, timeout=10.0):
    async def check():
        try:
            val = await has_class(browser, session, selector, cls)
            return val if present else (not val)
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def has_overlay(browser, session):
    return await browser.evaluate(
        "Boolean(document.querySelector('.guardian-keyword-overlay'))", session, await_promise=False)


async def overlay_text(browser, session):
    return await browser.evaluate(
        "document.querySelector('.guardian-keyword-overlay') ? document.querySelector('.guardian-keyword-overlay').textContent : ''",
        session, await_promise=False)


# ------------------------------------------------------------- dashboard helpers

async def open_dashboard(browser, ext_id):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def ready():
        try:
            return await browser.evaluate(
                "Boolean(document.getElementById('kwTable') && document.querySelector('#kwTable tr'))",
                session, await_promise=False,
            )
        except Exception:
            return None

    await bst.wait_until(ready, timeout=15.0, step=0.15)
    return target_id, session


async def dashboard_table_texts(browser, session):
    return await browser.evaluate(
        "Array.from(document.querySelectorAll('#kwTable tr td:first-child')).map(t => t.textContent)",
        session, await_promise=False)


async def wait_table_contains(browser, session, texts, timeout=8.0):
    async def check():
        try:
            table = await dashboard_table_texts(browser, session)
            return all(t in (table or []) for t in texts)
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def dashboard_add(browser, session, text, mode, scopes):
    await browser.evaluate(
        f"document.getElementById('kwText').value = {json.dumps(text)}", session, await_promise=False)
    await browser.evaluate(
        f"document.getElementById('kwMode').value = {json.dumps(mode)}", session, await_promise=False)
    for s in ["url", "title", "visible_text"]:
        checked = "true" if s in scopes else "false"
        await browser.evaluate(
            f"(() => {{ document.querySelectorAll('.kwScope').forEach(c => {{ if (c.value === {json.dumps(s)}) c.checked = {checked}; }}); }})()",
            session, await_promise=False)
    await browser.evaluate("document.getElementById('kwAdd').click()", session, await_promise=False)
    stored = await wait_stored_keyword(browser, session, text, True)
    shown = await wait_table_contains(browser, session, [text])
    return bool(stored and shown)


async def dashboard_toggle_enabled(browser, session, index, enabled):
    await browser.evaluate(
        f"(() => {{ const cbs = document.querySelectorAll('#kwTable input[type=checkbox]'); if (cbs[{index}]) {{ cbs[{index}].checked = {str(enabled).lower()}; cbs[{index}].dispatchEvent(new Event('change')); }} }})()",
        session, await_promise=False)

    async def stored():
        st = await get_settings(browser, session)
        kws = st.get("customKeywords") or []
        return bool(index < len(kws) and kws[index].get("enabled") is enabled)

    return await bst.wait_until(stored, timeout=8.0, step=0.15)


async def dashboard_edit(browser, session, index, new_text):
    await browser.evaluate(
        f"(() => {{ window.prompt = () => {json.dumps(new_text)}; }})()", session, await_promise=False)
    await browser.evaluate(
        f"(() => {{ const rows = document.querySelectorAll('#kwTable tr'); const row = rows[{index}];\n"
        f"  if (!row) return; const editBtn = Array.from(row.querySelectorAll('button')).find(b => b.textContent === 'Edit');\n"
        f"  if (editBtn) editBtn.click(); }})()", session, await_promise=False)
    stored = await wait_stored_keyword(browser, session, new_text, True)
    async def table_updated():
        try:
            table = await dashboard_table_texts(browser, session)
            return bool(table and table[index] == new_text)
        except Exception:
            return None
    await bst.wait_until(table_updated, timeout=8.0, step=0.15)
    return bool(stored)


async def dashboard_delete(browser, session, index, old_text):
    await browser.evaluate(
        f"(() => {{ const rows = document.querySelectorAll('#kwTable tr'); const row = rows[{index}];\n"
        f"  if (!row) return; const delBtn = Array.from(row.querySelectorAll('button')).find(b => b.textContent === 'Delete');\n"
        f"  if (delBtn) delBtn.click(); }})()", session, await_promise=False)
    stored = await wait_stored_keyword(browser, session, old_text, False)

    async def table_gone():
        try:
            table = await dashboard_table_texts(browser, session)
            return old_text not in (table or [])
        except Exception:
            return None

    await bst.wait_until(table_gone, timeout=8.0, step=0.15)
    return bool(stored)


async def set_custom_keywords(browser, session, entries):
    await bst.worker_eval(
        browser, session,
        f"(async () => {{ const {{ settings }} = await chrome.storage.local.get('settings'); "
        f"await chrome.storage.local.set({{ settings: {{ ...(settings || {{}}), customKeywords: {json.dumps(entries)} }} }}); }})()",
    )


# ---------------------------------------------------------------------- run

async def run_acceptance(report, root, headless):
    ext_dir = build_dev_copy(root)
    server = start_server()
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    browser_root = os.path.join(root, "browser")
    os.makedirs(browser_root, exist_ok=True)
    profile = os.path.join(browser_root, "profile")
    browser = launch(profile, ext_dir, headless, os.path.join(root, "edge1.log"))
    checks = []

    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" :: {detail}" if detail and not ok else ""))

    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")
        report["rule_state_initial"] = await bst.worker_eval(
            browser, session, "(async () => await chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()")

        # --- Dashboard workflow ---
        dash_tid, dash_sess = await open_dashboard(browser, ext_id)
        added = await dashboard_add(browser, dash_sess, "applepie", "exact_phrase", ["url", "title", "visible_text"])
        table = await dashboard_table_texts(browser, dash_sess)
        rec("dashboard: keyword appears in saved list", added and "applepie" in (table or []), table)

        st = await get_settings(browser, session)
        rec("dashboard: keyword persisted to settings", any(k.get("text") == "applepie" for k in (st.get("customKeywords") or [])))
        rule_ok = await wait_rule_keyword(browser, session, "applepie", True)
        rec("rules: URL keyword DNR rule is applied before navigation", bool(rule_ok))

        # URL scope: matching URL redirects to blocked page
        landed_url = await navigate_result(browser, f"{base_url}/blank.html?applepie=1", expect_blocked=True)
        rec("URL scope: matching URL redirects to blocked page", "blocked.html" in landed_url, landed_url)

        # Visible text scope
        await dashboard_add(browser, dash_sess, "apple", "exact_phrase", ["visible_text"])
        v_tid, v_sess = await open_page(browser, f"{base_url}/visible.html")
        try:
            card1_hidden = await wait_class(browser, v_sess, "#card1", "guardian-keyword-hidden", True)
            rec("visible text: matching card gets hidden class", card1_hidden is True, card1_hidden)
            card2_hidden = await has_class(browser, v_sess, "#card2", "guardian-keyword-hidden")
            rec("visible text: unrelated card not hidden", card2_hidden is False, card2_hidden)
            inp_hidden = await has_class(browser, v_sess, "#inp", "guardian-keyword-hidden")
            rec("visible text: input field not hidden", inp_hidden is not True, inp_hidden)
        finally:
            await close_page(browser, v_tid)

        # Dynamic insertion
        await dashboard_add(browser, dash_sess, "zebra", "exact_phrase", ["visible_text"])
        d_tid, d_sess = await open_page(browser, f"{base_url}/dyn.html")
        try:
            dyn_hidden = await wait_class(browser, d_sess, "#dynCard", "guardian-keyword-hidden", True, timeout=10.0)
            rec("visible text: dynamically inserted matching text gets hidden", dyn_hidden is True, dyn_hidden)
        finally:
            await close_page(browser, d_tid)

        # Title scope
        t_tid, t_sess = await open_page(browser, f"{base_url}/blank.html")
        try:
            await dashboard_add(browser, dash_sess, "applepie", "exact_phrase", ["title"])
            await browser.evaluate("document.title = 'applepie title page'", t_sess, await_promise=False)
            await browser.evaluate("document.body.appendChild(document.createElement('span'))", t_sess, await_promise=False)

            async def overlay_up():
                try:
                    return await has_overlay(browser, t_sess)
                except Exception:
                    return None

            has_ov = await bst.wait_until(overlay_up, timeout=10.0, step=0.15)
            rec("title scope: overlay shows on title match", has_ov is True, await overlay_text(browser, t_sess))
        finally:
            await close_page(browser, t_tid)

        # Edit rule: change first "applepie" -> "orangutan"
        await dashboard_edit(browser, dash_sess, 0, "orangutan")
        table = await dashboard_table_texts(browser, dash_sess)
        rec("dashboard: edit updates list", (table or [None])[0] == "orangutan", table)
        rule_swapped = await wait_rule_keyword(browser, session, "orangutan", True) and await wait_rule_keyword(browser, session, "applepie", False)
        rec("rules: edit replaces the old URL rule with the new one", bool(rule_swapped))

        landed_url = await navigate_result(browser, f"{base_url}/blank.html?applepie=1", expect_blocked=False)
        rec("edit: old value no longer triggers redirect", "blocked.html" not in landed_url, landed_url)

        # Disable rule
        await dashboard_toggle_enabled(browser, dash_sess, 0, False)
        rule_gone = await wait_rule_keyword(browser, session, "orangutan", False)
        landed_url = await navigate_result(browser, f"{base_url}/blank.html?orangutan=1", expect_blocked=False)
        rec("disable: matching stops", rule_gone and "blocked.html" not in landed_url, landed_url)

        # Enable again
        await dashboard_toggle_enabled(browser, dash_sess, 0, True)
        rule_back = await wait_rule_keyword(browser, session, "orangutan", True)
        landed_url = await navigate_result(browser, f"{base_url}/blank.html?orangutan=1", expect_blocked=True)
        rec("enable: matching resumes", rule_back and "blocked.html" in landed_url, landed_url)

        # Delete rule
        table = await dashboard_table_texts(browser, dash_sess)
        idx = (table or []).index("orangutan") if "orangutan" in (table or []) else 0
        await dashboard_delete(browser, dash_sess, idx, "orangutan")
        rule_removed = await wait_rule_keyword(browser, session, "orangutan", False)
        table = await dashboard_table_texts(browser, dash_sess)
        rec("dashboard: delete removes rule", rule_removed and "orangutan" not in (table or []), table)

        # Restart persistence
        await dashboard_add(browser, dash_sess, "persistkw", "exact_phrase", ["visible_text"])
        st_before = await get_settings(browser, session)
        kw_before = [k.get("text") for k in (st_before.get("customKeywords") or [])]
        rec("restart prep: keyword saved", "persistkw" in kw_before, kw_before)
        bs.stop(browser)

        browser2 = launch(profile, ext_dir, not headless, os.path.join(root, "edge2.log"))
        await browser2.connect()
        ext_id2, _w2, session2 = await browser2.find_extension(EXTENSION_NAME)
        await bst.wait_rule_state(browser2, session2, "redirect")
        stored_after = await wait_stored_keyword(browser2, session2, "persistkw", True, timeout=12.0)
        st_after = await get_settings(browser2, session2)
        kw_after = [k.get("text") for k in (st_after.get("customKeywords") or [])]
        rec("restart: keyword persists", bool(stored_after) and "persistkw" in kw_after, kw_after)

        # --- 40-token limit clarification test (on restarted browser) ---
        many = [{"id": f"m{i}", "text": f"tok{i}", "enabled": True, "scopes": ["url"], "matchMode": "exact_phrase"} for i in range(45)]
        before_rules = await get_rules(browser2, session2)
        base90 = sum(1 for r in before_rules if r.get("priority") == 90)
        await set_custom_keywords(browser2, session2, many)

        async def extra_keyword_rules():
            rules = await get_rules(browser2, session2)
            count90 = sum(1 for r in rules if r.get("priority") == 90)
            return count90 >= base90 + 5

        rules_ready = await bst.wait_until(extra_keyword_rules, timeout=12.0, step=0.15)

        async def rule_state_clean():
            s = await bst.worker_eval(browser2, session2, "(async () => await chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()")
            return s if s.get("ruleMode") in ("redirect", "block") and not s.get("ruleError") else None

        rs = await bst.wait_until(rule_state_clean, timeout=10.0, step=0.15)
        rec("40-token cap: rules apply without error", bool(rules_ready) and bool(rs), {"rules_ready": rules_ready, "state": rs})

        landed_url = await navigate_result(browser2, f"http://127.0.0.1:{port}/blank.html?tok44=1", expect_blocked=True, timeout=12.0)
        rec("40-token cap: 45th keyword still blocks via content script", "blocked.html" in landed_url, landed_url)

        # non-ASCII URL keyword via content script
        await set_custom_keywords(browser2, session2, [{"id": "n1", "text": "порно", "enabled": True, "scopes": ["url"], "matchMode": "exact_phrase"}])
        await wait_stored_keyword(browser2, session2, "порно", True)

        async def no_extra_keyword_rules():
            rules = await get_rules(browser2, session2)
            count90 = sum(1 for r in rules if r.get("priority") == 90)
            return count90 == base90

        await bst.wait_until(no_extra_keyword_rules, timeout=12.0, step=0.15)
        landed_url = await navigate_result(browser2, f"http://127.0.0.1:{port}/blank.html?x=%D0%BF%D0%BE%D1%80%D0%BD%D0%BE", expect_blocked=True, timeout=12.0)
        rec("URL scope: non-ASCII keyword blocks via content script", "blocked.html" in landed_url, landed_url)

        # hidden text exclusion
        await set_custom_keywords(browser2, session2, [{"id": "h1", "text": "apple", "enabled": True, "scopes": ["visible_text"], "matchMode": "exact_phrase"}])
        v_tid, v_sess = await open_page(browser2, f"http://127.0.0.1:{port}/visible.html")
        try:
            await wait_class(browser2, v_sess, "#card1", "guardian-keyword-hidden", True)
            hidden_div_hidden = await has_class(browser2, v_sess, "#hidden", "guardian-keyword-hidden")
            rec("visible text: hidden text excluded (no crash, hidden div not marked)", hidden_div_hidden is not True, hidden_div_hidden)
        finally:
            await close_page(browser2, v_tid)

        # any_word + case-insensitive + punctuation URL check
        await set_custom_keywords(browser2, session2, [{"id": "aw1", "text": "Red Blue", "enabled": True, "scopes": ["url"], "matchMode": "any_word"}])
        await wait_rule_keyword(browser2, session2, "blue", True)
        landed_url = await navigate_result(browser2, f"http://127.0.0.1:{port}/blank.html?color=BLUE", expect_blocked=True, timeout=12.0)
        rec("URL scope: any_word case-insensitive blocks", "blocked.html" in landed_url, landed_url)

        bs.stop(browser2)
        report["checks"] = checks
    finally:
        try:
            bs.stop(browser)
        except Exception:
            pass
        server.shutdown()
        server.server_close()

    failed = [c for c in checks if not c["ok"]]
    print(f"\n{len(checks) - len(failed)} passed, {len(failed)} failed")
    return checks


async def main_async(report, root, headless):
    await run_acceptance(report, root, headless)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--headful", action="store_true")
    args = parser.parse_args()
    report = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "browser": "", "extension_name": EXTENSION_NAME}
    version = subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    root = tempfile.mkdtemp(prefix="pornguard-kw-accept-")
    try:
        asyncio.run(main_async(report, root, not args.headful))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    out = args.out or os.path.join(HERE, "browser_keyword_acceptance_report.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    failed = [c for c in report.get("checks", []) if not c["ok"]]
    print(f"\nTOTAL: {len(report.get('checks', [])) - len(failed)} passed, {len(failed)} failed")
    for item in failed:
        print(f"  FAIL {item['name']}: {item['detail']}")
    print(f"report: {os.path.relpath(out, BASE)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
