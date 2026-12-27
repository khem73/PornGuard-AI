#!/usr/bin/env python3
"""Build an AI-enabled review candidate without unresolved bundled domain feeds."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
from tools.generate_candidate_icons import generate_icons  # noqa: E402

PROFILE = "model-backed"
VERSION = "0.16.0"
NAME = "pornguard-ai-0.16.0-ai-review-candidate"
DIST = ROOT / "dist"
STAGE = Path(build.stage_ext(PROFILE))
OUT_ZIP = DIST / f"{NAME}.zip"
SOURCE_ZIP = DIST / f"{NAME}-corresponding-source.zip"
MANIFEST_OUT = DIST / f"{NAME}-manifest.json"
MODEL_SHA256 = build.MODEL_SHA256
MODEL_SIZE = build.MODEL_SIZE

EXPECTED_NOTICE_HASHES = {
    "third_party_licenses/notsosafety/LICENSE": "ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d",
    "third_party_licenses/notsosafety/NOTICE": "16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307",
    "third_party_licenses/notsosafety/CREDITS.jsonl.gz": "0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec",
}

NOTICES = """# Third-party notices — AI-enabled review candidate

Review candidate only. Not legal clearance or release authorization.

## Project source
PornGuard AI project source is licensed under GNU AGPL-3.0. See LICENSE.
The corresponding project source is supplied separately. Final source-offer
and publication obligations remain subject to qualified review.

## NotSoSafety Vision Nano v0.10-preview
Publisher: NotSoCompany. Immutable revision:
2b91a4a71e722fd2029d9a6d06f63022a8750fe5.
Artifact: notsosafety-nano.onnx (FP32), SHA-256:
286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
Licence: Apache-2.0. The pinned LICENSE and matching NOTICE are included in
third_party_licenses/notsosafety/.
The publisher's written 22 December 2026 clarification permits this exact FP32
export to be bundled in a public browser extension, including a paid extension,
without royalties or separate approval:
https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb
The publisher states that model redistribution permission does not grant rights
to underlying training images. The project's training-data review is not
independently audited and remains an unresolved release gate.

## ONNX Runtime Web
Version 1.31.1, source:
https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/
Licence: MIT. Exact ONNX Runtime licence and bundled third-party notices are
supplied under third_party_licenses/. Emscripten and musl notices are retained.

## Public Suffix List
Snapshot d55ac0cfb7319178f9a0fa26a12a5d259a553226.
Licence: MPL-2.0. vendor/public_suffix_list/LICENSE is included.

## Adult-domain feeds
This candidate ships no bundled adult-domain data: no OISD list, no
StevenBlack-derived list, and no project-curated domain list. blocklist.txt
is empty and rules/adult.json contains zero rules. Users can add their own
website entries in settings. This is candidate-specific and does not clear
rights in historical repository data.

## Release status
Training-data provenance, project-wide third-party rights, contributor
ownership, source obligations, privacy/store review, and owner authorization
remain separate gates. Both distribution status files remain unauthorized.
"""

PRIVACY_NOTICE = """# Privacy notice — AI-enabled review candidate

Engineering disclosure only. Not a published privacy policy or legal approval.

## Local AI processing
The pinned NotSoSafety image model runs locally in an extension offscreen
document using ONNX Runtime Web (WebAssembly). Supported image elements and
sampled video frames may be checked on-device. Image bytes are obtained from
the original media URL without browser credentials, then processed locally.
Media inputs and model outputs are not uploaded to a PornGuard-operated
moderation service.

The browser may make a request to the original website or media host to obtain
media bytes. This is distinct from uploading them to the project.

## Page information
Depending on enabled settings, the content script may read the current page
URL (including path, query and fragment), document title, and bounded visible
text for keyword rules. Those checks occur locally.

## Local storage and retention
The extension stores settings, user-created site and keyword rules, activity
counters, protection state, and a local media-verdict cache in browser extension
storage. The cache is keyed by media URL and stores local verdict metadata. It
holds at most 5,000 flagged-media records. Each record is considered invalid
after 30 days and is not reused for a blocking decision. Expired records are
removed from the cache when it is next loaded or accessed and a storage save
runs. This is expiry-on-next-use, not a guaranteed deletion at the exact
30-day instant: if the extension is not used, an expired record may remain in
browser storage until the next cache load/access or until the user clears it.
Use "Clear media memory" in the popup to clear this cache sooner. Settings and
activity counters have separate reset/clear controls. Browser behavior governs
storage cleanup when the extension is uninstalled.

## Network behavior
Remote blocklist updates and signed updates are disabled. The reviewed code
does not configure telemetry, analytics, or a remote moderation endpoint.
Ordinary website requests and media retrieval from original website hosts may
still occur.

## Permissions and operator details
The extension requests broad access to matching websites and frames because
its features operate across pages. The offscreen permission supports local
inference. The operator's legal identity, address, support contact, privacy
contact, and final retention commitments have not been supplied here. A
separate privacy policy with accurate operator details and approved commitments
is required before public distribution. Public distribution remains disabled.
"""

MODIFICATIONS = """# Modifications — AI-enabled review candidate

Date: 24 December 2026
Candidate version: 0.16.0
Build profile: model-backed, no-default-domain-feed

- Retains the pinned NotSoSafety v0.10-preview FP32 model and local ONNX
  Runtime Web inference path.
- Retains the existing AI orchestration, evidence validation, moderation
  policy, media scanning, video sampling, and user-configured site/keyword
  controls.
- Removes all bundled adult-domain data: blocklist.txt is empty and
  rules/adult.json contains an empty array.
- Removes unused OISD and StevenBlack licence files because no data from those
  feeds is shipped in this candidate.
- Excludes dormant legacy NudeNet and Owen experimental adapter modules from
  the candidate package; only the active NotSoSafety provider is shipped.
- Retains model, ONNX Runtime, Emscripten/musl, and Public Suffix List notices.
- Adds candidate-specific privacy and third-party notices.
- Training-data, ownership, source-offer, privacy/store, and independent-review
  gates remain open. This candidate is not authorized for public distribution.
"""

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")

def replace_expected_count(path: Path, old: str, new: str, expected_count: int = 1) -> None:
    current = path.read_text(encoding="utf-8")
    count = current.count(old)
    if count != expected_count:
        raise RuntimeError(
            f"expected {expected_count} UI disclosure string(s) in {path}, found {count}: {old!r}"
        )
    write_text(path, current.replace(old, new))


def require_file(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"required file missing: {path}")

def prepare_ai_candidate() -> Path:
    # Downloads the immutable model and runtime; build.py verifies hashes/sizes.
    if build.cmd_deps(argparse.Namespace(profile=PROFILE)) != 0:
        raise RuntimeError("model-backed dependency acquisition failed")
    if build.prepare_stage(PROFILE) != 0:
        raise RuntimeError("model-backed staging failed")
    ext = STAGE

    # This candidate has one active provider (NotSoSafety). Do not ship dormant
    # legacy detector/provider modules in the review ZIP or its corresponding
    # source archive. Keep the repository history intact; this is package
    # minimization, not a claim about historical rights.
    for rel in ("engine.js", "model_owen_xs.js", "provider_factory_experimental.js", "provider_factory_public.js"):
        legacy = ext / rel
        if legacy.is_file():
            legacy.unlink()

    # Remove a stale performance comment that named the retired NudeNet path.
    offscreen_path = ext / "offscreen.js"
    offscreen_text = offscreen_path.read_text(encoding="utf-8")
    offscreen_text = offscreen_text.replace(
        "Measured warm NudeNet inference in",
        "Measured warm model inference in",
    )
    write_text(offscreen_path, offscreen_text)

    model_path = ext / "models" / build.MODEL_NAME
    require_file(model_path)
    if model_path.stat().st_size != MODEL_SIZE or sha256_file(model_path) != MODEL_SHA256:
        raise RuntimeError("pinned model identity mismatch")

    for rel, expected in EXPECTED_NOTICE_HASHES.items():
        path = ext / rel
        require_file(path)
        if sha256_file(path) != expected:
            raise RuntimeError(f"publisher notice hash mismatch: {rel}")

    config = (ext / "ai_config.js").read_text(encoding="utf-8")
    factory = (ext / "provider_factory.js").read_text(encoding="utf-8")
    content = (ext / "content.js").read_text(encoding="utf-8")
    if 'provider: "notsosafety-nano-experimental"' not in config:
        raise RuntimeError("NotSoSafety provider is not enabled in ai_config.js")
    if 'load: () => import("./model_notsosafety.js")' not in factory:
        raise RuntimeError("provider factory does not load the NotSoSafety adapter")
    if "let aiUnavailable = true;" in content:
        raise RuntimeError("model-free startup lock found in AI candidate")

    # Remove disputed default domain datasets from the staged package only.
    (ext / "blocklist.txt").write_bytes(b"")
    rules_path = ext / "rules" / "adult.json"
    write_text(rules_path, "[]\n")
    write_text(ext / "blocklist-meta.json", json.dumps({
        "count": 0, "rules": 0, "updated": "2026-12-24", "sources": [],
        "provenance": "blocklist-provenance.json",
        "default_domain_list_included": False,
    }, indent=2) + "\n")
    write_text(ext / "blocklist-provenance.json", json.dumps({
        "schema_version": 1, "sources": [],
        "blocklist_input_sha256": sha256_bytes(b""),
        "blocklist_input_size_bytes": 0,
        "rules_sha256": sha256_file(rules_path),
        "rules_file_size_bytes": rules_path.stat().st_size,
        "final_rule_count": 0, "deterministic": True,
        "third_party_domain_feeds_included": False,
        "default_domain_list_included": False,
    }, indent=2) + "\n")

    # Do not let this no-default-domain review build imply that it ships a
    # known-adult-domain database. Keep the UI precise about the actual scope.
    replace_expected_count(
        ext / "dashboard.html",
        "Adult content protection (adult websites + AI picture and video checks)",
        "AI media checks + your own site/keyword rules (no bundled adult-domain list in this review build)",
    )
    replace_expected_count(
        ext / "dashboard.html",
        "AI inference is local; images, frames, page text and matched text are not uploaded to a PornGuard server and are not retained for statistics. To classify a web image, the extension fetches that image from its original media host, which may send the browser's existing credentials or cookies to that host. It does not claim zero network communication.",
        "AI inference is local; images, frames, page text and matched text are not uploaded to a PornGuard server and are not retained for statistics. To classify a web image, the extension fetches it from its original media host with credentials omitted and a no-referrer policy. The original host still receives the request and may observe metadata such as the requesting IP address and media URL. It does not claim zero network communication.",
    )
    replace_expected_count(
        ext / "dashboard.html",
        "Uses the existing local NudeNet model, thresholds and inference path. Model-free builds keep website and keyword filtering and report image scanning as unavailable. Engine runtime metrics describe the current offscreen runtime session; activity totals below persist until reset.",
        "Uses the pinned NotSoSafety Nano v0.10-preview model and local ONNX Runtime inference path. Model-free builds keep user-configured website and keyword rules and report image scanning as unavailable. Engine runtime metrics describe the current offscreen runtime session; activity totals below persist until reset.",
    )
    replace_expected_count(
        ext / "dashboard.html",
        "To re-blur flagged media immediately, PornGuard AI keeps a local <code>mediaMemory</code> record. It stores only flagged media URLs and their verdict metadata (for example model, sensitivity, score and timestamp), with a maximum of 5,000 entries kept for up to 30 days. It is stored in this browser profile only and is not sent anywhere by PornGuard AI. Activity counters and diagnostic exports do not include media-memory URLs. Clear it at any time from the toolbar popup with <strong>Clear media memory</strong> (message <code>forgetMemory</code>), which deletes all retained media-memory entries immediately.",
        "To re-blur flagged media immediately, PornGuard AI keeps a local <code>mediaMemory</code> record. It stores only flagged media URLs and verdict metadata (for example model, sensitivity, score and timestamp), with a maximum of 5,000 entries. Each record is considered invalid after 30 days and is removed when the cache is next loaded or accessed and a storage save completes; this is not guaranteed deletion at the exact 30-day instant if the extension is not used. It is stored in this browser profile only and is not sent anywhere by PornGuard AI. Activity counters and diagnostic exports do not include media-memory URLs. Clear it at any time from the toolbar popup with <strong>Clear media memory</strong> (message <code>forgetMemory</code>), which deletes all retained media-memory entries immediately.",
    )
    replace_expected_count(
        ext / "options.html",
        "<h3>Adult Website Blocking</h3>",
        "<h3>AI Media and Custom Website Rules</h3>",
    )
    replace_expected_count(
        ext / "options.html",
        'aria-label="Adult website blocking"',
        'aria-label="AI media and custom website rules"',
    )
    replace_expected_count(
        ext / "options.html",
        "Block known adult websites, even when the address is not on your list. The AI also checks the pictures on a new site.",
        "This review build has no bundled adult-domain list. AI checks supported images and video frames locally; add your own blocked websites and keywords for site rules.",
    )
    replace_expected_count(
        ext / "options.js",
        "Blur nudity and soft porn in pictures and videos. The AI runs on this device.",
        "AI checks supported images and video frames locally. This review build has no bundled adult-domain list; use your own blocked-site and keyword rules for website filtering.",
        expected_count=2,
    )
    replace_expected_count(
        ext / "options.js",
        "AI image detection is unavailable in this build. Site and keyword filtering still work; pictures and videos are not checked.",
        "AI image detection is unavailable in this build. Your own blocked-site and keyword rules still work; this review build has no bundled adult-domain list.",
    )
    replace_expected_count(
        ext / "options.js",
        "The AI cannot run here. Site blocking still works; pictures and videos are not checked.",
        "The AI cannot run here. Your own blocked-site and keyword rules still work; this review build has no bundled adult-domain list.",
    )
    replace_expected_count(
        ext / "options.js",
        "Protection is off. No sites are blocked and pictures are not checked.",
        "Protection is off. Your custom site rules and AI media checks are paused.",
    )

    for rel in (
        "third_party_licenses/oisd-LICENSE.txt",
        "third_party_licenses/StevenBlack-hosts-license.txt",
        "PRIVACY_NOTICE_CURATED_ONLY.md",
    ):
        path = ext / rel
        if path.is_file():
            path.unlink()

    generated_icons = generate_icons(ext / "icons")
    write_text(ext / "CANDIDATE_ASSET_PROVENANCE.json", json.dumps({
        "generator": "tools/generate_candidate_icons.py", "assets": generated_icons,
    }, indent=2) + "\n")

    manifest_path = ext / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["version"] = VERSION
    manifest["name"] = "PornGuard AI - AI Review Candidate"
    manifest["description"] = (
        "On-device AI image and video checks, plus user-configured site and keyword blocking."
    )
    rules = manifest.get("declarative_net_request", {}).get("rule_resources", [])
    adult = next((item for item in rules if item.get("id") == "adult"), None)
    if adult is None:
        raise RuntimeError("adult DNR ruleset declaration missing")
    adult["enabled"] = False
    write_text(manifest_path, json.dumps(manifest, indent=2) + "\n")

    onboarding_path = ext / "onboarding.html"
    onboarding = onboarding_path.read_text(encoding="utf-8")
    old_step = """              <h3>Adult sites are blocked now</h3>
              <p>
                Adult sites and adult words stop at the block screen. Pictures on other
                sites may be checked on your computer when image detection is available.
                The model loads only when it is needed.
              </p>"""
    new_step = """              <h3>On-device AI checks are ready</h3>
              <p>
                Supported images and sampled video frames are checked on this device.
                Add websites and keywords in settings to create your own site-blocking
                rules. No default adult-domain list is bundled in this review candidate.
              </p>"""
    if old_step not in onboarding:
        raise RuntimeError("expected onboarding domain-blocking text not found")
    write_text(onboarding_path, onboarding.replace(old_step, new_step, 1))

    write_text(ext / "THIRD_PARTY_NOTICES.md", NOTICES)
    write_text(ext / "PRIVACY_NOTICE.md", PRIVACY_NOTICE)
    write_text(ext / "MODIFICATIONS.md", MODIFICATIONS)

    required = [
        "offscreen.html", "offscreen.js", "model_notsosafety.js",
        "models/notsosafety-nano.onnx", "vendor/ort/ort.wasm.min.mjs",
        "vendor/ort/ort-wasm-simd-threaded.mjs", "vendor/ort/ort-wasm-simd-threaded.wasm",
        "third_party_licenses/onnxruntime-LICENSE.txt",
        "third_party_licenses/onnxruntime-ThirdPartyNotices.txt",
        "third_party_licenses/emscripten-LICENSE.txt",
        "third_party_licenses/musl-COPYRIGHT.txt",
        "vendor/public_suffix_list/LICENSE", "model_provenance.json",
        "MODEL_DISTRIBUTION_STATUS.json", "DISTRIBUTION_STATUS.json", "LICENSE",
        "CANDIDATE_ASSET_PROVENANCE.json",
    ]
    for rel in required:
        require_file(ext / rel)

    dist_status = json.loads((ext / "DISTRIBUTION_STATUS.json").read_text(encoding="utf-8"))
    model_status = json.loads((ext / "MODEL_DISTRIBUTION_STATUS.json").read_text(encoding="utf-8"))
    if dist_status.get("public_distribution_authorized") is not False:
        raise RuntimeError("distribution status must remain unauthorized")
    if model_status.get("public_distribution_authorized") is not False:
        raise RuntimeError("model distribution status must remain unauthorized")
    return ext

def make_source_archive(ext: Path) -> dict:
    temp = Path(tempfile.mkdtemp(prefix="pornguard-ai-source-"))
    source_root = temp / "source"
    source_ext = source_root / "extension"

    def ignore(directory: str, names: list[str]) -> set[str]:
        here = Path(directory)
        ignored = set()
        if here == ext:
            ignored.update(n for n in names if n == "models")
        ignored.update(n for n in names if Path(n).suffix.lower() in {".onnx", ".wasm", ".part", ".map"})
        ignored.update(n for n in names if n in {"__pycache__", "node_modules"})
        return ignored

    shutil.copytree(ext, source_ext, ignore=ignore)
    for rel in (
        "LICENSE", "build.py", "model_approval.json",
        "tools/build_ai_review_candidate.py", "tools/ai_review_candidate_test.py",
        "tools/generate_candidate_icons.py",
    ):
        src = ROOT / rel
        require_file(src)
        target = source_root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)

    readme = """# PornGuard AI 0.16.0 corresponding project source

This archive contains the project source corresponding to the AI-enabled
review-candidate ZIP. It includes the ONNX Runtime Web JavaScript loader
modules, notices, project source, build scripts, generated icon source, and
model provenance evidence. It excludes only the separately licensed NotSoSafety
ONNX model weights and ONNX Runtime Web WebAssembly binary. Their exact
hashes, upstream revision, and licence notices are recorded in
extension/model_provenance.json, extension/THIRD_PARTY_NOTICES.md, and build.py.

Rebuild in a trusted environment:
1. Install Python 3.12 or newer.
2. Run python tools/build_ai_review_candidate.py.
3. The build downloads the pinned model and runtime over HTTPS and verifies
   file sizes and SHA-256 values before staging.
4. This command creates a review candidate only; it does not authorize release.
"""
    write_text(source_root / "README_CORRESPONDING_SOURCE.md", readme)
    records = []
    for path in sorted(p for p in source_root.rglob("*") if p.is_file()):
        records.append({
            "path": path.relative_to(source_root).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        })
    write_text(source_root / "SOURCE_ARCHIVE_MANIFEST.json", json.dumps({
        "schema_version": 1, "files": records,
    }, indent=2) + "\n")
    count = build.write_extension_zip(str(source_root), str(SOURCE_ZIP))
    result = {
        "path": SOURCE_ZIP.name, "sha256": sha256_file(SOURCE_ZIP),
        "files": count, "size_bytes": SOURCE_ZIP.stat().st_size,
    }
    shutil.rmtree(temp, ignore_errors=True)
    return result

def check_candidate_imports(ext: Path) -> list[str]:
    """Check relative JS imports while preserving explicit .mjs extensions.

    build.static_import_check predates ESM .mjs vendor files and appends .js
    to any extension that is not exactly .js, creating a false failure for
    legitimate ONNX Runtime .mjs imports.
    """
    patterns = (
        r'''from\s+['"](\./[^'"]+)['"]''',
        r'''import\s*\(\s*['"](\./[^'"]+)['"]\s*\)''',
    )
    errors = []
    for path in ext.rglob("*.js"):
        source = path.read_text(encoding="utf-8")
        for pattern in patterns:
            for match in re.finditer(pattern, source):
                rel = match.group(1)
                if Path(rel).suffix not in {".js", ".mjs"}:
                    rel += ".js"
                target = (path.parent / rel).resolve()
                if not target.is_file():
                    errors.append(f"{path.relative_to(ext)}: missing import {match.group(1)}")
    return errors


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    ext = prepare_ai_candidate()
    import_errors = check_candidate_imports(ext)
    if import_errors:
        raise RuntimeError("static imports failed: " + "; ".join(import_errors))

    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
    count = build.write_extension_zip(str(ext), str(OUT_ZIP))
    source = make_source_archive(ext)
    members = []
    with zipfile.ZipFile(OUT_ZIP) as archive:
        for info in archive.infolist():
            data = archive.read(info)
            members.append({
                "path": info.filename, "size_bytes": info.file_size,
                "sha256": sha256_bytes(data),
            })
    source_mapping = []
    external_binary_paths = {
        "models/notsosafety-nano.onnx",
        "vendor/ort/ort-wasm-simd-threaded.wasm",
    }
    for member in members:
        package_path = member["path"]
        if package_path in external_binary_paths:
            source_mapping.append({
                "package_path": package_path,
                "kind": "separately-licensed-third-party-binary",
                "source_archive_path": None,
                "note": "Pinned hash and upstream source/license identity are recorded in model_provenance.json and THIRD_PARTY_NOTICES.md.",
            })
        else:
            source_mapping.append({
                "package_path": package_path,
                "kind": "corresponding-project-or-vendored-source",
                "source_archive_path": f"extension/{package_path}",
            })

    manifest = {
        "schema_version": 1,
        "candidate": "PornGuard AI 0.16.0 AI-enabled review candidate",
        "source_commit": build._git_value(["rev-parse", "HEAD"]),
        "branch": build._git_value(["rev-parse", "--abbrev-ref", "HEAD"]),
        "archive": {
            "path": OUT_ZIP.name, "sha256": sha256_file(OUT_ZIP),
            "size_bytes": OUT_ZIP.stat().st_size, "file_count": count,
        },
        "model": {
            "path": "models/notsosafety-nano.onnx", "sha256": MODEL_SHA256,
            "size_bytes": MODEL_SIZE, "publisher_redistribution_permission": "confirmed",
            "training_data_cleared": False,
        },
        "default_domain_data": {"included": False, "domain_count": 0, "rules": 0},
        "source_archive": source,
        "source_mapping": source_mapping,
        "public_distribution_authorized": False,
        "members": members,
    }
    write_text(MANIFEST_OUT, json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({
        "candidate_zip": str(OUT_ZIP.relative_to(ROOT)),
        "candidate_sha256": manifest["archive"]["sha256"],
        "candidate_bytes": manifest["archive"]["size_bytes"],
        "candidate_files": count,
        "source_archive": str(SOURCE_ZIP.relative_to(ROOT)),
        "source_sha256": source["sha256"],
        "source_bytes": source["size_bytes"],
        "source_files": source["files"],
        "manifest": str(MANIFEST_OUT.relative_to(ROOT)),
        "public_distribution_authorized": False,
    }, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
