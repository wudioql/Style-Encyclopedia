#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build candidate spec templates from routed buckets (screening step).

Output: work_data/candidate_specs.json -- a list of spec objects mirroring
scripts/materialize_specs.py input. Text fields start empty on purpose: a
human (or an LLM under human review) writes name_zh / name_en /
impression_zh / texture_phrase_en per bucket, applying the admission tests
in docs/production.md (is it a style? distinguishable in one sentence?
mainstream wording?). The `flags` list pre-computes cheap warnings:
token overlap with existing entries and subject/scene words in the bucket
name or facets.

Buckets reach the templates only through data/bucket_map.json routing
(see scripts/analyze_buckets.py). --supplement-family appends one blank
template for hand-written entries (origin 项目补写） in an existing family.

Usage:
    python3 research/screen_candidates.py [--buckets work_data/buckets.json]
        [--map data/bucket_map.json] [--data data/styles.json]
        [--out work_data/candidate_specs.json]
        [--supplement-family "家族名"] [--top N]
"""
import argparse
import json
import pathlib
import re
import sys

SCENE_HINTS = {
    "portrait", "character", "girl", "boy", "woman", "man", "landscape",
    "cityscape", "animal", "cat", "dog", "bird", "flower", "forest",
    "ocean", "mountain", "street", "room", "interior", "exterior",
}
STOP = {"3d", "the", "and", "of", "with", "a", "style", "rendering", "render", "art", "illustration"}


def norm_key(x):
    x = (x or "").strip().lower().replace("-", " ").replace("_", " ").replace("/", " ")
    x = re.sub(r"[^a-z0-9 ]+", " ", x)
    return re.sub(r"\s+", " ", x).strip()


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def tokens(text):
    return {w for w in norm_key(text).split() if w not in STOP}


def slugify(text, fallback="candidate"):
    words = [w for w in norm_key(text).split() if w]
    slug = "-".join(words[:5]) or fallback
    return re.sub(r"-+", "-", slug).strip("-") or fallback


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--buckets", default="work_data/buckets.json")
    ap.add_argument("--map", default="data/bucket_map.json")
    ap.add_argument("--data", default="data/styles.json")
    ap.add_argument("--taxonomy", default="data/taxonomy.json")
    ap.add_argument("--out", default="work_data/candidate_specs.json")
    ap.add_argument("--supplement-family", default="", help="append a blank hand-written spec for this family")
    ap.add_argument("--top", type=int, default=0, help="keep only the N largest routed buckets (0 = all)")
    args = ap.parse_args(argv)

    buckets = load_json(args.buckets)
    payload = load_json(args.map)
    data = load_json(args.data)
    taxonomy = load_json(args.taxonomy)
    fam_home = {}
    for b in taxonomy.get("branches", []):
        for sg in b.get("subgroups", []):
            for fam in sg.get("families", []):
                fam_home[fam["name"]] = (b["id"], sg["id"])
    mapping = {}
    for raw, target in (payload.get("buckets") or {}).items():
        if isinstance(target, list) and len(target) == 2:
            mapping[norm_key(raw)] = tuple(target)

    existing_names = [(e["id"], tokens(e.get("name_en", ""))) for e in data.get("entries", [])]
    existing_ids = {r["id"] for pool in ("entries", "modifiers", "content_tags", "variant_archive")
                    for r in data.get(pool, [])}

    routed = []
    for raw_name, bucket in buckets.items():
        key = norm_key(raw_name)
        if key in mapping and isinstance(bucket, dict):
            routed.append((int(bucket.get("count", 0)), raw_name, key, bucket))
    routed.sort(key=lambda t: -t[0])
    if args.top:
        routed = routed[: args.top]

    specs = []
    used_ids = set(existing_ids)
    for count, raw_name, key, bucket in routed:
        bid, fam = mapping[key]
        sid = fam_home.get(fam, (bid, ""))[1]
        btoks = tokens(raw_name)
        flags = []
        for eid, etoks in existing_names:
            if btoks and etoks:
                j = len(btoks & etoks) / max(1, len(btoks | etoks))
                if j >= 0.5:
                    flags.append(f"near-duplicate risk vs entry {eid} (token overlap {j:.2f})")
        facet_text = " ".join(
            str(x) for col in ("top_medium", "top_brushwork", "top_surface", "top_pattern", "top_edge_outline")
            for x in (bucket.get(col) or []))
        scene_hits = sorted((btoks | tokens(facet_text)) & SCENE_HINTS)
        if scene_hits:
            flags.append("subject/scene words present, strip them when writing name_en: " + ", ".join(scene_hits))
        cand_id = slugify(raw_name)
        base, n = cand_id, 2
        while cand_id in used_ids:
            cand_id = f"{base}-{n}"
            n += 1
        used_ids.add(cand_id)
        specs.append({
            "action": "entry",
            "pool": "entries",
            "id": cand_id,
            "name_zh": "",
            "name_en": "",
            "impression_zh": "",
            "texture_phrase_en": "",
            "aliases": [],
            "tags": [],
            "origin": "MegaStyle 筛选改写",
            "branch": bid,
            "family": fam,
            "sub_id": sid,
            "bucket": key,
            "bucket_count": count,
            "facet_summary": {
                "medium": bucket.get("top_medium") or [],
                "brushwork": bucket.get("top_brushwork") or [],
                "surface": bucket.get("top_surface") or [],
                "pattern": bucket.get("top_pattern") or [],
                "edge": bucket.get("top_edge_outline") or [],
                "examples": bucket.get("examples") or [],
            },
            "flags": flags,
        })

    if args.supplement_family:
        fam = args.supplement_family
        if fam not in fam_home:
            print(f"family not in taxonomy: {fam}", file=sys.stderr)
            return 1
        bid, sid = fam_home[fam]
        specs.append({
            "action": "entry", "pool": "entries", "id": "",
            "name_zh": "", "name_en": "", "impression_zh": "", "texture_phrase_en": "",
            "aliases": [], "tags": ["补写"], "origin": "项目补写",
            "branch": bid, "family": fam, "sub_id": sid,
            "bucket": "", "flags": ["hand-written supplement; fill id and text fields"],
        })

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(specs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"candidate specs: {len(specs)} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
