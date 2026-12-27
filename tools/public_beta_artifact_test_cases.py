#!/usr/bin/env python3
"""Negative/positive test cases for tools/public_beta_artifact_test.py.

Generates temporary invalid ZIPs and asserts the validator rejects each.
Run from guardian/:  python tools/public_beta_artifact_test_cases.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
VALIDATOR = os.path.join(HERE, "public_beta_artifact_test.py")
_parser = argparse.ArgumentParser()
_parser.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.1-public-beta.zip"))
_parser.add_argument("--manifest", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.1-public-beta-build-manifest.json"))
_parser.add_argument("--expected-version", default="0.14.1")
_args = _parser.parse_args()
REAL_ZIP = os.path.abspath(_args.zip)
REAL_MANIFEST = os.path.abspath(_args.manifest)

_src = zipfile.ZipFile(REAL_ZIP)
REAL_MEMBERS = {i.filename: _src.read(i.filename) for i in _src.infolist()}
_src.close()

passed = 0
failed = 0


def run_validator(zip_path, manifest_path=None):
    cmd = [sys.executable, VALIDATOR, "--zip", zip_path]
    if manifest_path is not None:
        cmd += ["--manifest", manifest_path]
    cmd += ["--expected-version", _args.expected_version]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def case(name, build_fn, expect_fail=True, expected_failure_text=None):
    global passed, failed
    tmpdir = tempfile.mkdtemp(prefix="pornguard-cases-")
    try:
        zip_path, manifest_path = build_fn(tmpdir)
        rc, out = run_validator(zip_path, manifest_path)
        ok = ((rc != 0) and (expected_failure_text is None or expected_failure_text in out)) if expect_fail else (rc == 0)
        if ok:
            passed += 1
            print(f"PASS case: {name}")
        else:
            failed += 1
            print(f"FAIL case: {name} (rc={rc})")
            print(out[-500:])
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def make_base_zip(tmpdir, mutate=None, manifest=None):
    # copy real zip members into a temp zip, optionally mutate
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    infos = src.infolist()
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in infos:
            data = src.read(info.filename)
            if mutate:
                data, info = mutate(info.filename, data, info)
                if data is None:
                    continue
            zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, data)
    src.close()
    # manifest
    man_path = os.path.join(tmpdir, "test-build-manifest.json")
    if manifest is None:
        if os.path.isfile(REAL_MANIFEST):
            shutil.copyfile(REAL_MANIFEST, man_path)
            # fix archive sha to match? For negative cases we may want mismatch; handle per case
    else:
        with open(man_path, "w") as fh:
            json.dump(manifest, fh)
    return out_zip, man_path


# 1. Missing required file
def c1(tmpdir):
    def mutate(name, data, info):
        if name == "manifest.json":
            return None, None
        return data, info
    z, m = make_base_zip(tmpdir, mutate=mutate)
    return z, m
case("missing required file", c1)

# 2. Missing build manifest
def c2(tmpdir):
    z, m = make_base_zip(tmpdir)
    # point to non-existent manifest
    return z, os.path.join(tmpdir, "nope.json")
case("missing build manifest", c2)

# 3. Wrong recorded SHA
def c3(tmpdir):
    z, m = make_base_zip(tmpdir)
    man = json.load(open(m))
    man["archive_sha256"] = "0" * 64
    with open(m, "w") as fh:
        json.dump(man, fh)
    return z, m
case("wrong recorded SHA", c3)

# 4. Incorrect member hash
def c4(tmpdir):
    z, m = make_base_zip(tmpdir)
    man = json.load(open(m))
    # tamper first member sha
    for mm in man["members"]:
        mm["sha256"] = "0" * 64
        break
    with open(m, "w") as fh:
        json.dump(man, fh)
    return z, m
case("incorrect member hash", c4)

# 5. Duplicate archive paths
def c5(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        # duplicate manifest.json
        zout.writestr("manifest.json", src.read("manifest.json"))
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("duplicate archive paths", c5)

# 6. Path traversal attempt
def c6(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        zout.writestr("../evil.txt", b"x")
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("path traversal attempt", c6)

# 7. Absolute path
def c7(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        zout.writestr("/abs.txt", b"x")
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("absolute path", c7)

# 8. Backslash path
def c8(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        zout.writestr("a\b.txt", b"x")
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("backslash path", c8)

# 9. Case-insensitive path collision
def c9(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        zout.writestr("MANIFEST.JSON", src.read("manifest.json"))
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("case-insensitive path collision", c9)

# 10. Forbidden model file
def c10(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        zout.writestr("model.onnx", b"x")
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("forbidden model file", c10)

# 11. Forbidden runtime file
def c11(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            zout.writestr(info.filename, src.read(info.filename))
        zout.writestr("engine.js", b"x")
    src.close()
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man
case("forbidden runtime file", c11)

# 12. Incorrect manifest permission (manifest.json in zip with offscreen perm)
def c12(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    src = zipfile.ZipFile(REAL_ZIP)
    man_json = json.loads(src.read("manifest.json"))
    man_json["permissions"] = ["storage", "offscreen"]
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in src.infolist():
            if info.filename == "manifest.json":
                zout.writestr("manifest.json", json.dumps(man_json))
            else:
                zout.writestr(info.filename, src.read(info.filename))
    src.close()
    mpath = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, mpath)
    return out_zip, mpath


def c12(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    man_json = json.loads(REAL_MEMBERS["manifest.json"])
    man_json["permissions"] = ["storage", "offscreen"]
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for nm, data in REAL_MEMBERS.items():
            if nm == "manifest.json":
                zout.writestr("manifest.json", json.dumps(man_json))
            else:
                zout.writestr(nm, data)
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man


def c13(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    man_json = json.loads(REAL_MEMBERS["manifest.json"])
    man_json["description"] = "AI image detection is active and included."
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for nm, data in REAL_MEMBERS.items():
            if nm == "manifest.json":
                zout.writestr("manifest.json", json.dumps(man_json))
            else:
                zout.writestr(nm, data)
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man


def c14(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for nm, data in REAL_MEMBERS.items():
            if nm == "content.js":
                zout.writestr("content.js", data.decode("utf-8") + '\nimport "./nope_missing.js";\n')
            else:
                zout.writestr(nm, data)
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man


def c15(tmpdir):
    data = open(REAL_ZIP, "rb").read()
    ba = bytearray(data)
    ba[len(ba) // 2] ^= 0xFF
    out_zip = os.path.join(tmpdir, "test.zip")
    with open(out_zip, "wb") as fh:
        fh.write(ba)
    man = os.path.join(tmpdir, "m.json")
    shutil.copyfile(REAL_MANIFEST, man)
    return out_zip, man


case("incorrect manifest permission", c12)
case("misleading AI description", c13)
case("missing JavaScript dependency", c14)
case("corrupt ZIP CRC", c15)


def cpos(tmpdir):
    return REAL_ZIP, REAL_MANIFEST



# 16. Visible-text keyword scope must remain opt-in, with valid archive hashes.
# This mutates only a harmless dashboard checkbox in the synthetic test ZIP.
def c16(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    dashboard = REAL_MEMBERS.get("dashboard.html")
    if dashboard is None:
        raise RuntimeError("dashboard.html missing from baseline fixture")
    original = dashboard.decode("utf-8")
    unchecked = 'value="visible_text" class="kwScope" />'
    checked = 'value="visible_text" class="kwScope" checked />'
    if original.count(unchecked) != 1:
        raise RuntimeError("expected exactly one unchecked visible-text scope control")
    mutated = original.replace(unchecked, checked, 1).encode("utf-8")
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in REAL_MEMBERS.items():
            zout.writestr(name, mutated if name == "dashboard.html" else data)

    # Keep the sidecar internally consistent so rejection must come from the
    # privacy assertion, not from a stale archive or member checksum.
    with open(REAL_MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)
    with open(out_zip, "rb") as fh:
        manifest["archive_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    manifest["archive_file_count"] = len(REAL_MEMBERS)
    member_entries = manifest.get("members")
    if member_entries is None:
        member_entries = manifest.get("files")
    if not isinstance(member_entries, list):
        raise RuntimeError("build manifest has no members/files list")
    updated_entries = []
    for entry in member_entries:
        path = entry.get("path") if isinstance(entry, dict) else entry
        if path not in REAL_MEMBERS:
            raise RuntimeError(f"manifest references unknown archive member: {path}")
        if isinstance(entry, dict):
            item = dict(entry)
            data = mutated if path == "dashboard.html" else REAL_MEMBERS[path]
            item["size"] = len(data)
            item["sha256"] = hashlib.sha256(data).hexdigest()
            updated_entries.append(item)
        else:
            updated_entries.append(entry)
    if "members" in manifest:
        manifest["members"] = updated_entries
    else:
        manifest["files"] = updated_entries
    manifest_path = os.path.join(tmpdir, "test-build-manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh)
    return out_zip, manifest_path

case(
    "c16: checked visible-text scope rejected with valid package hashes",
    c16,
    expected_failure_text="FAIL visible-text keyword scope is opt-in by default",
)

case("real zip passes (positive)", cpos, expect_fail=False)

print("\nRESULT: " + str(passed) + " passed, " + str(failed) + " failed")
sys.exit(0 if failed == 0 else 1)


// 17. Removing the visible-text warning must be rejected even when all ZIP hashes are valid.
def c17(tmpdir):
    out_zip = os.path.join(tmpdir, "test.zip")
    dashboard = REAL_MEMBERS.get("dashboard.html")
    if dashboard is None:
        raise RuntimeError("dashboard.html missing from baseline fixture")
    original = dashboard.decode("utf-8")
    required_warning = "Visible-text scanning is off by default."
    if original.count(required_warning) != 1:
        raise RuntimeError("expected exactly one visible-text default warning")
    mutated = original.replace(required_warning, "Visible-text scanning is a configurable option.", 1).encode("utf-8")
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in REAL_MEMBERS.items():
            zout.writestr(name, mutated if name == "dashboard.html" else data)

    with open(REAL_MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)
    with open(out_zip, "rb") as fh:
        manifest["archive_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    manifest["archive_file_count"] = len(REAL_MEMBERS)
    member_entries = manifest.get("members")
    if member_entries is None:
        member_entries = manifest.get("files")
    if not isinstance(member_entries, list):
        raise RuntimeError("build manifest has no members/files list")
    updated_entries = []
    for entry in member_entries:
        path = entry.get("path") if isinstance(entry, dict) else entry
        if path not in REAL_MEMBERS:
            raise RuntimeError(f"manifest references unknown archive member: {path}")
        if isinstance(entry, dict):
            item = dict(entry)
            data = mutated if path == "dashboard.html" else REAL_MEMBERS[path]
            item["size"] = len(data)
            item["sha256"] = hashlib.sha256(data).hexdigest()
            updated_entries.append(item)
        else:
            updated_entries.append(entry)
    if "members" in manifest:
        manifest["members"] = updated_entries
    else:
        manifest["files"] = updated_entries
    manifest_path = os.path.join(tmpdir, "test-build-manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh)
    return out_zip, manifest_path

case(
    "c17: missing visible-text privacy warning rejected with valid package hashes",
    c17,
    expected_failure_text="FAIL visible-text scan warning is present beside keyword controls",
)
