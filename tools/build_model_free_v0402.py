#!/usr/bin/env python3
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, BASE)

import build

OUT_ZIP = os.path.join(BASE, "dist", "pornguard-ai-0.15.0-model-free-public-beta.zip")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    code = build.prepare_stage("public")
    if code:
        return code
    ext = build.stage_ext("public")
    forbidden = build.find_forbidden_model_assets(ext)
    if forbidden:
        print("FAIL forbidden assets:", forbidden)
        return 1
    count = build.write_extension_zip(ext, OUT_ZIP)
    sha = sha256_file(OUT_ZIP)
    with open(OUT_ZIP + ".sha256", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{sha}  {os.path.basename(OUT_ZIP)}\n")
    print(json.dumps({"zip": os.path.relpath(OUT_ZIP, BASE).replace(os.sep, "/"),
                      "files": count, "sha256": sha}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
