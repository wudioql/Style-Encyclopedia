#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the single-file site (index.html) from data/styles.json + data/taxonomy.json.

Usage:
    python3 tools/build.py            # validate, sync taxonomy counts, write index.html
    python3 tools/build.py --check    # validate only, write nothing

Standard library only. taxonomy.json is the structural source of truth
(branch / subgroup / family names and order, labels and notes); this script
recomputes all counts from styles.json and writes them back into taxonomy.json.

Errors block the build. Warnings are printed and do not block.
"""
import argparse
import collections
import copy
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STYLES = ROOT / "data" / "styles.json"
TAXONOMY = ROOT / "data" / "taxonomy.json"
TEMPLATE = ROOT / "tools" / "template.html"
OUT = ROOT / "index.html"

REQUIRED = ("id", "name_zh", "name_en", "impression_zh", "texture_phrase_en")
ORIGINS = {"常识补全", "MegaStyle 筛选改写", "项目补写"}
ARCHIVE_DISPOSITIONS = {"variant", "merged", "tag_alias"}
TAG_GROUPS = {"游戏与手游", "角色与吉祥物", "机甲与科幻", "漫画与出版", "动画与影视", "婚礼与时尚", "氛围与亚文化"}
MOD_GROUPS = {"光影色调", "材质", "复古劣化", "构图"}  # 构图组 2026-12-26 新增（荷兰角）：机位/画框维度独立于光影
VISUAL_KEYS = ("构图", "色彩", "光线", "质感")
GALLERY_PATH = ROOT / "data" / "gallery_map.json"
GALLERY_BASE = "https://lumenastrum.github.io/clio-style-preview/gallery/"
MATCH_LEVELS = {"同风格", "近似参考", "关键词首条", "原作"}
IMAGE_KINDS = {"original", "render", "keyword"}
# 公有领域原作图源：只允许这两个接口，且只允许其 CDN 与作品页域名
ORIGINAL_HOSTS = {
    "cma": ("https://openaccess-cdn.clevelandart.org/", "https://clevelandart.org/art/"),
    "aic": ("https://www.artic.edu/iiif/", "https://www.artic.edu/artworks/"),
}
ORIGINAL_LICENSES = re.compile(r"^(CC0( 1\.0)?|Public domain|PD-.*)$")
# second source (scripts/gallery_commons.py): first Commons hit only, links only, licence-checked
COMMONS_THUMB_HOSTS = ("https://thumb.wikimedia.org/", "https://upload.wikimedia.org/")
COMMONS_PAGE_HOST = "https://commons.wikimedia.org/"
COMMONS_LICENSE = re.compile(r"^(CC0|Public domain|PD-|CC BY(-SA)?( \d\.\d)?$)")
# 家族条数下限（<4）的证据豁免：配额改证据（2026-12-26 决策）。
# 豁免家族必须仍有 ≥3 条 texture 互异的配方，且理由在此登记；新家族不豁免。
FAMILY_EXEMPTIONS = {
    "清透半厚涂与空气感": "皮肤上色/肤质类碎片降层后剩 3 条可区分配方（半厚涂空气感、眼神光细描、透感发丝）",
    "柔光二次元3D": "环境光遮蔽上色折叠为宿主变体后剩 3 条（柔光二次元3D、软体挤压弹性、磨砂哑光立体）",
}
# colour words that should not appear in a style name_en (B5: downgraded to warning).
# 唯一实现：build 与 tests/audit_data.py 共用 color_hits()；材料名词与固定光影搭配豁免。
COLOR_WORDS = re.compile(r"\b(red|blue|green|yellow|pink|purple|golden|gold|silver|black|white|neon|teal|orange)\b", re.I)
COLOR_EXEMPT_PHRASES = ("charcoal", "blue hour", "golden hour", "golden age", "neon glow")


def color_hits(name_en):
    """name_en 中的色彩词（已剔除材料名词/固定搭配：charcoal、blue hour、golden hour、neon glow）。"""
    s = (name_en or "").lower()
    for ph in COLOR_EXEMPT_PHRASES:
        s = s.replace(ph, " ")
    return COLOR_WORDS.findall(s)


# 修饰层中性化（2026-12-26 决策）：修饰可叠加任意画风，name_en 不得绑定 anime/japanese 出身；
# 二次元检索词留在 name_zh/aliases 中。
MODIFIER_ORIGIN_RE = re.compile(r"\b(anime|japanese)\b", re.I)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_and_sync(data, taxonomy):
    """Return (fresh_taxonomy, errors, warnings). fresh_taxonomy has recomputed counts."""
    errors, warnings = [], []
    entries = data.get("entries", [])
    modifiers = data.get("modifiers", [])
    tags = data.get("content_tags", [])
    archive = data.get("variant_archive", [])

    # --- field completeness + id uniqueness across all pools ---
    seen = {}
    for pool_name, pool in (("entries", entries), ("modifiers", modifiers),
                            ("content_tags", tags), ("variant_archive", archive)):
        for rec in pool:
            for f in REQUIRED:
                if not rec.get(f):
                    errors.append(f"{pool_name}/{rec.get('id', '?')}: missing {f}")
            rid = rec.get("id")
            if rid in seen:
                errors.append(f"duplicate id: {rid} (in {seen[rid]} and {pool_name})")
            seen[rid] = pool_name
            if pool_name != "variant_archive" and not rec.get("aliases"):
                warnings.append(f"{pool_name}/{rid}: no aliases (search recall weaker)")
            if rec.get("origin") not in ORIGINS:
                errors.append(f"{pool_name}/{rid}: origin {rec.get('origin')!r} not in {sorted(ORIGINS)}")
    entry_ids = {e["id"] for e in entries}
    tag_ids = {t["id"] for t in tags}
    for rec in archive:
        if rec["id"] in entry_ids:
            errors.append(f"variant_archive id also present as entry: {rec['id']}")
        disp = rec.get("disposition")
        host = rec.get("host_id")
        if disp not in ARCHIVE_DISPOSITIONS:
            errors.append(f"variant_archive/{rec['id']}: disposition {disp!r} not in {sorted(ARCHIVE_DISPOSITIONS)}")
        elif disp in ("variant", "merged") and host not in entry_ids:
            errors.append(f"variant_archive/{rec['id']}: host_id {host!r} is not an entry (disposition={disp})")
        elif disp == "tag_alias" and host not in tag_ids:
            errors.append(f"variant_archive/{rec['id']}: host_id {host!r} is not a content_tag (disposition=tag_alias)")

    # --- 反向引用：宿主 variants 索引 <-> variant_archive 必须双向一致（2026-12-26 补，原只查单向） ---
    entry_by_id = {e["id"]: e for e in entries}
    arch_by_id = {a["id"]: a for a in archive}
    for e in entries:
        for v in e.get("variants", []):
            vid = v.get("id")
            if vid not in arch_by_id:
                errors.append(f"entry {e['id']}: variant {vid!r} has no variant_archive record")
            elif arch_by_id[vid].get("host_id") != e["id"]:
                errors.append(f"variant {vid!r}: archive host_id {arch_by_id[vid].get('host_id')!r} != hosting entry {e['id']!r}")
    for a in archive:
        if a.get("disposition") in ("variant", "merged"):
            host = entry_by_id.get(a.get("host_id"))
            if host is not None and a["id"] not in {v.get("id") for v in host.get("variants", [])}:
                errors.append(f"variant_archive/{a['id']}: not listed in host {a.get('host_id')!r} variants index")

    # --- taxonomy structure: family -> (branch, subgroup) membership ---
    fam_home = {}
    for b in taxonomy.get("branches", []):
        for sg in b.get("subgroups", []):
            for fam in sg.get("families", []):
                fam_home[fam["name"]] = (b, sg)
    for b in taxonomy.get("branches", []):
        fam_names = {f["name"] for f in b.get("families", [])}
        sg_fams = {f["name"] for sg in b.get("subgroups", []) for f in sg.get("families", [])}
        if fam_names != sg_fams:
            errors.append(f"branch {b['id']}: families list and subgroups disagree")

    fam_counter = collections.Counter()
    for e in entries:
        fam_counter[(e.get("branch"), e.get("family"))] += 1
        home = fam_home.get(e.get("family"))
        if home is None:
            errors.append(f"entry {e['id']}: family not in taxonomy: {e.get('family')}")
            continue
        b, sg = home
        if e.get("branch") != b["id"]:
            errors.append(f"entry {e['id']}: branch {e.get('branch')} != taxonomy branch {b['id']}")
        if e.get("sub_id") != sg["id"]:
            errors.append(f"entry {e['id']}: sub_id {e.get('sub_id')} != taxonomy subgroup {sg['id']}")
        if color_hits(e.get("name_en", "")):
            warnings.append(f"entry {e['id']}: name_en contains a colour word (check it is not a subject/finish): {e['name_en']}")
        vz = e.get("visual_zh")
        if not isinstance(vz, dict) or any(not isinstance(vz.get(k), str) or not vz.get(k).strip() for k in VISUAL_KEYS):
            errors.append(f"entry {e['id']}: visual_zh must have non-empty {VISUAL_KEYS}")

    for (bid, fname), n in fam_counter.items():
        if n < 3:
            errors.append(f"family {bid}/{fname} has only {n} entries (<3 minimum even with exemption); merge or fill it")
        elif n < 4 and fname not in FAMILY_EXEMPTIONS:
            errors.append(f"family {bid}/{fname} has only {n} entries (<4); merge, fill it, or register an evidence exemption")

    # --- modifiers and content tags: group enum + from_family must be real or empty ---
    for m in modifiers:
        if m.get("group") not in MOD_GROUPS:
            errors.append(f"modifier {m['id']}: group {m.get('group')!r} not in {sorted(MOD_GROUPS)}")
        if MODIFIER_ORIGIN_RE.search(m.get("name_en", "")):
            errors.append(f"modifier {m['id']}: name_en contains anime/japanese (modifiers are origin-neutral; keep in aliases): {m['name_en']}")
        if color_hits(m.get("name_en", "")):
            warnings.append(f"modifier {m['id']}: name_en contains a colour word (check it is not a subject/finish): {m['name_en']}")
        ff = m.get("from_family", "")
        if ff and ff not in fam_home:
            errors.append(f"modifier {m['id']}: from_family {ff!r} is not a taxonomy family")
    for t in tags:
        if t.get("group") not in TAG_GROUPS:
            errors.append(f"content_tag {t['id']}: group {t.get('group')!r} not in {sorted(TAG_GROUPS)}")
        ff = t.get("from_family", "")
        if ff and ff not in fam_home:
            errors.append(f"content_tag {t['id']}: from_family {ff!r} is not a taxonomy family")

    # --- fresh taxonomy with recomputed counts (structure/order preserved) ---
    fresh = copy.deepcopy(taxonomy)
    for b in fresh.get("branches", []):
        b_total = 0
        for sg in b.get("subgroups", []):
            sg_total = 0
            for fam in sg.get("families", []):
                n = fam_counter.get((b["id"], fam["name"]), 0)
                fam["count"] = n
                sg_total += n
            sg["count"] = sg_total
            b_total += sg_total
        b["count"] = b_total
        b["families"] = [
            {"name": fam["name"], "count": fam["count"]}
            for sg in b.get("subgroups", []) for fam in sg.get("families", [])
        ]
    return fresh, errors, warnings


def validate_gallery(gallery, entry_ids, check_files=True):
    """Gallery map is optional. If present: ids exist, match enum, URLs only from the declared source.

    kind="original" 指可再分发的公有领域原作：必须带 credit/license/page，外链与本地缓存
    必须同时存在（在线优先 + 仓库兜底），本地文件缺失即构建失败。
    """
    errors = []
    if not gallery:
        return errors
    for eid, v in gallery.get("map", {}).items():
        if eid not in entry_ids:
            errors.append(f"gallery_map: unknown entry {eid}")
        if v.get("match") not in MATCH_LEVELS:
            errors.append(f"gallery_map/{eid}: match {v.get('match')!r} not in {sorted(MATCH_LEVELS)}")
        kind = v.get("kind") or ("keyword" if v.get("source") == "commons" else "render")
        if kind not in IMAGE_KINDS:
            errors.append(f"gallery_map/{eid}: kind {kind!r} not in {sorted(IMAGE_KINDS)}")
        if kind == "original":
            src = v.get("source")
            if src not in ORIGINAL_HOSTS:
                errors.append(f"gallery_map/{eid}: original source {src!r} not in {sorted(ORIGINAL_HOSTS)}")
            else:
                img_host, page_host = ORIGINAL_HOSTS[src]
                if not str(v.get("remote", "")).startswith(img_host):
                    errors.append(f"gallery_map/{eid}: remote url outside {img_host}")
                if not str(v.get("page", "")).startswith(page_host):
                    errors.append(f"gallery_map/{eid}: page url outside {page_host}")
            if not ORIGINAL_LICENSES.match(str(v.get("license", ""))):
                errors.append(f"gallery_map/{eid}: original licence not public domain: {v.get('license')!r}")
            for f in ("credit", "title", "holding"):
                if not str(v.get(f, "")).strip():
                    errors.append(f"gallery_map/{eid}: original missing {f}")
            if v.get("match") != "原作":
                errors.append(f"gallery_map/{eid}: original must use match 原作")
            local = str(v.get("local", ""))
            if local != f"img/{eid}.webp":
                errors.append(f"gallery_map/{eid}: original local must be img/{eid}.webp, got {local!r}")
            elif check_files and not (ROOT / local).exists():
                errors.append(f"gallery_map/{eid}: local fallback image missing: {local}")
            if not (isinstance(v.get("w"), int) and isinstance(v.get("h"), int)):
                errors.append(f"gallery_map/{eid}: original needs integer w/h (avoids layout shift)")
        if v.get("source") == "commons":
            if not str(v.get("url", "")).startswith(COMMONS_THUMB_HOSTS):
                errors.append(f"gallery_map/{eid}: commons url outside {COMMONS_THUMB_HOSTS}")
            if not str(v.get("page", "")).startswith(COMMONS_PAGE_HOST):
                errors.append(f"gallery_map/{eid}: commons page missing or outside {COMMONS_PAGE_HOST}")
            if not COMMONS_LICENSE.match(str(v.get("license", ""))) or "NC" in v.get("license", "") or "ND" in v.get("license", ""):
                errors.append(f"gallery_map/{eid}: commons licence not allowed: {v.get('license')!r}")
            if v.get("match") != "关键词首条":
                errors.append(f"gallery_map/{eid}: commons entries must be 关键词首条")
        elif kind == "render":
            if not str(v.get("url", "")).startswith(GALLERY_BASE):
                errors.append(f"gallery_map/{eid}: url outside declared source {GALLERY_BASE}")
            if not v.get("style"):
                errors.append(f"gallery_map/{eid}: missing style name")
    return errors


DATASET = ROOT / "dataset"
DATASET_STYLES = DATASET / "styles.json"
DATASET_SCHEMA = DATASET / "schema.json"
DATASET_PRESETS = DATASET / "presets.json"
DATASET_COMMERCIAL = DATASET / "styles-commercial.json"
VERSION = "2026.12.26"

LICENSE_BLOCK = {
    "dataset": "CC BY 4.0",
    "url": "https://creativecommons.org/licenses/by/4.0/",
    "restricted_origin": "MegaStyle 筛选改写",
    "restricted_note": "标记为该来源的记录共 125 项，源自 MegaStyle 数据集，官方许可仅限研究与教育用途，"
                       "不得用于商业或生产用途；其余记录可商用（CC BY 4.0，需署名）。",
    "attribution": "Style Encyclopedia · 画风百科（CC BY 4.0；MegaStyle 来源记录受限）",
}

STYLE_PROPS = {
    "id": {"type": "string", "pattern": "^[a-z0-9]+(-[a-z0-9]+)*$"},
    "commercial_ok": {"type": "boolean", "description": "false = MegaStyle 来源，仅研究与教育用途"},
    "name_zh": {"type": "string", "minLength": 1},
    "name_en": {"type": "string", "minLength": 1},
    "impression_zh": {"type": "string", "minLength": 10},
    "texture_phrase_en": {"type": "string", "minLength": 10},
    "origin": {"enum": sorted(ORIGINS)},
    "aliases": {"type": "array", "items": {"type": "string"}, "minItems": 1},
    "branch": {"enum": ["A", "B", "C", "D"]},
    "family": {"type": "string", "minLength": 1},
    "sub_id": {"type": "string"},
    "tags": {"type": "array", "items": {"type": "string"}},
    "variants": {"type": "array", "items": {
        "type": "object", "required": ["id", "name_zh"],
        "properties": {"id": {"type": "string"}, "name_zh": {"type": "string"}, "name_en": {"type": "string"}},
        "additionalProperties": False}},
    "visual_zh": {"type": "object", "required": list(VISUAL_KEYS),
                  "properties": {k: {"type": "string", "minLength": 1} for k in VISUAL_KEYS},
                  "additionalProperties": False},
}

def build_schema():
    """Hand-written JSON Schema for the published dataset (draft 2020-12)."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://github.com/lumenastrum/style-encyclopedia/dataset/schema.json",
        "title": "Style Encyclopedia dataset",
        "type": "object",
        "required": ["name", "version", "license", "counts", "taxonomy", "styles", "modifiers", "content_tags"],
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string"},
            "version": {"type": "string"},
            "license": {"type": "object", "required": ["dataset", "restricted_origin", "attribution"],
                        "properties": {"dataset": {"type": "string"}, "url": {"type": "string"},
                                       "restricted_origin": {"type": "string"}, "restricted_note": {"type": "string"},
                                       "attribution": {"type": "string"}}},
            "by_branch": {"type": "object", "additionalProperties": {"type": "integer"}},
            "restricted_ids": {"type": "array", "items": {"type": "string"}},
            "restricted_counts": {"type": "object", "additionalProperties": {"type": "integer"}},
            "counts": {"type": "object",
                       "required": ["entries", "modifiers", "content_tags", "variant_aliases"],
                       "properties": {k: {"type": "integer", "minimum": 0}
                                      for k in ("entries", "modifiers", "content_tags", "variant_aliases", "variant_archive")}},
            "taxonomy": {"type": "object", "required": ["branches"], "properties": {"branches": {"type": "array"}}},
            "styles": {"type": "array", "items": {"$ref": "#/$defs/style"}},
            "modifiers": {"type": "array", "items": {"$ref": "#/$defs/modifier"}},
            "content_tags": {"type": "array", "items": {"$ref": "#/$defs/content_tag"}},
        },
        "$defs": {
            "style": {"type": "object", "required": list(REQUIRED) + ["branch", "family", "aliases", "visual_zh"],
                      "properties": STYLE_PROPS, "additionalProperties": True},
            "modifier": {"type": "object", "required": ["id", "name_zh", "name_en", "impression_zh", "texture_phrase_en", "group"],
                         "properties": {"id": {"type": "string"}, "name_zh": {"type": "string"},
                                        "name_en": {"type": "string"}, "impression_zh": {"type": "string"},
                                        "texture_phrase_en": {"type": "string"}, "group": {"type": "string"}},
                         "additionalProperties": True},
            "content_tag": {"type": "object", "required": ["id", "name_zh", "name_en", "group"],
                            "properties": {"id": {"type": "string"}, "name_zh": {"type": "string"},
                                           "name_en": {"type": "string"}, "group": {"type": "string"}},
                            "additionalProperties": True},
        },
    }

def build_presets(data):
    """生成器模板：只给「怎么拼」，不重复 `styles.json` 里已有的内容。

    每条风格的短语本来就在 `styles.json` 的 `texture_phrase_en` 里，再抄一份到 presets
    只会制造第二个真相源（和 240 KB 冗余），所以这里只保留约定与模板。
    也不给具体模型参数（步数、CFG、采样器在不同模型上差异太大，编出来的数字会误导人）。
    """
    return {
        "version": VERSION,
        "note": "只提供拼接约定与模板，不含模型参数；短语请从 styles.json 的 texture_phrase_en 取。",
        "convention": {
            "positive": "subject, {name_en}, {texture_phrase_en}, {modifier phrases}",
            "why": "画风短语描述的是画面特征（线、色、光、质感），不含主体；主体放最前面，风格放中间，修饰放最后。",
            "negative": "low quality, blurry, watermark（本项目不提供逐风格的负向词）",
        },
        "templates": {
            "generic": {"positive": "{subject}, {style}, {modifiers}", "negative": "low quality, blurry, watermark"},
            "midjourney": {"positive": "{subject}, {style}, {modifiers} --style raw", "negative": "{subject}, {style}, {modifiers} --no low quality, watermark"},
            "stable_diffusion": {"positive": "{subject}, {style}, {modifiers}", "negative": "{negative_extra}, lowres, bad anatomy, watermark"},
            "comfyui": {"positive": "{subject}, {style}, {modifiers}", "negative": "lowres, watermark",
                        "hint": "style 段接在正向提示词末尾，权重 1.0；需要更强时用 (style:1.2)。"},
        },
        "modifier_groups": sorted({m.get("group", "光影色调") for m in data.get("modifiers", [])}),
    }

def export_dataset(payload, data):
    DATASET.mkdir(exist_ok=True)
    ds = {
        "name": "Style Encyclopedia · 画风百科",
        "version": VERSION,
        "license": LICENSE_BLOCK,
        "counts": payload["meta"]["counts"],
        "by_branch": payload["meta"]["by_branch"],
        "taxonomy": payload["taxonomy"],
        "styles": data.get("entries", []),
        "modifiers": data.get("modifiers", []),
        "content_tags": data.get("content_tags", []),
    }
    restricted = [x["id"] for x in data.get("entries", []) if x.get("origin") == "MegaStyle 筛选改写"]
    for pool in ("entries", "modifiers", "variant_archive"):
        for rec in data.get(pool, []):
            if rec.get("origin") is not None:
                rec["commercial_ok"] = rec["origin"] != "MegaStyle 筛选改写"
    ds["restricted_ids"] = restricted
    ds["restricted_counts"] = {"styles": len(restricted),
                               "modifiers": sum(1 for m in data.get("modifiers", []) if m.get("origin") == "MegaStyle 筛选改写"),
                               "variant_archive": sum(1 for a in data.get("variant_archive", []) if a.get("origin") == "MegaStyle 筛选改写")}
    DATASET_STYLES.write_text(json.dumps(ds, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # 商用可用导出：剔除全部受限记录
    commercial = json.loads(json.dumps(ds))
    commercial["styles"] = [x for x in commercial["styles"] if x.get("commercial_ok", True)]
    commercial["modifiers"] = [x for x in commercial["modifiers"] if x.get("commercial_ok", True)]
    commercial["counts"] = dict(commercial["counts"], entries=len(commercial["styles"]),
                                modifiers=len(commercial["modifiers"]))
    commercial["license"] = dict(LICENSE_BLOCK, dataset="CC BY 4.0（已剔除 MegaStyle 来源记录）",
                                 restricted_note="本文件不含任何 MegaStyle 来源记录，可整体商用，需署名。")
    commercial["restricted_ids"] = []
    DATASET_COMMERCIAL.write_text(json.dumps(commercial, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    DATASET_SCHEMA.write_text(json.dumps(build_schema(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    DATASET_PRESETS.write_text(json.dumps(build_presets(data), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return len(ds["styles"])

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="validate only; write nothing")
    ap.add_argument("--export-only", action="store_true", help="rebuild dataset/ only (no index.html)")
    args = ap.parse_args(argv)

    data = load_json(STYLES)
    taxonomy = load_json(TAXONOMY)
    fresh, errors, warnings = validate_and_sync(data, taxonomy)
    gallery = load_json(GALLERY_PATH) if GALLERY_PATH.exists() else None
    errors += validate_gallery(gallery, {e["id"] for e in data.get("entries", [])})
    if gallery:
        seen_url, kinds = {}, collections.Counter()
        for eid, v in gallery.get("map", {}).items():
            kinds[v.get("kind") or ("keyword" if v.get("source") == "commons" else "render")] += 1
            u = v.get("remote") or v.get("url")
            if u in seen_url:
                warnings.append(f"gallery_map: {eid} reuses the image of {seen_url[u]}")
            else:
                seen_url[u] = eid
        gallery_counts = dict(kinds)
    else:
        gallery_counts = {}
    for w in warnings:
        print("WARN:", w, file=sys.stderr)
    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(" -", err, file=sys.stderr)
        return 1

    entries = data.get("entries", [])
    payload = {
        "meta": {
            "counts": {
                "entries": len(entries),
                "modifiers": len(data.get("modifiers", [])),
                "content_tags": len(data.get("content_tags", [])),
                "variant_aliases": sum(len(e.get("variants", [])) for e in entries),
                "variant_archive": len(data.get("variant_archive", [])),
            },
            "by_branch": dict(sorted(collections.Counter(e["branch"] for e in entries).items())),
        },
        "taxonomy": fresh,
        "entries": entries,
        "modifiers": data.get("modifiers", []),
        "content_tags": data.get("content_tags", []),
        "gallery": (gallery or {}).get("map", {}),
        "gallery_source": (gallery or {}).get("source", {}),
    }
    template = TEMPLATE.read_text(encoding="utf-8")
    if "__DATA_JSON__" not in template:
        print("template missing __DATA_JSON__ placeholder", file=sys.stderr)
        return 1
    html = template.replace(
        "__DATA_JSON__",
        json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"),
    )
    if args.check:
        print(f"check OK: {payload['meta']['counts']} by_branch={payload['meta']['by_branch']} "
              f"images={gallery_counts} warnings={len(warnings)}")
        return 0
    TAXONOMY.write_text(json.dumps(fresh, ensure_ascii=False, indent=1), encoding="utf-8")
    n_ds = export_dataset(payload, data)
    if not args.export_only:
        OUT.write_text(html, encoding="utf-8")
        print(f"built index.html: {payload['meta']['counts']} by_branch={payload['meta']['by_branch']} warnings={len(warnings)}")
    print(f"exported dataset/: styles={n_ds} schema + presets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
