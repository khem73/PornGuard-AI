#!/usr/bin/env python3
import json, hashlib, zipfile, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.path.join(ROOT, "dist", "pornguard-ai-0.14.2-model-backed.zip")
INV = os.path.join(ROOT, "tools", "model_backed_zip_inventory.json")
SBOM = os.path.join(ROOT, "tools", "sbom_model_backed.json")
EXPECTED_MODEL = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_FLAGS = {"public_distribution_authorized": False, "training_data_cleared": False, "ai_accuracy_established": False}

results = []
def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": detail})

# flags
try:
    z = zipfile.ZipFile(ZIP)
    ds = json.loads(z.read("DISTRIBUTION_STATUS.json"))
    flags_ok = ds.get("public_distribution_authorized") is False
    check("distribution flags unchanged", flags_ok, str(ds))
except Exception as e:
    check("distribution flags unchanged", False, str(e))

# model hash
try:
    z = zipfile.ZipFile(ZIP)
    data = z.read("models/notsosafety-nano.onnx")
    mh = hashlib.sha256(data).hexdigest()
    check("model hash", mh == EXPECTED_MODEL, mh)
except Exception as e:
    check("model hash", False, str(e))

# license files
try:
    z = zipfile.ZipFile(ZIP)
    names = set(z.namelist())
    required = ["LICENSE", "THIRD_PARTY_NOTICES.md"]
    present = all(r in names for r in required)
    check("required license files", present, str([r for r in required if r not in names]))
except Exception as e:
    check("required license files", False, str(e))

# inventory matches zip
try:
    inv = json.load(open(INV))
    z = zipfile.ZipFile(ZIP)
    zip_sha = hashlib.sha256(open(ZIP, "rb").read()).hexdigest()
    check("inventory zip sha", inv["zip_sha256"] == zip_sha, inv["zip_sha256"])
except Exception as e:
    check("inventory zip sha", False, str(e))

# sbom matches zip
try:
    sbom = json.load(open(SBOM))
    props = {p["name"]: p["value"] for p in sbom["metadata"]["properties"]}
    zsha = hashlib.sha256(open(ZIP, "rb").read()).hexdigest()
    check("sbom package sha", props.get("package_sha256") == zsha, props.get("package_sha256"))
except Exception as e:
    check("sbom package sha", False, str(e))

# placeholder scan in required docs
placeholders = ["TODO", "PLACEHOLDER", "XXX"]
found = []
for root, _, files in os.walk(ROOT):
    if "node_modules" in root or ".git" in root or "legal-review" in root or "store" in root:
        continue
    for f in files:
        if f.endswith(".md"):
            p = os.path.join(root, f)
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
                for ph in placeholders:
                    if ph in txt:
                        found.append((os.path.relpath(p, ROOT), ph))
            except Exception:
                pass
check("no placeholder tokens in markdown", len(found) == 0, str(found[:5]))

# blocker register check
try:
    br = json.load(open(os.path.join(ROOT, "FINAL_MASTER_BLOCKER_REGISTER.json")))
    blockers = br.get("blockers", [])
    unresolved = [b for b in blockers if not b.get("status", "").startswith("CLOSED")]
    check("no unresolved mandatory blockers", len(unresolved) == 0, f"{len(unresolved)} unresolved")
    # strict flags in register
    reg_flags_ok = (br.get("public_distribution_authorized") is False and br.get("training_data_cleared") is False and br.get("ai_accuracy_established") is False)
    check("register strict flags", reg_flags_ok, str({k: br.get(k) for k in ["public_distribution_authorized","training_data_cleared","ai_accuracy_established"]}))
except Exception as e:
    check("blocker register readable", False, str(e))

print(json.dumps({"results": results}, indent=2))
ok = all(r["ok"] for r in results)
if ok:
    print("ALL OK")
else:
    print("FAILURES PRESENT")
sys.exit(0 if ok else 1)