"""Phase 2C real-Edge acceptance test for Shorts and Reels platform controls.

Run from the guardian folder:

    python tools/browser_shorts_acceptance_test.py
    python tools/browser_shorts_acceptance_test.py --out tools/browser_shorts_acceptance_report.json

The test uses the real Microsoft Edge with a throw-away profile and the
model-free development copy. Platform hostnames (www.youtube.com,
www.instagram.com, www.facebook.com) are mapped to 127.0.0.1 by Edge
--host-resolver-rules, so the extensions runs on harmless local synthetic
page fixtures that copy platform-like structures.

This verifies the content-script logic, dashboard switches, dynamic DOM,
single-page navigation, cleanup, isolation, persistence and cleanup of marks.
It does not prove that the live services use the same page structure. Every
platform is therefore reported as PARTIAL, not fully verified.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import shutil
import ssl
import subprocess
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
import browser_website_acceptance_test as w

EXTENSION_NAME = "PornGuard AI - Model-Free Dev"
EVIDENCE_DIR = os.path.join(BASE, "evidence", "phase2c")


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


PAGES = {
    "/yt_home.html": b"""<!doctype html><meta charset="utf-8"><title>youtube fixture</title><body>
<nav><a id="ytNav" href="/shorts/">Shorts</a><a id="ytNormalNav" href="/feed/subscriptions">Subscriptions</a></nav>
<main>
  <div id="feed">
    <ytd-rich-item-renderer id="ytNormal"><a href="/watch?v=1">Normal video</a><p>ordinary video</p></ytd-rich-item-renderer>
    <ytd-rich-item-renderer id="ytShortsCard"><a href="/shorts/abc">Short card</a></ytd-rich-item-renderer>
    <ytd-reel-shelf-renderer id="ytShelf"><a href="/shorts/def">Shelf short</a></ytd-reel-shelf-renderer>
    <div id="ytOrdinary">Ordinary page text</div>
  </div>
</main>
<script>
  window.__classMutations = {};
  function note(el) {
    const id = el.id || "anon";
    window.__classMutations[id] = (window.__classMutations[id] || 0) + 1;
  }
  new MutationObserver((list) => {
    for (const m of list) if (m.type === "attributes" && m.attributeName === "class" && m.target.id) note(m.target);
  }).observe(document.getElementById("feed"), { attributes: true, subtree: true, attributeFilter: ["class"] });
  setTimeout(() => {
    const card = document.createElement("ytd-rich-item-renderer");
    card.id = "ytDyn";
    card.innerHTML = '<a href="/shorts/dyn">Dynamic short</a>';
    document.getElementById("feed").appendChild(card);
  }, 700);
</script>
</body>""",

    "/yt_spa.html": b"""<!doctype html><meta charset="utf-8"><title>youtube spa fixture</title><body>
<nav id="spaNav"><a id="spaNavShorts" href="/shorts/">Shorts</a></nav>
<main id="spaMain">
  <div id="home"><ytd-rich-item-renderer id="spaShortsCard"><a href="/shorts/1">Short card</a></ytd-rich-item-renderer><video id="homeVideo"></video></div>
  <div id="shortRoute" hidden><ytd-shorts id="shortBox"><video id="shortVideo"></video></ytd-shorts></div>
  <div id="watchRoute" hidden><video id="normalVideo"></video></div>
</main>
<script>
  function render() {
    const p = location.pathname;
    document.getElementById("shortRoute").hidden = !p.startsWith("/shorts/");
    document.getElementById("watchRoute").hidden = !p.startsWith("/watch");
  }
  render();
  document.getElementById("spaNavShorts").addEventListener("click", (e) => {
    e.preventDefault();
    history.pushState({}, "", "/shorts/abc");
    render();
    document.getElementById("shortRoute").appendChild(document.createElement("span"));
  });
  window.goWatch = () => {
    history.pushState({}, "", "/watch?v=2");
    render();
    document.getElementById("watchRoute").appendChild(document.createElement("span"));
  };
</script>
</body>""",

    "/ig_home.html": b"""<!doctype html><meta charset="utf-8"><title>instagram fixture</title><body>
<nav><a id="igNavReels" href="/reels/" aria-label="Reels">Reels</a><a id="igNavHome" href="/">Home</a></nav>
<main>
  <article id="igPost"><p>Normal post text</p><img alt="ordinary" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" /></article>
  <article id="igReelCard"><a href="/reel/123">Reel card</a><p>Reel preview</p></article>
  <article id="igOrdinaryVideo"><video id="igNormalVideo"></video><p>Ordinary video post</p></article>
</main>
<script>
  setTimeout(() => {
    const a = document.createElement("article");
    a.id = "igDynReel";
    a.innerHTML = '<a href="/reels/999">Dynamic reel</a>';
    document.querySelector("main").appendChild(a);
  }, 700);
</script>
</body>""",

    "/ig_reels.html": b"""<!doctype html><meta charset="utf-8"><title>instagram reels fixture</title><body>
<nav><a id="igRouteNav" href="/">Home</a></nav>
<main><video id="igReelVideo"></video><div id="igReelCaption">Reel caption</div></main>
</body>""",

    "/fb_home.html": b"""<!doctype html><meta charset="utf-8"><title>facebook fixture</title><body>
<nav><a id="fbNavReels" href="/reels/" aria-label="Reels">Reels</a><a id="fbNavHome" href="/">Home</a></nav>
<main>
  <div role="article" id="fbPost"><p>Normal post text</p></div>
  <div role="article" id="fbReelCard"><a href="/reel/456">Reel card</a></div>
  <div role="article" id="fbOrdinaryVideo"><video id="fbNormalVideo"></video><p>Ordinary video post</p></div>
</main>
<script>
  setTimeout(() => {
    const d = document.createElement("div");
    d.setAttribute("role", "article");
    d.id = "fbDynReel";
    d.innerHTML = '<a href="/reel/777">Dynamic reel</a>';
    document.querySelector("main").appendChild(d);
  }, 700);
</script>
</body>""",

    "/fb_reel.html": b"""<!doctype html><meta charset="utf-8"><title>facebook reel fixture</title><body>
<nav><a id="fbRouteNav" href="/">Home</a></nav>
<main><video id="fbReelVideo"></video><div id="fbReelCaption">Reel caption</div></main>
</body>""",

    "/yt_unknown.html": b"""<!doctype html><meta charset="utf-8"><title>changed youtube structure</title><body>
<main id="changed"><div id="newLayout"><p>Changed structure</p><a id="trending" href="/feed/trending">Trending</a></div>
<video id="changedVideo"></video></main>
</body>""",
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        host = (self.headers.get("Host") or "").lower()
        if path == "/reels/123" or path == "/reels":
            page_path = "/ig_reels.html" if "instagram" in host else "/fb_reel.html"
        elif path == "/reel/456" or path.startswith("/reel/"):
            page_path = "/fb_reel.html"
        else:
            page_path = path
        body = PAGES.get(page_path) or b"<!doctype html><meta charset=utf-8><title>fixture</title><body><p>ok</p></body>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def start_server(root):
    """Local HTTPS server. Platform hostnames are HSTS-preloaded, so Edge
    upgrades http to https even when the name resolves to 127.0.0.1."""
    cert = os.path.join(root, "fixture-cert.pem")
    key = os.path.join(root, "fixture-key.pem")
    subprocess.run(
        [
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-keyout", key, "-out", cert, "-days", "1", "-subj", "/CN=localhost",
        ],
        check=True, capture_output=True,
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=cert, keyfile=key)
    server.socket = ctx.wrap_socket(server.socket, server_side=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def launch_fixture_browser(profile_dir, ext_dir, headless, log_path):
    port = bs.free_port()
    os.makedirs(profile_dir, exist_ok=True)
    args = [
        bs.edge_path(),
        f"--user-data-dir={profile_dir}",
        f"--remote-debugging-port={port}",
        "--ignore-certificate-errors",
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
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    return bs.Browser(proc, port, ext_dir=ext_dir)


async def connect_fixture_browser(report, root, ext_dir, profile_dir, headless, log_name):
    browser = launch_fixture_browser(profile_dir, ext_dir, headless, os.path.join(root, log_name))
    await browser.connect()
    ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
    report["extension_id"] = ext_id
    await bst.wait_rule_state(browser, session, "redirect", timeout=20.0)
    return browser, ext_id, session


async def class_has(browser, session, el_id, cls):
    return await browser.evaluate(
        f"(() => {{ const el = document.getElementById({json.dumps(el_id)}); return Boolean(el && el.classList.contains({json.dumps(cls)})); }})()",
        session, await_promise=False,
    )


async def attr_val(browser, session, el_id, attr):
    return await browser.evaluate(
        f"(() => {{ const el = document.getElementById({json.dumps(el_id)}); return el ? (el.getAttribute({json.dumps(attr)}) || '') : ''; }})()",
        session, await_promise=False,
    )


async def wait_hidden(browser, session, el_id, want=True, timeout=9.0):
    async def check():
        try:
            v = await class_has(browser, session, el_id, "guardian-shorts-hidden")
            return v if want else (not v)
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def wait_notice(browser, session, want=True, timeout=9.0):
    async def check():
        try:
            return await browser.evaluate(
                "Boolean(document.querySelector('.guardian-shorts-notice'))" if want
                else "!document.querySelector('.guardian-shorts-notice')",
                session, await_promise=False,
            )
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def wait_visible(browser, session, el_id, timeout=8.0):
    async def check():
        try:
            return await browser.evaluate(
                f"(() => {{ const el = document.getElementById({json.dumps(el_id)}); if (!el) return null; return getComputedStyle(el).display !== 'none'; }})()",
                session, await_promise=False,
            )
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def set_settings(browser, worker, patch):
    await w.wset_settings(browser, worker, patch)


async def wait_setting(browser, worker, predicate, timeout=8.0):
    async def check():
        s = await w.wget_settings(browser, worker)
        return s if s is not None and predicate(s) else None

    return await bst.wait_until(check, timeout=timeout, step=0.15)


async def run(report, root, headless):
    ext_dir = w.build_test_copy(root)
    server = start_server(root)
    port = server.server_address[1]

    def url(host, path):
        return f"https://{host}:{port}{path}"

    checks = []
    evidence = report.setdefault("evidence", {})

    def rec(name, ok, detail=""):
        checks.append({"category": "shorts", "name": name, "ok": bool(ok), "detail": str(detail)})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" :: {detail}" if detail and not ok else ""))

    profile = os.path.join(root, "profile")
    browser, ext_id, worker = await connect_fixture_browser(report, root, ext_dir, profile, headless, "edge-shorts-1.log")
    try:
        version = await browser.send("Browser.getVersion")
        report["browser"] = version.get("product", "")
        report["platform_verification"] = {
            "youtube": "PARTIAL",
            "instagram": "PARTIAL",
            "facebook": "PARTIAL",
        }

        # ---------------- Dashboard Shorts & Reels section ----------------
        dash, dsess = await w.open_dashboard(browser, ext_id)
        await w.install_overrides(browser, dsess)
        await browser.evaluate("document.querySelector('nav button[data-section=\"shorts\"]').click()", dsess, await_promise=False)
        await bst.wait_until(
            lambda: browser.evaluate(
                "document.querySelectorAll('#shortsTable tr').length === 3",
                dsess, await_promise=False,
            ), timeout=8.0, step=0.15,
        )
        dash_text = await browser.evaluate("document.getElementById('section-shorts').innerText", dsess, await_promise=False)
        rec("dashboard: Shorts & Reels section shows all three platforms",
            "YouTube Shorts" in dash_text and "Instagram Reels" in dash_text and "Facebook Reels" in dash_text)
        rec("dashboard: verification is labelled PARTIAL / NOT TESTED, not full",
            "PARTIAL" in dash_text and "NOT TESTED" in dash_text and "full" not in dash_text.lower())
        rec("dashboard: master switch and platform switches start on",
            await browser.evaluate(
                "document.getElementById('shortsMaster').checked && Array.from(document.querySelectorAll('.shortsPlatform')).every((c) => c.checked)",
                dsess, await_promise=False,
            ) is True)
        evidence["dashboard_shorts"] = await shot(browser, dsess, "shorts-dashboard.png")

        # ---------------- YouTube fixtures ----------------
        yt_tid, yt = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            shelf_hidden = await wait_hidden(browser, yt, "ytShelf", True)
            card_hidden = await wait_hidden(browser, yt, "ytShortsCard", True)
            nav_hidden = await wait_hidden(browser, yt, "ytNav", True)
            dyn_hidden = await wait_hidden(browser, yt, "ytDyn", True, timeout=10.0)
            rec("youtube: Shorts shelf entry point is hidden", shelf_hidden is True, shelf_hidden)
            rec("youtube: Shorts card containing a /shorts/ link is hidden", card_hidden is True, card_hidden)
            rec("youtube: Shorts navigation entry point is hidden", nav_hidden is True, nav_hidden)
            rec("youtube: dynamically added Shorts card is hidden", dyn_hidden is True, dyn_hidden)
            normal_hidden = await class_has(browser, yt, "ytNormal", "guardian-shorts-hidden")
            normal_nav_hidden = await class_has(browser, yt, "ytNormalNav", "guardian-shorts-hidden")
            ordinary_hidden = await class_has(browser, yt, "ytOrdinary", "guardian-shorts-hidden")
            rec("youtube: ordinary video card, normal navigation and page text are preserved",
                normal_hidden is False and normal_nav_hidden is False and ordinary_hidden is False,
                {"normal": normal_hidden, "nav": normal_nav_hidden, "ordinary": ordinary_hidden})
            # No duplicate marking of nested elements inside a hidden shelf
            nested_marked = await browser.evaluate(
                "document.querySelector('#ytShelf a').hasAttribute('data-guardian-shorts')",
                yt, await_promise=False,
            )
            rec("youtube: nested link inside a hidden shelf is not processed again", nested_marked is False, nested_marked)
            marker = await attr_val(browser, yt, "ytShelf", "data-guardian-shorts")
            rec("youtube: hidden element carries the youtube platform marker", marker == "youtube", marker)
            # Repeating the periodic sweep must not toggle or re-mark the element
            mut_before = await browser.evaluate("window.__classMutations.ytShelf || 0", yt, await_promise=False)
            await asyncio.sleep(3.2)
            mut_after = await browser.evaluate("window.__classMutations.ytShelf || 0", yt, await_promise=False)
            rec("youtube: repeated sweeps do not add duplicate class changes",
                mut_after == mut_before and mut_after <= 1, {"before": mut_before, "after": mut_after})
        finally:
            await w.close_page(browser, yt_tid)

        # ---------------- YouTube SPA navigation ----------------
        spa_tid, spa = await w.open_page(browser, url("www.youtube.com", "/yt_spa.html"))
        try:
            rec("youtube spa: Shorts card is hidden on the home route",
                (await wait_hidden(browser, spa, "spaShortsCard", True)) is True)
            await browser.evaluate("document.getElementById('spaNavShorts').click()", spa, await_promise=False)
            rec("youtube spa: navigating to /shorts/ hides the short player",
                (await wait_hidden(browser, spa, "shortBox", True, timeout=10.0)) is True)
            rec("youtube spa: short route shows a notice and keeps normal controls",
                (await wait_notice(browser, spa, True, timeout=10.0)) is True
                and await browser.evaluate("Boolean(document.getElementById('spaNav'))", spa, await_promise=False) is True)
            await browser.evaluate("window.goWatch()", spa, await_promise=False)
            rec("youtube spa: navigating to a normal watch page removes the short marks",
                (await wait_hidden(browser, spa, "shortBox", False, timeout=10.0)) is True)
            rec("youtube spa: notice is removed on a normal page",
                (await wait_notice(browser, spa, False, timeout=10.0)) is True)
            rec("youtube spa: ordinary video on the watch route is not hidden",
                (await class_has(browser, spa, "normalVideo", "guardian-shorts-hidden")) is False)
        finally:
            await w.close_page(browser, spa_tid)

        # ---------------- Instagram fixtures ----------------
        ig_tid, ig = await w.open_page(browser, url("www.instagram.com", "/ig_home.html"))
        try:
            reel_hidden = await wait_hidden(browser, ig, "igReelCard", True)
            nav_hidden = await wait_hidden(browser, ig, "igNavReels", True)
            dyn_hidden = await wait_hidden(browser, ig, "igDynReel", True, timeout=10.0)
            rec("instagram: Reel card is hidden", reel_hidden is True, reel_hidden)
            rec("instagram: Reels navigation entry point is hidden", nav_hidden is True, nav_hidden)
            rec("instagram: dynamically added Reel card is hidden", dyn_hidden is True, dyn_hidden)
            post_hidden = await class_has(browser, ig, "igPost", "guardian-shorts-hidden")
            ordinary_video_hidden = await class_has(browser, ig, "igNormalVideo", "guardian-shorts-hidden")
            home_nav_hidden = await class_has(browser, ig, "igNavHome", "guardian-shorts-hidden")
            rec("instagram: ordinary post, ordinary video and home navigation are preserved",
                post_hidden is False and ordinary_video_hidden is False and home_nav_hidden is False,
                {"post": post_hidden, "video": ordinary_video_hidden, "nav": home_nav_hidden})
            marker = await attr_val(browser, ig, "igReelCard", "data-guardian-shorts")
            rec("instagram: hidden element carries the instagram platform marker", marker == "instagram", marker)
        finally:
            await w.close_page(browser, ig_tid)
        igr_tid, igr = await w.open_page(browser, url("www.instagram.com", "/reels/123"))
        try:
            rec("instagram: /reels/ route hides the Reel player video",
                (await wait_hidden(browser, igr, "igReelVideo", True, timeout=10.0)) is True)
            rec("instagram: /reels/ route shows a notice and keeps the page navigation",
                (await wait_notice(browser, igr, True, timeout=10.0)) is True
                and await browser.evaluate("getComputedStyle(document.getElementById('igRouteNav')).display !== 'none'", igr, await_promise=False) is True)
        finally:
            await w.close_page(browser, igr_tid)

        # ---------------- Facebook fixtures ----------------
        fb_tid, fb = await w.open_page(browser, url("www.facebook.com", "/fb_home.html"))
        try:
            reel_hidden = await wait_hidden(browser, fb, "fbReelCard", True)
            nav_hidden = await wait_hidden(browser, fb, "fbNavReels", True)
            dyn_hidden = await wait_hidden(browser, fb, "fbDynReel", True, timeout=10.0)
            rec("facebook: Reel card is hidden", reel_hidden is True, reel_hidden)
            rec("facebook: Reels navigation entry point is hidden", nav_hidden is True, nav_hidden)
            rec("facebook: dynamically added Reel card is hidden", dyn_hidden is True, dyn_hidden)
            post_hidden = await class_has(browser, fb, "fbPost", "guardian-shorts-hidden")
            ordinary_video_hidden = await class_has(browser, fb, "fbNormalVideo", "guardian-shorts-hidden")
            home_nav_hidden = await class_has(browser, fb, "fbNavHome", "guardian-shorts-hidden")
            rec("facebook: ordinary post, ordinary video and home navigation are preserved",
                post_hidden is False and ordinary_video_hidden is False and home_nav_hidden is False,
                {"post": post_hidden, "video": ordinary_video_hidden, "nav": home_nav_hidden})
            marker = await attr_val(browser, fb, "fbReelCard", "data-guardian-shorts")
            rec("facebook: hidden element carries the facebook platform marker", marker == "facebook", marker)
        finally:
            await w.close_page(browser, fb_tid)
        fbr_tid, fbr = await w.open_page(browser, url("www.facebook.com", "/reel/456"))
        try:
            rec("facebook: /reel/ route hides the Reel player video",
                (await wait_hidden(browser, fbr, "fbReelVideo", True, timeout=10.0)) is True)
            rec("facebook: /reel/ route shows a notice",
                (await wait_notice(browser, fbr, True, timeout=10.0)) is True)
        finally:
            await w.close_page(browser, fbr_tid)

        # ---------------- Unsupported / changed page structure ----------------
        unk_tid, unk = await w.open_page(browser, url("www.youtube.com", "/yt_unknown.html"))
        try:
            await asyncio.sleep(1.5)
            changed_hidden = await browser.evaluate(
                "Boolean(document.querySelector('#changed .guardian-shorts-hidden'))",
                unk, await_promise=False,
            )
            rec("changed structure: unknown layout is not hidden or broken", changed_hidden is False, changed_hidden)
            rec("changed structure: ordinary video and link remain available",
                (await class_has(browser, unk, "changedVideo", "guardian-shorts-hidden")) is False
                and (await class_has(browser, unk, "trending", "guardian-shorts-hidden")) is False)
        finally:
            await w.close_page(browser, unk_tid)

        # ---------------- Per-platform switch, isolation, master switch ----------------
        async def click_platform(platform_id, checked):
            await browser.evaluate(
                f"""(() => {{
                  const cb = document.querySelector('.shortsPlatform[data-platform="{platform_id}"]');
                  if (!cb) return 'missing';
                  cb.checked = {str(checked).lower()};
                  cb.dispatchEvent(new Event('change'));
                  return 'clicked';
                }})()""",
                dsess, await_promise=False,
            )

        await click_platform("instagram", False)
        await wait_setting(browser, worker, lambda s: (s.get("shortsPlatforms") or {}).get("instagram") is False)
        rec("switch: disabling Instagram Reels saves only its own preference",
            (await w.wget_settings(browser, worker)).get("shortsPlatforms") == {"youtube": True, "instagram": False, "facebook": True})

        # Instagram fixture now shows reels again; YouTube and Facebook still hide.
        ig2_tid, ig2 = await w.open_page(browser, url("www.instagram.com", "/ig_home.html"))
        try:
            rec("switch: Instagram off clears hidden Reel cards",
                (await wait_hidden(browser, ig2, "igReelCard", False, timeout=9.0)) is True)
            rec("switch: Instagram off shows the Reels entry point again",
                (await wait_hidden(browser, ig2, "igNavReels", False, timeout=9.0)) is True)
        finally:
            await w.close_page(browser, ig2_tid)
        yt2_tid, yt2 = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            rec("isolation: YouTube remains protected while Instagram is off",
                (await wait_hidden(browser, yt2, "ytShelf", True)) is True)
        finally:
            await w.close_page(browser, yt2_tid)
        fb2_tid, fb2 = await w.open_page(browser, url("www.facebook.com", "/fb_home.html"))
        try:
            rec("isolation: Facebook remains protected while Instagram is off",
                (await wait_hidden(browser, fb2, "fbReelCard", True)) is True)
        finally:
            await w.close_page(browser, fb2_tid)

        # Individual off switch cleans up on an already open page (cleanup on disable)
        yt_off_tid, yt_off = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            await wait_hidden(browser, yt_off, "ytShelf", True)
            await set_settings(browser, worker, {"shortsPlatforms": {"youtube": False, "instagram": False, "facebook": True}})
            cleared = await wait_hidden(browser, yt_off, "ytShelf", False, timeout=9.0)
            rec("switch: turning YouTube off cleans the hidden Shorts card on an open page",
                cleared is True, cleared)
            rec("switch: turned-off YouTube content is visible again",
                (await wait_visible(browser, yt_off, "ytShelf")) is True)
            # Facebook still protected while YouTube is off
            fb3_tid, fb3 = await w.open_page(browser, url("www.facebook.com", "/fb_home.html"))
            try:
                rec("isolation: Facebook stays protected when YouTube is off",
                    (await wait_hidden(browser, fb3, "fbReelCard", True)) is True)
            finally:
                await w.close_page(browser, fb3_tid)
            # Restore YouTube on, Instagram stays off
            await set_settings(browser, worker, {"shortsPlatforms": {"youtube": True, "instagram": False, "facebook": True}})
            restored = await wait_hidden(browser, yt_off, "ytShelf", True, timeout=9.0)
            rec("switch: turning YouTube back on re-hides Shorts on the open page", restored is True, restored)
        finally:
            await w.close_page(browser, yt_off_tid)

        # Master switch off via dashboard: all off, saved choices stay
        await browser.evaluate(
            "(() => { const m = document.getElementById('shortsMaster'); m.checked = false; m.dispatchEvent(new Event('change')); })()",
            dsess, await_promise=False,
        )
        master_off = await wait_setting(browser, worker, lambda s: s.get("shorts") is False)
        rec("master: turning the master switch off saves shorts=false", bool(master_off))
        rec("master: saved platform choices are kept when master is off",
            (master_off or {}).get("shortsPlatforms") == {"youtube": True, "instagram": False, "facebook": True},
            (master_off or {}).get("shortsPlatforms"))
        status_text = await browser.evaluate("document.getElementById('shortsStatus').textContent", dsess, await_promise=False)
        rec("master: dashboard explains that all platform protections are off",
            "Master switch is off" in status_text and "all platform protections are off" in status_text, status_text)
        yt3_tid, yt3 = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            rec("master: YouTube Shorts are visible while master is off",
                (await wait_hidden(browser, yt3, "ytShelf", False, timeout=9.0)) is True)
        finally:
            await w.close_page(browser, yt3_tid)
        ig3_tid, ig3 = await w.open_page(browser, url("www.instagram.com", "/ig_home.html"))
        try:
            rec("master: Instagram Reel card is visible while master is off",
                (await wait_hidden(browser, ig3, "igReelCard", False, timeout=9.0)) is True)
        finally:
            await w.close_page(browser, ig3_tid)
        # A page already open before master off gets cleaned too
        yt_clean_tid, yt_clean = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            await set_settings(browser, worker, {"shorts": True})
            await wait_hidden(browser, yt_clean, "ytShelf", True)
            await set_settings(browser, worker, {"shorts": False})
            rec("master: turning master off cleans an open page",
                (await wait_hidden(browser, yt_clean, "ytShelf", False, timeout=9.0)) is True)
            await set_settings(browser, worker, {"shorts": True})
            rec("master: turning master on restores YouTube active and Instagram still off in storage",
                (await wait_setting(browser, worker, lambda s: s.get("shorts") is True)).get("shortsPlatforms") == {"youtube": True, "instagram": False, "facebook": True})
        finally:
            await w.close_page(browser, yt_clean_tid)

        # Global protection off cleans Shorts and on restores
        yt4_tid, yt4 = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            await wait_hidden(browser, yt4, "ytShelf", True)
            await set_settings(browser, worker, {"enabled": False})
            rec("global: disabling protection removes Shorts hiding on an open page",
                (await wait_hidden(browser, yt4, "ytShelf", False, timeout=9.0)) is True)
            await set_settings(browser, worker, {"enabled": True})
            rec("global: enabling protection restores Shorts hiding",
                (await wait_hidden(browser, yt4, "ytShelf", True, timeout=9.0)) is True)
        finally:
            await w.close_page(browser, yt4_tid)

        # ---------------- Persistence across browser restart ----------------
        evidence["dashboard_master"] = await shot(browser, dsess, "shorts-dashboard-master.png")
        before = await w.wget_settings(browser, worker)
        rec("persistence: settings before restart include master on, Instagram off",
            before.get("shorts") is True and (before.get("shortsPlatforms") or {}).get("instagram") is False,
            {"shorts": before.get("shorts"), "platforms": before.get("shortsPlatforms")})
    finally:
        bs.stop(browser)

    browser, ext_id, worker = await connect_fixture_browser(report, root, ext_dir, profile, headless, "edge-shorts-2.log")
    try:
        after = await bst.wait_until(lambda: w.wget_settings(browser, worker), timeout=10.0, step=0.25)
        rec("persistence: Shorts/Reels settings survive browser restart",
            bool(after and after.get("shorts") is True
                 and after.get("shortsPlatforms") == {"youtube": True, "instagram": False, "facebook": True}),
            after and {"shorts": after.get("shorts"), "platforms": after.get("shortsPlatforms")})
        yt5_tid, yt5 = await w.open_page(browser, url("www.youtube.com", "/yt_home.html"))
        try:
            rec("persistence: YouTube protection still applies after restart",
                (await wait_hidden(browser, yt5, "ytShelf", True, timeout=10.0)) is True)
        finally:
            await w.close_page(browser, yt5_tid)
        ig5_tid, ig5 = await w.open_page(browser, url("www.instagram.com", "/ig_home.html"))
        try:
            await asyncio.sleep(1.8)
            rec("persistence: Instagram remains off after restart",
                (await class_has(browser, ig5, "igReelCard", "guardian-shorts-hidden")) is False)
        finally:
            await w.close_page(browser, ig5_tid)
        fb5_tid, fb5 = await w.open_page(browser, url("www.facebook.com", "/fb_home.html"))
        try:
            rec("persistence: Facebook protection still applies after restart",
                (await wait_hidden(browser, fb5, "fbReelCard", True, timeout=10.0)) is True)
        finally:
            await w.close_page(browser, fb5_tid)
        # Defaults restored for a clean state
        await set_settings(browser, worker, {"shortsPlatforms": {"youtube": True, "instagram": True, "facebook": True}, "shorts": True})
        await wait_setting(browser, worker, lambda s: s.get("shortsPlatforms") == {"youtube": True, "instagram": True, "facebook": True})
    finally:
        bs.stop(browser)
        server.shutdown()
        server.server_close()

    report["checks"] = checks


async def main_async(report, root, headless):
    await run(report, root, headless)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    report = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "browser": "", "extension_name": EXTENSION_NAME}
    root = tempfile.mkdtemp(prefix="pornguard-shorts-accept-")
    try:
        asyncio.run(main_async(report, root, not args.headful))
    finally:
        if args.keep:
            print(f"profile kept in {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)
    checks = report.get("checks", [])
    failed = [c for c in checks if not c["ok"]]
    out = args.out or os.path.join(HERE, "browser_shorts_acceptance_report.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"\nTOTAL: {len(checks) - len(failed)} passed, {len(failed)} failed")
    for item in failed:
        print(f"  FAIL {item['name']}: {item['detail']}")
    print("Platform verification: YouTube PARTIAL, Instagram PARTIAL, Facebook PARTIAL (synthetic Edge fixtures; live page structures not tested)")
    print(f"report: {os.path.relpath(out, BASE)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
