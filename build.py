"""Build the PornGuard AI extension.

No Node.js is needed. Everything is downloaded or copied into extension/.

Commands (run from the repository folder):
    python build.py model-free-candidate  build a model-free review candidate
    python build.py dev                   make an unpacked model-free dev copy
    python build.py deps                  download model/runtime for owner testing
    python build.py check                 validate local model-backed files only
    python build.py private-ai-zip        make an owner-testing-only ZIP
    python build.py zip                   public full-AI ZIP; BLOCKED until formal approval

The unresolved NudeNet model is never authorised for public redistribution by
this script's default configuration. A successful local integrity check is
not a licence grant. The model-free candidate is not automatically cleared for
store submission; review the remaining third-party data licences and release gates.
"""

from __future__ import annotations

import argparse
import hashlib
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
MODEL_SHA256 = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
LICENSING_POLICY_PATH = os.path.join(BASE, "licensing_policy.json")
MODEL_APPROVAL_PATH = os.path.join(BASE, "MODEL_REDISTRIBUTION_APPROVAL.json")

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
    print("PRIVATE / OWNER-CONTROLLED TESTING ONLY: downloading a model does not grant redistribution rights.")
    print("NudeNet licensing status: UNRESOLVED. Do not share a model-containing build.\n")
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


def cmd_check(_: argparse.Namespace) -> int:
    problems = []

    manifest_path = os.path.join(EXT, "manifest.json")
    try:
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL manifest.json is not valid JSON: {exc}")
        return 1

    for name in missing_required():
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

    if problems:
        print("\nFAIL")
        for item in problems:
            print(f"  - {item}")
        return 1
    print("\nPRIVATE AI PACKAGE CHECK: PASS")
    print("This check validates local package integrity only. It does NOT approve public redistribution.")
    return 0


def missing_required() -> list[str]:
    return [name for name in REQUIRED_IN_PACKAGE if not os.path.exists(os.path.join(EXT, name))]


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def model_redistribution_approval_errors() -> list[str]:
    """Require both a deliberate policy clearance and artifact-specific evidence."""
    errors: list[str] = []
    try:
        with open(LICENSING_POLICY_PATH, encoding="utf-8") as fh:
            policy = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        return [f"licensing policy missing or invalid: {exc}"]

    model = policy.get("model", {})
    if model.get("license_status") != "cleared":
        errors.append("licensing_policy.json does not mark the exact NudeNet artifact as cleared")
    if model.get("public_redistribution_allowed") is not True:
        errors.append("licensing_policy.json does not explicitly allow public redistribution")
    if model.get("sha256") != MODEL_SHA256:
        errors.append("licensing policy model hash does not match the frozen artifact hash")
    policy_spdx = model.get("spdx")
    if not isinstance(policy_spdx, str) or policy_spdx.strip().upper() in {"", "UNRESOLVED", "UNKNOWN", "NOASSERTION"}:
        errors.append("licensing policy must name a specific SPDX licence")
    if model.get("training_data_rights_status") != "cleared":
        errors.append("licensing policy must explicitly clear or resolve training-data rights")

    try:
        with open(MODEL_APPROVAL_PATH, encoding="utf-8") as fh:
            approval = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        return errors + [f"MODEL_REDISTRIBUTION_APPROVAL.json missing or invalid: {exc}"]

    expected = {
        "status": "approved",
        "artifact_sha256": MODEL_SHA256,
        "written_redistribution_permission": True,
        "qualified_legal_review": True,
    }
    for key, value in expected.items():
        if approval.get(key) != value:
            errors.append(f"model approval field {key!r} must equal {value!r}")

    for key in (
        "license_spdx", "rights_holder", "grantor", "evidence_reference",
        "reviewer", "review_date", "license_text_path",
        "permission_evidence_path", "permission_evidence_sha256",
        "legal_review_evidence_path", "legal_review_evidence_sha256",
    ):
        if not isinstance(approval.get(key), str) or not approval[key].strip():
            errors.append(f"model approval field {key!r} is required")
    approval_spdx = approval.get("license_spdx")
    if str(approval_spdx or "").upper() in {"UNRESOLVED", "UNKNOWN", "NOASSERTION"}:
        errors.append("model approval must identify a specific licence, not an unresolved value")
    if isinstance(policy_spdx, str) and isinstance(approval_spdx, str) and policy_spdx.strip().upper() != approval_spdx.strip().upper():
        errors.append("policy SPDX licence and artifact approval SPDX licence do not match")
    if approval.get("training_data_rights_cleared") is not True:
        errors.append("artifact approval must explicitly confirm training-data rights were reviewed and cleared")
    scope = approval.get("permission_scope")
    if not isinstance(scope, list) or "public_redistribution" not in scope:
        errors.append("model approval permission_scope must include public_redistribution")

    def checked_evidence(
        path_key: str,
        hash_key: str,
        description: str,
        required_root: str | None = None,
    ) -> None:
        if required_root is None:
            required_root = BASE
        rel_path = approval.get(path_key)
        expected_hash = approval.get(hash_key)
        if not isinstance(rel_path, str) or not rel_path.strip():
            errors.append(f"{description} evidence path is required")
            return
        candidate = os.path.realpath(os.path.join(BASE, rel_path))
        root_abs = os.path.realpath(required_root)
        try:
            inside = os.path.commonpath([root_abs, candidate]) == root_abs and candidate != root_abs
        except ValueError:
            inside = False
        if not inside or not os.path.isfile(candidate):
            errors.append(f"{description} evidence file must exist inside {required_root}")
            return
        if not isinstance(expected_hash, str) or not expected_hash.strip():
            errors.append(f"{description} evidence SHA-256 is required")
        elif sha256_file(candidate) != expected_hash.lower():
            errors.append(f"{description} evidence SHA-256 does not match the file")

    # The upstream licence text must ship with the public extension package.
    checked_evidence("license_text_path", "license_text_sha256", "Upstream licence text", EXT)
    checked_evidence("permission_evidence_path", "permission_evidence_sha256", "Written redistribution permission")
    checked_evidence("legal_review_evidence_path", "legal_review_evidence_sha256", "Qualified legal review")
    return errors


def find_forbidden_model_assets(root: str) -> list[str]:
    """Return model/runtime artifacts that must not enter a model-free package."""
    forbidden: list[str] = []
    forbidden_dirs = {"models", "vendor"}
    forbidden_files = {"engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"}
    forbidden_suffixes = {
        ".onnx", ".wasm", ".mjs", ".bin", ".pt", ".pth", ".weights",
        ".ckpt", ".safetensors", ".tflite", ".pb",
    }
    for current, dirs, files in os.walk(root):
        rel_current = os.path.relpath(current, root)
        kept_dirs = []
        for directory in dirs:
            if directory.lower() in forbidden_dirs:
                forbidden.append(os.path.join(rel_current, directory))
            else:
                kept_dirs.append(directory)
        dirs[:] = kept_dirs
        for filename in files:
            rel = os.path.join(rel_current, filename)
            if filename in forbidden_files or os.path.splitext(filename.lower())[1] in forbidden_suffixes:
                forbidden.append(rel)
    return forbidden


def write_extension_zip(source_extension: str, output_path: str) -> int:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    temporary = output_path + ".part"
    count = 0
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for root, dirs, files in os.walk(source_extension):
                dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", "node_modules"})
                for name in sorted(files):
                    if name.endswith((".map", ".part")) or name.startswith("."):
                        continue
                    full = os.path.join(root, name)
                    zf.write(full, os.path.relpath(full, source_extension).replace(os.sep, "/"))
                    count += 1
        os.replace(temporary, output_path)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)
    return count


def cmd_zip(_: argparse.Namespace) -> int:
    """Public full-AI package; fail closed until the exact model is cleared."""
    errors = model_redistribution_approval_errors()
    if errors:
        print("BLOCKED: public full-AI ZIP is not authorised.")
        for item in errors:
            print(f"  - {item}")
        print("Use 'python build.py model-free-candidate' for a review candidate, or")
        print("'python build.py private-ai-zip' for an owner-controlled test archive.")
        return 2

    code = cmd_check(None)
    if code:
        return code
    model_path = os.path.join(MODELS, MODEL_NAME)
    if not os.path.isfile(model_path) or sha256_file(model_path) != MODEL_SHA256:
        print("BLOCKED: the packaged model is missing or its SHA-256 differs from the approved artifact.")
        return 2
    with open(os.path.join(EXT, "manifest.json"), encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    out = os.path.join(DIST, "public", f"pornguard-ai-{version}-public-full-ai.zip")
    count = write_extension_zip(EXT, out)
    print(f"wrote {os.path.relpath(out, BASE)}: {count} files")
    print("The ZIP passed the repository's licence gate. This is not store approval or legal advice.")
    return 0


def cmd_private_zip(_: argparse.Namespace) -> int:
    """Create a clearly labelled local test archive without implying redistribution rights."""
    code = cmd_check(None)
    if code:
        return code
    model_path = os.path.join(MODELS, MODEL_NAME)
    if not os.path.isfile(model_path):
        print(f"FAIL private AI test archive: missing models/{MODEL_NAME}")
        return 1
    actual_hash = sha256_file(model_path)
    if actual_hash != MODEL_SHA256:
        print(f"FAIL private AI test archive: model SHA-256 mismatch: {actual_hash}")
        return 1
    with open(os.path.join(EXT, "manifest.json"), encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    out = os.path.join(DIST, "private-testing", f"pornguard-ai-{version}-private-testing.zip")
    count = write_extension_zip(EXT, out)
    print(f"wrote {os.path.relpath(out, BASE)}: {count} files")
    print("PERSONAL/OWNER-CONTROLLED TESTING ONLY — NOT CLEARED FOR REDISTRIBUTION.")
    return 0


def cmd_model_free_candidate(args: argparse.Namespace) -> int:
    """Create a model-free review candidate; it is not automatically store-approved."""
    out_dir = os.path.abspath(args.out) if getattr(args, "out", "") else os.path.join(DIST, "staging", "model-free-candidate")
    code = cmd_dev(argparse.Namespace(out=out_dir))
    if code:
        return code

    ext_out = os.path.join(out_dir, "extension")
    manifest_path = os.path.join(ext_out, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    manifest["name"] = "PornGuard AI - Model-Free Candidate"
    manifest["description"] = "Blocks listed sites and URL keywords. AI image and video detection are not included."
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    onboarding_path = os.path.join(ext_out, "onboarding.html")
    with open(onboarding_path, encoding="utf-8") as fh:
        onboarding = fh.read()
    onboarding = onboarding.replace("Development build", "Model-free candidate")
    onboarding = onboarding.replace("This is a development build", "This is a model-free candidate")
    with open(onboarding_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(onboarding)

    # The PSL snapshot is still shipped as psl_data.js. Its licence must not be
    # lost merely because the larger vendor/ directory is excluded.
    psl_source = os.path.join(EXT, "vendor", "public_suffix_list", "LICENSE")
    if not os.path.isfile(psl_source):
        print("FAIL: Public Suffix List licence source is missing.")
        return 1
    third_party_dir = os.path.join(ext_out, "third_party_licenses")
    os.makedirs(third_party_dir, exist_ok=True)
    shutil.copyfile(psl_source, os.path.join(third_party_dir, "public_suffix_list-LICENSE.txt"))

    # Remove notices for libraries that are not present in this model-free profile.
    for filename in (
        "onnxruntime-LICENSE.txt",
        "onnxruntime-ThirdPartyNotices.txt",
        "emscripten-LICENSE.txt",
        "musl-COPYRIGHT.txt",
        "onnx-LICENSE.txt",
    ):
        path = os.path.join(third_party_dir, filename)
        if os.path.isfile(path):
            os.remove(path)

    candidate_readme = """# PornGuard AI — model-free review candidate

This archive is a V031 model-free review candidate, not an approved store release.

Included: website/domain filtering, packaged block lists, custom rules and URL keyword filtering.
Not included: NudeNet model weights, ONNX Runtime, AI image detection or video-frame analysis.

The NudeNet model licence remains UNRESOLVED. This candidate excludes the model and
its inference runtime. That exclusion does not, by itself, clear the licences of
the remaining project code, compiled domain lists, Public Suffix List data or
other third-party material. Complete the applicable legal, privacy, security,
Chrome/Edge and store reviews before any public distribution or submission.

The extension source is under AGPL-3.0. See the packaged LICENSE and
THIRD_PARTY_NOTICES.md. This candidate makes no accuracy or completeness claim.
"""
    with open(os.path.join(out_dir, "MODEL_FREE_CANDIDATE_REVIEW.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(candidate_readme)

    with open(os.path.join(ext_out, "ai_config.js"), encoding="utf-8") as fh:
        ai_config = fh.read()
    if 'provider: "none"' not in ai_config or "MODEL_FREE = true" not in ai_config:
        print("FAIL: model-free AI configuration was not generated.")
        return 1
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    if "offscreen" in manifest.get("permissions", []):
        print("FAIL: model-free manifest still requests offscreen permission.")
        return 1
    csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
    if "wasm-unsafe-eval" in csp:
        print("FAIL: model-free manifest still permits WebAssembly execution.")
        return 1
    forbidden = find_forbidden_model_assets(ext_out)
    if forbidden:
        print("FAIL: model-free candidate contains forbidden model/runtime assets:")
        for name in forbidden:
            print(f"  - {name}")
        return 1

    required = [
        "manifest.json", "LICENSE", "THIRD_PARTY_NOTICES.md",
        "third_party_licenses/public_suffix_list-LICENSE.txt",
        "third_party_licenses/StevenBlack-hosts-license.txt",
        "third_party_licenses/oisd-LICENSE.txt",
    ]
    missing = [name for name in required if not os.path.isfile(os.path.join(ext_out, name))]
    if missing:
        print("FAIL: model-free candidate is missing required notices:")
        for name in missing:
            print(f"  - {name}")
        return 1

    with open(manifest_path, encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    output_zip = os.path.abspath(args.zip_out) if getattr(args, "zip_out", "") else os.path.join(DIST, f"pornguard-ai-{version}-model-free-review-candidate.zip")
    count = write_extension_zip(ext_out, output_zip)
    print(f"wrote {os.path.relpath(output_zip, BASE)}: {count} files")
    print("MODEL-FREE REVIEW CANDIDATE ONLY — not automatically cleared for public distribution or store submission.")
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


DEV_NOTICES = '''# Third-party notices for the PornGuard AI model-free build

This profile contains no NudeNet model weights and no ONNX Runtime files.
AI image detection and video-frame analysis are unavailable.

## NudeNet model — licence status: UNRESOLVED / BLOCKED

The separate model-backed development package contains the NudeNet 320n model
(models/nudenet-320n.onnx, SHA-256 c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f).
Its exact weight licence and training-data rights remain unresolved. It is not
included in this model-free profile. This notice records exclusion; it does not
grant rights to redistribute the model or clear the remaining package contents.

## Public Suffix List

The domain normalizer uses a pinned Public Suffix List snapshot under MPL-2.0.
Source: https://github.com/publicsuffix/list, commit d55ac0cfb7319178f9a0fa26a12a5d259a553226.
The snapshot is compiled into psl_data.js. Its licence text is included as
third_party_licenses/public_suffix_list-LICENSE.txt.

## Adult domain lists

The packaged adult-domain rules include these upstream sources:

- StevenBlack/hosts porn-only (MIT plus applicable upstream source licences).
  Licence text: third_party_licenses/StevenBlack-hosts-license.txt.
- oisd nsfw (GPL-3.0).
  Licence text: third_party_licenses/oisd-LICENSE.txt.

The merged data and its source-specific obligations require review for the
exact generated list before public distribution. See the component inventory
and model provenance records in the repository.

## Project licence

PornGuard AI source code is licensed under the GNU AGPL-3.0. See LICENSE.

This file is specific to the model-free profile. It does not describe the
contents of the model-backed private-testing archive.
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

    # psl_data.js is retained in model-free builds, so its MPL-2.0 licence
    # must be copied out of the excluded vendor/ tree into the package.
    psl_source = os.path.join(EXT, "vendor", "public_suffix_list", "LICENSE")
    if not os.path.isfile(psl_source):
        print("FAIL model-free copy: Public Suffix List licence source is missing.")
        return 1
    third_party_dir = os.path.join(ext_out, "third_party_licenses")
    os.makedirs(third_party_dir, exist_ok=True)
    shutil.copyfile(psl_source, os.path.join(third_party_dir, "public_suffix_list-LICENSE.txt"))

    # Avoid carrying notices for runtime libraries that this profile excludes.
    for filename in (
        "onnxruntime-LICENSE.txt",
        "onnxruntime-ThirdPartyNotices.txt",
        "emscripten-LICENSE.txt",
        "musl-COPYRIGHT.txt",
        "onnx-LICENSE.txt",
    ):
        unused_notice = os.path.join(third_party_dir, filename)
        if os.path.isfile(unused_notice):
            os.remove(unused_notice)

    forbidden = [name for name in ("models", "vendor", "engine.js", "model_nudenet.js") if os.path.exists(os.path.join(ext_out, name))]
    if forbidden:
        print(f"FAIL model-free copy contains model files: {', '.join(forbidden)}")
        return 1
    count = sum(len(files) for _, _, files in os.walk(ext_out))
    print(f"wrote model-free development copy: {os.path.relpath(out, BASE)} ({count} files in extension/)")
    print("no model weights, no ONNX Runtime, no release ZIP")
    return 0



def cmd_all(_: argparse.Namespace) -> int:
    print("BLOCKED: the legacy all command downloads and packages the unresolved NudeNet model.")
    print("Use 'python build.py model-free-candidate' for a model-free review candidate.")
    print("Use 'python build.py deps' followed by 'python build.py private-ai-zip' only for owner-controlled testing.")
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="PornGuard AI licence-aware build")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, fn in (
        ("deps", cmd_deps),
        ("check", cmd_check),
        ("zip", cmd_zip),
        ("all", cmd_all),
        ("private-ai-zip", cmd_private_zip),
    ):
        sub.add_parser(name).set_defaults(func=fn)

    dev = sub.add_parser("dev")
    dev.add_argument("--out", default="", help="output folder (default: dev/model-free)")
    dev.set_defaults(func=cmd_dev)

    candidate = sub.add_parser("model-free-candidate")
    candidate.add_argument("--out", default="", help="staging folder for the model-free candidate")
    candidate.add_argument("--zip-out", default="", help="optional output ZIP path")
    candidate.set_defaults(func=cmd_model_free_candidate)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
