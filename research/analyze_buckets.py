#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Route extracted buckets through the explicit bucket map and render a digest.

Routing is explicit only: a bucket goes to a family if and only if
data/bucket_map.json maps it there. Buckets listed under "dropped" (with a
reviewed reason) are excluded; everything else stays unrouted for human
review. Nothing is guessed from keywords.

Outputs (default under work_data/):
- digest.md      routed buckets grouped by branch/family, with top facets
- unrouted.json  [{bucket, count}] sorted by count
- dropped.json   [{bucket, count, reason}]

Usage:
    python3 research/analyze_buckets.py [--buckets work_data/buckets.json]
        [--map data/bucket_map.json] [--taxonomy data/taxonomy.json]
"""
import argparse
import collections
import json
import pathlib
import re
import sys


def norm_key(x):
    x = (x or "").strip().lower().replace("-", " ").replace("_", " ").replace("/", " ")
    x = re.sub(r"[^a-z0-9 ]+", " ", x)
    return re.sub(r"\s+", " ", x).strip()


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--buckets", default="work_data/buckets.json")
    ap.add_argument("--map", default="data/bucket_map.json")
    ap.add_argument("--taxonomy", default="data/taxonomy.json")
    ap.add_argument("--out-dir", default="work_data")
    args = ap.parse_args(argv)

    buckets = load_json(args.buckets)
    payload = load_json(args.map)
    taxonomy = load_json(args.taxonomy)
    if payload.get("schema_version") != 1 or not isinstance(payload.get("buckets"), dict):
        print("bucket map must have schema_version=1 and a buckets object", file=sys.stderr)
        return 1

    valid = set()
    for b in taxonomy.get("branches", []):
        for fam in b.get("families", []):
            valid.add((b["id"], fam["name"]))
    mapping = {}
    for raw, target in payload["buckets"].items():
        if not (isinstance(target, list) and len(target) == 2):
            print(f"bucket map target must be [branch, family]: {raw}", file=sys.stderr)
            return 1
        if tuple(target) not in valid:
            print(f"bucket map target outside taxonomy: {raw} -> {target}", file=sys.stderr)
            return 1
        mapping[norm_key(raw)] = tuple(target)
    dropped_reasons = {}
    for raw, reason in (payload.get("dropped") or {}).items():
        key = norm_key(raw)
        if key in mapping:
            print(f"bucket cannot be both mapped and dropped: {raw}", file=sys.stderr)
            return 1
        if not (isinstance(reason, str) and reason.strip()):
            print(f"dropped bucket needs a non-empty reason: {raw}", file=sys.stderr)
            return 1
        dropped_reasons[key] = reason.strip()

    grouped = collections.defaultdict(list)
    unrouted, dropped = [], []
    for raw_name, bucket in buckets.items():
        if not isinstance(bucket, dict):
            continue
        key = norm_key(raw_name)
        count = int(bucket.get("count", 0))
        if key in mapping:
            grouped[mapping[key]].append((raw_name, bucket))
        elif key in dropped_reasons:
            dropped.append({"bucket": raw_name, "count": count, "reason": dropped_reasons[key]})
        else:
            unrouted.append({"bucket": raw_name, "count": count})

    branch_order = {b["id"]: i for i, b in enumerate(taxonomy.get("branches", []))}
    fam_order = {}
    for b in taxonomy.get("branches", []):
        for i, fam in enumerate(b.get("families", [])):
            fam_order[(b["id"], fam["name"])] = i

    lines = [
        "# Bucket digest (explicit mapping only)",
        "",
        f"- routed buckets: {sum(len(v) for v in grouped.values())}",
        f"- dropped buckets: {len(dropped)}",
        f"- unrouted buckets: {len(unrouted)}",
        "",
    ]
    for (bid, fam), items in sorted(grouped.items(), key=lambda kv: (branch_order.get(kv[0][0], 99), fam_order.get(kv[0], 99))):
        lines.append(f"## {bid} · {fam} ({len(items)} buckets)")
        lines.append("")
        for name, bucket in sorted(items, key=lambda kv: -int(kv[1].get("count", 0))):
            lines.append(f"- `{name}` ×{bucket.get('count', 0)}"
                         f" · medium: {', '.join(bucket.get('top_medium') or []) or '—'}"
                         f" · brushwork: {', '.join(bucket.get('top_brushwork') or []) or '—'}"
                         f" · surface: {', '.join(bucket.get('top_surface') or []) or '—'}")
        lines.append("")

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "digest.md").write_text("\n".join(lines), encoding="utf-8")
    (out_dir / "unrouted.json").write_text(
        json.dumps(sorted(unrouted, key=lambda r: -r["count"]), ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "dropped.json").write_text(
        json.dumps(sorted(dropped, key=lambda r: -r["count"]), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"routed={sum(len(v) for v in grouped.values())} dropped={len(dropped)} unrouted={len(unrouted)} -> {out_dir}/digest.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
