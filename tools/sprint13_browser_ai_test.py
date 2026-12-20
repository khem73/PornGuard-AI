import argparse, asyncio, base64, json, os, shutil, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
MODEL = r"C:\tmp\ns_model\notsosafety-nano.fp16.onnx"
if HERE not in __import__("sys").path: __import__("sys").path.insert(0, HERE)
import browser_smoke as bs

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", choices=["edge","chrome"], default="edge")
    args = parser.parse_args()
    if args.browser == "chrome":
        bs.edge_path = lambda: r"C:\Program Files\Google\Chrome\Application\chrome.exe"

    root = tempfile.mkdtemp(prefix="s13-")
    os.makedirs(os.path.join(root, "main"), exist_ok=True)
    ext_dir = os.path.join(root, "extension")
    shutil.copytree(EXT, ext_dir)
    op = os.path.join(ext_dir, "offscreen.js")
    txt = open(op, encoding="utf-8").read()
    txt = txt.replace('from "./provider_factory.js"', 'from "./provider_factory_experimental.js"')
    open(op, "w", encoding="utf-8").write(txt)
    with open(os.path.join(ext_dir, "ai_config.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write('''export const AI_CONFIG = {
  provider: "notsosafety-nano-experimental",
  model: "notsosafety-nano",
  modelFile: "models/notsosafety-nano.onnx",
  runtimeDir: "vendor/ort/",
  labelCount: 4,
};
export const MODEL_FREE = false;
export const MODEL_FREE_REASON = "model-not-bundled";
''')
    os.makedirs(os.path.join(ext_dir, "models"), exist_ok=True)
    shutil.copyfile(MODEL, os.path.join(ext_dir, "models", "notsosafety-nano.onnx"))
    with open(os.path.join(ext_dir, "manifest.json"), encoding="utf-8") as f:
        m = json.load(f)
    m["name"] = "PornGuard AI - Sprint13 AI"
    m["version"] = "0.18.0"
    with open(os.path.join(ext_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(m, f, indent=2); f.write("\n")

    browser = bs.new_browser(os.path.join(root, "main"), ext_dir, True, True)
    await browser.connect()
    ext_id, _worker, session = await browser.find_extension("PornGuard AI - Sprint13 AI")
    print("EXT_ID", ext_id)

    # install model into IndexedDB from bundled temp file
    install = await browser.evaluate('''(async () => {
      const resp = await fetch(chrome.runtime.getURL('models/notsosafety-nano.onnx'));
      const buf = await resp.arrayBuffer();
      const bytes = new Uint8Array(buf);
      const digest = await crypto.subtle.digest('SHA-256', bytes);
      const sha = Array.from(new Uint8Array(digest)).map(b=>b.toString(16).padStart(2,'0')).join('');
      const db = await new Promise((res,rej)=>{const r=indexedDB.open('pornguard-local-models',1); r.onupgradeneeded=()=>{const d=r.result; if(!d.objectStoreNames.contains('models')) d.createObjectStore('models');}; r.onsuccess=()=>res(r.result); r.onerror=()=>rej(r.error);});
      await new Promise((res,rej)=>{const tx=db.transaction('models','readwrite'); tx.objectStore('models').put({bytes, sha256:sha, storedAt:Date.now(), revision:'2b91a4a71e722fd2029d9a6d06f63022a8750fe5', version:'v5.1', size:bytes.length}, 'notsosafety-nano'); tx.oncomplete=()=>{db.close();res(true);}; tx.onerror=()=>{db.close();rej(tx.error);};});
      return {sha, size:bytes.length};
    })()''', session)
    print("INSTALL", json.dumps(install)[:300])

    await asyncio.sleep(2)
    warm = await browser.evaluate('''(async () => {
      try { await chrome.offscreen.createDocument({url:"offscreen.html", reasons:["WORKERS"], justification:"test"}); } catch(e){}
      return await chrome.runtime.sendMessage({target:"offscreen", type:"warmUp"});
    })()''', session)
    print("WARMUP", json.dumps(warm)[:500])
    wg = await browser.evaluate('''(() => globalThis.__ns_webgpu_error || null)()''', session)
    print("WEBGPU_ERROR", wg)
    ad = await browser.evaluate('''(() => globalThis.__ns_webgpu_adapter)()''', session)
    print("WEBGPU_ADAPTER", ad)

    from PIL import Image, ImageDraw
    import io
    img = Image.new("RGB",(320,240),(100,120,140))
    d = ImageDraw.Draw(img)
    d.rectangle([50,50,200,180], fill=(200,50,50))
    buf = io.BytesIO(); img.save(buf, format="JPEG", quality=80)
    b64 = base64.b64encode(buf.getvalue()).decode()

    res = await browser.evaluate('''(async () => {
      return await chrome.runtime.sendMessage({target:"offscreen", type:"classifyBytes", bytes64:%s, mime:"image/jpeg", sensitivity:"medium"});
    })()''' % json.dumps(b64), session)
    print("RESULT", json.dumps(res)[:4000])

    status = await browser.evaluate('''(async () => { return await chrome.runtime.sendMessage({target:"offscreen", type:"status"}); })()''', session)
    print("STATUS", json.dumps(status)[:3000])

    bs.stop(browser)
    shutil.rmtree(root, ignore_errors=True)

asyncio.run(main())