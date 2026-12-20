import os, shutil, json, zipfile, hashlib, tempfile
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
MODEL = r"C:\tmp\ns_model\notsosafety-nano.fp16.onnx"
OUT = os.path.join(BASE, "dist", "pornguard-ai-0.16.0-private-ai-preview.zip")
root = tempfile.mkdtemp(prefix="priv-")
ext_dir = os.path.join(root, "extension")
shutil.copytree(EXT, ext_dir)
# experimental config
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
# offscreen uses experimental factory
op = os.path.join(ext_dir, "offscreen.js")
txt = open(op, encoding="utf-8").read()
txt = txt.replace('from "./provider_factory.js"', 'from "./provider_factory_experimental.js"')
open(op, "w", encoding="utf-8").write(txt)
# model
os.makedirs(os.path.join(ext_dir, "models"), exist_ok=True)
shutil.copyfile(MODEL, os.path.join(ext_dir, "models", "notsosafety-nano.onnx"))
# manifest
with open(os.path.join(ext_dir, "manifest.json"), encoding="utf-8") as f:
    m = json.load(f)
m["name"] = "PornGuard AI - PRIVATE AI PREVIEW (EXPERIMENTAL)"
m["version"] = "0.16.0"
m["description"] = "PRIVATE/EXPERIMENTAL preview. Requires verified local model. Not for public distribution."
with open(os.path.join(ext_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(m, f, indent=2); f.write("\n")

# zip
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for cur, _, files in os.walk(ext_dir):
        for name in files:
            full = os.path.join(cur, name)
            arc = os.path.relpath(full, ext_dir).replace(os.sep, "/")
            zf.write(full, arc)
print("wrote", OUT)
# sha256
h = hashlib.sha256()
with open(OUT, "rb") as f:
    for c in iter(lambda: f.read(1024*1024), b""):
        h.update(c)
print("sha256", h.hexdigest())
shutil.rmtree(root, ignore_errors=True)
