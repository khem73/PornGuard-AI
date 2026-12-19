"""Build the PornGuard AI extension.

No Node.js is needed. Everything is downloaded or copied into extension/.

Commands (run from the guardian folder):
    python build.py deps    download ONNX Runtime Web and copy the model
    python build.py check   verify the package before you upload it
    python build.py zip     make dist/guardian-<version>.zip for the stores
    python build.py all     deps, check and zip
    python build.py dev     make an unpacked model-free development copy
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import urllib.request
import zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.join(BASE, "extension")
VENDOR = os.path.join(EXT, "vendor", "ort")
MODELS = os.path.join(EXT, "models")
DIST = os.path.join(BASE, "dist")

# Pinned on purpose: the store build must not change behind our back.
ORT_VERSION = "1.31.1"
ORT_BASE = f"https://cdn.jsdelivr.net/npm/onnxruntime-web@{ORT_VERSION}/dist/"
# The wasm-only build has no WebGPU code and no `new Function`, so it passes
# the Manifest V3 content security policy.
ORT_FILES = [
    "ort.wasm.min.mjs",           # library (about 54 KB)
    "ort-wasm-simd-threaded.mjs",  # loader glue (about 25 KB)
    "ort-wasm-simd-threaded.wasm",  # engine (about 15 MB)
]

BLOCKLIST_SRC = os.path.join(BASE, "blocklist.txt")  # packaged as blocklist.txt
MODEL_NAME = "nudenet-320n.onnx"
MODEL_URL = (
    "https://github.com/notAI-tech/NudeNet/releases/download/v3.4-weights/320n.onnx"
)

REQUIRED_IN_PACKAGE = [
    "manifest.json",
    "background.js",
    "content.js",
    "content.css",
    "popup.html",
    "popup.js",
    "options.html",
    "options.js",
    "dashboard.html",
    "dashboard.js",
    "blocked.html",
    "blocked.js",
    "onboarding.html",
    "onboarding.js",
    "settings.js",
    "commitment.js",
    "site_export.js",
    "shorts_settings.js",
    "activity.js",
    "ai_status.js",
    "rules.js",
    "policy.js",
    "evidence.js",
    "queue.js",
    "domains.js",
    "psl_data.js",
    "keywords.js",
    "ai_config.js",
    "model_nudenet.js",
    "categories.json",
    "blocklist.txt",
    "blocklist-meta.json",
    "rules/adult.json",
    # The AI engine. It is not optional: without it the extension cannot see
    # a picture, so the zip step refuses to run.
    "offscreen.html",
    "offscreen.js",
    "engine.js",
    "policy.js",
    "evidence.js",
    "queue.js",
    "provider_factory.js",
    "icons/icon16.png",
    "icons/icon32.png",
    "icons/icon48.png",
    "icons/icon128.png",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "vendor/public_suffix_list/LICENSE",
    f"models/{MODEL_NAME}",
] + [f"vendor/ort/{name}" for name in ORT_FILES]


# Files that only exist in a model-backed (AI) build. A public model-free build
# must not contain any of these.
AI_ENGINE_FILES = {
    "offscreen.html", "offscreen.js", "engine.js", "model_nudenet.js",
    "provider_factory.js",
}
MODEL_RUNTIME_FILES = [f"models/{MODEL_NAME}"] + [f"vendor/ort/{name}" for name in ORT_FILES]
FORBIDDEN_PUBLIC = AI_ENGINE_FILES | set(MODEL_RUNTIME_FILES)

# Historical name kept for compatibility; this is the model-backed required set.
REQUIRED_MODEL_BACKED = list(REQUIRED_IN_PACKAGE)


def required_files(profile: str) -> list[str]:
    if profile == "public":
        return [name for name in REQUIRED_MODEL_BACKED if name not in FORBIDDEN_PUBLIC]
    return list(REQUIRED_MODEL_BACKED)


def download(url: str, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) > 1024:
        print(f"  keep   {os.path.relpath(path, BASE)} ({human(os.path.getsize(path))})")
        return
    print(f"  fetch  {url}")
    tmp = path + ".part"
    with urllib.request.urlopen(url, timeout=120) as resp, open(tmp, "wb") as fh:
        shutil.copyfileobj(resp, fh)
    os.replace(tmp, path)
    print(f"  wrote  {os.path.relpath(path, BASE)} ({human(os.path.getsize(path))})")


def find_local_model() -> str | None:
    """Look for the model that the Python package already downloaded."""
    candidates = []
    try:
        import nudenet  # noqa: F401  (only to find the package folder)

        candidates.append(os.path.join(os.path.dirname(nudenet.__file__), "320n.onnx"))
    except Exception:
        pass
    candidates.append(os.path.join(os.path.expanduser("~"), ".nudenet", "320n.onnx"))
    for path in candidates:
        if os.path.exists(path) and os.path.getsize(path) > 1024:
            return path
    return None


def cmd_deps(_: argparse.Namespace) -> int:
    print(f"ONNX Runtime Web {ORT_VERSION}")
    for name in ORT_FILES:
        download(ORT_BASE + name, os.path.join(VENDOR, name))

    target = os.path.join(MODELS, MODEL_NAME)
    local = find_local_model()
    if local and not os.path.exists(target):
        os.makedirs(MODELS, exist_ok=True)
        shutil.copyfile(local, target)
        print(f"  copy   {local}")
        print(f"  wrote  {os.path.relpath(target, BASE)} ({human(os.path.getsize(target))})")
    else:
        download(MODEL_URL, target)

    target_list = os.path.join(EXT, "blocklist.txt")
    shutil.copyfile(BLOCKLIST_SRC, target_list)
    print(f"  copy   blocklist.txt ({count_domains(target_list)} domains)")

    print(f"\ntotal extension size: {human(folder_size(EXT))}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    profile = getattr(args, "profile", "public") or "public"
    problems = []
    print(f"build profile: {profile}")

    manifest_path = os.path.join(EXT, "manifest.json")
    try:
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL manifest.json is not valid JSON: {exc}")
        return 1

    for name in missing_required(profile):
        problems.append(f"missing file: {name}")

    csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
    if "wasm-unsafe-eval" not in csp:
        problems.append("manifest: content_security_policy has no 'wasm-unsafe-eval'")
    if "unsafe-eval" in csp.replace("wasm-unsafe-eval", ""):
        problems.append("manifest: content_security_policy uses 'unsafe-eval' (rejected by stores)")
    if not manifest.get("icons"):
        problems.append("manifest: no icons")
    if not manifest.get("minimum_chrome_version"):
        problems.append("manifest: no minimum_chrome_version")
    if "offscreen" not in manifest.get("permissions", []):
        problems.append("manifest: 'offscreen' permission is missing (needed for the AI)")

    description = manifest.get("description", "")
    if len(description) > 132:
        problems.append(f"manifest: description is {len(description)} characters (max 132)")

    # Store rule: all code ships inside the package. No eval, no remote script.
    for name in (
        "background.js", "content.js", "popup.js", "options.js", "blocked.js",
        "offscreen.js", "engine.js", "policy.js", "settings.js", "rules.js", "onboarding.js",
    ):
        path = os.path.join(EXT, name)
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8").read()
        for bad in ("eval(", "new Function(", "document.write("):
            if bad in text:
                problems.append(f"{name}: contains {bad} (store policy risk)")
        if "http://" in text or "https://" in text:
            print(f"  note   {name} has a URL; check that it is data, not code")

    options_page = manifest.get("options_ui", {}).get("page")
    if options_page != "options.html":
        problems.append("manifest: options_ui.page must be options.html")
    try:
        with open(os.path.join(EXT, "categories.json"), encoding="utf-8") as fh:
            cats = json.load(fh)
        if len(cats) < 4:
            problems.append(f"categories.json has {len(cats)} groups (need 4)")
    except Exception as exc:  # noqa: BLE001
        problems.append(f"categories.json is not valid JSON: {exc}")

    domains = count_domains(os.path.join(EXT, "blocklist.txt"))
    if domains < 50:
        problems.append(f"blocklist.txt has {domains} domains (run: python build.py deps)")
    try:
        with open(os.path.join(EXT, "blocklist-meta.json"), encoding="utf-8") as fh:
            big = json.load(fh)
        if big.get("count", 0) < 1000:
            problems.append("blocklist-meta.json has too few domains (run: python tools/make_big_list.py)")
        else:
            print(f"blocked sites: {domains} curated + {big['count']} in the big ruleset ({big['rules']} rules)")
    except Exception as exc:  # noqa: BLE001
        problems.append(f"blocklist-meta.json is missing or not valid JSON: {exc}")

    if not manifest.get("declarative_net_request", {}).get("rule_resources"):
        problems.append("manifest.json has no declarative_net_request rule_resources")

    size = folder_size(EXT)
    print(f"package size: {human(size)}")
    if size > 900 * 1024 * 1024:
        problems.append("package is over 900 MB")
    if os.path.exists(os.path.join(MODELS, MODEL_NAME)):
        print(f"model size:   {human(os.path.getsize(os.path.join(MODELS, MODEL_NAME)))}")
    print(f"version:      {manifest.get('version')}")

    # Profile-specific distribution gates.
    if profile == "public":
        for name in FORBIDDEN_PUBLIC:
            if os.path.exists(os.path.join(EXT, name)):
                problems.append(f"public profile refuses restricted asset: {name}")
        # Notices must disclose NudeNet status.
        notices_path = os.path.join(EXT, "THIRD_PARTY_NOTICES.md")
        if os.path.exists(notices_path):
            txt = open(notices_path, encoding="utf-8").read()
            for kw in ("NudeNet", "UNRESOLVED"):
                if kw not in txt:
                    problems.append(f"public profile notices missing keyword: {kw}")
    elif profile == "private-testing":
        if os.environ.get("PORNGUARD_PRIVATE_TESTING") != "1":
            problems.append("private-testing profile requires PORNGUARD_PRIVATE_TESTING=1 (deliberate opt-in)")
        if not os.path.exists(os.path.join(EXT, f"models/{MODEL_NAME}")):
            problems.append("private-testing profile requires the model file")
    elif profile == "model-backed":
        approval_path = os.path.join(BASE, "model_approval.json")
        if not os.path.exists(approval_path):
            problems.append("model-backed profile requires model_approval.json (fails closed)")
        else:
            try:
                with open(approval_path, encoding="utf-8") as fh:
                    approval = json.load(fh)
            except Exception as exc:  # noqa: BLE001
                problems.append(f"model_approval.json invalid: {exc}")
                approval = {}
            for field in ("model_spdx", "training_data_cleared", "model_licence_verified"):
                if not approval.get(field):
                    problems.append(f"model_approval.json missing or false: {field}")
            if approval.get("model_spdx") and approval.get("model_spdx") not in ("AGPL-3.0", "MIT", "Apache-2.0"):
                # SPDX must be one of the known verified identifiers; unknown fails.
                problems.append(f"model_approval.json has unverified SPDX: {approval.get('model_spdx')}")
    else:
        problems.append(f"unknown build profile: {profile}")

    if problems:
        print("\nFAIL")
        for item in problems:
            print(f"  - {item}")
        return 1
    print("\nOK: the package looks ready to zip")
    return 0


def missing_required(profile: str = "public") -> list[str]:
    return [name for name in required_files(profile) if not os.path.exists(os.path.join(EXT, name))]


def cmd_zip(args: argparse.Namespace) -> int:
    profile = getattr(args, "profile", "public") or "public"
    print(f"build profile: {profile}")
    missing = missing_required(profile)
    if missing:
        print("FAIL cannot zip: the package is not complete")
        for name in missing:
            print(f"  - missing {name}")
        if any(n.startswith(("offscreen", "engine")) for n in missing):
            print("  the AI engine is missing, so the zip would have no detector")
        return 1

    # Profile gates for zip (mirror check).
    if profile == "public":
        for name in FORBIDDEN_PUBLIC:
            if os.path.exists(os.path.join(EXT, name)):
                print(f"FAIL cannot zip: public profile refuses restricted asset: {name}")
                return 1
    elif profile == "private-testing":
        if os.environ.get("PORNGUARD_PRIVATE_TESTING") != "1":
            print("FAIL cannot zip: private-testing requires PORNGUARD_PRIVATE_TESTING=1")
            return 1
    elif profile == "model-backed":
        approval_path = os.path.join(BASE, "model_approval.json")
        if not os.path.exists(approval_path):
            print("FAIL cannot zip: model-backed requires model_approval.json")
            return 1
        try:
            with open(approval_path, encoding="utf-8") as fh:
                approval = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL cannot zip: invalid model_approval.json: {exc}")
            return 1
        for field in ("model_spdx", "training_data_cleared", "model_licence_verified"):
            if not approval.get(field):
                print(f"FAIL cannot zip: model_approval.json missing/false: {field}")
                return 1
    else:
        print(f"FAIL unknown profile: {profile}")
        return 1

    with open(os.path.join(EXT, "manifest.json"), encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    os.makedirs(DIST, exist_ok=True)
    suffix = "" if profile == "public" else f"-{profile}"
    out = os.path.join(DIST, f"pornguard-ai-{version}{suffix}.zip")

    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, dirs, files in os.walk(EXT):
            dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", "node_modules"})
            for name in sorted(files):
                if name.endswith((".map", ".part")) or name.startswith("."):
                    continue
                full = os.path.join(root, name)
                zf.write(full, os.path.relpath(full, EXT).replace(os.sep, "/"))
                count += 1

    print(f"wrote {os.path.relpath(out, BASE)}: {count} files, {human(os.path.getsize(out))}")
    return 0


def count_domains(path: str) -> int:
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as fh:
        return sum(
            1
            for line in fh
            if line.strip() and not line.strip().startswith("#") and "." in line
        )


def human(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{size} B"
        size /= 1024
    return f"{size:.1f} GB"


def folder_size(path: str) -> int:
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


DEV_IGNORE = ("models", "vendor", "__pycache__", "engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html")

DEV_CONFIG = '''// Generated by `python build.py dev`. Model-free development copy.
export const AI_CONFIG = {
  provider: "none",
  model: "none",
  modelFile: "",
  runtimeDir: "",
  labelCount: 0,
};
export const MODEL_FREE = true;
export const MODEL_FREE_REASON = "model-not-bundled";
'''

DEV_README = '''# PornGuard AI model-free development build

This folder is an unpacked development copy made by `python build.py dev`.
It contains no model weights and no ONNX Runtime files.

## What works

- Site blocking from the packaged domain lists, categories, safe search,
  custom block/allow lists and URL keyword rules.
- Remote domain updates are disabled in this build. No network fetch is made,
  even when a URL is stored. Signed updates are not implemented yet.

## What is off

- AI image detection and video frame checks. The popup and settings page say
  that AI image detection is unavailable. Pictures are never marked as checked
  or safe.

This mode is not equal to full AI protection. It cannot find adult images on
an unlisted site without an adult domain or URL keyword.

Load the `extension` folder as an unpacked extension in a Chromium browser for
local development. Do not upload it to a store and do not build a release ZIP
from it.
'''


DEV_NOTICES = '''# Third-party notices for the PornGuard AI model-free development build

This model-free development build contains no NudeNet model weights and no
ONNX Runtime files. AI image detection and video analysis are unavailable.

## NudeNet model - licence status: UNRESOLVED / BLOCKED

The full production package bundles the NudeNet 320n model (models/nudenet-320n.onnx,
SHA-256 c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f),
whose weight licence and training-data rights are unresolved. Public distribution
of that package remains blocked pending written rights-holder clarification and
qualified legal review. No model file is included in this model-free development
build, so this build is not subject to the NudeNet redistribution block on its
own; however, any feature that depends on the model is unavailable.

## Public Suffix List

The domain normalizer uses a pinned Public Suffix List snapshot under MPL-2.0.
Source: https://github.com/publicsuffix/list, commit d55ac0cfb7319178f9a0fa26a12a5d259a553226,
snapshot SHA-256 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2.
The vendored snapshot and its MPL-2.0 licence text live in vendor/public_suffix_list/.

## Adult domain lists

The packaged adult-domain lists keep their upstream credits and licences:

- StevenBlack/hosts porn-only (MIT, plus upstream licences). Licence text:
  third_party_licenses/StevenBlack-hosts-license.txt.
- oisd nsfw (GPL-3.0). Licence text: third_party_licenses/oisd-LICENSE.txt.

See the full package notice (extension/THIRD_PARTY_NOTICES.md) for the full
component inventory and licence texts.

## Project licence

PornGuard AI source code is licensed under the GNU AGPL-3.0. See LICENSE.
'''


def cmd_dev(args: argparse.Namespace) -> int:
    out = os.path.abspath(args.out) if getattr(args, "out", "") else os.path.join(BASE, "dev", "model-free")
    ext_out = os.path.join(out, "extension")
    os.makedirs(out, exist_ok=True)
    if os.path.isdir(ext_out):
        shutil.rmtree(ext_out)
    shutil.copytree(EXT, ext_out, ignore=shutil.ignore_patterns(*DEV_IGNORE))

    # Model-free onboarding: do not inherit the full product's image claims.
    onboarding_path = os.path.join(ext_out, "onboarding.html")
    with open(onboarding_path, encoding="utf-8") as fh:
        onboarding = fh.read()
    onboarding = onboarding.replace(
        '<p class="tag">Welcome. You are protected.</p>',
        '<p class="tag">Development build. Site blocking only.</p>',
    )
    old_step = '''              <h3>Adult sites are blocked now</h3>
              <p>
                Adult sites and adult words stop at the block screen. Pictures on other
                sites are checked on your computer, so soft porn on Instagram, Reddit and
                X blurs too. The model loads on the first picture.
              </p>'''
    new_step = '''              <h3>Development build: site blocking only</h3>
              <p>
                This build blocks adult websites and adult words in addresses. Domain
                blocking and keyword filtering work. AI image detection and video
                analysis are unavailable because no model is bundled. Pictures are not
                checked or marked safe. This is a development build, not the full product.
              </p>'''
    if old_step in onboarding:
        onboarding = onboarding.replace(old_step, new_step)
    with open(onboarding_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(onboarding)

    manifest_path = os.path.join(ext_out, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    manifest["name"] = "PornGuard AI - Model-Free Dev"
    manifest["description"] = "Development build: blocks sites and URL keywords. AI image detection is off."
    manifest["permissions"] = [p for p in manifest.get("permissions", []) if p != "offscreen"]
    csp = manifest.get("content_security_policy") or {}
    csp["extension_pages"] = "script-src 'self'; object-src 'self'"
    manifest["content_security_policy"] = csp
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    with open(os.path.join(ext_out, "ai_config.js"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(DEV_CONFIG)
    with open(os.path.join(out, "README_DEV.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(DEV_README)
    with open(os.path.join(ext_out, "THIRD_PARTY_NOTICES.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(DEV_NOTICES)

    forbidden = [name for name in ("models", "vendor", "engine.js", "model_nudenet.js") if os.path.exists(os.path.join(ext_out, name))]
    if forbidden:
        print(f"FAIL model-free copy contains model files: {', '.join(forbidden)}")
        return 1
    count = sum(len(files) for _, _, files in os.walk(ext_out))
    print(f"wrote model-free development copy: {os.path.relpath(out, BASE)} ({count} files in extension/)")
    print("no model weights, no ONNX Runtime, no release ZIP")
    return 0


def cmd_all(args: argparse.Namespace) -> int:
    for step in (cmd_deps, cmd_check, cmd_zip):
        code = step(args)
        if code:
            return code
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="PornGuard AI extension build")
    sub = parser.add_subparsers(dest="command", required=True)
    PROFILE_CHOICES = ("public", "private-testing", "model-backed")
    for name, fn in (
        ("deps", cmd_deps),
        ("check", cmd_check),
        ("zip", cmd_zip),
        ("all", cmd_all),
    ):
        p = sub.add_parser(name)
        if name in ("check", "zip"):
            p.add_argument("--profile", choices=PROFILE_CHOICES, default="public",
                           help="distribution profile (default: public)")
        p.set_defaults(func=fn)
    dev = sub.add_parser("dev")
    dev.add_argument("--out", default="", help="output folder (default: dev/model-free)")
    dev.set_defaults(func=cmd_dev)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
