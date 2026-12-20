import os, shutil, json, zipfile, hashlib, tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
OUT = os.path.join(BASE, "dist", "pornguard-ai-0.17.0-private-ai-preview.zip")

root = tempfile.mkdtemp(prefix="priv017-")
ext_dir = os.path.join(root, "extension")
shutil.copytree(EXT, ext_dir)

# Experimental AI config (no bundled model).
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

# Offscreen uses experimental factory.
op = os.path.join(ext_dir, "offscreen.js")
txt = open(op, encoding="utf-8").read()
txt = txt.replace('from "./provider_factory.js"', 'from "./provider_factory_experimental.js"')
open(op, "w", encoding="utf-8").write(txt)

# Remove any model weights.
models_dir = os.path.join(ext_dir, "models")
if os.path.isdir(models_dir):
    shutil.rmtree(models_dir)
os.makedirs(models_dir, exist_ok=True)
# Keep runtime vendor/ort for ONNX Runtime.

# Manifest.
with open(os.path.join(ext_dir, "manifest.json"), encoding="utf-8") as f:
    m = json.load(f)
m["name"] = "PornGuard AI - PRIVATE AI PREVIEW (EXPERIMENTAL)"
m["version"] = "0.17.0"
m["description"] = "PRIVATE/EXPERIMENTAL preview. Requires verified local model. Not for public distribution."
with open(os.path.join(ext_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(m, f, indent=2)
    f.write("\n")

# Remove forbidden weight files just in case.
for cur, _, files in os.walk(ext_dir):
    for name in files:
        if name.lower().endswith((".onnx", ".safetensors", ".pt", ".pth", ".bin", ".ckpt", ".weights")):
            os.remove(os.path.join(cur, name))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for cur, _, files in os.walk(ext_dir):
        for name in files:
            full = os.path.join(cur, name)
            arc = os.path.relpath(full, ext_dir).replace(os.sep, "/")
            zf.write(full, arc)
print("wrote", OUT)

h = hashlib.sha256()
with open(OUT, "rb") as f:
    for c in iter(lambda: f.read(1024*1024), b""):
        h.update(c)
print("sha256", h.hexdigest())

# Verify no weights in zip.
import zipfile as z
bad = []
with z.ZipFile(OUT) as zf:
    for n in zf.namelist():
        if n.lower().endswith((".onnx", ".safetensors", ".pt", ".pth", ".bin", ".ckpt", ".weights", ".tflite")):
            bad.append(n)
print("weight files in zip:", bad)

shutil.rmtree(root, ignore_errors=True)