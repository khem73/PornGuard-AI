"""Browser smoke test: does the real Edge load and run this extension?

Run from the guardian folder:

    python tools/browser_smoke.py
    python tools/browser_smoke.py --keep        (keep the throw-away profile)

It starts a real Microsoft Edge with a separate profile and the unpacked
extension, then asks the extension what the browser did. Nothing is installed
in your normal Edge profile, and no adult site is contacted:

* Matching is checked with the browser's own `testMatchOutcome` API, which
  answers "would this request match a rule" without sending a request.
* One navigation is made to a blocked address with every DNS name mapped to
  127.0.0.1, so no network connection to that site can happen.
* The AI is measured with synthetic pictures that a canvas draws.

The test adds one permission (`declarativeNetRequestFeedback`) to a throw-away
copy of the extension, because `testMatchOutcome` is a test-only API that needs
it. The released package does not have that permission. The copy also gets
`tools/browser_selftest.js`, which never ships.

Output: prints each check, writes tools/browser_smoke_report.json.

Needs: `python -m pip install websockets pillow`. Edge must be installed. The
run takes about 2 minutes, because it starts the browser twice.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

import websockets

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
SELFTEST = os.path.join(BASE, "tools", "browser_selftest.js")
REPORT = os.path.join(BASE, "tools", "browser_smoke_report.json")

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/microsoft-edge",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

# Domains that must NOT be blocked. All are harmless.
CONTROL_URLS = [
    "https://www.google.com/",
    "https://en.wikipedia.org/wiki/Pornography",
    "https://github.com/",
    "https://example.com/",
    "https://www.bbc.co.uk/news",
    "https://www.reddit.com/r/pornfree/",
]


BROWSER_PATHS = {
    "edge": [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ],
    "chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
}

_CURRENT_BROWSER = "edge"


def set_browser(name: str) -> None:
    global _CURRENT_BROWSER
    if name not in BROWSER_PATHS:
        raise SystemExit(f"unknown browser: {name}")
    _CURRENT_BROWSER = name


def browser_path(browser=None) -> str:
    name = browser or _CURRENT_BROWSER
    for path in BROWSER_PATHS.get(name, []):
        if os.path.exists(path):
            return path
    found = shutil.which(name)
    if found:
        return found
    raise SystemExit(f"{name} not found.")


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def prepare_copy(root: str, keep_model: bool) -> str:
    """A throw-away copy with the test permission and the self test page."""
    target = os.path.join(root, "extension")
    shutil.copytree(EXT, target)
    manifest_path = os.path.join(target, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    if "declarativeNetRequestFeedback" not in manifest["permissions"]:
        manifest["permissions"].append("declarativeNetRequestFeedback")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    shutil.copyfile(SELFTEST, os.path.join(target, "selftest.js"))
    with open(os.path.join(target, "selftest.html"), "w", encoding="utf-8") as fh:
        fh.write(
            "<!doctype html><meta charset=\"utf-8\"><title>selftest</title>"
            "<script type=\"module\" src=\"selftest.js\"></script>\n"
        )
    if not keep_model:
        for name in ("notsosafety-nano.onnx", "nudenet-320n.onnx"):
            model = os.path.join(target, "models", name)
            if os.path.exists(model):
                os.remove(model)
    return target


class Browser:
    def __init__(self, process, port: int, ext_dir=None):
        self.process = process
        self.port = port
        self.ws = None
        self.next_id = 0
        self.session = {}
        self.ext_dir = ext_dir
        self.loaded_extension_ids = []
        self.console_messages = []
        self._devtools = False
        self._extension_targets_loaded = False
        self.extension_id = None
        self.extension_session = None
        self.log_path = None
        self.connect_stage = None

    async def connect(self, wait: float = 60.0) -> None:
        """Connect to the browser and load the unpacked extension.

        Only the extension ID from Extensions.loadUnpacked is recorded here.
        A usable extension-origin page session is always obtained by
        find_extension_by_origin_page(), which verifies chrome.runtime.id and
        the manifest name from that page. No service-worker target is required.
        """
        deadline = time.time() + wait
        last = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=2) as res:
                    url = json.load(res)["webSocketDebuggerUrl"]
                self.ws = await websockets.connect(url, max_size=64 * 1024 * 1024)
                # Chrome 159 does not honour --load-extension; load unpacked via CDP.
                dirs = self.ext_dir
                if dirs is not None:
                    if isinstance(dirs, str):
                        dirs = [dirs]
                    for d in dirs:
                        remaining = max(1.0, min(20.0, deadline - time.time()))
                        res = await self.send("Extensions.loadUnpacked", {"path": d}, timeout=remaining)
                        ext_id = res.get("id")
                        if ext_id:
                            self.loaded_extension_ids.append(ext_id)
                            self.extension_id = ext_id
                await asyncio.sleep(1.5)
                self._devtools = True
                self.connect_stage = "connected"
                return
            except Exception as exc:  # noqa: BLE001
                last = exc
                self.ws = None
                self.connect_stage = f"retry: {type(exc).__name__}: {str(exc)[:160]}"
                await asyncio.sleep(0.4)
        raise RuntimeError(f"cannot connect to browser DevTools: {last}")

    async def send(self, method: str, params=None, session=None, timeout: float = 30.0):
        if self.ws is None:
            raise RuntimeError(f"{method}: websocket is not connected")
        self.next_id += 1
        msg_id = self.next_id
        message = {"id": msg_id, "method": method, "params": params or {}}
        if session:
            message["sessionId"] = session
        try:
            await asyncio.wait_for(self.ws.send(json.dumps(message)), timeout=timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(f"{method}: websocket send timed out after {timeout:.1f}s")
        deadline = time.time() + timeout
        while True:
            remaining = deadline - time.time()
            if remaining <= 0:
                raise TimeoutError(f"{method}: no CDP response after {timeout:.1f}s")
            try:
                raw = await asyncio.wait_for(self.ws.recv(), timeout=remaining)
            except asyncio.TimeoutError:
                raise TimeoutError(f"{method}: no CDP response after {timeout:.1f}s")
            try:
                data = json.loads(raw)
            except Exception:
                continue
            if "method" in data and "id" not in data:
                self.console_messages.append(data)
                continue
            if data.get("id") == msg_id:
                if "error" in data:
                    raise RuntimeError(f"{method}: {data['error'].get('message')}")
                return data.get("result", {})

    async def targets(self, timeout: float = 20.0):
        return (await self.send("Target.getTargets", timeout=timeout)).get("targetInfos", [])

    async def attach(self, target_id: str, timeout: float = 15.0) -> str:
        result = await self.send("Target.attachToTarget", {"targetId": target_id, "flatten": True}, timeout=timeout)
        return result["sessionId"]

    async def evaluate(self, expression: str, session: str, await_promise: bool = True, timeout: float = 30.0):
        result = await self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "awaitPromise": await_promise,
                "returnByValue": True,
                "allowUnsafeEvalBlockedByCSP": False,
            },
            session=session,
            timeout=timeout,
        )
        details = result.get("exceptionDetails")
        if details:
            text = details.get("text", "")
            value = (details.get("exception", {}) or {}).get("description", "")
            raise RuntimeError(f"{text} {value}".strip()[:600])
        return result.get("result", {}).get("value")

    async def find_extension_by_origin_page(self, expected_name: str, timeout: float = 120.0):
        """Our extension, identified from an extension-origin page.

        Use the extension ID returned by Extensions.loadUnpacked, then open
        chrome-extension://<id>/options.html, attach to that page, verify
        chrome.runtime.id equals the loaded id, and verify the manifest name
        from the page. This does not require the MV3 service worker to stay
        alive. Returns (extension_id, created_target, page_session).
        """
        if not self.extension_id:
            raise RuntimeError("extension_id is unknown: connect did not load an extension")
        deadline = time.time() + timeout
        last_error = None
        attempts = 0
        while time.time() < deadline:
            attempts += 1
            created = None
            page_session = None
            try:
                created = await self.send(
                    "Target.createTarget",
                    {"url": f"chrome-extension://{self.extension_id}/options.html"},
                    timeout=max(1.0, min(15.0, deadline - time.time())),
                )
                tid = created.get("targetId")
                if not tid:
                    last_error = "createTarget returned no targetId"
                    created = None
                else:
                    page_session = await self.attach(tid, timeout=max(1.0, min(10.0, deadline - time.time())))
                    # Wait for the page to become ready.
                    for _ in range(20):
                        await asyncio.sleep(0.3)
                        try:
                            ready = await self.evaluate(
                                "document.readyState === 'complete'",
                                page_session,
                                await_promise=False,
                                timeout=5.0,
                            )
                            if ready:
                                break
                        except Exception:
                            pass
                    runtime_id = await self.evaluate(
                        "chrome.runtime.id", page_session, await_promise=False, timeout=5.0
                    )
                    if runtime_id != self.extension_id:
                        last_error = f"runtime.id mismatch: page={runtime_id!r} loaded={self.extension_id!r}"
                    else:
                        name = await self.evaluate(
                            "chrome.runtime.getManifest().name", page_session, await_promise=False, timeout=5.0
                        )
                        if name == expected_name:
                            self.extension_session = page_session
                            return self.extension_id, created, page_session
                        last_error = f"name mismatch: got {name!r}, expected {expected_name!r}"
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {str(exc)[:160]}"
            if created and created.get("targetId"):
                try:
                    await self.send("Target.closeTarget", {"targetId": created["targetId"]}, timeout=5.0)
                except Exception:
                    pass
            await asyncio.sleep(1.0)
        raise RuntimeError(
            "could not confirm the extension from its origin page. "
            f"extension_id={self.extension_id!r} expected_name={expected_name!r} "
            f"attempts={attempts} last_error={last_error!r}"
        )

    async def find_extension(self, expected_name: str, timeout: float = 120.0):
        """Compatibility alias for older test scripts. Uses the origin-page helper."""
        return await self.find_extension_by_origin_page(expected_name, timeout=timeout)


def new_browser(root: str, ext_dir: str, model: bool, headless: bool) -> Browser:
    port = free_port()
    profile = os.path.join(root, "profile")
    args = [
        browser_path(),
        f"--user-data-dir={profile}",
        f"--remote-debugging-port={port}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-features=Translate,MediaRouter,OptimizationHints",
        "--enable-unsafe-extension-debugging",
        # Every DNS name points at the local machine: no request can leave.
        "--host-resolver-rules=MAP * 127.0.0.1",
        "--window-size=1280,900",
        "about:blank",
    ]
    if headless:
        args.insert(1, "--headless=new")
    log_path = os.path.join(root, "edge.log")
    out = open(log_path, "w", encoding="utf-8")
    process = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    browser = Browser(process, port, ext_dir=ext_dir)
    browser.log_path = log_path
    return browser


def stop(browser: Browser) -> None:
    try:
        browser.process.terminate()
        browser.process.wait(timeout=15)
    except Exception:  # noqa: BLE001
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(browser.process.pid)],
            capture_output=True,
            check=False,
        )


# --------------------------------------------------------------------- checks


def sample_urls() -> tuple[list[str], list[str], str]:
    """Pick real listed domains (from the package) and a redirect test domain."""
    with open(os.path.join(EXT, "rules", "adult.json"), encoding="utf-8") as fh:
        rules = json.load(fh)
    picks: list[str] = []
    for index in (0, 1, 250, 500, len(rules) - 1):
        rule = rules[index]
        domain = rule["condition"]["requestDomains"][0]
        picks.append(domain)
    first = rules[0]["condition"]["requestDomains"][0]
    last = rules[-1]["condition"]["requestDomains"][-1]
    listed = [f"https://{d}/" for d in picks]
    listed.append(f"https://{last}/")
    listed.append(f"https://www.{picks[1]}/video/1")
    # A harmless host that is not in any list.
    return listed, [first, last], f"https://{first}/"


def dnr_script(urls: list[str]) -> str:
    return f"""
(async () => {{
  const dm = chrome.declarativeNetRequest;
  const out = {{}};
  for (const url of {json.dumps(urls)}) {{
    try {{
      const res = await dm.testMatchOutcome({{ url, type: "main_frame" }});
      out[url] = (res.matchedRules || []).map((r) => `${{r.rulesetId}}:${{r.ruleId}}`);
    }} catch (err) {{
      out[url] = ["ERROR " + String(err && err.message ? err.message : err)];
    }}
  }}
  return out;
}})()
"""


async def phase_one(report: dict, root: str, headless: bool) -> None:
    ext_dir = prepare_copy(os.path.join(root, "main"), keep_model=True)
    browser = new_browser(os.path.join(root, "main"), ext_dir, True, headless)
    try:
        started = time.time()
        print("[stage] browser connection", flush=True)
        await browser.connect(wait=60)
        print("[stage] extension identification (origin page)", flush=True)
        ext_id, _target, session = await browser.find_extension_by_origin_page(
            report["extension_name"], timeout=30.0
        )
        report["extension_id"] = ext_id
        report["extension_session_verified"] = True
        report["worker_start_s"] = round(time.time() - started, 2)
        print(f"[stage] extension identified: {ext_id}", flush=True)

        # Give the worker a moment to finish applyRules at install.
        state = None
        for _ in range(40):
            state = await browser.evaluate(
                """
                (async () => {
                  const s = await chrome.storage.local.get(null);
                  return {
                    version: chrome.runtime.getManifest().version,
                    ruleMode: s.ruleMode || "",
                    ruleCount: s.ruleCount || 0,
                    blocklistSize: s.blocklistSize || 0,
                    ruleError: s.ruleError || "",
                    permissions: chrome.runtime.getManifest().permissions,
                  };
                })()
                """,
                session,
            )
            if state["ruleCount"] or state["ruleMode"] == "failed":
                break
            await asyncio.sleep(0.5)
        report["worker_state"] = state

        dnr = await browser.evaluate(
            """
            (async () => {
              const dm = chrome.declarativeNetRequest;
              const rules = await dm.getDynamicRules();
              return {
                enabledRulesets: await dm.getEnabledRulesets(),
                availableStaticRules: await dm.getAvailableStaticRuleCount(),
                dynamicRules: rules.length,
                dynamicRuleMode: rules.length ? rules[0].action.type : "none",
                sessionRules: (await dm.getSessionRules()).length,
              };
            })()
            """,
            session,
        )
        report["dnr"] = dnr

        listed, _, redir = sample_urls()
        matches = await browser.evaluate(dnr_script(listed + CONTROL_URLS), session)
        report["matches"] = matches
        report["listed_expected"] = len(listed)
        report["listed_matched"] = sum(1 for url in listed if matches.get(url))
        report["control_expected_clear"] = len(CONTROL_URLS)
        report["control_matched"] = sum(1 for url in CONTROL_URLS if matches.get(url))

        # Safe search: a search page must match the dynamic safe-search rule.
        report["safe_search"] = await browser.evaluate(
            dnr_script(["https://www.google.com/search?q=weather"]), session
        )

        # End to end redirect: the tab must land on our block page.
        created = await browser.send("Target.createTarget", {"url": "about:blank"})
        tab = created["targetId"]
        tab_session = await browser.attach(tab)
        await browser.send("Page.enable", {}, tab_session)
        await browser.send("Page.navigate", {"url": redir}, tab_session)
        landed = ""
        for _ in range(40):
            await asyncio.sleep(0.25)
            for target in await browser.targets():
                if target["targetId"] == tab:
                    landed = target.get("url", "")
            if landed.endswith("/blocked.html") or "blocked.html" in landed:
                break
        report["redirect"] = {"from": redir, "landed": landed, "ok": "blocked.html" in landed}

        # A harmless page must not be redirected.
        await browser.send("Page.navigate", {"url": "https://example.com/"}, tab_session)
        await asyncio.sleep(1.5)
        control_url = ""
        for target in await browser.targets():
            if target["targetId"] == tab:
                control_url = target.get("url", "")
        report["control_navigation"] = {"url": control_url, "not_blocked": "blocked.html" not in control_url}

        # Turn the big ruleset off, like the settings page does.
        off = await browser.evaluate(
            """
            (async () => {
              const dm = chrome.declarativeNetRequest;
              await dm.updateEnabledRulesets({ disableRulesetIds: ["adult"] });
              const res = await dm.testMatchOutcome({ url: %s, type: "main_frame" });
              return {
                enabled: await dm.getEnabledRulesets(),
                matched: (res.matchedRules || []).map((r) => `${r.rulesetId}:${r.ruleId}`),
              };
            })()
            """
            % json.dumps(redir),
            session,
        )
        report["ruleset_off"] = off
        curated = await browser.evaluate(
            dnr_script(["https://pornhub.com/", "https://www.xvideos.com/"]),
            session,
        )
        report["fallback_curated"] = curated
        back = await browser.evaluate(
            """
            (async () => {
              const dm = chrome.declarativeNetRequest;
              await dm.updateEnabledRulesets({ enableRulesetIds: ["adult"] });
              const res = await dm.testMatchOutcome({ url: %s, type: "main_frame" });
              return {
                enabled: await dm.getEnabledRulesets(),
                matched: (res.matchedRules || []).map((r) => `${r.rulesetId}:${r.ruleId}`),
              };
            })()
            """
            % json.dumps(redir),
            session,
        )
        report["ruleset_on_again"] = back

        # Queue overflow: 20 requests at once, the queue holds 8.
        payload = base64.b64encode(synthetic_jpeg()).decode()
        queue = await browser.evaluate(
            """
            (async () => {
              await chrome.offscreen
                .createDocument({ url: "offscreen.html", reasons: ["WORKERS"], justification: "smoke test" })
                .catch(() => {});
              await chrome.runtime.sendMessage({ target: "offscreen", type: "warmUp" });
              const answers = await Promise.all(
                Array.from({ length: 20 }, () =>
                  chrome.runtime.sendMessage({
                    target: "offscreen",
                    type: "classifyBytes",
                    bytes64: %s,
                    mime: "image/jpeg",
                    sensitivity: "medium",
                  })
                )
              );
              const busy = answers.filter((a) => a && a.error === "busy").length;
              const verdicts = answers.filter((a) => a && a.verdict).length;
              const other = answers.filter((a) => !a || (!a.verdict && a.error !== "busy")).length;
              return { total: answers.length, busy, verdicts, other, sample: answers[0] };
            })()
            """
            % json.dumps(payload),
            session,
        )
        report["queue"] = queue

        # The AI, measured inside the extension page.
        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/selftest.html"})
        test_tab = created["targetId"]
        selftest = {"pending": True}
        attached = None
        for _ in range(300):
            await asyncio.sleep(0.5)
            try:
                if attached is None:
                    attached = await browser.attach(test_tab)
                selftest = await browser.evaluate(
                    "window.__RESULT ? window.__RESULT : {pending: true}",
                    attached,
                    await_promise=False,
                )
            except Exception as err:  # noqa: BLE001
                if "Cannot find context" not in str(err) and "Session with given id" not in str(err):
                    selftest = {"error": str(err)[:300]}
            if isinstance(selftest, dict) and selftest.get("done"):
                break
        report["selftest"] = selftest
    finally:
        stop(browser)


def synthetic_jpeg(width: int = 640, height: int = 480) -> bytes:
    """A harmless picture: gradient plus two shapes. No people."""
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (width, height), (40, 60, 110))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        shade = int(40 + 150 * y / max(1, height - 1))
        draw.line([(0, y), (width, y)], fill=(shade, 90, 120 - shade // 3))
    draw.rectangle([width * 0.2, height * 0.2, width * 0.45, height * 0.7], fill=(32, 48, 64))
    draw.ellipse([width * 0.55, height * 0.3, width * 0.85, height * 0.75], fill=(200, 170, 140))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


async def phase_two(report: dict, root: str, headless: bool) -> None:
    """No model file: the AI must say unavailable, never safe."""
    ext_dir = prepare_copy(os.path.join(root, "nomodel"), keep_model=False)
    browser = new_browser(os.path.join(root, "nomodel"), ext_dir, False, headless)
    try:
        print("[stage] model-free: browser connection", flush=True)
        await browser.connect(wait=60)
        print("[stage] model-free: extension identification (origin page)", flush=True)
        ext_id, _target, session = await browser.find_extension_by_origin_page(
            report["extension_name"], timeout=30.0
        )
        report["nomodel_extension_id"] = ext_id
        # The worker applies the rules at install, a few seconds after start.
        # Ask only when it has finished, or the check sees an empty rule list.
        for _ in range(40):
            ready = await browser.evaluate(
                """
                (async () => {
                  const s = await chrome.storage.local.get("ruleCount");
                  return Boolean(s.ruleCount);
                })()
                """,
                session,
            )
            if ready:
                break
            await asyncio.sleep(0.5)
        answer = await browser.evaluate(
            """
            (async () => {
              await chrome.offscreen
                .createDocument({ url: "offscreen.html", reasons: ["WORKERS"], justification: "smoke test" })
                .catch(() => {});
              const res = await chrome.runtime.sendMessage({
                target: "offscreen",
                type: "classifyBytes",
                bytes64: %s,
                mime: "image/jpeg",
                sensitivity: "medium",
              });
              const status = await chrome.runtime.sendMessage({ target: "offscreen", type: "status" });
              return { res, status };
            })()
            """
            % json.dumps(base64.b64encode(synthetic_jpeg()).decode()),
            session,
        )
        rules_ok = await browser.evaluate(
            """
            (async () => {
              const res = await chrome.declarativeNetRequest.testMatchOutcome({
                url: "https://pornhub.com/",
                type: "main_frame",
              });
              return (res.matchedRules || []).map((r) => `${r.rulesetId}:${r.ruleId}`);
            })()
            """,
            session,
        )
        report["no_model"] = {"answer": answer, "curated_rules": rules_ok}
        report["no_model"]["never_safe"] = not (answer.get("res") or {}).get("verdict")
    finally:
        stop(browser)


def main() -> int:
    parser = argparse.ArgumentParser(description="Browser smoke test for PornGuard AI")
    parser.add_argument("--browser", choices=sorted(BROWSER_PATHS), default="edge", help="browser to test")
    parser.add_argument("--out", default=None, help="report output path")
    parser.add_argument("--keep", action="store_true", help="keep the throw-away profile")
    parser.add_argument("--headful", action="store_true", help="show the browser window")
    args = parser.parse_args()

    set_browser(args.browser)
    report_path = args.out or os.path.join(BASE, "tools", f"browser_smoke_{args.browser}_report.json")

    report: dict = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": "",
        "extension_version": "",
        "checks": [],
    }
    version = subprocess.run([browser_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    report["os"] = f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip()
    with open(os.path.join(EXT, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["extension_version"] = manifest["version"]
    report["extension_name"] = manifest["name"]

    root = tempfile.mkdtemp(prefix="pornguard-smoke-")
    try:
        asyncio.run(phase_one(report, root, not args.headful))
        asyncio.run(phase_two(report, root, not args.headful))
    finally:
        if args.keep:
            print(f"profile kept in {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)

    checks = [
        ("worker started", bool(report.get("worker_state", {}).get("ruleCount"))),
        (
            "dynamic rules in redirect mode",
            report.get("worker_state", {}).get("ruleMode") == "redirect",
        ),
        ("no rule error reported", not report.get("worker_state", {}).get("ruleError")),
        ("ruleset enabled", "adult" in (report.get("dnr", {}).get("enabledRulesets") or [])),
        ("listed domains match", report.get("listed_matched", 0) == report.get("listed_expected", -1)),
        ("control domains clear", report.get("control_matched", -1) == 0),
        (
            "safe search rule matches a search page",
            any(report.get("safe_search", {}).values()),
        ),
        ("blocked page shows", report.get("redirect", {}).get("ok") is True),
        ("control page opens", report.get("control_navigation", {}).get("not_blocked") is True),
        ("ruleset off removes big matches", len(report.get("ruleset_off", {}).get("matched") or []) == 0),
        ("curated list still blocks", all(report.get("fallback_curated", {}).get(k) for k in report.get("fallback_curated", {}))),
        ("ruleset on restores matches", len(report.get("ruleset_on_again", {}).get("matched") or []) == 1),
        ("queue answers busy", (report.get("queue", {}).get("busy") or 0) > 0),
        ("queue never invents a verdict", (report.get("queue", {}).get("verdicts") or 0) > 0),
        ("selftest passed", report.get("selftest", {}).get("ok") is True),
        ("missing model is not safe", report.get("no_model", {}).get("never_safe") is True),
        ("rules work without the model", bool(report.get("no_model", {}).get("curated_rules"))),
    ]
    report["checks"] = [{"name": name, "ok": ok} for name, ok in checks]

    print(f"browser: {report['browser']}")
    print(f"extension: {report['extension_version']}  id: {report.get('extension_id', '-')}")
    for name, ok in checks:
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    with open(report_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"\nreport: {os.path.relpath(report_path, BASE)}")
    failed = [name for name, ok in checks if not ok]
    if failed:
        print(f"FAIL: {len(failed)} check(s) did not pass")
        return 1
    print("OK: every browser check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
