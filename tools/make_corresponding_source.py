#!/usr/bin/env python3
import os, zipfile, hashlib, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed-corresponding-source.zip")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

EXCLUDE_DIRS = {".git", "dist", "staging", "__pycache__", ".pytest_cache"}
EXCLUDE_FILES = set()

def should_skip(rel):
    parts = rel.split(os.sep)
    if any(p in EXCLUDE_DIRS for p in parts):
        return True
    if os.path.basename(rel) in EXCLUDE_FILES:
        return True
    return False

count = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, BASE)
            if should_skip(rel):
                continue
            arcname = "pornguard-ai-corresponding-source/" + rel.replace(os.sep, "/")
            zf.write(full, arcname)
            count += 1

print("wrote", OUT, count, "files")
h = hashlib.sha256()
with open(OUT, "rb") as fh:
    for chunk in iter(lambda: fh.read(65536), b""):
        h.update(chunk)
print("sha256", h.hexdigest())
print("size", os.path.getsize(OUT))