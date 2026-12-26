"""Strict local dataset manifest validation for first-party training."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from PIL import Image, UnidentifiedImageError

LABELS = {"allowed", "blocked"}
SPLITS = {"train", "validation", "test"}

class ManifestError(ValueError):
    pass

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def load_and_validate(data_dir: str | Path) -> tuple[dict, list[dict]]:
    root = Path(data_dir).resolve()
    if not root.is_dir():
        raise ManifestError("dataset directory does not exist")
    manifest_path = (root / "manifest.json").resolve()
    if root not in manifest_path.parents or not manifest_path.is_file():
        raise ManifestError("manifest.json is missing or escapes dataset directory")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestError("manifest.json is unreadable") from exc
    if manifest.get("schema_version") != 1:
        raise ManifestError("unsupported manifest schema_version")
    if not manifest.get("dataset_id") or not manifest.get("version"):
        raise ManifestError("dataset_id and version are required")
    if manifest.get("rights_review_status") != "cleared":
        raise ManifestError("dataset rights review is not cleared")
    def evidence_file(value: str, field: str) -> Path:
        if not isinstance(value, str) or not value:
            raise ManifestError(f"{field} must reference a file")
        rel = Path(value)
        if rel.is_absolute() or ".." in rel.parts:
            raise ManifestError(f"{field} must be a safe relative path")
        target = (root / rel).resolve()
        if root not in target.parents or not target.is_file():
            raise ManifestError(f"{field} file is missing or escapes dataset directory")
        return target

    dataset_evidence = manifest.get("rights_review_evidence")
    if not isinstance(dataset_evidence, list) or not dataset_evidence:
        raise ManifestError("dataset-level rights evidence is required")
    for evidence in dataset_evidence:
        evidence_file(evidence, "dataset rights evidence")
    records = manifest.get("records")
    if not isinstance(records, list) or len(records) < 6:
        raise ManifestError("at least six reviewed records are required for a baseline run")
    seen_ids, seen_files, seen_content, group_splits = set(), set(), set(), {}
    split_labels = {s: set() for s in SPLITS}
    for row in records:
        if not isinstance(row, dict):
            raise ManifestError("each record must be an object")
        rid, rel = row.get("id"), row.get("file")
        if not isinstance(rid, str) or not rid or rid in seen_ids:
            raise ManifestError("record ids must be non-empty and unique")
        if not isinstance(rel, str) or not rel:
            raise ManifestError("record file is required")
        rel_path = Path(rel)
        if rel_path.is_absolute() or ".." in rel_path.parts:
            raise ManifestError("record file must be a safe relative path")
        target = (root / rel_path).resolve()
        if root not in target.parents or not target.is_file():
            raise ManifestError("record file is missing or escapes dataset directory")
        if target in seen_files:
            raise ManifestError("duplicate file path")
        if row.get("label") not in LABELS:
            raise ManifestError("label must be allowed or blocked")
        split = row.get("split")
        if split not in SPLITS:
            raise ManifestError("split must be train, validation, or test")
        group = row.get("source_group")
        if not isinstance(group, str) or not group:
            raise ManifestError("source_group is required for leakage control")
        if group in group_splits and group_splits[group] != split:
            raise ManifestError("source_group leakage across dataset splits")
        group_splits[group] = split
        if row.get("rights_status") != "cleared":
            raise ManifestError("every record needs cleared rights and evidence")
        evidence_file(row.get("rights_evidence"), "record rights evidence")
        expected = row.get("sha256")
        if not isinstance(expected, str) or len(expected) != 64:
            raise ManifestError("record SHA-256 is missing or malformed")
        actual = sha256_file(target)
        if actual.lower() != expected.lower():
            raise ManifestError("record SHA-256 mismatch")
        if actual in seen_content:
            raise ManifestError("duplicate image content detected; remove duplicates before splitting")
        seen_content.add(actual)
        try:
            with Image.open(target) as image:
                width, height = image.size
                if width < 1 or height < 1 or width * height > 16 * 1024 * 1024:
                    raise ManifestError("image dimensions are invalid or exceed the 16-megapixel limit")
                if getattr(image, "n_frames", 1) != 1:
                    raise ManifestError("animated or multi-frame images are not supported in this dataset")
                image.verify()
        except (OSError, ValueError, UnidentifiedImageError) as exc:
            if isinstance(exc, ManifestError):
                raise
            raise ManifestError("record file is not a supported, valid image") from exc
        seen_ids.add(rid); seen_files.add(target); split_labels[split].add(row["label"])
    for split in SPLITS:
        if split_labels[split] != LABELS:
            raise ManifestError(f"split must contain both allowed and blocked labels: {split}")
    return manifest, records
