#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent breadth check: style names from an external list (clio, names only) vs our records.
Crude token match. Output is a REVIEW LIST for manual classification (artist/IP alias, concept gap, not a style),
not a pass/fail gate. Run: python3 tests/independent_coverage.py"""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data/styles.json").read_text(encoding="utf-8"))
ref = json.loads((ROOT / "tests/ref/clio_style_names.json").read_text(encoding="utf-8"))
recs = d["entries"] + d["modifiers"] + d["content_tags"]
blob = "\n".join(" ".join([r.get("name_zh", ""), r.get("name_en", ""), r.get("texture_phrase_en", "")] + r.get("aliases", [])).lower() for r in recs)
STOP = {"style", "styles", "art", "artist", "the", "and", "of", "with", "in", "a", "an", "inspired", "look", "aesthetic", "era", "vibe"}
covered, missing = [], []
for name in ref["names"]:
    toks = [t for t in re.findall(r"[a-z0-9]+", name.lower()) if t not in STOP and len(t) > 2] or re.findall(r"[a-z0-9]+", name.lower())
    (covered if all(t in blob for t in toks) else missing).append(name)
print(f"external names: {len(ref['names'])}  token-covered: {len(covered)} ({len(covered)/len(ref['names']):.0%})")
print(f"token-missing (review manually): {len(missing)}")
for m in missing:
    print("  -", m)
