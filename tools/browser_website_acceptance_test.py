"""Phase 2B end-to-end acceptance test for the Website Manager in real Edge.

Run from the guardian folder:

    python tools/browser_website_acceptance_test.py
    python tools/browser_website_acceptance_test.py --out tools/browser_website_acceptance_report.json

The test builds a throw-away model-free development copy, adds the test-only
`declarativeNetRequestFeedback` permission to that copy so it can ask the
browser's `testMatchOutcome` API what would match, and adds one test-only hook
to force a rule update failure. No production file is changed.

Every request uses RFC 2606 reserved `.test` names mapped to 127.0.0.1 by Edge
(`--host-resolver-rules`). A local HTTP server answers every path with a
harmless fixture page. No external network request is made.

Each scenario records three separate facts where it applies:

  * saved    - the entry is in chrome.storage settings (from the dashboard)
  * applied  - a dynamic DNR rule for the host is in getDynamicRules()
  * request  - a real navigation is blocked (lands on blocked.html) or loads

Output: prints PASS/FAIL per check and writes a JSON report with evidence.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402
import browser_content_test as bct  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Model-Free Dev"
EVIDENCE_DIR = os.path.join(BASE, "evidence", "phase2b")

BYPASS_WORDING = (
    "Adding a website to Trusted Exceptions may bypass PornGuard website rules, "
    "keyword checks and supported image/video scanning for that website and its "
    "selected subdomains."
)

PAGE_LOADS = 0


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        global PAGE_LOADS
        path = self.path.split("?", 1)[0]
        if path == "/visible.html":
            body = (
                b"<!doctype html><meta charset=utf-8><title>fixture page</title><body>"
                b"<div class='card' id='card1'>This is a harmless card with the word apple inside.</div>"
                b"<div class='card' id='card2'>Nothing special here.</div>"
                b"</body>"
            )
            PAGE_LOADS += 1
        else:
            body = (
                b"<!doctype html><meta charset=utf-8><title>fixture page</title><body>"
                b"<p id='marker'>harmless local fixture</p></body>"
            )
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


def build_test_copy(root):
    """Model-free dev build plus test-only permission and failure hook."""
    out = os.path.join(root, "dev-out")
    build = __import__("subprocess").run(
        [sys.executable, os.path.join(BASE, "build.py"), "dev", "--out", out],
        cwd=BASE, capture_output=True, text=True, check=False,
    )
    if build.returncode != 0:
        raise RuntimeError(f"build.py dev failed: {build.stderr or build.stdout}")
    ext_dir = os.path.join(root, "ext")
    shutil.copytree(os.path.join(out, "extension"), ext_dir)

    manifest_path = os.path.join(ext_dir, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    if "declarativeNetRequestFeedback" not in manifest["permissions"]:
        manifest["permissions"].append("declarativeNetRequestFeedback")
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    bg_path = os.path.join(ext_dir, "background.js")
    with open(bg_path, encoding="utf-8") as fh:
        text = fh.read()
    target = "async function writeRules(rules) {\n  const existing = await chrome.declarativeNetRequest.getDynamicRules();"
    if target not in text:
        raise RuntimeError("background.js writeRules hook target was not found")
    text = text.replace(
        target,
        "async function writeRules(rules) {\n"
        "  if (globalThis.__testFailRules) throw new Error(\"test forced rule update failure\");\n"
        "  const existing = await chrome.declarativeNetRequest.getDynamicRules();",
        1,
    )
    with open(bg_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return ext_dir


def launch_browser(profile_dir, ext_dir, headless, log_path):
    """Launch Edge with every DNS name mapped to 127.0.0.1."""
    port = bs.free_port()
    os.makedirs(profile_dir, exist_ok=True)
    args = [
        bs.browser_path(),
        f"--user-data-dir={profile_dir}",
        f"--remote-debugging-port={port}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-features=Translate,MediaRouter,OptimizationHints",
        "--enable-unsafe-extension-debugging",
        "--host-resolver-rules=MAP * 127.0.0.1",
        "--no-proxy-server",
        "--proxy-server=direct://",
        "--proxy-bypass-list=*",
        "--window-size=1280,900",
        "about:blank",
    ]
    if headless:
        args.insert(1, "--headless=new")
    out = open(log_path, "w", encoding="utf-8")
    process = __import__("subprocess").Popen(args, stdout=out, stderr=__import__("subprocess").STDOUT)
    return bs.Browser(process, port, ext_dir=ext_dir)


async def connect_browser(report, root, ext_dir, profile_dir, headless, log_name):
    browser = launch_browser(profile_dir, ext_dir, headless, os.path.join(root, log_name))
    await browser.connect()
    ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
    report["extension_id"] = ext_id
    await bst.wait_rule_state(browser, session, "redirect", timeout=20.0)
    return browser, ext_id, session


# ---------------------------------------------------------------- page helpers

async def open_page(browser, url, ready_js="document.readyState === 'complete'"):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def ready():
        try:
            return await browser.evaluate(ready_js, session, await_promise=False)
        except Exception:
            return None

    await bst.wait_until(ready, timeout=15.0, step=0.2)
    return target_id, session


async def close_page(browser, target_id):
    try:
        await browser.send("Target.closeTarget", {"targetId": target_id})
    except Exception:
        pass


async def target_url(browser, target_id):
    for t in await browser.targets():
        if t["targetId"] == target_id:
            return t.get("url", "")
    return ""


async def visit(browser, url, timeout=12.0):
    """Open url in a new tab and report whether the browser blocked it."""
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        await browser.send("Page.enable", {}, session)
        await browser.send("Page.navigate", {"url": url}, session)
        deadline = time.time() + timeout
        last_url = ""
        while time.time() < deadline:
            u = await target_url(browser, target_id)
            last_url = u
            if "blocked.html" in u:
                return {"blocked": True, "url": u}
            try:
                state = await browser.evaluate(
                    "({ready: document.readyState, title: document.title, href: location.href})",
                    session,
                    await_promise=False,
                )
            except Exception:
                state = None
            if state:
                href = state.get("href", "")
                title = state.get("title", "")
                if "blocked.html" in href or title.startswith("Blocked"):
                    return {"blocked": True, "url": href or u}
                if state.get("ready") == "complete" and href.startswith("http") and title == "fixture page":
                    return {"blocked": False, "url": href}
            await asyncio.sleep(0.15)
        return {"blocked": None, "url": last_url}
    finally:
        await close_page(browser, target_id)


async def shot(browser, session, name):
    os.makedirs(EVIDENCE_DIR, exist_ok=True)
    try:
        res = await browser.send("Page.captureScreenshot", {"format": "png"}, session=session)
        path = os.path.join(EVIDENCE_DIR, name)
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(res["data"]))
        return os.path.relpath(path, BASE).replace("\\", "/")
    except Exception as exc:  # noqa: BLE001
        return f"capture failed: {exc}"


# -------------------------------------------------------------- worker helpers

async def wget_settings(browser, session):
    return await bst.worker_eval(
        browser, session,
        "(async () => { const { settings } = await chrome.storage.local.get('settings'); return settings || null; })()",
    )


async def wset_settings(browser, session, patch):
    await bst.worker_eval(
        browser, session,
        f"(async () => {{ const {{ settings }} = await chrome.storage.local.get('settings'); "
        f"await chrome.storage.local.set({{ settings: {{ ...(settings || {{}}), ...{json.dumps(patch)} }} }}); }})()",
    )


async def wrules(browser, session):
    return await bst.worker_eval(
        browser, session,
        "(async () => await chrome.declarativeNetRequest.getDynamicRules())()",
    )


async def wmatch(browser, session, url, rtype="main_frame"):
    return await bst.worker_eval(
        browser, session,
        f"""
        (async () => {{
          const dm = chrome.declarativeNetRequest;
          const res = await dm.testMatchOutcome({{ url: {json.dumps(url)}, type: {json.dumps(rtype)} }});
          const dyn = await dm.getDynamicRules();
          const byId = new Map(dyn.map((r) => [r.id, r]));
          const matched = (res.matchedRules || []).map((m) => {{
            const r = byId.get(m.ruleId);
            return {{
              ruleId: m.ruleId,
              rulesetId: m.rulesetId,
              priority: r ? r.priority : null,
              action: r ? r.action.type : "static",
              isDynamic: Boolean(r),
            }};
          }});
          const top = matched.slice().sort((a, b) => (b.priority || 0) - (a.priority || 0))[0] || null;
          return {{ matched, top }};
        }})()
        """,
    )


async def wait_rule_state(browser, session, mode, timeout=12.0):
    async def check():
        s = await bst.worker_eval(
            browser, session,
            "(async () => await chrome.storage.local.get(['ruleMode', 'ruleCount', 'ruleError']))()",
        )
        return s if s.get("ruleMode") == mode else None

    return await bst.wait_until(check, timeout=timeout, step=0.25)


def rules_for_host(rules, host):
    esc = host.replace(".", "\\.")
    out = []
    for r in rules:
        c = r.get("condition", {})
        rd = c.get("requestDomains") or []
        rf = c.get("regexFilter") or ""
        if host in rd or esc in rf or host in rf:
            out.append(r)
    return out


def has_rule(rules, host, action, priority=None, sub_scope=None):
    match = []
    for r in rules_for_host(rules, host):
        a = r.get("action", {}).get("type")
        if action == "block":
            if a not in ("redirect", "block"):
                continue
        elif a != action:
            continue
        if priority is not None and r.get("priority") != priority:
            continue
        if sub_scope is not None:
            rf = r.get("condition", {}).get("regexFilter") or ""
            is_sub = "([^/]+\\.)?" in rf
            if is_sub != sub_scope:
                continue
        match.append(r)
    return match


async def wait_rule(browser, session, host, action, present=True, priority=None, sub_scope=None, timeout=12.0):
    async def check():
        rules = await wrules(browser, session)
        found = bool(has_rule(rules, host, action, priority, sub_scope))
        return found if present else not found

    return await bst.wait_until(check, timeout=timeout, step=0.25)


async def wait_settings(browser, session, predicate, timeout=10.0):
    async def check():
        s = await wget_settings(browser, session)
        return s if s is not None and predicate(s) else None

    return await bst.wait_until(check, timeout=timeout, step=0.2)


# ------------------------------------------------------------ dashboard helpers

async def open_dashboard(browser, ext_id):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def ready():
        try:
            return await browser.evaluate("Boolean(document.getElementById('wbTable'))", session, await_promise=False)
        except Exception:
            return None

    await bst.wait_until(ready, timeout=15.0, step=0.2)
    return target_id, session


async def dashboard_show_websites(browser, session):
    await browser.evaluate(
        "document.querySelector('nav button[data-section=\"websites\"]').click()",
        session, await_promise=False,
    )

    async def shown():
        try:
            return await browser.evaluate(
                "!document.getElementById('section-websites').classList.contains('hidden') && window.__wbLoaded === true",
                session, await_promise=False,
            )
        except Exception:
            return None

    await bst.wait_until(shown, timeout=10.0, step=0.15)


async def install_overrides(browser, session):
    await browser.evaluate(
        """
        window.__confirms = [];
        window.__promptValue = null;
        window.__lastPrompt = null;
        window.confirm = (m) => { window.__confirms.push(String(m)); return window.__confirmAnswer !== false; };
        window.__confirmAnswer = true;
        window.prompt = (m, d) => { window.__lastPrompt = { message: String(m), def: d }; return window.__promptValue; };
        """,
        session, await_promise=False,
    )


async def dash_eval(browser, session, expr):
    return await browser.evaluate(expr, session, await_promise=False)


async def clear_toast(browser, session):
    await dash_eval(
        browser, session,
        "(() => { const t = document.getElementById('toast'); if (t) { t.textContent = ''; t.classList.remove('show'); } })()",
    )


async def read_toast(browser, session, timeout=3.0):
    async def check():
        try:
            text = await dash_eval(
                browser, session,
                "(() => { const t = document.getElementById('toast'); return t && t.classList.contains('show') ? t.textContent : ''; })()",
            )
            return text or None
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.08)


async def add_blocked(browser, dash, host, include_sub=True, expect_confirm=None):
    await clear_toast(browser, dash)
    await dash_eval(
        browser, dash,
        f"(() => {{ document.getElementById('wbHost').value = {json.dumps(host)}; "
        f"document.getElementById('wbSub').checked = {str(include_sub).lower()}; "
        f"window.__confirms = []; document.getElementById('wbAdd').click(); }})()",
    )


async def add_trusted(browser, dash, host, include_sub=True):
    await clear_toast(browser, dash)
    await dash_eval(
        browser, dash,
        f"(() => {{ document.getElementById('weHost').value = {json.dumps(host)}; "
        f"document.getElementById('weSub').checked = {str(include_sub).lower()}; "
        f"window.__confirms = []; document.getElementById('weAdd').click(); }})()",
    )


async def table_hosts(browser, session, table_id):
    return await browser.evaluate(
        f"Array.from(document.querySelectorAll('#{table_id} tr')).map((tr) => tr.children[0] ? tr.children[0].textContent : '')",
        session, await_promise=False,
    )


async def wait_row_exists(browser, session, table_id, host, present=True, timeout=8.0):
    async def check():
        try:
            val = await browser.evaluate(
                f"Array.from(document.querySelectorAll('#{table_id} tr')).some((tr) => tr.children[0] && tr.children[0].textContent === {json.dumps(host)})",
                session, await_promise=False,
            )
            return val if present else (not val)
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def row_action(browser, session, table_id, host, label):
    await wait_row_exists(browser, session, table_id, host)
    return await browser.evaluate(
        f"""
        (() => {{
          const row = Array.from(document.querySelectorAll('#{table_id} tr')).find((tr) => tr.children[0] && tr.children[0].textContent === {json.dumps(host)});
          if (!row) return 'no-row';
          const btn = Array.from(row.querySelectorAll('button')).find((b) => b.textContent === {json.dumps(label)});
          if (!btn) return 'no-button';
          btn.click();
          return 'clicked';
        }})()
        """,
        session, await_promise=False,
    )


async def row_toggle(browser, session, table_id, host, checked):
    await wait_row_exists(browser, session, table_id, host)
    return await browser.evaluate(
        f"""
        (() => {{
          const row = Array.from(document.querySelectorAll('#{table_id} tr')).find((tr) => tr.children[0] && tr.children[0].textContent === {json.dumps(host)});
          if (!row) return 'no-row';
          const cb = row.querySelector('input[type=checkbox]');
          if (!cb) return 'no-checkbox';
          cb.checked = {str(checked).lower()};
          cb.dispatchEvent(new Event('change'));
          return 'toggled';
        }})()
        """,
        session, await_promise=False,
    )


async def row_scope(browser, session, table_id, host):
    return await browser.evaluate(
        f"""
        (() => {{
          const row = Array.from(document.querySelectorAll('#{table_id} tr')).find((tr) => tr.children[0] && tr.children[0].textContent === {json.dumps(host)});
          return row && row.children[1] ? row.children[1].textContent : '';
        }})()
        """,
        session, await_promise=False,
    )


async def edit_host(browser, session, table_id, old_host, new_host):
    await browser.evaluate(
        f"(() => {{ window.__confirms = []; window.__promptValue = {json.dumps(new_host)}; }})()",
        session, await_promise=False,
    )
    return await row_action(browser, session, table_id, old_host, "Edit")


async def delete_host(browser, session, table_id, host):
    await browser.evaluate(
        "(() => { window.__confirms = []; window.__confirmAnswer = true; })()",
        session, await_promise=False,
    )
    return await row_action(browser, session, table_id, host, "Delete")


async def set_filter(browser, session, element_id, value, event="change"):
    await browser.evaluate(
        f"(async () => {{ const el = document.getElementById({json.dumps(element_id)}); "
        f"el.value = {json.dumps(value)}; el.dispatchEvent(new Event({json.dumps(event)}, {{ bubbles: true }})); "
        f"await new Promise((r) => setTimeout(r, 30)); }})()",
        session,
    )


# ---------------------------------------------------------------------- checks

async def run(report, root, headless):
    ext_dir = build_test_copy(root)
    manifest = json.load(open(os.path.join(ext_dir, "manifest.json"), encoding="utf-8"))
    report["extension_version"] = manifest["version"]
    report["minimum_chrome_version"] = manifest.get("minimum_chrome_version")
    server = start_server()
    port = server.server_address[1]
    def url(host, path="/"):
        return f"http://{host}:{port}{path}"

    checks = []
    evidence = report.setdefault("evidence", {})

    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" :: {detail}" if detail and not ok else ""))

    profile = os.path.join(root, "profile")
    browser, ext_id, worker = await connect_browser(report, root, ext_dir, profile, headless, "edge-run1.log")
    try:
        # Browser and baseline facts
        version = await browser.send("Browser.getVersion")
        report["browser"] = version.get("product", "")
        state = await bst.worker_eval(
            browser, worker,
            """
            (async () => {
              const dm = chrome.declarativeNetRequest;
              const s = await chrome.storage.local.get(['ruleMode','ruleCount','ruleError','blocklistSize','categoryCount','adultRulesetStatus']);
              const enabledRulesets = await dm.getEnabledRulesets();
              return {
                manifestMinimum: chrome.runtime.getManifest().minimum_chrome_version,
                enabledRulesets,
                adultRulesetEnabled: enabledRulesets.includes('adult'),
                availableStaticRules: await dm.getAvailableStaticRuleCount(),
                dynamicRuleCount: (await dm.getDynamicRules()).length,
                sessionRuleCount: (await dm.getSessionRules()).length,
                state: s,
              };
            })()
            """,
        )
        evidence["baseline"] = state
        rec("baseline: extension loaded, rules in redirect mode, no rule error",
            state["state"].get("ruleMode") == "redirect" and not state["state"].get("ruleError"),
            state["state"])
        rec("baseline: packaged adult static ruleset is actually enabled",
            state.get("adultRulesetEnabled") is True and "adult" in state.get("enabledRulesets", []),
            {"enabled": state.get("adultRulesetEnabled"), "enabledRulesets": state.get("enabledRulesets")})
        rec("baseline: saved adult ruleset health agrees with browser state",
            state["state"].get("adultRulesetStatus", {}).get("enabled") is True,
            state["state"].get("adultRulesetStatus"))
        rec("compatibility: manifest minimum_chrome_version is 116",
            manifest.get("minimum_chrome_version") == "116", manifest.get("minimum_chrome_version"))
        rec("compatibility: baseline rules stay inside the 5,000 dynamic rule limit of Chrome 116",
            state["dynamicRuleCount"] <= 5000,
            state["dynamicRuleCount"])
        evidence["baseline"]["rules_before_websites"] = await wrules(browser, worker)

        # Existing protection before any website entry. Use the browser's
        # real DNR match evaluator; never navigate to an adult website.
        m_adult = await wmatch(browser, worker, "https://pornhub.com/")
        m_xhamster = await wmatch(browser, worker, "https://xhamster.com/")
        m_xhamster_www = await wmatch(browser, worker, "https://www.xhamster.com/")
        m_xhamster_sub = await wmatch(browser, worker, "https://media.xhamster.com/")
        m_xhamster_look = await wmatch(browser, worker, "https://xhamster.com.evil.test/")
        m_clean = await wmatch(browser, worker, "https://example.org/")
        m_word = await wmatch(browser, worker, "https://example.org/nude-pics")
        rec("baseline: existing adult list still blocks pornhub.com", bool(m_adult["matched"]), m_adult)
        rec("baseline: xhamster.com root host matches a block rule", bool(m_xhamster["matched"]), m_xhamster)
        rec("baseline: www.xhamster.com matches a block rule", bool(m_xhamster_www["matched"]), m_xhamster_www)
        rec("baseline: media.xhamster.com subdomain matches a block rule",
            any(m["priority"] == 100 for m in m_xhamster_sub["matched"]), m_xhamster_sub)
        rec("baseline: look-alike xhamster.com.evil.test does not match the adult domain-list rule",
            not any(m["priority"] == 100 for m in m_xhamster_look["matched"]), m_xhamster_look)
        rec("baseline: unrelated clean host still has no match", not m_clean["matched"], m_clean)
        rec("baseline: adult URL keyword rule still matches", bool(m_word["matched"]), m_word)

        # Dashboard opens, website section, bypass wording
        dash, dsess = await open_dashboard(browser, ext_id)
        await install_overrides(browser, dsess)
        await dashboard_show_websites(browser, dsess)
        rec("dashboard: Website Blocking section opens", (await table_hosts(browser, dsess, "wbTable")) == ["No blocked websites yet."],
            await table_hosts(browser, dsess, "wbTable"))
        warning = await dash_eval(
            browser, dsess,
            "Array.from(document.querySelectorAll('#section-websites p.muted')).map((p) => p.textContent).find((t) => t.includes('bypass PornGuard')) || ''",
        )
        rec("dashboard: trusted exception bypass explanation is visible", BYPASS_WORDING in (warning or ""), warning)

        # Add keyword through dashboard (Phase 2A still works, used for content scanning test)
        await dash_eval(
            browser, dsess,
            "(() => { document.getElementById('kwText').value = 'apple'; "
            "document.getElementById('kwMode').value = 'exact_phrase'; "
            "document.querySelectorAll('.kwScope').forEach((c) => { c.checked = c.value === 'visible_text'; }); "
            "document.getElementById('kwAdd').click(); })()",
        )
        kw_saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(k, dict) and k.get("text") == "apple" and k.get("scopes") == ["visible_text"]
            for k in (s.get("customKeywords") or [])
        ))
        rec("dashboard: keyword section still saves a keyword", bool(kw_saved), kw_saved is not None)

        # ---------------- Dashboard add + exact/subdomain enforcement ----------------
        await add_blocked(browser, dsess, "Enforce-Sub.Test.", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "enforce-sub.test" and e.get("enabled") is True and e.get("includeSubdomains") is True
            for e in (s.get("customBlock") or [])
        ))
        entry = next((e for e in (saved or {}).get("customBlock", []) if isinstance(e, dict) and e.get("hostname") == "enforce-sub.test"), None)
        rec("normalization: uppercase and trailing dot are stored as enforce-sub.test",
            bool(entry and entry.get("hostname") == "enforce-sub.test"), entry)
        rec("dashboard: blocked website appears in table after add", "enforce-sub.test" in (await table_hosts(browser, dsess, "wbTable")),
            await table_hosts(browser, dsess, "wbTable"))
        rec("saved: entry has id, enabled, scope and createdAt",
            bool(entry and entry.get("id") and entry.get("createdAt")), entry)
        applied = await wait_rule(browser, worker, "enforce-sub.test", "block", present=True, priority=200, sub_scope=True)
        rec("applied: dynamic block rule for enforce-sub.test (host + subdomains) exists", bool(applied), applied)
        r_sub = await visit(browser, url("enforce-sub.test"))
        rec("request: enforce-sub.test root is blocked", r_sub["blocked"] is True, r_sub)
        r_child = await visit(browser, url("www.enforce-sub.test"))
        rec("request: www.enforce-sub.test subdomain is blocked", r_child["blocked"] is True, r_child)
        r_look = await visit(browser, url("notenforce-sub.test"))
        rec("request: unrelated similarly named notenforce-sub.test is not blocked", r_look["blocked"] is False, r_look)
        m_look = await wmatch(browser, worker, "https://enforce-sub.test.evil.test/")
        rec("rule: similarly named enforce-sub.test.evil.test does not match the site rule",
            not any(m["priority"] == 200 for m in m_look["matched"]), m_look)

        await add_blocked(browser, dsess, "enforce-exact.test", include_sub=False)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "enforce-exact.test" and e.get("includeSubdomains") is False
            for e in (s.get("customBlock") or [])
        ))
        rec("dashboard: exact-host entry saves includeSubdomains=false", bool(saved), saved is not None)
        applied = await wait_rule(browser, worker, "enforce-exact.test", "block", present=True, priority=200, sub_scope=False)
        rec("applied: exact-host dynamic block rule has no subdomain prefix", bool(applied), applied)
        r_exact = await visit(browser, url("enforce-exact.test"))
        rec("request: exact-host enforce-exact.test root is blocked", r_exact["blocked"] is True, r_exact)
        r_exact_sub = await visit(browser, url("sub.enforce-exact.test"))
        rec("request: sub.enforce-exact.test is NOT blocked by an exact-host rule", r_exact_sub["blocked"] is False, r_exact_sub)
        m_root = await wmatch(browser, worker, "https://enforce-exact.test/")
        m_sub = await wmatch(browser, worker, "https://sub.enforce-exact.test/")
        rec("rule: testMatchOutcome matches root but not subdomain for exact-host rule",
            any(m["priority"] == 200 for m in m_root["matched"]) and not any(m["priority"] == 200 for m in m_sub["matched"]),
            {"root": m_root["matched"], "sub": m_sub["matched"]})

        await add_blocked(browser, dsess, "WWW.Upper-Test.TEST.", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "upper-test.test" for e in (s.get("customBlock") or [])
        ))
        rec("normalization: leading www, uppercase and trailing dot are stored as upper-test.test", bool(saved), saved is not None)
        rec("applied: dynamic block rule for upper-test.test exists",
            bool(await wait_rule(browser, worker, "upper-test.test", "block", present=True, priority=200, sub_scope=True)),
            "rule missing")
        r_upper = await visit(browser, url("UPPER-TEST.test"))
        rec("request: uppercase URL host upper-test.test is blocked", r_upper["blocked"] is True, r_upper)

        # ---------------- Invalid and public-suffix rejection ----------------
        before = await wget_settings(browser, worker)
        invalid_inputs = ["not a domain", "http://", "-bad.test", "bad..test", "co.uk", "com", "github.io"]
        invalid_results = []
        for idx, bad in enumerate(invalid_inputs):
            await clear_toast(browser, dsess)
            await dash_eval(
                browser, dsess,
                f"(() => {{ document.getElementById('wbHost').value = {json.dumps(bad)}; document.getElementById('wbAdd').click(); }})()",
            )
            toast = await read_toast(browser, dsess)
            invalid_results.append({"input": bad, "toast": toast})
        after = await wget_settings(browser, worker)
        rec("validation: invalid and public-suffix inputs show 'Invalid domain'",
            all(r["toast"] == "Invalid domain" for r in invalid_results), invalid_results)
        rec("validation: invalid and public-suffix inputs do not change stored blocklist",
            (before.get("customBlock") or []) == (after.get("customBlock") or []),
            {"before": len(before.get("customBlock") or []), "after": len(after.get("customBlock") or [])})
        # allowlist public suffix is rejected too
        await clear_toast(browser, dsess)
        await dash_eval(
            browser, dsess,
            "(() => { window.__confirms = []; document.getElementById('weHost').value = 'co.uk'; document.getElementById('weAdd').click(); })()",
        )
        toast = await read_toast(browser, dsess)
        confirms = await dash_eval(browser, dsess, "window.__confirms.length")
        rec("validation: public suffix co.uk is rejected by trusted exceptions without bypass prompt",
            toast == "Invalid domain" and confirms == 0, {"toast": toast, "confirms": confirms})

        # ---------------- Dashboard edit / scope toggle / enable-disable ----------------
        await edit_host(browser, dsess, "wbTable", "enforce-exact.test", "edited-exact.test")
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "edited-exact.test" for e in (s.get("customBlock") or [])
        ))
        rec("dashboard: edit updates the saved hostname", bool(saved), saved is not None)
        await wait_row_exists(browser, dsess, "wbTable", "edited-exact.test")
        rows_edited = await table_hosts(browser, dsess, "wbTable")
        rec("dashboard: table shows edited-exact.test after edit and removes the old host",
            "edited-exact.test" in rows_edited and "enforce-exact.test" not in rows_edited, rows_edited)
        rec("applied: old enforce-exact.test rule is removed after edit",
            bool(await wait_rule(browser, worker, "enforce-exact.test", "block", present=False, priority=200)),
            "old rule still present")
        rec("applied: edited-exact.test rule is added after edit",
            bool(await wait_rule(browser, worker, "edited-exact.test", "block", present=True, priority=200)),
            "new rule missing")
        r_old = await visit(browser, url("enforce-exact.test"))
        rec("request: old host enforce-exact.test is no longer blocked", r_old["blocked"] is False, r_old)
        r_new = await visit(browser, url("edited-exact.test"))
        rec("request: edited host edited-exact.test is blocked", r_new["blocked"] is True, r_new)

        # Scope button toggles exact -> subdomains (button shows the target scope)
        scope_click = await row_action(browser, dsess, "wbTable", "edited-exact.test", "Subdomains")
        rec("dashboard: scope button is present for exact-host entry", scope_click == "clicked", scope_click)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "edited-exact.test" and e.get("includeSubdomains") is True
            for e in (s.get("customBlock") or [])
        ))
        rec("dashboard: scope button changes exact host to host + subdomains", bool(saved), saved is not None)
        rec("applied: scope change adds subdomain-inclusive block rule for edited-exact.test",
            bool(await wait_rule(browser, worker, "edited-exact.test", "block", present=True, priority=200, sub_scope=True)),
            "subdomain rule missing")
        async def scope_text_shown():
            try:
                return (await row_scope(browser, dsess, "wbTable", "edited-exact.test")) == "Host + subdomains"
            except Exception:
                return None
        await bst.wait_until(scope_text_shown, timeout=6.0, step=0.15)
        r_scope = await visit(browser, url("child.edited-exact.test"))
        rec("request: subdomain child.edited-exact.test is now blocked after scope change", r_scope["blocked"] is True, r_scope)
        rec("dashboard: table scope text shows Host + subdomains",
            (await row_scope(browser, dsess, "wbTable", "edited-exact.test")) == "Host + subdomains",
            await row_scope(browser, dsess, "wbTable", "edited-exact.test"))

        # Toggle disable / enable
        await row_toggle(browser, dsess, "wbTable", "enforce-sub.test", False)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "enforce-sub.test" and e.get("enabled") is False
            for e in (s.get("customBlock") or [])
        ))
        rec("dashboard: disable checkbox saves enabled=false", bool(saved), saved is not None)
        rec("applied: disabled enforce-sub.test rule is removed",
            bool(await wait_rule(browser, worker, "enforce-sub.test", "block", present=False, priority=200)),
            "rule still present")
        r_off = await visit(browser, url("enforce-sub.test"))
        rec("request: disabled enforce-sub.test is no longer blocked", r_off["blocked"] is False, r_off)
        await row_toggle(browser, dsess, "wbTable", "enforce-sub.test", True)
        await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "enforce-sub.test" and e.get("enabled") is True
            for e in (s.get("customBlock") or [])
        ))
        rec("applied: re-enabled enforce-sub.test rule returns",
            bool(await wait_rule(browser, worker, "enforce-sub.test", "block", present=True, priority=200)),
            "rule missing")
        r_on = await visit(browser, url("enforce-sub.test"))
        rec("request: re-enabled enforce-sub.test is blocked again", r_on["blocked"] is True, r_on)

        # Search and filter
        await set_filter(browser, dsess, "wbSearch", "enforce", event="input")
        rows_search = await table_hosts(browser, dsess, "wbTable")
        rec("filter: search 'enforce' shows only matching hosts",
            bool(rows_search) and all("enforce" in r for r in rows_search) and "enforce-sub.test" in rows_search,
            rows_search)
        await set_filter(browser, dsess, "wbSearch", "", event="input")
        await set_filter(browser, dsess, "wbFilter", "disabled")
        rows_disabled = await table_hosts(browser, dsess, "wbTable")
        rec("filter: status Disabled shows no active entries", rows_disabled == ["No blocked websites yet."], rows_disabled)
        await set_filter(browser, dsess, "wbFilter", "enabled")
        rows_enabled = await table_hosts(browser, dsess, "wbTable")
        rec("filter: status Active shows enforce-sub.test", "enforce-sub.test" in rows_enabled, rows_enabled)
        await set_filter(browser, dsess, "wbFilter", "all")
        await set_filter(browser, dsess, "wbScopeFilter", "exact")
        rows_exact = await table_hosts(browser, dsess, "wbTable")
        rec("filter: scope Exact host only hides subdomain-scope entries",
            "enforce-sub.test" not in rows_exact and "edited-exact.test" not in rows_exact,
            rows_exact)
        await set_filter(browser, dsess, "wbScopeFilter", "all")

        evidence["dashboard_main"] = await shot(browser, dsess, "dashboard-websites.png")

        # ---------------- Trusted exceptions: add/edit/delete/confirm ----------------
        await add_trusted(browser, dsess, "allow-parent.test", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "allow-parent.test" and e.get("enabled") is True and e.get("includeSubdomains") is True
            for e in (s.get("allowList") or [])
        ))
        confirms = await dash_eval(browser, dsess, "window.__confirms")
        rec("trusted: bypass confirmation wording matches the required sentence",
            any(BYPASS_WORDING in c for c in confirms), confirms)
        rec("trusted: trusted exception saves enabled host with subdomains", bool(saved), saved is not None)
        rec("applied: dynamic allow rule for allow-parent.test exists",
            bool(await wait_rule(browser, worker, "allow-parent.test", "allow", present=True)),
            "allow rule missing")
        m_allow = await wmatch(browser, worker, url("allow-parent.test"))
        rec("rule: allow list rule has priority 300 and wins for allow-parent.test",
            bool(m_allow["top"] and m_allow["top"]["action"] == "allow" and m_allow["top"]["priority"] == 300), m_allow)
        r_allow = await visit(browser, url("allow-parent.test"))
        rec("request: allow-parent.test loads (exception allows request)", r_allow["blocked"] is False, r_allow)
        r_allow_sub = await visit(browser, url("sub.allow-parent.test"))
        rec("request: sub.allow-parent.test loads by subdomain-inclusive exception", r_allow_sub["blocked"] is False, r_allow_sub)

        # Exact-host allowlist scope: root allowed, subdomain stays blocked by a subdomain block entry
        await add_trusted(browser, dsess, "exact-allow.test", include_sub=False)
        await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "exact-allow.test" and e.get("includeSubdomains") is False
            for e in (s.get("allowList") or [])
        ))
        await add_blocked(browser, dsess, "exact-allow.test", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "exact-allow.test"
            for e in (s.get("allowList") or [])
        ) and any(
            isinstance(e, dict) and e.get("hostname") == "exact-allow.test"
            for e in (s.get("customBlock") or [])
        ))
        confirms = await dash_eval(browser, dsess, "window.__confirms")
        rec("conflict: adding a blocked host covered by an exact trusted entry asks for confirmation",
            bool(saved) and any("Trusted Exceptions" in c for c in confirms), confirms)
        rec("applied: exact allow rule exists for exact-allow.test",
            bool(await wait_rule(browser, worker, "exact-allow.test", "allow", present=True)),
            "allow rule missing")
        rec("applied: block rule also exists for exact-allow.test (not deleted)",
            bool(await wait_rule(browser, worker, "exact-allow.test", "block", present=True, priority=200)),
            "block rule missing")
        r_ex_allow = await visit(browser, url("exact-allow.test"))
        rec("request: exact-allow.test root loads (exact allowlist wins)", r_ex_allow["blocked"] is False, r_ex_allow)
        r_ex_block = await visit(browser, url("sub.exact-allow.test"))
        rec("request: sub.exact-allow.test is blocked (exact allowlist does not cover subdomains)",
            r_ex_block["blocked"] is True, r_ex_block)

        # Same host in both lists
        await add_blocked(browser, dsess, "conflict-host.test", include_sub=True)
        await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "conflict-host.test" for e in (s.get("customBlock") or [])
        ))
        await add_trusted(browser, dsess, "conflict-host.test", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "conflict-host.test" for e in (s.get("allowList") or [])
        ))
        confirms = await dash_eval(browser, dsess, "window.__confirms")
        rec("conflict: same host in both lists is kept in both lists (not silently deleted)",
            bool(saved) and any(
                isinstance(e, dict) and e.get("hostname") == "conflict-host.test" for e in ((saved or {}).get("customBlock") or [])
            ), saved is not None)
        rec("conflict: adding a conflicting trusted exception shows bypass wording after conflict warning",
            len(confirms) >= 2 and any("Blocked Websites" in c for c in confirms) and any(BYPASS_WORDING in c for c in confirms),
            confirms)
        rec("applied: both allow and block rules exist for conflict-host.test",
            bool(await wait_rule(browser, worker, "conflict-host.test", "allow", present=True))
            and bool(await wait_rule(browser, worker, "conflict-host.test", "block", present=True, priority=200)),
            "one rule missing")
        m_conf = await wmatch(browser, worker, url("conflict-host.test"))
        rec("rule: allow rule (300) beats block rule (200) for conflict-host.test",
            m_conf["top"] and m_conf["top"]["action"] == "allow" and m_conf["top"]["priority"] == 300, m_conf)
        r_conf = await visit(browser, url("conflict-host.test"))
        rec("request: conflict-host.test loads (exception wins)", r_conf["blocked"] is False, r_conf)

        # Parent allowlist with narrower blocked subdomain
        await add_blocked(browser, dsess, "bad.allow-parent.test", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "bad.allow-parent.test" for e in (s.get("customBlock") or [])
        ))
        confirms = await dash_eval(browser, dsess, "window.__confirms")
        rec("conflict: narrower blocked subdomain under an allowed parent asks for confirmation",
            bool(saved) and any("Trusted Exceptions" in c for c in confirms), confirms)
        rec("applied: block rule for bad.allow-parent.test exists",
            bool(await wait_rule(browser, worker, "bad.allow-parent.test", "block", present=True, priority=200)),
            "rule missing")
        status_text = await dash_eval(browser, dsess, "document.getElementById('weStatus').textContent")
        rec("conflict: dashboard displays that allowlist overrides the blocked subdomain",
            "Conflict:" in status_text and "bad.allow-parent.test" in status_text and "Allowlist has precedence" in status_text,
            status_text)
        r_bad = await visit(browser, url("bad.allow-parent.test"))
        rec("request: narrower blocked subdomain bad.allow-parent.test loads (parent allowlist wins)",
            r_bad["blocked"] is False, r_bad)

        # Parent blocklist with narrower trusted subdomain
        await add_blocked(browser, dsess, "block-parent.test", include_sub=True)
        await wait_rule(browser, worker, "block-parent.test", "block", present=True, priority=200)
        await add_trusted(browser, dsess, "good.block-parent.test", include_sub=True)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "good.block-parent.test" for e in (s.get("allowList") or [])
        ))
        confirms = await dash_eval(browser, dsess, "window.__confirms")
        rec("trusted: narrower trusted subdomain under a blocked parent is saved without a conflict warning",
            bool(saved) and all("Blocked Websites" not in c for c in confirms), confirms)
        rec("applied: allow rule exists for trusted good.block-parent.test",
            bool(await wait_rule(browser, worker, "good.block-parent.test", "allow", present=True)),
            "allow rule missing")
        r_bp = await visit(browser, url("block-parent.test"))
        rec("request: parent block-parent.test is blocked", r_bp["blocked"] is True, r_bp)
        r_bp_other = await visit(browser, url("other.block-parent.test"))
        rec("request: other.block-parent.test is blocked", r_bp_other["blocked"] is True, r_bp_other)
        r_bp_good = await visit(browser, url("good.block-parent.test"))
        rec("request: trusted good.block-parent.test loads", r_bp_good["blocked"] is False, r_bp_good)
        r_bp_sub = await visit(browser, url("x.good.block-parent.test"))
        rec("request: x.good.block-parent.test loads (trusted subdomain includes its subdomains)",
            r_bp_sub["blocked"] is False, r_bp_sub)

        await dash_eval(
            browser, dsess,
            "document.getElementById('weStatus').scrollIntoView({ block: 'center' })",
        )
        await asyncio.sleep(0.3)
        await shot(browser, dsess, "dashboard-conflicts.png")
        await dash_eval(browser, dsess, "window.scrollTo(0, 0)")

        # Disable allowlist entry -> block rule resumes
        await row_toggle(browser, dsess, "weTable", "good.block-parent.test", False)
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "good.block-parent.test" and e.get("enabled") is False
            for e in (s.get("allowList") or [])
        ))
        rec("trusted: disabling a trusted exception saves enabled=false", bool(saved), saved is not None)
        rec("applied: disabled trusted subdomain allow rule is removed",
            bool(await wait_rule(browser, worker, "good.block-parent.test", "allow", present=False)),
            "allow rule still present")
        m_dis = await wmatch(browser, worker, url("good.block-parent.test"))
        rec("rule: after disabling allowlist, block rule (200) is the effective match",
            bool(m_dis["top"] and m_dis["top"]["priority"] == 200), m_dis)
        r_dis = await visit(browser, url("good.block-parent.test"))
        rec("request: good.block-parent.test is blocked again after its exception is disabled",
            r_dis["blocked"] is True, r_dis)
        await row_toggle(browser, dsess, "weTable", "good.block-parent.test", True)
        await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "good.block-parent.test" and e.get("enabled") is True
            for e in (s.get("allowList") or [])
        ))
        confirms = await dash_eval(browser, dsess, "window.__confirms")
        rec("trusted: re-enabling a trusted entry asks for bypass confirmation",
            any(BYPASS_WORDING in c for c in confirms), confirms)
        rec("applied: re-enabled trusted allow rule returns",
            bool(await wait_rule(browser, worker, "good.block-parent.test", "allow", present=True)),
            "allow rule missing")
        r_reen = await visit(browser, url("good.block-parent.test"))
        rec("request: good.block-parent.test loads again after its exception is re-enabled",
            r_reen["blocked"] is False, r_reen)

        # Trusted edit and delete
        await edit_host(browser, dsess, "weTable", "allow-parent.test", "allow-parent2.test")
        saved = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "allow-parent2.test" for e in (s.get("allowList") or [])
        ))
        rec("trusted: edit updates the trusted hostname", bool(saved), saved is not None)
        rec("applied: old allow-parent.test allow rule is removed",
            bool(await wait_rule(browser, worker, "allow-parent.test", "allow", present=False)),
            "old allow rule still present")
        rec("applied: new allow-parent2.test allow rule is present",
            bool(await wait_rule(browser, worker, "allow-parent2.test", "allow", present=True)),
            "new allow rule missing")
        await delete_host(browser, dsess, "weTable", "allow-parent2.test")
        saved = await wait_settings(browser, worker, lambda s: not any(
            isinstance(e, dict) and e.get("hostname") == "allow-parent2.test" for e in (s.get("allowList") or [])
        ))
        rec("trusted: delete removes the trusted entry", bool(saved), saved is not None)
        rec("applied: deleted trusted allow rule is removed",
            bool(await wait_rule(browser, worker, "allow-parent2.test", "allow", present=False)),
            "rule still present")
        # allow-parent2.test must be back to normal (not blocked, loads)
        r_del = await visit(browser, url("allow-parent2.test"))
        rec("request: deleted trusted host loads as a normal site", r_del["blocked"] is False, r_del)

        # Delete blocked website
        await delete_host(browser, dsess, "wbTable", "upper-test.test")
        saved = await wait_settings(browser, worker, lambda s: not any(
            isinstance(e, dict) and e.get("hostname") == "upper-test.test" for e in (s.get("customBlock") or [])
        ))
        rec("dashboard: delete removes the blocked website", bool(saved), saved is not None)
        rec("applied: deleted upper-test.test block rule is removed",
            bool(await wait_rule(browser, worker, "upper-test.test", "block", present=False, priority=200)),
            "rule still present")
        r_del2 = await visit(browser, url("upper-test.test"))
        rec("request: deleted upper-test.test is no longer blocked", r_del2["blocked"] is False, r_del2)

        # ---------------- Content scanning + trusted exception bypass ----------------
        p_tid, p_sess = await open_page(browser, url("plain-scan.test", "/visible.html"))
        try:
            hidden = await bst.wait_until(
                lambda: browser.evaluate(
                    "Boolean(document.querySelector('#card1') && document.querySelector('#card1').classList.contains('guardian-keyword-hidden'))",
                    p_sess, await_promise=False,
                ),
                timeout=10.0, step=0.2,
            )
            other = await browser.evaluate(
                "Boolean(document.querySelector('#card2') && document.querySelector('#card2').classList.contains('guardian-keyword-hidden'))",
                p_sess, await_promise=False,
            )
            rec("content: custom keyword still hides matching text on a normal site (Phase 2A intact)",
                hidden is True and other is False, {"card1": hidden, "card2": other})
        finally:
            await close_page(browser, p_tid)

        await add_trusted(browser, dsess, "allow-scan.test", include_sub=False)
        await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "allow-scan.test" for e in (s.get("allowList") or [])
        ))
        await wait_rule(browser, worker, "allow-scan.test", "allow", present=True)
        p_tid, p_sess = await open_page(browser, url("allow-scan.test", "/visible.html"))
        try:
            await asyncio.sleep(1.2)
            hidden_allowed = await browser.evaluate(
                "Boolean(document.querySelector('#card1') && document.querySelector('#card1').classList.contains('guardian-keyword-hidden'))",
                p_sess, await_promise=False,
            )
            rec("content: exact trusted exception bypasses keyword scanning on its own host",
                hidden_allowed is False, hidden_allowed)
        finally:
            await close_page(browser, p_tid)
        p_tid, p_sess = await open_page(browser, url("sub.allow-scan.test", "/visible.html"))
        try:
            hidden_sub = await bst.wait_until(
                lambda: browser.evaluate(
                    "Boolean(document.querySelector('#card1') && document.querySelector('#card1').classList.contains('guardian-keyword-hidden'))",
                    p_sess, await_promise=False,
                ),
                timeout=10.0, step=0.2,
            )
            rec("content: exact trusted exception does NOT bypass keyword scanning on a subdomain",
                hidden_sub is True, hidden_sub)
        finally:
            await close_page(browser, p_tid)
        p_tid, p_sess = await open_page(browser, url("sub.allow-parent2.test", "/visible.html"))
        try:
            # allow-parent2.test was deleted; subdomain should scan again too
            await asyncio.sleep(1.2)
            hidden_after_del = await browser.evaluate(
                "Boolean(document.querySelector('#card1') && document.querySelector('#card1').classList.contains('guardian-keyword-hidden'))",
                p_sess, await_promise=False,
            )
            rec("content: deleted trusted exception no longer bypasses scanning on subdomains",
                hidden_after_del is True, hidden_after_del)
        finally:
            await close_page(browser, p_tid)

        # ---------------- Rule update error handling ----------------
        before_rules = await wrules(browser, worker)
        fail = await bst.worker_eval(
            browser, worker,
            """
            (async () => {
              const dm = chrome.declarativeNetRequest;
              const existing = await dm.getDynamicRules();
              try {
                await dm.updateDynamicRules({
                  removeRuleIds: existing.map((r) => r.id),
                  addRules: [{ id: 999999, priority: 1, action: { type: "redirect", redirect: { regexSubstitution: "x" } }, condition: { regexFilter: "(", resourceTypes: ["main_frame"] } }],
                });
                return { rejected: false };
              } catch (err) {
                return { rejected: true, message: String(err && err.message ? err.message : err) };
              }
            })()
            """,
        )
        after_rules = await wrules(browser, worker)
        rec("rules: browser rejects an invalid DNR update", fail.get("rejected") is True, fail)
        rec("rules: failed DNR update leaves the previous dynamic rules unchanged",
            before_rules == after_rules, {"before": len(before_rules), "after": len(after_rules)})
        r_still = await visit(browser, url("enforce-sub.test"))
        rec("request: rules still block enforce-sub.test after the failed update", r_still["blocked"] is True, r_still)

        # Force applyRules to fail and check the error is recorded and old rules are kept
        await bst.worker_eval(browser, worker, "globalThis.__testFailRules = true")
        await add_blocked(browser, dsess, "failtest.test", include_sub=True)
        await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "failtest.test" for e in (s.get("customBlock") or [])
        ))
        failed_state = await bst.wait_until(
            lambda: bst.worker_eval(
                browser, worker,
                "(async () => { const s = await chrome.storage.local.get(['ruleMode','ruleCount','ruleError']); return s.ruleMode === 'failed' ? s : null; })()",
            ),
            timeout=10.0, step=0.25,
        )
        rec("rules: failed rule update records ruleMode=failed and an error message",
            bool(failed_state and "test forced rule update failure" in (failed_state.get("ruleError") or "")), failed_state)
        kept_rules = await wrules(browser, worker)
        rec("rules: failed applyRules keeps the previous working dynamic rule set",
            len(kept_rules) == len(after_rules) and has_rule(kept_rules, "enforce-sub.test", "block", 200),
            {"before": len(after_rules), "after_kept": len(kept_rules)})
        r_kept = await visit(browser, url("enforce-sub.test"))
        rec("request: previous block still works while rule update is failed", r_kept["blocked"] is True, r_kept)
        await bst.worker_eval(browser, worker, "globalThis.__testFailRules = false")
        await browser.evaluate("chrome.runtime.sendMessage({ type: 'refreshRules' })", dsess)
        recovered = await wait_rule_state(browser, worker, "redirect", timeout=12.0)
        rec("rules: rule update recovers after the failure is cleared",
            bool(recovered and not recovered.get("ruleError")), recovered)
        rec("applied: failtest.test block rule is applied after recovery",
            bool(await wait_rule(browser, worker, "failtest.test", "block", present=True, priority=200)),
            "rule missing")
        # remove the test failure entry from the UI to prove the UI can delete it
        await delete_host(browser, dsess, "wbTable", "failtest.test")
        await wait_rule(browser, worker, "failtest.test", "block", present=False, priority=200)

        # ---------------- Backup export / restore / malformed import ----------------
        opts_tid, opts = await open_page(browser, f"chrome-extension://{ext_id}/options.html",
                                         "document.readyState === 'complete' && Boolean(document.getElementById('backupExport'))")
        download_dir = os.path.join(root, "downloads")
        os.makedirs(download_dir, exist_ok=True)
        await browser.send("Page.setDownloadBehavior", {"behavior": "allow", "downloadPath": download_dir}, session=opts)
        await browser.evaluate("document.getElementById('backupExport').click()", opts, await_promise=False)

        async def backup_file():
            for name in os.listdir(download_dir):
                path = os.path.join(download_dir, name)
                if name.endswith(".json") and os.path.getsize(path) > 0 and not name.endswith(".crdownload"):
                    return path
            return None

        bpath = await bst.wait_until(backup_file, timeout=10.0, step=0.2)
        backup_data = json.load(open(bpath, encoding="utf-8")) if bpath else None
        host_list_backup = [e.get("hostname") for e in (backup_data or {}).get("settings", {}).get("customBlock", []) if isinstance(e, dict)]
        rec("backup: export downloads a JSON backup with website entries",
            bool(backup_data and backup_data.get("schemaVersion") == 2 and "edited-exact.test" in host_list_backup),
            host_list_backup)
        rec("backup: exported entries include scope and enabled state",
            bool(backup_data and all(
                isinstance(e, dict) and "enabled" in e and "includeSubdomains" in e
                for e in backup_data["settings"]["customBlock"]
            )), backup_data and backup_data["settings"]["customBlock"][:2])

        # Malformed backup must not change settings
        malformed = os.path.join(root, "malformed-backup.json")
        with open(malformed, "w", encoding="utf-8") as fh:
            fh.write("{not valid json")
        bad_schema = os.path.join(root, "bad-schema-backup.json")
        with open(bad_schema, "w", encoding="utf-8") as fh:
            json.dump({"schemaVersion": 99, "settings": {"customBlock": ["bad host"], "unknownField": 1}}, fh)

        async def set_backup_file(path):
            await browser.send("DOM.enable", {}, opts)
            doc = await browser.send("DOM.getDocument", {"depth": 0}, opts)
            node = await browser.send("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": "#backupFile"}, opts)
            await browser.send("DOM.setFileInputFiles", {"files": [path], "nodeId": node["nodeId"]}, opts)

        before_settings = await wget_settings(browser, worker)
        await set_backup_file(malformed)
        await browser.evaluate("document.getElementById('backupPreview').click()", opts, await_promise=False)
        out1 = await bst.wait_until(
            lambda: browser.evaluate(
                "(() => { const t = document.getElementById('backupOut').textContent; return t.startsWith('Invalid backup') ? t : (t ? '' : null); })()",
                opts, await_promise=False,
            ), timeout=6.0, step=0.15,
        )
        disabled1 = await browser.evaluate("document.getElementById('backupApply').disabled", opts, await_promise=False)
        rec("backup: malformed JSON is rejected and Apply is disabled",
            bool(out1 and "Invalid backup" in out1 and disabled1 is True), {"out": out1, "disabled": disabled1})
        await set_backup_file(bad_schema)
        await browser.evaluate("document.getElementById('backupOut').textContent = ''; document.getElementById('backupPreview').click()", opts, await_promise=False)
        out2 = await bst.wait_until(
            lambda: browser.evaluate(
                "(() => { const t = document.getElementById('backupOut').textContent; return t.startsWith('Invalid backup') ? t : null; })()",
                opts, await_promise=False,
            ), timeout=6.0, step=0.15,
        )
        disabled2 = await browser.evaluate("document.getElementById('backupApply').disabled", opts, await_promise=False)
        after_bad = await wget_settings(browser, worker)
        rec("backup: bad schema and invalid entries are rejected and Apply is disabled",
            bool(out2 and "Invalid backup" in out2 and disabled2 is True), {"out": out2, "disabled": disabled2})
        rec("backup: failed imports preserve existing settings",
            before_settings == after_bad,
            {"before": len(before_settings.get("customBlock") or []), "after": len(after_bad.get("customBlock") or [])})

        # ---------------- Dashboard bulk import: malformed lines, duplicates, invalid ----------------
        await dash_eval(
            browser, dsess,
            "(() => { document.getElementById('wbBulk').value = 'bulk-valid.test\\nbad domain\\nBULK-VALID.test.\\n#comment\\nco.uk\\nbulk-second.test'; "
            "document.getElementById('wbBulkPreview').click(); })()",
        )
        preview1 = await bst.wait_until(
            lambda: browser.evaluate(
                "(() => { const t = document.getElementById('wbBulkOut').textContent; return t ? t : null; })()",
                dsess, await_promise=False,
            ), timeout=6.0, step=0.15,
        )
        apply_disabled = await dash_eval(browser, dsess, "document.getElementById('wbBulkApply').disabled")
        rec("import: bulk preview counts valid, duplicate and invalid lines",
            bool(preview1 and "Valid new: 2" in preview1 and "Duplicates: 1" in preview1 and "Invalid: 2" in preview1),
            preview1)
        rec("import: bulk apply is enabled when valid new hosts exist", apply_disabled is False, apply_disabled)
        await dash_eval(browser, dsess, "document.getElementById('wbBulkApply').click()")
        saved = await wait_settings(browser, worker, lambda s: all(
            any(isinstance(e, dict) and e.get("hostname") == h for e in (s.get("customBlock") or []))
            for h in ("bulk-valid.test", "bulk-second.test")
        ))
        rec("import: valid new hosts are saved", bool(saved), saved is not None)
        s_imp = await wget_settings(browser, worker)
        bad_saved = [e.get("hostname") for e in (s_imp.get("customBlock") or []) if isinstance(e, dict) and e.get("hostname") in ("bad domain", "co.uk")]
        rec("import: invalid lines from bulk import are not saved", not bad_saved, bad_saved)
        rec("applied: imported bulk-valid.test block rule exists",
            bool(await wait_rule(browser, worker, "bulk-valid.test", "block", present=True, priority=200)),
            "rule missing")
        # duplicate add via single input
        await clear_toast(browser, dsess)
        await dash_eval(
            browser, dsess,
            "(() => { document.getElementById('wbHost').value = 'bulk-valid.test'; document.getElementById('wbAdd').click(); })()",
        )
        dup_toast = await read_toast(browser, dsess)
        rec("dashboard: adding an existing host shows 'Already in list'", dup_toast == "Already in list", dup_toast)

        # Delete an entry through the UI, then restore the exported backup through the UI
        await delete_host(browser, dsess, "wbTable", "edited-exact.test")
        await wait_settings(browser, worker, lambda s: not any(
            isinstance(e, dict) and e.get("hostname") == "edited-exact.test" for e in (s.get("customBlock") or [])
        ))
        await set_backup_file(bpath)
        await browser.evaluate("document.getElementById('backupOut').textContent = ''; document.getElementById('backupPreview').click()", opts, await_promise=False)
        out3 = await bst.wait_until(
            lambda: browser.evaluate(
                "(() => { const t = document.getElementById('backupOut').textContent; return t.startsWith('Valid backup') ? t : null; })()",
                opts, await_promise=False,
            ), timeout=6.0, step=0.15,
        )
        apply_enabled = await browser.evaluate("document.getElementById('backupApply').disabled", opts, await_promise=False)
        rec("backup: valid exported backup previews and enables Apply",
            bool(out3 and apply_enabled is False), {"out": out3, "disabled": apply_enabled})
        await browser.evaluate("document.getElementById('backupApply').click()", opts, await_promise=False)
        restored = await wait_settings(browser, worker, lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "edited-exact.test" for e in (s.get("customBlock") or [])
        ))
        backup_hosts = sorted(e.get("hostname") for e in backup_data["settings"]["customBlock"] if isinstance(e, dict))
        restored_hosts = sorted(e.get("hostname") for e in ((restored or {}).get("customBlock") or []) if isinstance(e, dict))
        rec("backup: restore through the settings page restores website entries",
            bool(restored) and backup_hosts == restored_hosts, {"backup": backup_hosts, "restored": restored_hosts})
        rec("backup: restore re-applies the edited-exact.test block rule",
            bool(await wait_rule(browser, worker, "edited-exact.test", "block", present=True, priority=200)),
            "rule missing")
        r_restored = await visit(browser, url("edited-exact.test"))
        rec("request: restored edited-exact.test is blocked again", r_restored["blocked"] is True, r_restored)
        rec("backup: bulk-valid.test not in the backup is removed by restore",
            "bulk-valid.test" not in restored_hosts, restored_hosts)
        await close_page(browser, opts_tid)

        # Reload dashboard so it shows restored settings
        await close_page(browser, dash)
        dash, dsess = await open_dashboard(browser, ext_id)
        await install_overrides(browser, dsess)
        await dashboard_show_websites(browser, dsess)
        await bst.wait_until(
            lambda: browser.evaluate(
                "Array.from(document.querySelectorAll('#wbTable tr')).some((tr) => tr.children[0] && tr.children[0].textContent === 'edited-exact.test')",
                dsess, await_promise=False,
            ), timeout=8.0, step=0.2,
        )

        # ---------------- Browser restart persistence ----------------
        await wait_rule_state(browser, worker, "redirect")
        before_restart = await wget_settings(browser, worker)
        expected_block = before_restart.get("customBlock") or []
        expected_allow = before_restart.get("allowList") or []
        evidence["persistence_before_restart"] = {
            "customBlock": expected_block,
            "allowList": expected_allow,
        }
        rec("persistence: multiple website entries exist before restart",
            len(expected_block) >= 5 and len(expected_allow) >= 3,
            {"blocked": len(expected_block), "trusted": len(expected_allow)})
        await shot(browser, dsess, "dashboard-before-restart.png")
    finally:
        bs.stop(browser)

    # ---- Restart 1: same profile, same extension copy ----
    browser, ext_id, worker = await connect_browser(report, root, ext_dir, profile, headless, "edge-run2.log")
    try:
        after_restart = await bst.wait_until(
            lambda: wget_settings(browser, worker), timeout=10.0, step=0.25,
        )
        same_block = (after_restart or {}).get("customBlock") == expected_block
        same_allow = (after_restart or {}).get("allowList") == expected_allow
        rec("persistence: blocked website entries survive browser restart unchanged", same_block,
            {"before": len(expected_block), "after": len((after_restart or {}).get("customBlock") or [])})
        rec("persistence: trusted exception entries survive browser restart unchanged", same_allow,
            {"before": len(expected_allow), "after": len((after_restart or {}).get("allowList") or [])})
        rec("persistence: rules re-apply after browser restart",
            bool(await wait_rule(browser, worker, "block-parent.test", "block", present=True, priority=200))
            and bool(await wait_rule(browser, worker, "good.block-parent.test", "allow", present=True)),
            "rule missing after restart")
        r_restart_block = await visit(browser, url("block-parent.test"))
        rec("request: block still enforced after browser restart", r_restart_block["blocked"] is True, r_restart_block)
        r_restart_allow = await visit(browser, url("good.block-parent.test"))
        rec("request: trusted exception still enforced after browser restart", r_restart_allow["blocked"] is False, r_restart_allow)
        dash2, dsess2 = await open_dashboard(browser, ext_id)
        await dashboard_show_websites(browser, dsess2)
        rows_after = await table_hosts(browser, dsess2, "wbTable")
        rec("persistence: dashboard shows website entries after browser restart",
            "block-parent.test" in rows_after and "edited-exact.test" in rows_after, rows_after)
        evidence["dashboard_after_restart"] = await shot(browser, dsess2, "dashboard-after-restart.png")
        await close_page(browser, dash2)

        # ---------------- Settings migration from legacy string arrays ----------------
        await wset_settings(browser, worker, {
            "customBlock": ["legacy-block.test", "Legacy-Block.Test."],
            "allowList": ["legacy-allow.test"],
        })
        migrated = await wait_settings(browser, worker, lambda s: (
            isinstance((s.get("customBlock") or [None])[0], dict)
            and isinstance((s.get("allowList") or [None])[0], dict)
        ), timeout=10.0)
        rec("migration: legacy string arrays are converted to per-entry objects",
            bool(migrated), migrated and {"customBlock": migrated.get("customBlock"), "allowList": migrated.get("allowList")})
        if migrated:
            block_objs = migrated.get("customBlock") or []
            allow_objs = migrated.get("allowList") or []
            rec("migration: duplicate legacy strings collapse to one entry",
                len(block_objs) == 1 and block_objs[0].get("hostname") == "legacy-block.test", block_objs)
            rec("migration: migrated entries are enabled, subdomain-inclusive, with id and createdAt",
                bool(block_objs and block_objs[0].get("id") and block_objs[0].get("enabled") is True
                     and block_objs[0].get("includeSubdomains") is True and isinstance(block_objs[0].get("createdAt"), (int, float))
                     and allow_objs and allow_objs[0].get("hostname") == "legacy-allow.test"
                     and allow_objs[0].get("enabled") is True and allow_objs[0].get("includeSubdomains") is True),
                {"block": block_objs, "allow": allow_objs})
        rec("migration: migrated block entry gets a working DNR rule",
            bool(await wait_rule(browser, worker, "legacy-block.test", "block", present=True, priority=200, sub_scope=True)),
            "rule missing")
        rec("migration: migrated allow entry gets a working allow rule",
            bool(await wait_rule(browser, worker, "legacy-allow.test", "allow", present=True)),
            "allow rule missing")
        r_mig_b = await visit(browser, url("legacy-block.test"))
        rec("request: migrated legacy-block.test is blocked", r_mig_b["blocked"] is True, r_mig_b)
        r_mig_a = await visit(browser, url("legacy-allow.test"))
        rec("request: migrated legacy-allow.test loads", r_mig_a["blocked"] is False, r_mig_a)
        dash3, dsess3 = await open_dashboard(browser, ext_id)
        await dashboard_show_websites(browser, dsess3)
        rows_mig = await table_hosts(browser, dsess3, "wbTable")
        rec("migration: dashboard displays migrated entries", "legacy-block.test" in rows_mig, rows_mig)
        await close_page(browser, dash3)
    finally:
        bs.stop(browser)

    # ---- Restart 2: migrated data persists and still enforces ----
    browser, ext_id, worker = await connect_browser(report, root, ext_dir, profile, headless, "edge-run3.log")
    try:
        persisted = await bst.wait_until(lambda: wget_settings(browser, worker), timeout=10.0, step=0.25)
        rec("persistence: migrated entries survive a further browser restart as objects",
            bool(persisted
                 and isinstance((persisted.get("customBlock") or [None])[0], dict)
                 and persisted["customBlock"][0].get("hostname") == "legacy-block.test"
                 and isinstance((persisted.get("allowList") or [None])[0], dict)
                 and persisted["allowList"][0].get("hostname") == "legacy-allow.test"),
            persisted and {"customBlock": persisted.get("customBlock"), "allowList": persisted.get("allowList")})
        rec("persistence: migrated rule enforces after restart",
            bool(await wait_rule(browser, worker, "legacy-block.test", "block", present=True, priority=200)),
            "rule missing")
        r_mig2 = await visit(browser, url("legacy-block.test"))
        rec("request: migrated legacy-block.test still blocked after restart", r_mig2["blocked"] is True, r_mig2)

        # ---------------- 200-entry cap and import failure preservation ----------------
        dash4, dsess4 = await open_dashboard(browser, ext_id)
        await install_overrides(browser, dsess4)
        await dashboard_show_websites(browser, dsess4)
        full = [
            {"id": f"cap-{i}", "hostname": f"cap{i}.test", "enabled": True, "includeSubdomains": True, "createdAt": 1}
            for i in range(200)
        ]
        await wset_settings(browser, worker, {"customBlock": full})
        rec("limit: 200-entry stored list is applied as rules",
            bool(await wait_rule(browser, worker, "cap199.test", "block", present=True, priority=200, timeout=20.0)),
            "cap rule missing")
        await close_page(browser, dash4)
        dash4, dsess4 = await open_dashboard(browser, ext_id)
        await install_overrides(browser, dsess4)
        await dashboard_show_websites(browser, dsess4)
        await clear_toast(browser, dsess4)
        await dash_eval(
            browser, dsess4,
            "(() => { document.getElementById('wbBulk').value = 'over-limit.test'; document.getElementById('wbBulkPreview').click(); })()",
        )
        await asyncio.sleep(0.3)
        await dash_eval(browser, dsess4, "document.getElementById('wbBulkApply').click()")
        limit_toast = await read_toast(browser, dsess4)
        after_limit = await wget_settings(browser, worker)
        cap_hosts = [e.get("hostname") for e in (after_limit.get("customBlock") or []) if isinstance(e, dict)]
        rec("limit: import over the 200-entry cap is refused with a message",
            limit_toast == "Import exceeds 200-entry limit", limit_toast)
        rec("limit: refused import preserves the existing 200 settings",
            len(cap_hosts) == 200 and "over-limit.test" not in cap_hosts, len(cap_hosts))
        # single add at the cap
        await clear_toast(browser, dsess4)
        await dash_eval(
            browser, dsess4,
            "(() => { document.getElementById('wbHost').value = 'over-limit.test'; document.getElementById('wbAdd').click(); })()",
        )
        cap_toast = await read_toast(browser, dsess4)
        rec("limit: single add at the 200-entry cap is refused with a message",
            cap_toast == "200-entry limit reached", cap_toast)
        # ---------------- Clean up test entries ----------------
        await wset_settings(browser, worker, {"customBlock": [], "allowList": [], "customKeywords": []})
        await wait_settings(browser, worker, lambda s: s.get("customBlock") == [] and s.get("allowList") == [])
        await browser.evaluate("chrome.runtime.sendMessage({ type: 'refreshRules' })", dsess4)
        await wait_rule_state(browser, worker, "redirect")

        async def no_test_rules():
            rules = await wrules(browser, worker)
            bad = [r for r in rules if any(
                h in json.dumps(r) for h in ("enforce-sub", "edited-exact", "legacy-block", "block-parent", "cap0.test")
            )]
            return not bad

        cleaned_ok = await bst.wait_until(no_test_rules, timeout=10.0, step=0.25)
        cleaned_rules = await wrules(browser, worker)
        rec("cleanup: test website entries are removed and their rules are gone", bool(cleaned_ok), len(cleaned_rules))
        await close_page(browser, dash4)
    finally:
        bs.stop(browser)
        server.shutdown()
        server.server_close()

    report["checks"] = checks
    report["evidence"]["dynamic_rules_final_count"] = len(cleaned_rules) if "cleaned_rules" in locals() else None


async def main_async(report, root, headless):
    await run(report, root, headless)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    bs.set_browser(args.browser)
    report = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "browser": "", "requested_browser": args.browser, "extension_name": EXTENSION_NAME}
    root = tempfile.mkdtemp(prefix="pornguard-web-accept-")
    try:
        asyncio.run(main_async(report, root, not args.headful))
    finally:
        if args.keep:
            print(f"profile kept in {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)
    checks = report.get("checks", [])
    failed = [c for c in checks if not c["ok"]]
    out = args.out or os.path.join(HERE, "browser_website_acceptance_report.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"\nTOTAL: {len(checks) - len(failed)} passed, {len(failed)} failed")
    for item in failed:
        print(f"  FAIL {item['name']}: {item['detail']}")
    print(f"report: {os.path.relpath(out, BASE)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
