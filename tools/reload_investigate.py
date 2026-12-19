import asyncio, json, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import browser_smoke as bs

async def main():
    ext_dir = bs.prepare_copy(tempfile.mkdtemp(prefix="reloadinv-"), keep_model=True) if False else None
    # prepare copy
    root = tempfile.mkdtemp(prefix="reloadinv-")
    ext_dir = bs.prepare_copy(root, keep_model=True)
    profile = os.path.join(root, "profile")
    port = bs.free_port()
    args = [bs.edge_path(), f"--user-data-dir={profile}", f"--remote-debugging-port={port}",
            "--no-first-run","--no-default-browser-check","--disable-sync","--headless=new",
            "--disable-background-networking","--disable-component-update",
            "--enable-unsafe-extension-debugging","--window-size=1280,900","about:blank"]
    proc = subprocess.Popen(args, stdout=open(os.path.join(root,"chrome.log"),"w"), stderr=subprocess.STDOUT)
    browser = bs.Browser(proc, port, ext_dir=ext_dir)
    await browser.connect()
    name = json.load(open(os.path.join(bs.EXT,"manifest.json")))["name"]
    ext_id, worker, session = await browser.find_extension(name)
    print("EXT_ID", ext_id)
    # trigger reload via probe page
    probe_url = f"chrome-extension://{ext_id}/probe.html" if False else None
    # create a page in extension context to call reload
    # Use an html file
    with open(os.path.join(ext_dir,"probe.html"),"w") as f:
        f.write("<!doctype html><meta charset=utf-8><title>p</title><body>p</body>")
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/probe.html"})
    tid = created["targetId"]
    sess = await browser.attach(tid)
    # ensure loaded
    await asyncio.sleep(2)
    print("before reload targets:")
    for t in await browser.targets():
        if ext_id in t.get("url",""):
            print("  ", t.get("type"), t.get("url"))
    try:
        await browser.evaluate("chrome.runtime.reload()", sess)
        print("reload() called, no exception")
    except Exception as e:
        print("reload() threw:", str(e)[:200])
    # poll for new worker
    for i in range(60):
        await asyncio.sleep(2)
        found = False
        for t in await browser.targets():
            if t.get("url","").startswith(f"chrome-extension://{ext_id}/") and t.get("type") in ("service_worker","background_page"):
                found = True
        # also check manifest name
        sw_found = False
        for t in await browser.targets():
            if t.get("url","").startswith("chrome-extension://") and t.get("type") in ("service_worker","background_page"):
                try:
                    s = await browser.attach(t["targetId"])
                    n = await browser.evaluate("chrome.runtime.getManifest().name", s)
                    if n == name:
                        sw_found = True
                        break
                except Exception:
                    pass
        print(f"poll {i+1}: sw_found={sw_found}")
        if sw_found:
            print("RELOAD RECOVERED")
            break
    else:
        print("RELOAD DID NOT RECOVER within 120s")
    proc.terminate()
    proc.wait(timeout=15)

asyncio.run(main())
