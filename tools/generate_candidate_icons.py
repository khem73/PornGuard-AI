"""Copy the checked-in PornGuard AI cat mascot icons into candidate staging.

The PNG files are generated from the project mascot artwork by
tools/make_logo_icons.py and committed under extension/icons/. Candidate builds
copy those exact files rather than synthesizing a different brand mark.
"""
from __future__ import annotations

import hashlib
import shutil
import struct
from pathlib import Path

SIZES = (16, 32, 48, 128)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = PROJECT_ROOT / "extension" / "icons"


def generate_icons(output_dir: str | Path) -> list[dict]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for size in SIZES:
        name = f"icon{size}.png"
        source = SOURCE_DIR / name
        target = out / name
        if not source.is_file():
            raise FileNotFoundError(f"project mascot icon is missing: {source}")
        if source.resolve() != target.resolve():
            shutil.copyfile(source, target)
        data = target.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"invalid PNG icon: {target}")
        width, height = struct.unpack(">II", data[16:24])
        if (width, height) != (size, size):
            raise ValueError(f"{name} must be {size}x{size}, got {width}x{height}")
        written.append({
            "path": f"icons/{name}",
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "dimensions": [width, height],
            "source": f"extension/icons/{name}",
        })
    return written


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir")
    args = parser.parse_args()
    for item in generate_icons(args.output_dir):
        print(f"{item['path']} {item['size']} bytes {item['sha256']}")
