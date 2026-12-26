#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract style buckets from the downloaded source files.

A "bucket" is one normalized style-head name (e.g. "cel shaded animation").
For every bucket occurring at least --min-count times we tally the facet
columns (medium / brushwork / surface / pattern / edge) and keep a few
example facet combinations. The output (work_data/buckets.json) is the
candidate pool for screening; it makes no taxonomy decisions.

Inputs (either or both):
- metadata.csv (from download_sources.py): a wide table whose first column is
  the style head; facet columns are located by header name when present
  (medium, brushwork, surface/texture, pattern, edge/outline, color, light),
  falling back to the historical column positions documented in README of
  the dataset table layout.
- style_indices.pkl: a dict whose keys are style sentences of the form
  "In the style of <head>, <color>, <light>, <medium>, <texture>, <brushwork>"
  and whose values are image row indices (ignored here). Loaded with a
  whitelist unpickler (containers only) -- never unpickle untrusted data
  without it.

Usage:
    python3 research/extract_buckets.py [--csv work_data/raw/metadata.csv]
                                       [--pkl work_data/raw/style_indices.pkl]
                                       [--out work_data/buckets.json] [--min-count 10]
"""
import argparse
import collections
import csv
import json
import pickle
import pathlib
import re
import sys



def norm_key(x):
    x = (x or "").strip().lower()
    x = x.replace("-", " ").replace("_", " ").replace("/", " ")
    x = re.sub(r"[^a-z0-9 ]+", " ", x)
    return re.sub(r"\s+", " ", x).strip()


def clean_tok(x):
    x = (x or "").strip().rstrip(".").strip()
    return "" if (not x or x.upper() == "N/A") else x


HEADER_ALIASES = {
    "head": ("style", "head", "name", "style_name", "overall_style"),
    "color": ("color", "colour", "palette"),
    "light": ("light", "lighting"),
    "pattern": ("pattern",),
    "surface": ("surface", "texture"),
    "medium": ("medium", "media"),
    "brushwork": ("brushwork", "brush"),
    "edge": ("edge", "outline", "edge_outline"),
}
# Historical column positions used when the CSV has no recognisable header.
FALLBACK_COLS = {"head": 0, "color": 1, "light": 3, "pattern": 4, "surface": 5,
                 "medium": 6, "brushwork": 7, "edge": 8}


def detect_columns(header):
    cols = dict(FALLBACK_COLS)
    if not header:
        return cols, False
    lowered = [re.sub(r"[^a-z0-9 ]", " ", str(h).lower()).strip() for h in header]
    found = False
    for key, aliases in HEADER_ALIASES.items():
        for i, name in enumerate(lowered):
            if name in aliases or any(a in name.split() for a in aliases):
                cols[key] = i
                found = True
                break
    return cols, found


class BucketBuilder:
    def __init__(self):
        self.counts = collections.Counter()
        self.facets = {k: collections.defaultdict(collections.Counter)
                       for k in ("medium", "brushwork", "surface", "pattern", "edge")}
        self.examples = collections.defaultdict(list)

    def add(self, head, values, max_examples=5):
        head = norm_key(head)
        if not head:
            return
        self.counts[head] += 1
        for key in self.facets:
            val = clean_tok(values.get(key, ""))
            if val:
                self.facets[key][head][val] += 1
        if len(self.examples[head]) < max_examples:
            parts = []
            for label, key in (("medium", "medium"), ("brushwork", "brushwork"),
                               ("surface", "surface"), ("pattern", "pattern"),
                               ("edge/outline", "edge")):
                val = clean_tok(values.get(key, ""))
                if val:
                    parts.append(f"{label}: {val}")
            self.examples[head].append({
                "texture_parts": " ; ".join(parts),
                "optional_light": clean_tok(values.get("light", "")),
                "optional_color": clean_tok(values.get("color", "")),
            })

    def finish(self, min_count):
        out = {}
        for head, n in self.counts.most_common():
            if n < min_count:
                continue
            out[head] = {
                "count": n,
                "top_medium": [k for k, _ in self.facets["medium"][head].most_common(6)],
                "top_brushwork": [k for k, _ in self.facets["brushwork"][head].most_common(5)],
                "top_surface": [k for k, _ in self.facets["surface"][head].most_common(4)],
                "top_pattern": [k for k, _ in self.facets["pattern"][head].most_common(4)],
                "top_edge_outline": [k for k, _ in self.facets["edge"][head].most_common(4)],
                "examples": self.examples[head],
            }
        return out


def extract_csv(path, builder):
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        first = next(reader, None)
        if first is None:
            return
        cols, has_header = detect_columns(first)
        if not has_header:
            # No recognisable header: the first row is data.
            rows = [first]
            rows.extend(reader)
        else:
            rows = reader
        need = max(cols.values()) + 1
        for row in rows:
            if not row or len(row) < need:
                continue
            values = {k: row[i] for k, i in cols.items()}
            builder.add(values.get("head", ""), values)


_ALLOWED = {(m, n) for m in ("builtins", "collections") for n in
            ("dict", "list", "tuple", "set", "int", "str", "Counter", "OrderedDict")}


class SafeUnpickler(pickle.Unpickler):
    """Whitelist unpickler: containers only."""

    def find_class(self, module, name):
        if (module, name) in _ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"Blocked class: {module}.{name}")


STYLE_RX = re.compile(r"(?is)^\s*In the style of\s*([^,]+?)\s*,\s*(.+?)\s*$")


def extract_pkl(path, builder):
    with path.open("rb") as fp:
        data = SafeUnpickler(fp).load()
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: expected a dict in pickle, got {type(data).__name__}")
    for sentence in data.keys():
        if not isinstance(sentence, str):
            continue
        m = STYLE_RX.match(sentence)
        head = m.group(1).strip() if m else sentence[:40]
        rest = m.group(2) if m else sentence
        parts = [p.strip() for p in rest.rstrip(".").split(", ")]
        values = {}
        if len(parts) == 5:  # color, light, medium, texture, brushwork
            values = {"color": parts[0], "light": parts[1], "medium": parts[2],
                      "surface": parts[3], "brushwork": parts[4]}
        builder.add(head, values)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", default="work_data/raw/metadata.csv")
    ap.add_argument("--pkl", default="work_data/raw/style_indices.pkl")
    ap.add_argument("--out", default="work_data/buckets.json")
    ap.add_argument("--min-count", type=int, default=10)
    args = ap.parse_args(argv)

    builder = BucketBuilder()
    used = 0
    csv_path = pathlib.Path(args.csv)
    if csv_path.exists():
        extract_csv(csv_path, builder)
        used += 1
        print(f"csv buckets processed: {csv_path}")
    pkl_path = pathlib.Path(args.pkl)
    if pkl_path.exists():
        extract_pkl(pkl_path, builder)
        used += 1
        print(f"pkl buckets processed: {pkl_path}")
    if not used:
        print("no input files found; run scripts/download_sources.py first", file=sys.stderr)
        return 1
    summary = builder.finish(args.min_count)
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"buckets (>={args.min_count}): {len(summary)} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
