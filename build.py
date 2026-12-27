"""Build the PornGuard AI extension.

No Node.js is needed. Everything is downloaded or copied into extension/.

Commands (run from the guardian folder):
    python build.py deps [--profile public|private-testing|model-backed]
    python build.py check --profile public|private-testing|model-backed
    python build.py zip --profile public|private-testing|model-backed
    python build.py all   safe public model-free build, check and ZIP
    python build.py dev   unpacked model-free development copy
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import socket
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile

class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


BASE = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.join(BASE, "extension")
VENDOR = os.path.join(EXT, "vendor", "ort")
MODELS = os.path.join(EXT, "models")
DIST = os.path.join(BASE, "dist")
STAGING_ROOT = os.path.join(DIST, "staging")

MODEL_NAME = "notsosafety-nano.onnx"
MODEL_SHA256 = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
MODEL_SIZE = 19870256
MODEL_REVISION = "2b91a4a71e722fd2029d9a6d06f63022a8750fe5"
MODEL_URL = "https://huggingface.co/NotSoCompany/notsosafety-vision-nano/resolve/" + MODEL_REVISION + "/onnx/notsosafety-vision-nano.fp32.onnx"
BLOCKLIST_SRC = os.path.join(BASE, "blocklist.txt")
ORT_VERSION = "1.31.1"
ORT_BASE = f"https://cdn.jsdelivr.net/npm/onnxruntime-web@{ORT_VERSION}/dist/"
ORT_FILES = [
    "ort.wasm.min.mjs",
    "ort-wasm-simd-threaded.mjs",
    "ort-wasm-simd-threaded.wasm",
]

ORT_EXPECTED = {
    "ort.wasm.min.mjs": ("c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234", 53725),
    "ort-wasm-simd-threaded.mjs": ("30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3", 24738),
    "ort-wasm-simd-threaded.wasm": ("4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d", 14848852),
}

# Exact host allowlist for build-time downloads. Redirect destinations are
# validated before every request; no wildcard or parent-domain matching is used.
PERMITTED_DOWNLOAD_HOSTS = {
    "huggingface.co",          # Model resolve endpoint; redirects to Hugging Face CDN.
    "us.aws.cdn.hf.co",        # Observed Hugging Face CDN destination for the pinned model.
    "cdn.jsdelivr.net",        # ONNX Runtime Web package assets.
}
MAX_DOWNLOAD_REDIRECTS = 5

AI_ENGINE_FILES = {
    "offscreen.html", "offscreen.js", "engine.js", "model_notsosafety.js",
}
# provider_factory.js is retained in public builds as a model-free-safe variant.
MODEL_RUNTIME_FILES = [f"models/{MODEL_NAME}"] + [f"vendor/ort/{name}" for name in ORT_FILES]
FORBIDDEN_PUBLIC = AI_ENGINE_FILES | set(MODEL_RUNTIME_FILES)

REQUIRED_MODEL_BACKED = [
    "manifest.json", "background.js", "content.js", "content.css", "popup.html",
    "popup.js", "options.html", "options.js", "dashboard.html", "dashboard.js",
    "blocked.html", "blocked.js", "onboarding.html", "onboarding.js", "settings.js",
    "commitment.js", "site_export.js", "shorts_settings.js", "activity.js",
    "ai_status.js", "rules.js", "policy.js", "evidence.js", "queue.js", "domains.js",
    "psl_data.js", "keywords.js", "ai_config.js", "model_notsosafety.js", "categories.json",
    "blocklist.txt", "blocklist-meta.json", "rules/adult.json", "offscreen.html",
    "offscreen.js", "engine.js", "policy.js", "evidence.js", "queue.js",
    "provider_factory.js", "icons/icon16.png", "icons/icon32.png", "icons/icon48.png",
    "icons/icon128.png", "LICENSE", "THIRD_PARTY_NOTICES.md", "MODIFICATIONS.md",
    "model_provenance.json",
    "DISTRIBUTION_STATUS.json",
    "MODEL_DISTRIBUTION_STATUS.json",
    "vendor/public_suffix_list/LICENSE", f"models/{MODEL_NAME}",
    "third_party_licenses/notsosafety/LICENSE",
    "third_party_licenses/notsosafety/NOTICE",
    "third_party_licenses/notsosafety/CREDITS.jsonl",
] + [f"vendor/ort/{name}" for name in ORT_FILES]

PUBLIC_REQUIRED_EXTRA = [
    "third_party_licenses/public_suffix_list-LICENSE.txt",
    "third_party_licenses/StevenBlack-hosts-license.txt",
    "third_party_licenses/oisd-LICENSE.txt",
]


def required_files(profile: str) -> list[str]:
    if profile == "public":
        base = [name for name in REQUIRED_MODEL_BACKED if name not in FORBIDDEN_PUBLIC and name not in ("vendor/public_suffix_list/LICENSE", "MODEL_DISTRIBUTION_STATUS.json")]
        return base + PUBLIC_REQUIRED_EXTRA
    return list(REQUIRED_MODEL_BACKED)



def read_model_evidence() -> tuple[dict | None, list[str]]:
    """Read model-level licence evidence without treating it as release approval.

    The model-backed profile creates a review candidate only. Public distribution
    remains disabled until a separate documented review authorizes it.
    """
    path = os.path.join(BASE, "model_approval.json")
    problems: list[str] = []
    if not os.path.isfile(path):
        return None, ["model_approval.json evidence record is missing"]
    try:
        with open(path, encoding="utf-8") as fh:
            record = json.load(fh)
    except Exception as exc:
        return None, [f"model_approval.json is invalid: {exc}"]
    if not isinstance(record, dict):
        return None, ["model_approval.json must contain a JSON object"]
    expected = {
        "schema_version": 2,
        "record_type": "model_evidence_only_not_distribution_approval",
        "model_spdx": "Apache-2.0",
        "model_licence_verified": True,
        "model_release": "v0.10-preview",
        "model_training_run": "s1-v5.1-nano",
        "publisher_declared_commercial_use": True,
        "model_revision": MODEL_REVISION,
        "model_sha256": MODEL_SHA256,
        "model_size": MODEL_SIZE,
        "training_data_review_status": "not_independently_audited",
        "public_distribution_authorized": False,
    }
    for field, wanted in expected.items():
        if record.get(field) != wanted:
            problems.append(f"model evidence field {field!r} must equal {wanted!r}")
    if record.get("training_data_cleared") is not False:
        problems.append("training_data_cleared must remain false until documented independent review")
    return record, problems


def write_distribution_status(ext_dir: str, profile: str) -> None:
    """Mark every generated package as a candidate, not public-release approval."""
    status = {
        "schema_version": 1,
        "status": "REVIEW_CANDIDATE_ONLY",
        "build_profile": profile,
        "public_distribution_authorized": False,
        "notice": "A successful build is not authorization for public distribution or store submission.",
    }
    target = os.path.join(ext_dir, "DISTRIBUTION_STATUS.json")
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(status, fh, indent=2)
        fh.write("\n")


def write_model_distribution_status(ext_dir: str, record: dict) -> None:
    """Mark the model-backed ZIP as a review candidate, never as an approved release."""
    status = {
        "schema_version": 1,
        "status": "REVIEW_CANDIDATE_ONLY",
        "public_distribution_authorized": False,
        "reason": [
            "Training-data provenance has not been independently audited.",
            "Project-wide third-party rights review remains pending.",
            "Contractor and contributor ownership evidence remains pending.",
            "Browser, privacy, security and packaged-build release gates remain incomplete.",
        ],
        "model": {
            "release": record.get("model_release"),
            "revision": MODEL_REVISION,
            "sha256": MODEL_SHA256,
            "size": MODEL_SIZE,
            "spdx": "Apache-2.0",
            "publisher_declared_commercial_use": True,
        },
        "notice": "This package is not authorized for public distribution or store submission.",
    }
    target = os.path.join(ext_dir, "MODEL_DISTRIBUTION_STATUS.json")
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(status, fh, indent=2)
        fh.write("\n")


def stage_dir(profile: str) -> str:
    return os.path.join(STAGING_ROOT, profile)


def stage_ext(profile: str) -> str:
    return os.path.join(stage_dir(profile), "extension")


REDIRECT_STATUSES = {301, 302, 303, 307, 308}


def _build_opener():
    # Use an opener without cookie or credential processors. Each request below
    # sends only a neutral User-Agent header.
    opener = urllib.request.OpenerDirector()
    opener.add_handler(urllib.request.HTTPSHandler())
    opener.add_handler(_NoRedirectHandler())
    return opener


def _validate_download_url(url: str) -> None:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https":
        raise ValueError(f"download URL must use HTTPS: {parsed.scheme or 'missing'}")
    if not parsed.hostname:
        raise ValueError("download URL has no host")
    host = parsed.hostname.lower()
    if host not in PERMITTED_DOWNLOAD_HOSTS:
        raise ValueError(f"download host is not permitted: {host}")
    if parsed.username or parsed.password:
        raise ValueError("download URL must not contain credentials")
    if parsed.port not in (None, 443):
        raise ValueError(f"download port is not permitted: {parsed.port}")
    if not parsed.path:
        raise ValueError("download URL has no path")


def _response_status(response) -> int:
    status = getattr(response, "status", None)
    if status is None:
        status = getattr(response, "code", 200)
    return int(status)


def _redirect_location(response, current_url: str) -> str:
    location = response.headers.get("Location")
    if not location:
        raise ValueError("redirect response has no Location header")
    return urllib.parse.urljoin(current_url, location)


def download(url: str, path: str, expected_sha256: str | None = None, expected_size: int | None = None) -> None:
    _validate_download_url(url)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Reuse a cache file only when both expected identity checks are available
    # and pass. A stale or tampered cache is never trusted on size alone.
    if (
        os.path.isfile(path)
        and expected_sha256 is not None
        and expected_size is not None
        and os.path.getsize(path) == expected_size
        and _sha256_file(path).lower() == expected_sha256.lower()
    ):
        print(f"  keep   {os.path.relpath(path, BASE)} ({human(os.path.getsize(path))})")
        return

    print(f"  fetch  {urllib.parse.urlsplit(url).hostname}")
    current_url = url
    visited = {current_url}
    fd, tmp = tempfile.mkstemp(prefix=os.path.basename(path) + ".", suffix=".part", dir=os.path.dirname(path))
    os.close(fd)
    response = None
    try:
        redirects = 0
        while True:
            request = urllib.request.Request(current_url, headers={"User-Agent": "PornGuard-AI-build/1"})
            opener = _build_opener()
            try:
                response = opener.open(request, timeout=120)
            except urllib.error.HTTPError as exc:
                response = exc

            status = _response_status(response)
            if status in REDIRECT_STATUSES:
                if redirects >= MAX_DOWNLOAD_REDIRECTS:
                    raise ValueError("too many redirects")
                next_url = _redirect_location(response, current_url)
                _validate_download_url(next_url)
                if next_url in visited:
                    raise ValueError("redirect loop detected")
                visited.add(next_url)
                redirects += 1
                response.close()
                response = None
                current_url = next_url
                continue
            if status != 200:
                raise ValueError(f"unexpected HTTP status {status}")

            # Stream with a strict byte limit. Content-Length is advisory only;
            # the expected size (when supplied) is the maximum accepted count.
            max_bytes = expected_size
            content_length = None
            raw_length = response.headers.get("Content-Length")
            if raw_length is not None:
                try:
                    content_length = int(raw_length)
                except (TypeError, ValueError):
                    content_length = None
            if (
                content_length is not None
                and max_bytes is not None
                and content_length > max_bytes
            ):
                raise ValueError(
                    f"Content-Length exceeds expected size: {content_length} > {max_bytes}"
                )

            written = 0
            chunk_size = 64 * 1024
            with open(tmp, "wb") as fh:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    if max_bytes is not None and written + len(chunk) > max_bytes:
                        raise ValueError(
                            f"downloaded file size exceeds expected size: "
                            f"{written + len(chunk)} > {max_bytes}"
                        )
                    fh.write(chunk)
                    written += len(chunk)
                    if max_bytes is not None and written > max_bytes:
                        raise ValueError(
                            f"downloaded file size exceeds expected size: {written} > {max_bytes}"
                        )
            response.close()
            response = None
            break

        if expected_size is not None:
            actual_size = os.path.getsize(tmp)
            if actual_size != expected_size:
                raise ValueError(f"downloaded file size mismatch: {actual_size} != {expected_size}")
        if expected_sha256 is not None:
            actual_sha = _sha256_file(tmp)
            if actual_sha.lower() != expected_sha256.lower():
                raise ValueError(f"downloaded file SHA-256 mismatch: {actual_sha} != {expected_sha256}")
        os.replace(tmp, path)
        tmp = None
        print(f"  wrote  {os.path.relpath(path, BASE)} ({human(os.path.getsize(path))})")
    finally:
        if response is not None:
            try:
                response.close()
            except Exception:
                pass
        if tmp and os.path.exists(tmp):
            os.remove(tmp)



def find_local_model() -> str | None:
    target = os.path.join(MODELS, MODEL_NAME)
    if os.path.exists(target) and os.path.getsize(target) > 1024:
        return target
    return None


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

PUBLIC_CONFIG = '''// Generated by `python build.py` for the model-free public beta package.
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

PUBLIC_NOTICES = """# Third-party notices — PornGuard AI model-free beta candidate

This package contains no AI model weights and no ONNX Runtime inference files.
AI image and video classification are unavailable in this build profile.

## Public Suffix List

The domain normalizer uses a pinned Public Suffix List snapshot under MPL-2.0.
Source: https://github.com/publicsuffix/list, commit
d55ac0cfb7319178f9a0fa26a12a5d259a553226, snapshot SHA-256
8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2.
The vendored snapshot licence text is supplied as
third_party_licenses/public_suffix_list-LICENSE.txt.

## Adult domain lists

The packaged adult-domain lists retain their upstream notices and licence files:
- StevenBlack/hosts porn-only; see third_party_licenses/StevenBlack-hosts-license.txt.
- oisd nsfw; see third_party_licenses/oisd-LICENSE.txt.

## Project licence

PornGuard AI source code is licensed under GNU AGPL-3.0. See LICENSE.

This build profile is a model-free beta package. This notice is not a release
authorization or a statement that all project-wide legal reviews are complete.
"""


def cmd_deps(args: argparse.Namespace) -> int:
    profile = getattr(args, "profile", "public") or "public"
    print(f"build profile: {profile}")
    if profile == "public":
        print("Public profile: no model weights or ONNX Runtime files are downloaded.")
        target_list = os.path.join(EXT, "blocklist.txt")
        if os.path.exists(BLOCKLIST_SRC):
            shutil.copyfile(BLOCKLIST_SRC, target_list)
            print(f"  copy   blocklist.txt ({count_domains(target_list)} domains)")
        return 0
    if profile == "private-testing":
        if os.environ.get("PORNGUARD_PRIVATE_TESTING") != "1":
            print("FAIL private-testing profile requires PORNGUARD_PRIVATE_TESTING=1")
            return 1
    elif profile == "model-backed":
        _, evidence_problems = read_model_evidence()
        if evidence_problems:
            print("FAIL model-backed candidate evidence:")
            for item in evidence_problems:
                print(f"  - {item}")
            return 1
    else:
        print(f"FAIL unknown build profile: {profile}")
        return 1

    print("PRIVATE / OWNER-CONTROLLED TESTING ONLY: model-containing candidate for review.")
    print("NotSoSafety is Apache-2.0; NudeNet is excluded from distributable builds.\n")
    print(f"ONNX Runtime Web {ORT_VERSION}")
    for name in ORT_FILES:
        expected_hash, expected_size = ORT_EXPECTED[name]
        download(ORT_BASE + name, os.path.join(VENDOR, name), expected_hash, expected_size)

    target = os.path.join(MODELS, MODEL_NAME)
    local = find_local_model()
    if local and local != target and not os.path.exists(target):
        os.makedirs(MODELS, exist_ok=True)
        shutil.copyfile(local, target)
        print(f"  copy   {local}")
        print(f"  wrote  {os.path.relpath(target, BASE)} ({human(os.path.getsize(target))})")
    elif not os.path.exists(target):
        download(MODEL_URL, target, MODEL_SHA256, MODEL_SIZE)
    actual_sha = _sha256_file(target)
    actual_size = os.path.getsize(target)
    if actual_sha.lower() != MODEL_SHA256.lower():
        raise SystemExit(f"FAIL model SHA-256 mismatch: {actual_sha} != {MODEL_SHA256}")
    if actual_size != MODEL_SIZE:
        raise SystemExit(f"FAIL model size mismatch: {actual_size} != {MODEL_SIZE}")

    target_list = os.path.join(EXT, "blocklist.txt")
    shutil.copyfile(BLOCKLIST_SRC, target_list)
    print(f"  copy   blocklist.txt ({count_domains(target_list)} domains)")
    print(f"\ntotal extension size: {human(folder_size(EXT))}")
    return 0


def expand_edge_credits_archive(ext_dir: str) -> None:
    """Expand the pinned upstream gzip credits file for Edge Add-ons packages.

    Edge Add-ons rejects compressed archive payloads inside extension ZIPs.
    Keep the upstream .gz in the repository/source archive, but stage only
    the verified plain JSONL form in the extension package.
    """
    source_rel = "third_party_licenses/notsosafety/CREDITS.jsonl.gz"
    target_rel = "third_party_licenses/notsosafety/CREDITS.jsonl"
    source_path = os.path.join(ext_dir, source_rel)
    target_path = os.path.join(ext_dir, target_rel)
    source_sha256 = "0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec"
    source_size = 2558118
    target_sha256 = "909c0d2c921c7f1044f92c5ef74e69c6dac345bd407c0b4639ed38131ed48fcf"
    target_size = 23408313

    if os.path.isfile(source_path):
        with open(source_path, "rb") as fh:
            compressed = fh.read()
        actual_source_hash = hashlib.sha256(compressed).hexdigest()
        if len(compressed) != source_size or actual_source_hash != source_sha256:
            raise ValueError("pinned NotSoSafety credits archive identity mismatch")
        try:
            plain = gzip.decompress(compressed)
        except OSError as exc:
            raise ValueError(f"pinned NotSoSafety credits archive is invalid: {exc}") from exc
    elif os.path.isfile(target_path):
        with open(target_path, "rb") as fh:
            plain = fh.read()
    else:
        raise FileNotFoundError(f"missing NotSoSafety credits input: {source_rel}")

    actual_target_hash = hashlib.sha256(plain).hexdigest()
    if len(plain) != target_size or actual_target_hash != target_sha256:
        raise ValueError("expanded NotSoSafety credits identity mismatch")

    # The credits are UTF-8 JSON Lines. Parse each record before packaging.
    try:
        decoded = plain.decode("utf-8")
        lines = decoded.splitlines()
        for line_number, line in enumerate(lines, start=1):
            json.loads(line)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"expanded NotSoSafety credits are not valid JSONL: {exc}") from exc
    if len(lines) != 62391:
        raise ValueError(f"unexpected NotSoSafety credits record count: {len(lines)}")

    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    temporary = target_path + ".part"
    with open(temporary, "wb") as fh:
        fh.write(plain)
    os.replace(temporary, target_path)
    if os.path.exists(source_path):
        os.remove(source_path)

    provenance_path = os.path.join(ext_dir, "model_provenance.json")
    with open(provenance_path, encoding="utf-8") as fh:
        provenance = json.load(fh)
    credits = provenance.get("notices", {}).get("credits")
    if not isinstance(credits, dict) or not str(credits.get("url", "")).endswith("/CREDITS.jsonl.gz"):
        raise ValueError("model_provenance.json has no pinned upstream credits URL")
    credits["path"] = "extension/" + target_rel
    credits["sha256"] = target_sha256
    credits["size"] = target_size
    credits["upstreamArchive"] = {
        "format": "gzip",
        "sha256": source_sha256,
        "size": source_size,
    }
    credits["packagedFormat"] = "plain UTF-8 JSON Lines; expanded for Edge Add-ons compatibility"
    with open(provenance_path, "w", encoding="utf-8", newline="\\n") as fh:
        json.dump(provenance, fh, indent=2)
        fh.write("\\n")


def prepare_stage(profile: str) -> int:
    if profile not in ("public", "private-testing", "model-backed"):
        print(f"FAIL unknown build profile: {profile}")
        return 1

    root = stage_dir(profile)
    ext_out = stage_ext(profile)
    if os.path.isdir(root):
        shutil.rmtree(root)
    os.makedirs(root, exist_ok=True)
    shutil.copytree(EXT, ext_out)

    if profile == "model-backed":
        expand_edge_credits_archive(ext_out)

    write_distribution_status(ext_out, profile)

    if profile == "public":
        # Remove restricted assets after copying the PSL licence out.
        psl_source = os.path.join(EXT, "vendor", "public_suffix_list", "LICENSE")
        third_party_dir = os.path.join(ext_out, "third_party_licenses")
        os.makedirs(third_party_dir, exist_ok=True)
        if os.path.isfile(psl_source):
            shutil.copyfile(psl_source, os.path.join(third_party_dir, "public_suffix_list-LICENSE.txt"))

        # StevenBlack and oisd notices are already packaged in extension/third_party_licenses.
        for name in ("models", "vendor"):
            path = os.path.join(ext_out, name)
            if os.path.isdir(path):
                shutil.rmtree(path)
        for name in ("engine.js", "model_nudenet.js", "model_notsosafety.js", "model_owen_xs.js", "provider_factory_experimental.js", "offscreen.js", "offscreen.html"):
            path = os.path.join(ext_out, name)
            if os.path.exists(path):
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)

        # Safe provider variant: keep the import path, remove model loading.
        safe_factory = os.path.join(EXT, "provider_factory_public.js")
        if os.path.isfile(safe_factory):
            shutil.copyfile(safe_factory, os.path.join(ext_out, "provider_factory.js"))

        # Model-free onboarding.
        onboarding_path = os.path.join(ext_out, "onboarding.html")
        if os.path.isfile(onboarding_path):
            with open(onboarding_path, encoding="utf-8") as fh:
                onboarding = fh.read()
            onboarding = onboarding.replace(
                '<p class="tag">Welcome. You are protected.</p>',
                '<p class="tag">Public beta. Site blocking only.</p>',
            )
            old_step = """              <h3>Adult sites are blocked now</h3>
              <p>
                Adult sites and adult words stop at the block screen. Pictures on other
                sites may be checked on your computer when image detection is available.
                The model loads only when it is needed.
              </p>"""
            new_step = """              <h3>Public beta: site blocking only</h3>
              <p>
                This build blocks adult websites and adult words in addresses. Domain
                blocking and keyword filtering work. AI image detection and video
                analysis are unavailable because no model is bundled. Pictures are not
                checked or marked safe. This is an early beta, not complete protection.
              </p>"""
            if old_step in onboarding:
                onboarding = onboarding.replace(old_step, new_step)
            with open(onboarding_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(onboarding)

        manifest_path = os.path.join(ext_out, "manifest.json")
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
        manifest["name"] = "PornGuard AI - Model-Free Public Beta"
        manifest["description"] = "Blocks listed adult sites and URL keywords. AI image and video detection are not included."
        manifest["permissions"] = [p for p in manifest.get("permissions", []) if p != "offscreen"]
        csp = manifest.get("content_security_policy") or {}
        csp["extension_pages"] = "script-src 'self'; object-src 'self'"
        manifest["content_security_policy"] = csp
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(manifest, fh, indent=2)
            fh.write("\n")

        with open(os.path.join(ext_out, "ai_config.js"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(PUBLIC_CONFIG)
        with open(os.path.join(ext_out, "THIRD_PARTY_NOTICES.md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(PUBLIC_NOTICES)

        for filename in (
            "onnxruntime-LICENSE.txt", "onnxruntime-ThirdPartyNotices.txt",
            "emscripten-LICENSE.txt", "musl-COPYRIGHT.txt", "onnx-LICENSE.txt",
        ):
            path = os.path.join(third_party_dir, filename)
            if os.path.isfile(path):
                os.remove(path)

    elif profile == "private-testing":
        if os.environ.get("PORNGUARD_PRIVATE_TESTING") != "1":
            print("FAIL private-testing profile requires PORNGUARD_PRIVATE_TESTING=1")
            return 1
    elif profile == "model-backed":
        evidence, evidence_problems = read_model_evidence()
        if evidence_problems or evidence is None:
            print("FAIL model-backed candidate evidence:")
            for item in evidence_problems:
                print(f"  - {item}")
            return 1
        write_model_distribution_status(ext_out, evidence)

    return 0


def static_import_check(ext_dir: str) -> list[str]:
    problems = []
    for root, _, files in os.walk(ext_dir):
        for name in files:
            if not name.endswith(".js"):
                continue
            path = os.path.join(root, name)
            try:
                text = open(path, encoding="utf-8").read()
            except Exception:
                continue
            patterns = [
                r'''from\s+['"](\./[^'"]+)['"]''',
                r'''import\s*\(\s*['"](\./[^'"]+)['"]\s*\)''',
            ]
            for pattern in patterns:
                for match in re.finditer(pattern, text):
                    rel = match.group(1)
                    if not rel.endswith(".js"):
                        rel = rel + ".js"
                    target = os.path.normpath(os.path.join(os.path.dirname(path), rel))
                    if not os.path.isfile(target):
                        problems.append(f"{os.path.relpath(path, ext_dir)}: missing import {match.group(1)}")
    return problems


def missing_required(profile: str) -> list[str]:
    ext = stage_ext(profile)
    return [name for name in required_files(profile) if not os.path.exists(os.path.join(ext, name))]


def cmd_check(args: argparse.Namespace) -> int:
    profile = getattr(args, "profile", "public") or "public"
    code = prepare_stage(profile)
    if code:
        return code
    ext = stage_ext(profile)
    problems = []
    print(f"build profile: {profile}")
    print(f"staging directory: {os.path.relpath(ext, BASE)}")

    manifest_path = os.path.join(ext, "manifest.json")
    try:
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except Exception as exc:
        print(f"FAIL manifest.json is not valid JSON: {exc}")
        return 1

    for name in missing_required(profile):
        problems.append(f"missing file: {name}")

    csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
    if "wasm-unsafe-eval" not in csp and profile != "public":
        problems.append("manifest: content_security_policy has no 'wasm-unsafe-eval'")
    if "unsafe-eval" in csp.replace("wasm-unsafe-eval", ""):
        problems.append("manifest: content_security_policy uses 'unsafe-eval' (rejected by stores)")
    if not manifest.get("icons"):
        problems.append("manifest: no icons")
    if not manifest.get("minimum_chrome_version"):
        problems.append("manifest: no minimum_chrome_version")
    if profile != "public" and "offscreen" not in manifest.get("permissions", []):
        problems.append("manifest: 'offscreen' permission is missing (needed for the AI)")

    description = manifest.get("description", "")
    if len(description) > 132:
        problems.append(f"manifest: description is {len(description)} characters (max 132)")

    for name in (
        "background.js", "content.js", "popup.js", "options.js", "blocked.js",
    ):
        path = os.path.join(ext, name)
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
        with open(os.path.join(ext, "categories.json"), encoding="utf-8") as fh:
            cats = json.load(fh)
        if len(cats) < 4:
            problems.append(f"categories.json has {len(cats)} groups (need 4)")
    except Exception as exc:
        problems.append(f"categories.json is not valid JSON: {exc}")

    domains = count_domains(os.path.join(ext, "blocklist.txt"))
    if domains < 50:
        problems.append(f"blocklist.txt has {domains} domains (run: python build.py deps)")
    try:
        with open(os.path.join(ext, "blocklist-meta.json"), encoding="utf-8") as fh:
            big = json.load(fh)
        if big.get("count", 0) < 1000:
            problems.append("blocklist-meta.json has too few domains")
        else:
            print(f"blocked sites: {domains} curated + {big['count']} in the big ruleset ({big['rules']} rules)")
    except Exception as exc:
        problems.append(f"blocklist-meta.json is missing or not valid JSON: {exc}")

    if not manifest.get("declarative_net_request", {}).get("rule_resources"):
        problems.append("manifest.json has no declarative_net_request rule_resources")

    size = folder_size(ext)
    print(f"package size: {human(size)}")
    if size > 900 * 1024 * 1024:
        problems.append("package is over 900 MB")
    model_path = os.path.join(EXT, "models", MODEL_NAME)
    if profile != "public" and os.path.exists(model_path):
        print(f"model size:   {human(os.path.getsize(model_path))}")
    print(f"version:      {manifest.get('version')}")

    if profile == "public":
        for name in FORBIDDEN_PUBLIC:
            if os.path.exists(os.path.join(ext, name)):
                problems.append(f"public profile refuses restricted asset: {name}")
        forbidden = find_forbidden_model_assets(ext)
        for name in forbidden:
            problems.append(f"public profile refuses restricted asset: {name}")
        notices_path = os.path.join(ext, "THIRD_PARTY_NOTICES.md")
        if os.path.exists(notices_path):
            txt = open(notices_path, encoding="utf-8").read()
            for kw in ("AGPL-3.0", "Public Suffix List", "oisd nsfw"):
                if kw not in txt:
                    problems.append(f"public profile notices missing keyword: {kw}")
        # Required notice files.
        for name in PUBLIC_REQUIRED_EXTRA:
            if not os.path.isfile(os.path.join(ext, name)):
                problems.append(f"public profile missing notice: {name}")
        # Static import check.
        for item in static_import_check(ext):
            problems.append(item)
        # AI config check.
        config_path = os.path.join(ext, "ai_config.js")
        if os.path.isfile(config_path):
            config = open(config_path, encoding="utf-8").read()
            for kw in ('provider: "none"', "MODEL_FREE = true", 'modelFile: ""', 'runtimeDir: ""'):
                if kw not in config:
                    problems.append(f"public profile ai_config missing: {kw}")
        # Manifest checks.
        if "offscreen" in manifest.get("permissions", []):
            problems.append("public profile manifest must not request offscreen")
        if "wasm-unsafe-eval" in csp:
            problems.append("public profile manifest must not permit WebAssembly execution")
        if manifest.get("name", "").find("Model-Free") < 0:
            problems.append("public profile manifest name must identify the model-free build")
    elif profile == "private-testing":
        if os.environ.get("PORNGUARD_PRIVATE_TESTING") != "1":
            problems.append("private-testing profile requires PORNGUARD_PRIVATE_TESTING=1")
        if not os.path.exists(os.path.join(ext, f"models/{MODEL_NAME}")):
            problems.append("private-testing profile requires the model file")
    elif profile == "model-backed":
        approval_path = os.path.join(BASE, "model_approval.json")
        if not os.path.exists(approval_path):
            problems.append("model-backed profile requires model_approval.json")
        else:
            try:
                with open(approval_path, encoding="utf-8") as fh:
                    approval = json.load(fh)
            except Exception as exc:
                problems.append(f"model_approval.json invalid: {exc}")
                approval = {}
            _, evidence_problems = read_model_evidence()
            problems.extend(evidence_problems)

    if problems:
        print("\nFAIL")
        for item in problems:
            print(f"  - {item}")
        return 1
    print("\nOK: the package looks ready to zip")
    return 0


def find_forbidden_model_assets(root: str) -> list[str]:
    forbidden = []
    forbidden_dirs = {"models", "vendor"}
    forbidden_files = {"engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"}
    forbidden_suffixes = {".onnx", ".wasm", ".mjs", ".bin", ".pt", ".pth", ".weights", ".ckpt", ".safetensors", ".tflite", ".pb"}
    for current, dirs, files in os.walk(root):
        rel_current = os.path.relpath(current, root)
        kept_dirs = []
        for directory in dirs:
            if directory.lower() in forbidden_dirs:
                forbidden.append(os.path.join(rel_current, directory) if rel_current != "." else directory)
            else:
                kept_dirs.append(directory)
        dirs[:] = kept_dirs
        for filename in files:
            rel = os.path.join(rel_current, filename) if rel_current != "." else filename
            if filename in forbidden_files or os.path.splitext(filename.lower())[1] in forbidden_suffixes:
                forbidden.append(rel)
    return forbidden


FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def _collect_zip_members(source_extension: str) -> list[tuple[str, str]]:
    members = []
    for root, dirs, files in os.walk(source_extension):
        dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", "node_modules"})
        for name in files:
            if name.endswith((".map", ".part")) or name.startswith("."):
                continue
            full = os.path.join(root, name)
            arc = os.path.relpath(full, source_extension).replace(os.sep, "/")
            if not arc or arc.startswith("/") or ".." in arc.split("/"):
                continue
            members.append((full, arc))
    members.sort(key=lambda item: item[1])
    return members


def write_extension_zip(source_extension: str, output_path: str) -> int:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    temporary = output_path + ".part"
    members = _collect_zip_members(source_extension)
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as zf:
            for full, arc in members:
                with open(full, "rb") as fh:
                    data = fh.read()
                info = zipfile.ZipInfo(filename=arc, date_time=FIXED_ZIP_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (0o100644 & 0xFFFF) << 16
                info.create_system = 3
                zf.writestr(info, data, compresslevel=9)
        os.replace(temporary, output_path)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)
    return len(members)


def _git_value(args: list[str], default: str = "") -> str:
    try:
        import subprocess

        result = subprocess.run(
            ["git", "-C", BASE] + args,
            capture_output=True, text=True, check=False,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return default


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _node_version() -> str:
    import subprocess

    for binary in ("node", "nodejs"):
        found = shutil.which(binary)
        if found:
            try:
                result = subprocess.run([found, "--version"], capture_output=True, text=True, check=False)
                if result.returncode == 0:
                    return result.stdout.strip()
            except Exception:
                pass
    bun = os.environ.get("FREEBUFF_BUN")
    if bun and os.path.exists(bun):
        try:
            result = subprocess.run([bun, "--version"], capture_output=True, text=True, check=False)
            if result.returncode == 0:
                return "node not installed; bun " + result.stdout.strip()
        except Exception:
            pass
    return "not available"


def write_build_manifest(profile: str, zip_path: str, count: int, members: list, ext_dir: str) -> str:
    import datetime

    version = None
    try:
        with open(os.path.join(ext_dir, "manifest.json"), encoding="utf-8") as fh:
            version = json.load(fh).get("version")
    except Exception:
        version = "unknown"
    base_name = os.path.basename(zip_path).replace(".zip", "")
    manifest_path = os.path.join(os.path.dirname(zip_path), base_name + "-build-manifest.json")
    member_info = []
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            data = zf.read(info)
            member_info.append({
                "path": info.filename,
                "size": info.file_size,
                "sha256": hashlib.sha256(data).hexdigest(),
            })
    build_manifest = {
        "source_commit": _git_value(["rev-parse", "HEAD"]),
        "branch": _git_value(["rev-parse", "--abbrev-ref", "HEAD"]),
        "extension_version": version,
        "build_profile": profile,
        "build_timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "archive_name": os.path.basename(zip_path),
        "archive_sha256": _sha256_file(zip_path),
        "archive_file_count": count,
        "members": member_info,
        "python_version": sys.version.split()[0],
        "node_version": _node_version(),
        "build_command": "python build.py zip --profile " + profile,
        "test_result_summary": os.environ.get("PORNGUARD_TEST_SUMMARY", "not recorded"),
    }
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(build_manifest, fh, indent=2)
        fh.write("\n")
    return manifest_path


def cmd_zip(args: argparse.Namespace) -> int:
    profile = getattr(args, "profile", "public") or "public"
    code = prepare_stage(profile)
    if code:
        return code
    ext = stage_ext(profile)
    missing = [name for name in required_files(profile) if not os.path.exists(os.path.join(ext, name))]
    if missing:
        print("FAIL cannot zip: the package is not complete")
        for name in missing:
            print(f"  - missing {name}")
        return 1

    if profile == "public":
        for name in FORBIDDEN_PUBLIC:
            if os.path.exists(os.path.join(ext, name)):
                print(f"FAIL cannot zip: public profile refuses restricted asset: {name}")
                return 1
        forbidden = find_forbidden_model_assets(ext)
        if forbidden:
            print("FAIL cannot zip: public profile refuses restricted asset")
            for name in forbidden:
                print(f"  - {name}")
            return 1
    elif profile == "private-testing":
        if os.environ.get("PORNGUARD_PRIVATE_TESTING") != "1":
            print("FAIL cannot zip: private-testing requires PORNGUARD_PRIVATE_TESTING=1")
            return 1
        if not os.path.exists(os.path.join(ext, f"models/{MODEL_NAME}")):
            print("FAIL cannot zip: private-testing requires the model file")
            return 1
    elif profile == "model-backed":
        approval_path = os.path.join(BASE, "model_approval.json")
        if not os.path.exists(approval_path):
            print("FAIL cannot zip: model-backed requires model_approval.json")
            return 1
        try:
            with open(approval_path, encoding="utf-8") as fh:
                approval = json.load(fh)
        except Exception as exc:
            print(f"FAIL cannot zip: invalid model_approval.json: {exc}")
            return 1
        _, evidence_problems = read_model_evidence()
        if evidence_problems:
            print("FAIL cannot zip: model-backed candidate evidence is incomplete")
            for item in evidence_problems:
                print(f"  - {item}")
            return 1
    else:
        print(f"FAIL unknown profile: {profile}")
        return 1

    with open(os.path.join(ext, "manifest.json"), encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    os.makedirs(DIST, exist_ok=True)
    if profile == "public":
        out = os.path.join(DIST, f"pornguard-ai-{version}-public-beta.zip")
    elif profile == "private-testing":
        out = os.path.join(DIST, "private-testing", f"pornguard-ai-{version}-private-testing.zip")
        os.makedirs(os.path.dirname(out), exist_ok=True)
    else:
        out = os.path.join(DIST, f"pornguard-ai-{version}-model-backed.zip")

    count = write_extension_zip(ext, out)
    print(f"wrote {os.path.relpath(out, BASE)}: {count} files, {human(os.path.getsize(out))}")

    # SHA-256 sidecar.
    sha = _sha256_file(out)
    sidecar = out + ".sha256"
    with open(sidecar, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{sha}  {os.path.basename(out)}\n")
    print(f"wrote {os.path.relpath(sidecar, BASE)}: {sha}")

    # Build manifest sidecar.
    manifest_sidecar = write_build_manifest(profile, out, count, [], ext)
    print(f"wrote {os.path.relpath(manifest_sidecar, BASE)}")

    if profile == "public":
        # Post-build forbidden check on archive.
        with zipfile.ZipFile(out) as zf:
            names = set(zf.namelist())
        bad = [name for name in names if name in FORBIDDEN_PUBLIC or name.endswith((".onnx", ".wasm", ".mjs"))]
        if bad:
            print("FAIL post-build archive contains restricted assets:")
            for name in bad:
                print(f"  - {name}")
            return 1
    return 0


def cmd_all(args: argparse.Namespace) -> int:
    print("Running the safe public model-free build path.")
    for step in (lambda a: cmd_deps(argparse.Namespace(profile="public")), lambda a: cmd_check(argparse.Namespace(profile="public")), lambda a: cmd_zip(argparse.Namespace(profile="public"))):
        code = step(args)
        if code:
            return code
    return 0


def cmd_dev(args: argparse.Namespace) -> int:
    out = os.path.abspath(args.out) if getattr(args, "out", "") else os.path.join(BASE, "dev", "model-free")
    ext_out = os.path.join(out, "extension")
    os.makedirs(out, exist_ok=True)
    if os.path.isdir(ext_out):
        shutil.rmtree(ext_out)
    shutil.copytree(EXT, ext_out, ignore=shutil.ignore_patterns(*DEV_IGNORE))

    onboarding_path = os.path.join(ext_out, "onboarding.html")
    with open(onboarding_path, encoding="utf-8") as fh:
        onboarding = fh.read()
    onboarding = onboarding.replace(
        '<p class="tag">Welcome. You are protected.</p>',
        '<p class="tag">Development build. Site blocking only.</p>',
    )
    old_step = """              <h3>Adult sites are blocked now</h3>
              <p>
                Adult sites and adult words stop at the block screen. Pictures on other
                sites may be checked on your computer when image detection is available.
                The model loads only when it is needed.
              </p>"""
    new_step = """              <h3>Development build: site blocking only</h3>
              <p>
                This build blocks adult websites and adult words in addresses. Domain
                blocking and keyword filtering work. AI image detection and video
                analysis are unavailable because no model is bundled. Pictures are not
                checked or marked safe. This is a development build, not the full product.
              </p>"""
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

    psl_source = os.path.join(EXT, "vendor", "public_suffix_list", "LICENSE")
    if not os.path.isfile(psl_source):
        print("FAIL model-free copy: Public Suffix List licence source is missing.")
        return 1
    third_party_dir = os.path.join(ext_out, "third_party_licenses")
    os.makedirs(third_party_dir, exist_ok=True)
    shutil.copyfile(psl_source, os.path.join(third_party_dir, "public_suffix_list-LICENSE.txt"))

    for filename in (
        "onnxruntime-LICENSE.txt", "onnxruntime-ThirdPartyNotices.txt",
        "emscripten-LICENSE.txt", "musl-COPYRIGHT.txt", "onnx-LICENSE.txt",
    ):
        unused_notice = os.path.join(third_party_dir, filename)
        if os.path.isfile(unused_notice):
            os.remove(unused_notice)

    forbidden = [name for name in ("models", "vendor", "engine.js", "model_nudenet.js", "model_notsosafety.js") if os.path.exists(os.path.join(ext_out, name))]
    if forbidden:
        print(f"FAIL model-free copy contains model files: {', '.join(forbidden)}")
        return 1
    count = sum(len(files) for _, _, files in os.walk(ext_out))
    try:
        display_out = os.path.relpath(out, BASE)
    except ValueError:
        # Windows can place the temporary output on a different drive from
        # the repository workspace. Show its absolute path instead of failing
        # after the development copy has already been built successfully.
        display_out = os.path.abspath(out)
    print(f"wrote model-free development copy: {display_out} ({count} files in extension/)")
    print("no model weights, no ONNX Runtime, no release ZIP")
    return 0


def cmd_all_safe(args: argparse.Namespace) -> int:
    return cmd_all(args)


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


DEV_IGNORE = ("models", "vendor", "__pycache__", "engine.js", "model_nudenet.js", "model_notsosafety.js", "offscreen.js", "offscreen.html")

DEV_README = """# PornGuard AI model-free development build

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
"""

DEV_NOTICES = """# Third-party notices — PornGuard AI model-free development build

This unpacked development build contains no AI model weights and no ONNX Runtime
inference files. AI image and video classification are unavailable.

## Public Suffix List

The domain normalizer uses a pinned Public Suffix List snapshot under MPL-2.0.
Source: https://github.com/publicsuffix/list, commit
d55ac0cfb7319178f9a0fa26a12a5d259a553226, snapshot SHA-256
8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2.
The vendored snapshot licence text lives in vendor/public_suffix_list/.

## Adult domain lists

The packaged adult-domain lists retain their upstream notices and licence files:
- StevenBlack/hosts porn-only; see third_party_licenses/StevenBlack-hosts-license.txt.
- oisd nsfw; see third_party_licenses/oisd-LICENSE.txt.

## Project licence

PornGuard AI source code is licensed under GNU AGPL-3.0. See LICENSE.

This is a development copy, not a public release package.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="PornGuard AI extension build")
    sub = parser.add_subparsers(dest="command", required=True)
    profile_choices = ("public", "private-testing", "model-backed")

    for name, fn in (("deps", cmd_deps), ("check", cmd_check), ("zip", cmd_zip), ("all", cmd_all)):
        p = sub.add_parser(name)
        if name in ("deps", "check", "zip", "all"):
            if name != "all":
                p.add_argument("--profile", choices=profile_choices, default="public",
                               help="distribution profile (default: public)")
        p.set_defaults(func=fn)

    dev = sub.add_parser("dev")
    dev.add_argument("--out", default="", help="output folder (default: dev/model-free)")
    dev.set_defaults(func=cmd_dev)

    args = parser.parse_args()
    if args.command == "all":
        args.profile = "public"
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
