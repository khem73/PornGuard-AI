"""Rename the program to PornGuard AI in the files that the user sees.

Run once from the guardian folder:  python tools/rename_to_pornguard.py

Only the capital word `Guardian` becomes `PornGuard AI`. Lowercase names stay,
because they are real identifiers: the folder `guardian/`, the CSS class
`guardian-hide`, the storage keys and the test environment variable.
"""

from __future__ import annotations

import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = "Guardian"
NEW = "PornGuard AI"

FILES = [
    "build.py",
    "README.md",
    "store/listing.md",
    "demo/index.html",
    "demo/live.html",
]
FOLDERS = ["extension"]

for folder in FOLDERS:
    path = os.path.join(BASE, folder)
    for name in sorted(os.listdir(path)):
        if name.endswith((".js", ".html", ".css", ".json")):
            FILES.append(f"{folder}/{name}")


def main() -> None:
    changed = 0
    for rel in FILES:
        path = os.path.join(BASE, rel.replace("/", os.sep))
        if not os.path.exists(path):
            print(f"  skip   {rel}")
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if OLD not in text:
            continue
        hits = text.count(OLD)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text.replace(OLD, NEW))
        changed += 1
        print(f"  edit   {rel} ({hits})")
    print(f"\n{changed} files now say {NEW}")


if __name__ == "__main__":
    main()
