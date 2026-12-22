#!/usr/bin/env python3
"""Build an exact source snapshot and file-level correspondence evidence.

The archive is a review artifact, not a publication or release approval.
The report records package hashes, direct-copy matches, generated-file origins,
and Git commit-message AI markers for candidate source files. It never emits
source contents or blocklist entries to stdout.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"

SPECIAL_SOURCES = {
    "rules/adult.json": ["tools/alt_build_stevenblack_only/adult.json"],
    "blocklist-meta.json": ["tools/alt_build_stevenblack_only/blocklist-meta.json",
                            "tools/build_stevenblack_only_public.py"],
    "blocklist-provenance.json": ["tools/alt_build_stevenblack_only/blocklist_provenance.json",
                                  "tools/build_stevenblack_only_public.py"],
    "ai_config.js": ["build.py"],
    "DISTRIBUTION_STATUS.json": ["build.py"],
    "THIRD_PARTY_NOTICES.md": ["tools/build_stevenblack_only_public.py"],
    "MODIFICATIONS.md": ["tools/build_stevenblack_only_public.py"],
    "CANDIDATE_ASSET_PROVENANCE.json": ["tools/build_stevenblack_only_public.py",
                                        "tools/generate_candidate_icons.py"],
    "manifest.json": ["extension/manifest.json", "build.py",
                      "tools/build_stevenblack_only_public.py"],
    "options.html": ["extension/options.html", "tools/build_stevenblack_only_public.py"],
    "options.js": ["extension/options.js", "tools/build_stevenblack_only_public.py"],
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def git_file_history(path: str) -> dict:
    try:
        output = subprocess.check_output(
            ["git", "-C", str(ROOT), "log", "--follow", "--format=%H%x1f%B%x1e", "--", path],
            text=True, stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        output = ""
    markers = {
        "Freebuff": ("co-authored-by: freebuff", "generated with freebuff"),
        "Codebuff": ("co-authored-by: codebuff", "generated with codebuff"),
        "Buffy": ("co-authored-by: buffy", "generated with buffy"),
        "ChatGPT/OpenAI": ("chatgpt", "openai"),
        "Copilot": ("copilot",),
        "Claude": ("claude",),
    }
    found = {key: [] for key in markers}
    scanned = 0
    for record in output.split("\x1e"):
        record = record.strip()
        if not record:
            continue
        parts = record.split("\x1f", 1)
        if len(parts) != 2:
            continue
        commit, body = parts[0], parts[1].lower()
        scanned += 1
        for label, needles in markers.items():
            if any(needle in body for needle in needles):
                found[label].append(commit)
    return {
        "history_commits_scanned": scanned,
        "ai_marker_commit_shas": {key: sorted(set(values)) for key, values in found.items() if values},
        "scope": "Git commit-message markers only; not line/block provenance and not proof that unmarked code was not AI-assisted."
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", required=True)
    parser.add_argument("--build-manifest", required=True)
    parser.add_argument("--out-dir", default="dist/source-evidence")
    args = parser.parse_args()

    package = Path(args.package)
    build_manifest_path = Path(args.build_manifest)
    build_manifest = json.loads(build_manifest_path.read_text(encoding="utf-8"))
    source_commit = run_git("rev-parse", "HEAD")
    manifest_commit = build_manifest.get("source_commit")
    if manifest_commit != source_commit:
        raise SystemExit(f"build manifest source_commit mismatch: {manifest_commit} != {source_commit}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"pornguard-ai-{build_manifest.get('extension_version','unknown')}-single-source-corresponding-source.tar.gz"
    archive_path = out_dir / archive_name

    # Git archive contains only tracked source at the exact commit.
    tar_bytes = subprocess.check_output(
        ["git", "-C", str(ROOT), "archive", "--format=tar", source_commit]
    )
    compressed = gzip.compress(tar_bytes, compresslevel=9, mtime=0)
    archive_path.write_bytes(compressed)
    archive_sha = sha256(compressed)
    archive_sidecar = Path(str(archive_path) + ".sha256")
    archive_sidecar.write_text(f"{archive_sha}  {archive_path.name}\n", encoding="utf-8")

    # Record the number of files represented in the exact Git source snapshot.
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as tar:
        source_archive_tracked_file_count = sum(1 for member in tar.getmembers() if member.isfile())

    package_file_map = []
    with zipfile.ZipFile(package) as zf:
        for info in sorted(zf.infolist(), key=lambda x: x.filename):
            data = zf.read(info.filename)
            package_path = info.filename
            candidate_source = f"extension/{package_path}"
            source_candidates = SPECIAL_SOURCES.get(package_path, [candidate_source])
            comparisons = []
            for source_path in source_candidates:
                local = ROOT / source_path
                if local.is_file():
                    source_data = local.read_bytes()
                    comparisons.append({
                        "source_path": source_path,
                        "source_sha256": sha256(source_data),
                        "exact_byte_match": sha256(source_data) == sha256(data),
                    })
            exact = any(item["exact_byte_match"] for item in comparisons)
            generated_by = []
            if not exact:
                if package_path.startswith("icons/"):
                    generated_by = ["tools/generate_candidate_icons.py"]
                elif package_path in SPECIAL_SOURCES:
                    generated_by = SPECIAL_SOURCES[package_path]
                elif package_path == "blocklist-provenance.json":
                    generated_by = ["tools/build_stevenblack_only_public.py"]
                else:
                    generated_by = ["tools/build_stevenblack_only_public.py", "build.py"]
            source_paths = [item["source_path"] for item in comparisons]
            history = []
            for source_path in source_paths:
                history.append({"source_path": source_path, **git_file_history(source_path)})
            package_file_map.append({
                "package_path": package_path,
                "package_size": info.file_size,
                "package_sha256": sha256(data),
                "source_candidates": comparisons,
                "status": "exact_source_copy" if exact else "generated_or_transformed_from_recorded_sources",
                "generator_or_transform_files": generated_by,
                "source_history": history,
            })

    report = {
        "schema_version": 1,
        "status": "CORRESPONDING_SOURCE_PREPARED_FOR_REVIEW_NOT_PUBLISHED",
        "source_commit": source_commit,
        "branch": run_git("rev-parse", "--abbrev-ref", "HEAD"),
        "build_profile": build_manifest.get("build_profile"),
        "package_name": package.name,
        "package_size_bytes": package.stat().st_size,
        "package_sha256": sha256(package.read_bytes()),
        "package_file_count": len(package_file_map),
        "source_archive_name": archive_path.name,
        "source_archive_size_bytes": archive_path.stat().st_size,
        "source_archive_sha256": archive_sha,
        "source_archive_method": "git archive of the exact source commit; tracked files only",
        "source_archive_tracked_file_count": source_archive_tracked_file_count,\n        "source_archive_tar_bytes": len(tar_bytes),
        "package_file_map": package_file_map,
        "limitations": [
            "This is a reproducible source snapshot and file map, not an independent legal opinion.",
            "The source archive includes repository-tracked material beyond the exact extension ZIP.",
            "Build-generated and transformed files are mapped to their generator scripts and source inputs.",
            "Git commit-message markers provide commit-level tool provenance only, not line/block authorship.",\n            "The source archive contains all tracked repository files at the selected commit, not only the files shipped in the extension ZIP.",
            "The exact delivery method and availability period for corresponding source require qualified AGPL review."
        ]
    }
    report_path = out_dir / "corresponding-source-manifest.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"source_commit={source_commit}")
    print(f"package_sha256={report['package_sha256']}")
    print(f"package_files={len(package_file_map)}")
    print(f"source_archive={archive_path.name}")
    print(f"source_archive_sha256={archive_sha}")
    print(f"source_archive_bytes={archive_path.stat().st_size}")
    print(f"manifest={report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
