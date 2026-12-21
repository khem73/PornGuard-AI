#!/usr/bin/env python3
"""Generate a machine-readable inventory for a ZIP archive."""

import argparse
import hashlib
import json
import os
import zipfile


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inventory_zip(zip_path: str) -> dict:
    with zipfile.ZipFile(zip_path) as zf:
        entries = []
        for info in zf.infolist():
            if info.is_dir():
                continue
            data = zf.read(info)
            entries.append(
                {
                    "path": info.filename,
                    "size": len(data),
                    "sha256": sha256_bytes(data),
                }
            )
        entries.sort(key=lambda item: item["path"])
        zip_sha = sha256_bytes(open(zip_path, "rb").read())
        return {
            "zip": os.path.basename(zip_path),
            "zip_sha256": zip_sha,
            "zip_size": os.path.getsize(zip_path),
            "file_count": len(entries),
            "files": entries,
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("zip_path")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = inventory_zip(args.zip_path)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=2)
        fh.write("\n")
    print(f"wrote {args.out}: {result['file_count']} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

