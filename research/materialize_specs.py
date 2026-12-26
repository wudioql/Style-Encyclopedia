#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate candidate specs and merge approved ones into data/styles.json.

Specs are written directly (human/LLM fills every field; see
docs/production.md). The former MegaStyle bucket pipeline that used to
generate spec templates was removed 2026-12-26 (see git history). This script is fail-closed: it validates EVERY spec first, applies
the batch to a copy of the data, re-runs the site validation
(tools/build.py rules) on the result, and only then writes. On any failure
nothing is written.

Actions:
- entry     new style entry (requires branch/family/sub_id from taxonomy)
- modifier  new composable modifier (requires group)
- tag       new content/application tag (requires from_family)
- variant   fold into an existing entry: name index goes to the host entry's
            `variants`, full text goes to `variant_archive`

Usage:
    python3 research/materialize_specs.py [specs.json] [--dry-run]
"""
import argparse
import copy
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ID_RX = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
COLOR_WORDS = {
    "red", "orange", "yellow", "green", "blue", "purple", "pink", "brown",
    "black", "white", "gray", "grey", "gold", "silver", "violet", "cyan",
    "magenta", "beige", "cream", "turquoise", "teal", "navy", "maroon",
    "olive", "coral", "ivory", "charcoal", "crimson", "scarlet", "amber",
}
SCENE_HINTS = {
    "portrait", "girl", "boy", "woman", "man", "cat", "dog", "bird",
    "flower", "forest", "ocean", "mountain", "cityscape", "landscape",
}
GROUPS = {"光影色调", "材质", "复古劣化"}
ORIGINS = {"MegaStyle 筛选改写", "常识补全", "项目补写"}
POOLS = {"entry": "entries", "modifier": "modifiers", "tag": "content_tags"}


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def words(text):
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def norm_en(text):
    return " ".join(words(text))


def taxonomy_maps(taxonomy):
    fam_home, branch_label, sub_label = {}, {}, {}
    for b in taxonomy.get("branches", []):
        branch_label[b["id"]] = b["label"]
        for sg in b.get("subgroups", []):
            sub_label[sg["id"]] = sg["label"]
            for fam in sg.get("families", []):
                fam_home[fam["name"]] = (b["id"], sg["id"])
    return fam_home, branch_label, sub_label


def validate_specs(specs, data, taxonomy):
    errors, warnings = [], []
    fam_home, branch_label, sub_label = taxonomy_maps(taxonomy)
    existing_ids = {r["id"] for pool in ("entries", "modifiers", "content_tags", "variant_archive")
                    for r in data.get(pool, [])}
    existing_en = {norm_en(e.get("name_en", "")) for e in data.get("entries", [])}
    existing_zh = {e.get("name_zh", "") for e in data.get("entries", [])}
    entry_ids = {e["id"] for e in data.get("entries", [])}
    seen_ids, seen_en, seen_zh = set(), set(), set()

    for i, spec in enumerate(specs):
        where = f"spec[{i}] id={spec.get('id') or '?'}"
        action = spec.get("action") or {"entries": "entry", "modifiers": "modifier",
                                        "content_tags": "tag"}.get(spec.get("pool", ""), "")
        if action not in ("entry", "modifier", "tag", "variant"):
            errors.append(f"{where}: unknown action {spec.get('action')!r}")
            continue
        sid = spec.get("id") or ""
        if not ID_RX.match(sid):
            errors.append(f"{where}: id must be kebab-case")
        if sid in existing_ids or sid in seen_ids:
            errors.append(f"{where}: duplicate id")
        seen_ids.add(sid)
        for field in ("name_zh", "name_en", "impression_zh", "texture_phrase_en"):
            if not str(spec.get(field) or "").strip():
                errors.append(f"{where}: missing {field}")
        name_en = spec.get("name_en") or ""
        if name_en.strip().endswith("."):
            errors.append(f"{where}: name_en must not end with a period")
        if "in the style of" in name_en.lower():
            errors.append(f"{where}: name_en must not contain 'in the style of'")
        color_hits = sorted(set(words(name_en)) & COLOR_WORDS)
        tex_hits = sorted(set(words(spec.get("texture_phrase_en", ""))) & COLOR_WORDS)
        if color_hits:
            errors.append(f"{where}: specific color words in name_en: {', '.join(color_hits)} (put tone relations only)")
        if tex_hits:
            warnings.append(f"{where}: color words in texture_phrase_en: {', '.join(tex_hits)}")
        if len(words(name_en)) > 12:
            warnings.append(f"{where}: name_en longer than 12 words")
        if len(words(spec.get("texture_phrase_en", ""))) < 5:
            warnings.append(f"{where}: texture_phrase_en shorter than 5 words")
        scene_hits = sorted(set(words(name_en)) & SCENE_HINTS)
        if scene_hits:
            warnings.append(f"{where}: possible subject/scene words in name_en: {', '.join(scene_hits)}")
        nen, nzh = norm_en(name_en), spec.get("name_zh") or ""
        if nen and (nen in existing_en or nen in seen_en):
            errors.append(f"{where}: duplicate name_en against existing/spec entries")
        if nzh and (nzh in existing_zh or nzh in seen_zh):
            errors.append(f"{where}: duplicate name_zh against existing/spec entries")
        seen_en.add(nen)
        seen_zh.add(nzh)
        origin = spec.get("origin") or ("MegaStyle 筛选改写" if spec.get("bucket") else "常识补全")
        if origin not in ORIGINS:
            errors.append(f"{where}: origin must be one of {sorted(ORIGINS)}")
        if action == "entry":
            fam = spec.get("family") or ""
            home = fam_home.get(fam)
            if home is None:
                errors.append(f"{where}: family not in taxonomy: {fam}")
            else:
                if spec.get("branch") and spec["branch"] != home[0]:
                    errors.append(f"{where}: branch {spec.get('branch')} != taxonomy branch {home[0]} for family {fam}")
                if spec.get("sub_id") and spec["sub_id"] != home[1]:
                    errors.append(f"{where}: sub_id {spec.get('sub_id')} != taxonomy subgroup {home[1]}")
        elif action == "modifier":
            if spec.get("group") not in GROUPS:
                errors.append(f"{where}: modifier group must be one of {sorted(GROUPS)}")
        elif action == "tag":
            if not str(spec.get("from_family") or "").strip():
                errors.append(f"{where}: tag requires from_family")
        elif action == "variant":
            if spec.get("host_id") not in entry_ids:
                errors.append(f"{where}: variant host_id not an existing entry: {spec.get('host_id')}")
    return errors, warnings


def apply_specs(specs, data, taxonomy):
    fam_home, branch_label, sub_label = taxonomy_maps(taxonomy)
    out = copy.deepcopy(data)
    by_id = {e["id"]: e for e in out.get("entries", [])}
    summary = collections_summary = {"entries": 0, "modifiers": 0, "content_tags": 0, "variants": 0}
    for spec in specs:
        action = spec.get("action") or {"entries": "entry", "modifiers": "modifier",
                                        "content_tags": "tag"}.get(spec.get("pool", ""), "")
        origin = spec.get("origin") or ("MegaStyle 筛选改写" if spec.get("bucket") else "常识补全")
        base = {
            "id": spec["id"], "name_zh": spec["name_zh"], "name_en": spec["name_en"],
            "impression_zh": spec["impression_zh"], "texture_phrase_en": spec["texture_phrase_en"],
            "origin": origin, "aliases": spec.get("aliases") or [],
        }
        if action == "entry":
            bid, sid = fam_home[spec["family"]]
            rec = {**base, "branch": bid, "branch_label": branch_label[bid],
                   "family": spec["family"], "sub_id": sid, "sub_label": sub_label[sid],
                   "tags": spec.get("tags") or [], "variants": []}
            out["entries"].append(rec)
            by_id[rec["id"]] = rec
            summary["entries"] += 1
        elif action == "modifier":
            rec = {**base, "group": spec["group"], "from_family": spec.get("from_family") or ""}
            out["modifiers"].append(rec)
            summary["modifiers"] += 1
        elif action == "tag":
            rec = {**base, "from_family": spec["from_family"]}
            out["content_tags"].append(rec)
            summary["content_tags"] += 1
        elif action == "variant":
            host = by_id[spec["host_id"]]
            host.setdefault("variants", []).append(
                {"id": spec["id"], "name_zh": spec["name_zh"], "name_en": spec["name_en"]})
            out.setdefault("variant_archive", []).append(
                {**base, "disposition": "variant", "host_id": spec["host_id"]})
            summary["variants"] += 1
    return out, summary


def load_site_builder():
    spec = importlib.util.spec_from_file_location("site_build", ROOT / "tools" / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("specs", nargs="?", default="work_data/candidate_specs.json")
    ap.add_argument("--dry-run", action="store_true", help="validate only; write nothing")
    args = ap.parse_args(argv)

    specs_path = pathlib.Path(args.specs)
    if not specs_path.exists():
        print(f"specs not found: {specs_path}", file=sys.stderr)
        return 1
    specs = load_json(specs_path)
    if not isinstance(specs, list) or not specs:
        print("specs file must be a non-empty list", file=sys.stderr)
        return 1
    data = load_json(ROOT / "data" / "styles.json")
    taxonomy = load_json(ROOT / "data" / "taxonomy.json")

    errors, warnings = validate_specs(specs, data, taxonomy)
    for w in warnings:
        print("warning:", w)
    if errors:
        print("SPEC VALIDATION FAILED (nothing written):", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        return 1

    mutated, summary = apply_specs(specs, data, taxonomy)
    builder = load_site_builder()
    _fresh, site_errors, _site_warnings = builder.validate_and_sync(mutated, taxonomy)
    if site_errors:
        print("SITE VALIDATION FAILED (nothing written):", file=sys.stderr)
        for e in site_errors:
            print(" -", e, file=sys.stderr)
        return 1
    print(f"specs OK: {summary}")
    if args.dry_run:
        print("dry-run: no files written")
        return 0
    target = ROOT / "data" / "styles.json"
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(mutated, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(target)
    print(f"updated {target}; rebuilding site...")
    return builder.main([])


if __name__ == "__main__":
    sys.exit(main())
