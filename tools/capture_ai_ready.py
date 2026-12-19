#!/usr/bin/env python3
import argparse, asyncio, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser_smoke as bs

BUILD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dist", "pornguard-ai-v031-dev")
BROWSERS = {
    "edge": [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"],
    "chrome": [r"C:\Program Files\Google\Chrome\Application\chrome.exe"],
}
NAME = "PornGuard AI - Content Blocker"

async def main(browser_name, out_name):
    path = None
    for p in BROWSERS[browser_name]:
        if os.path.exists(p): path = p; break
    root = tempfile.mkdtemp()
    ext = os.path.join(root, "ext")
    shutil.copytree(BUILD, ext)
    port = bs.free_port()
    profile = os.path.join(root, "profile")
    args = [path, f"--user-data-dir={profile}", f"--remote-debugging-port={port}", "--no-first-run",
            "--no-default-browser-check", "--disable-sync", "--autoplay-policy=no-user-gesture-required",
            "--headless=new", "--window-size=1280,900", "about:blank"]
    proc = subprocess.Popen(args, stdout=open(os.path.join(root,"l.log"),"w"), stderr=subprocess.STDOUT)
    b = bs.Browser(proc, port, ext_dir=ext)
    await b.connect()
    ext_id, _, session = await b.find_extension(NAME)
    await asyncio.sleep(6.0)
    created = await b.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
    dtid = created["targetId"]
    dsess = await b.attach(dtid)
    await asyncio.sleep(4.0)
    # click ai section via JS eval in dashboard
    await b.evaluate("var btn=document.querySelector('nav button[data-section=\"ai\"]'); if(btn) btn.click();", dsess, await_promise=False)
    await asyncio.sleep(3.0)
    res = await b.send("Page.captureScreenshot", {"format": "png"}, session=dsess)
    import base64
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "evidence", "phase2e", out_name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(base64.b64decode(res["data"]))
    print("saved", out)
    bs.stop(b)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", choices=["edge","chrome"], default="edge")
    ap.add_argument("--out", default="ai-ready-edge.png")
    args = ap.parse_args()
    asyncio.run(main(args.browser, args.out))
