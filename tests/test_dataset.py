#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Published dataset checks. Run from repo root: python3 tests/test_dataset.py

Verifies dataset/styles.json matches data/styles.json (no drift), satisfies
dataset/schema.json (skipped when jsonschema is not installed), carries the
licence block, and that presets cover every style.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


src, ds = load("data/styles.json"), load("dataset/styles.json")
sch, pre = load("dataset/schema.json"), load("dataset/presets.json")
com = load("dataset/styles-commercial.json")

check("dataset exported", bool(ds.get("styles")))
def strip(recs):
    """导出时会加 commercial_ok（derived）；比对时忽略它。"""
    return [{k: v for k, v in r.items() if k != "commercial_ok"} for r in recs]


check("styles match data/styles.json (no drift)", strip(ds["styles"]) == src["entries"],
      f'{len(ds["styles"])} vs {len(src["entries"])}')
check("modifiers + tags match", strip(ds["modifiers"]) == src["modifiers"] and ds["content_tags"] == src["content_tags"])
check("counts match", ds["counts"]["entries"] == len(src["entries"]) and
      ds["counts"]["modifiers"] == len(src["modifiers"]))
check("licence block present", ds["license"]["dataset"] == "CC BY 4.0" and
      ds["license"]["restricted_origin"] == "MegaStyle 筛选改写" and "125" in ds["license"]["restricted_note"])
check("restricted records still flagged", sum(1 for s in ds["styles"] if s.get("origin") == "MegaStyle 筛选改写")
      == sum(1 for s in src["entries"] if s.get("origin") == "MegaStyle 筛选改写"))
check("presets stay small (no duplicated per-style data)",
      len(json.dumps(pre, ensure_ascii=False)) < 8_000, f'{len(json.dumps(pre, ensure_ascii=False))} bytes')
check("presets state the join convention", "texture_phrase_en" in pre["convention"]["positive"])
check("presets do not invent model parameters",
      not any(k in json.dumps(pre["templates"]) for k in ("steps", "cfg", "sampler", "--v ", "--s ")))
check("presets cover the four platforms",
      set(pre["templates"]) == {"generic", "midjourney", "stable_diffusion", "comfyui"})

try:
    import jsonschema
except ImportError:
    print("SKIP schema validation (jsonschema not installed)")
else:
    v = jsonschema.Draft202012Validator(sch)
    errs = list(v.iter_errors(ds))
    check("dataset validates against schema.json", not errs, "; ".join(e.message for e in errs[:3]))
    errs_c = list(v.iter_errors(com))
    check("commercial export validates against the same schema", not errs_c,
          "; ".join(e.message for e in errs_c[:3]))

check("commercial export drops every restricted style",
      not any(not x.get("commercial_ok", True) for x in com["styles"]) and com["restricted_ids"] == [],
      f'{len(com["styles"])} styles left')
check("commercial export keeps the rest", len(com["styles"]) ==
      sum(1 for x in ds["styles"] if x.get("commercial_ok", True)))
check("commercial export states it is commercially clean", "已剔除" in com["license"]["dataset"])

check("schema declares draft 2020-12", sch.get("$schema", "").endswith("2020-12/schema"))
check("schema requires id/name/impression/texture on styles",
      all(f in sch["$defs"]["style"]["required"] for f in
          ("id", "name_zh", "name_en", "impression_zh", "texture_phrase_en")))

rd = (ROOT / "dataset" / "README.md").read_text(encoding="utf-8")
check("dataset/README.md states the real entry count",
      f"全部 {len(ds['styles'])} 条风格" in rd, f"expects {len(ds['styles'])}")
check("dataset/README.md states the real commercial split",
      f"362 → {len(com['styles'])}" in rd or f"{len(ds['styles'])} → {len(com['styles'])}" in rd,
      f"commercial has {len(com['styles'])}")

print(f"\n{'FAILED' if fails else 'OK'}: {len(fails)} failing")
sys.exit(1 if fails else 0)
