#!/usr/bin/env python3
"""Sprint 3 social-style DOM compatibility test."""
import argparse, asyncio, hashlib, json, os, shutil, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
BUILD_DIR = os.path.join(BASE, "dist", "pornguard-ai-v031-dev")
EXT_NAME = "PornGuard AI - Content Blocker"
BROWSERS = {"edge":[r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"],
            "chrome":[r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]}
def browser_path(n):
    for p in BROWSERS[n]:
        if os.path.exists(p): return p
    raise SystemExit(f"{n} not found")
def sha256_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as fh:
        for c in iter(lambda: fh.read(1024*1024), b""): h.update(c)
    return h.hexdigest()

# Synthetic image
def make_png(w,h,rgb):
    import struct,zlib
    raw=b"".join(b"\x00"+bytes(rgb)*w for _ in range(h))
    def chunk(tag,data): return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xFFFFFFFF)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b"")

PNG = make_png(64,64,(100,150,200))

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): return
    def do_GET(self):
        path=self.path.split("?")[0]
        if path=="/img.png":
            body=PNG; ctype="image/png"
        elif path=="/social.html":
            body = ("""<!doctype html><meta charset=utf-8><body style=margin:0>
<div style="background-image:url('/img.png')" id="bg1"></div>
<div style="background-image:url('/img.png')" id="bg2"></div>
<img src="/img.png" loading="lazy" style="width:64px;height:64px" id="lazy1">
<img src="/img.png" srcset="/img.png 1x, /img.png 2x" style="width:64px;height:64px" id="srcset1">
<video src="/img.png" poster="/img.png" style="width:64px;height:64px" id="vid1"></video>
</body>""").encode(); ctype="text/html; charset=utf-8"
        else:
            body=b"nf"; ctype="text/plain"
        self.send_response(200)
        self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(body)

def start_server():
    srv=ThreadingHTTPServer(("127.0.0.1",0),H)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    return srv

async def launch(bn,root,ext_dir):
    path=browser_path(bn)
    port=bs.free_port()
    profile=os.path.join(root,"profile")
    args=[path,f"--user-data-dir={profile}",f"--remote-debugging-port={port}","--no-first-run",
          "--no-default-browser-check","--disable-sync","--disable-background-networking",
          "--disable-component-update","--disable-features=Translate,MediaRouter,OptimizationHints",
          "--enable-unsafe-extension-debugging","--headless=new","--no-proxy-server",
          "--proxy-server=direct://","--proxy-bypass-list=*","--autoplay-policy=no-user-gesture-required",
          "--window-size=1280,900","about:blank"]
    out=open(os.path.join(root,"browser.log"),"w",encoding="utf-8")
    proc=subprocess.Popen(args,stdout=out,stderr=subprocess.STDOUT)
    b=bs.Browser(proc,port,ext_dir=ext_dir)
    await b.connect()
    return b

def stop(b):
    try: b.process.terminate(); b.process.wait(timeout=15)
    except Exception: subprocess.run(["taskkill","/F","/T","/PID",str(b.process.pid)],capture_output=True,check=False)

async def get_storage(b,session,keys):
    return await b.evaluate(f"(async () => await chrome.storage.local.get({__import__('json').dumps(keys)}))()", session, await_promise=True)
async def get_activity(b,session):
    v=await b.evaluate("chrome.storage.local.get('activity').then(r=>r.activity||null)", session, await_promise=True)
    return v or {}
async def wait_until(cond,timeout=20.0,step=0.3):
    deadline=time.time()+timeout; last=None
    while time.time()<deadline:
        try: last=await cond()
        except Exception: last=None
        if last: return last
        await asyncio.sleep(step)
    return last
async def open_page(b,url):
    created=await b.send("Target.createTarget",{"url":url})
    tid=created["targetId"]; sess=await b.attach(tid)
    async def ready():
        try: return await b.evaluate("document.readyState === 'complete'", sess, await_promise=False)
        except Exception: return None
    await wait_until(ready,timeout=15.0,step=0.2)
    return tid,sess
async def close_page(b,tid):
    try: await b.send("Target.closeTarget",{"targetId":tid})
    except Exception: pass
async def reset_activity(b,session):
    await b.evaluate("(async () => { try { await chrome.runtime.sendMessage({type:'resetActivity'}); } catch(e){} })()", session, await_promise=True)
    await asyncio.sleep(0.5)

async def run(bn):
    assert os.path.isdir(BUILD_DIR)
    root=tempfile.mkdtemp(prefix=f"pg-social-{bn}-")
    try:
        ext_dir=os.path.join(root,"ext"); shutil.copytree(BUILD_DIR,ext_dir)
        srv=start_server(); port=srv.server_address[1]; base=f"http://127.0.0.1:{port}"
        b=await launch(bn,root,ext_dir)
        try:
            ext_id,worker,session=await b.find_extension(EXT_NAME)
            for _ in range(40):
                st=await get_storage(b,session,["ruleCount"])
                if st.get("ruleCount"): break
                await asyncio.sleep(0.5)
            await reset_activity(b,session)
            tid,page=await open_page(b,f"{base}/social.html")
            # social host? not necessarily; backgrounds only scanned on social hosts.
            # Force social host by using x.com? host is 127.0.0.1, not social. So backgrounds won't scan.
            # We'll measure images + video + poster.
            await asyncio.sleep(6.0)
            act=await get_activity(b,session)
            report={"browser":bn,"generated_at":time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "images_scanned":act.get("imagesScanned",0),
                    "video_frames_scanned":act.get("videoFramesScanned",0),
                    "unavailable_captures":act.get("unavailableCaptures",0),
                    "not_scanned":act.get("notScanned",0),
                    "note":"background-image scanning only activates on social hosts (127.0.0.1 is not social); backgrounds counted as not tested here"}
            print(json.dumps(report,indent=2))
            out=os.path.join(HERE,f"ai_sprint3_social_dom_{bn}.json")
            with open(out,"w") as fh: json.dump(report,fh,indent=2)
            await close_page(b,tid)
        finally:
            stop(b)
        srv.shutdown(); srv.server_close()
    finally:
        shutil.rmtree(root,ignore_errors=True)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--browser",choices=["edge","chrome"],default="edge")
    args=ap.parse_args(); asyncio.run(run(args.browser))

if __name__=="__main__":
    main()
