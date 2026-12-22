"""Alternative blocklist build (StevenBlack only, OISD excluded).

Engineering mitigation only, not a legal conclusion. Outputs are written to
tools/alt_build_stevenblack_only/ so the original merged build
(extension/rules/adult.json) is not overwritten.

Run from the guardian-sprint27 folder:
    python tools/build_blocklist_stevenblack_only.py
"""
from __future__ import annotations

import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools"))

import make_big_list as mbl  # noqa: E402

ALT = os.path.join(BASE, "tools", "alt_build_stevenblack_only")
os.makedirs(ALT, exist_ok=True)

mbl.SOURCES_META = os.path.join(BASE, "tools", "blocklist_sources_stevenblack_only.json")
mbl.OUT_RULES = os.path.join(ALT, "adult.json")
mbl.OUT_META = os.path.join(ALT, "blocklist-meta.json")
mbl.PROVENANCE = os.path.join(ALT, "blocklist_provenance.json")

mbl.main()