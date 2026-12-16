"""Data governance guards for the v0.15 evaluation.

Track A only: harmless synthetic fixtures, generated at runtime into a
temporary folder outside the Git repository. No labelled explicit material is
read, stored or requested by these tools.

Rules in code:
  * A data folder must sit outside the guardian/ Git repository.
  * A generated folder carries a marker file, so the delete step only removes
    folders that the harness created.
  * Fixture files must never be tracked by Git.
  * A fixture with no confident label is skipped, never given an invented one.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.realpath(os.path.dirname(os.path.dirname(HERE)))
MARKER = ".pornguard-eval-fixtures"
ALLOWED_GROUPS = {
    "gradients",
    "skin_tone_abstract",
    "shapes_geometry",
    "text_ui_like",
    "noise",
    "edge_cases",
    "aspect_variants",
}
ALLOWED_EXPECTED = {"safe", "skip"}


class DatasetGuardError(RuntimeError):
    pass


def is_inside_repo(path: str) -> bool:
    target = os.path.realpath(os.path.abspath(path))
    try:
        common = os.path.commonpath([target, REPO_ROOT])
    except ValueError:
        return False
    return os.path.normcase(common) == os.path.normcase(REPO_ROOT)


def require_outside_repo(path: str) -> str:
    if is_inside_repo(path):
        raise DatasetGuardError(
            "evaluation data must stay outside the guardian/ repository"
        )
    return os.path.realpath(os.path.abspath(path))


def tracked_eval_data() -> list[str]:
    """Tracked files that look like evaluation data (should always be empty)."""
    if not os.path.isdir(os.path.join(REPO_ROOT, ".git")):
        return []
    proc = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    bad = []
    for line in proc.stdout.splitlines():
        lower = line.replace("\\", "/").lower()
        if lower.startswith("tools/eval/fixtures/") or lower.startswith("tools/eval/data/"):
            bad.append(line)
        if lower.endswith(("labels.json", ".jpg", ".jpeg", ".png", ".webp")) and lower.startswith("tools/eval/"):
            bad.append(line)
    return sorted(set(bad))


def load_manifest(data_dir: str) -> dict:
    """Read and validate the fixture manifest. No file is returned to reports."""
    require_outside_repo(data_dir)
    manifest_path = os.path.join(data_dir, "manifest.json")
    if not os.path.exists(manifest_path):
        raise DatasetGuardError("manifest.json is missing from the data folder")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    items = manifest.get("items")
    if not isinstance(items, list):
        raise DatasetGuardError("manifest.json has no item list")
    real_dir = os.path.realpath(data_dir)
    for item in items:
        if not isinstance(item, dict):
            raise DatasetGuardError("manifest item is not an object")
        if item.get("group") not in ALLOWED_GROUPS:
            raise DatasetGuardError(f"unknown fixture group: {item.get('group')!r}")
        if item.get("expected") not in ALLOWED_EXPECTED:
            raise DatasetGuardError("fixture needs expected=safe or expected=skip")
        rel = str(item.get("file", ""))
        if not rel or os.path.isabs(rel) or ".." in rel.replace("\\", "/").split("/"):
            raise DatasetGuardError("fixture path must stay inside the data folder")
        full = os.path.realpath(os.path.join(real_dir, rel))
        if os.path.commonpath([full, real_dir]) != real_dir:
            raise DatasetGuardError("fixture path escapes the data folder")
        if not os.path.exists(full):
            raise DatasetGuardError("a fixture file listed in manifest.json is missing")
    return manifest


def write_marker(data_dir: str) -> None:
    with open(os.path.join(data_dir, MARKER), "w", encoding="utf-8") as fh:
        fh.write("Created by PornGuard AI tools/eval/make_synthetic.py\n")


def delete_fixture_dir(data_dir: str) -> None:
    """Delete a generated fixture folder. Refuses anything else."""
    target = require_outside_repo(data_dir)
    if not os.path.isdir(target):
        raise DatasetGuardError("data folder does not exist")
    if not os.path.exists(os.path.join(target, MARKER)):
        raise DatasetGuardError("refusing to delete: folder has no harness marker")
    if os.path.dirname(target) == target:
        raise DatasetGuardError("refusing to delete a drive root")
    shutil.rmtree(target)
