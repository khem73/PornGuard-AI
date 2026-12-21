"""Security audit check: verify manifest, CSP, permissions, model checksum, no telemetry.

Run from the guardian folder:
    python tools/security_audit_check.py

Exit code 0 on success, 1 on failure.
"""
import json
import os
import sys
import hashlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    return cond

ok = True

# 1. Manifest
manifest = load(os.path.join(EXT, "manifest.json"))
ok &= check(manifest.get("manifest_version") == 3, "manifest_version == 3")
perms = manifest.get("permissions", [])
for p in ("storage", "declarativeNetRequest", "alarms", "offscreen"):
    ok &= check(p in perms, f"permission {p} present")
ok &= check("host_permissions" in manifest, "host_permissions present")
csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
ok &= check("wasm-unsafe-eval" in csp, "CSP allows wasm-unsafe-eval")
ok &= check("script-src" in csp, "CSP has script-src")

# 2. Model checksum
model_path = os.path.join(EXT, "models", "notsosafety-nano.onnx")
if os.path.exists(model_path):
    h = hashlib.sha256()
    with open(model_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    ok &= check(h.hexdigest() == "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675", "model SHA-256 matches")
    ok &= check(os.path.getsize(model_path) == 19870256, "model size matches")
else:
    print("FAIL model file missing")
    ok = False

# 3. No telemetry endpoints in code
# Check for actual external fetch calls (not chrome.runtime.getURL, not comments-only).
import re
external_fetch_found = False
for root, _, files in os.walk(EXT):
    for fn in files:
        if fn.endswith(".js") and fn != "psl_data.js":
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8", errors="ignore") as f:
                content = f.read()
            # Look for fetch( with a string literal containing http
            for m in re.finditer(r'fetch\s*\(\s*["\']([^"\']+)["\']', content):
                url = m.group(1)
                if url.startswith("http://") or url.startswith("https://"):
                    external_fetch_found = True
                    print(f"  WARN external fetch URL: {url} in {path}")
ok &= check(not external_fetch_found, "no external fetch URLs in extension code (only chrome.runtime.getURL)")

# 4. Legal flags unchanged
lc = load(os.path.join(BASE, "LOCAL_RELEASE_CANDIDATE_MANIFEST.json"))
lf = lc.get("legal_flags", {})
ok &= check(lf.get("training_data_cleared") is False, "training_data_cleared == false")
ok &= check(lf.get("public_distribution_authorized") is False, "public_distribution_authorized == false")

print()
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
PYEOF