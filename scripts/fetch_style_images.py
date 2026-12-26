#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch one public-domain "original" reference image per style entry.

Sources (both allow redistribution of the image file):
  * Cleveland Museum of Art Open Access API  — images whose share_license_status is CC0
  * Art Institute of Chicago API            — images whose is_public_domain is True

Pipeline per entry:
  1. read the query from data/image_queries.json (hand-curated, one line per entry)
  2. ask Cleveland first, then AIC; keep a licence-clean hit only
  3. download the "web" rendition, downscale to 400 px, re-encode as WebP (local fallback copy)
  4. write img/<entry-id>.webp and img/manifest.json
  5. merge the records into data/gallery_map.json under kind="original"

Nothing is written for an entry that has no licence-clean hit; those stay image-less
rather than getting a wrong picture.

    python3 scripts/fetch_style_images.py --dry-run      # report only, write nothing
    python3 scripts/fetch_style_images.py                # fetch + write images and gallery_map
    python3 scripts/fetch_style_images.py --only ukiyo-e-woodblock,cyanotype-blueprint-art
"""
import argparse
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUERIES = ROOT / "data" / "image_queries.json"
GALLERY = ROOT / "data" / "gallery_map.json"
STYLES = ROOT / "data" / "styles.json"
IMGDIR = ROOT / "img"
MANIFEST = IMGDIR / "manifest.json"

UA = {"User-Agent": "StyleEncyclopedia/1.0 (static art-reference fetch; non-commercial research)"}
THUMB = 400
QUALITY = 72


def get_json(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def get_bytes(url, timeout=40):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# ---------------------------------------------------------------- Cleveland
def _text(a):
    """All searchable text of one Cleveland record, for the `require` filter."""
    bits = [a.get("title"), a.get("technique"), a.get("type"), a.get("description"),
            a.get("department"), a.get("culture"), a.get("creators")]
    return " ".join(str(b) for b in bits if b).lower()


def cleveland_by_accession(acc):
    """Pin one exact Cleveland object (preferred path for hand-verified picks)."""
    url = ("https://openaccess-api.clevelandart.org/api/artworks/"
           "?cc0=1&has_image=1&limit=5&q=" + urllib.parse.quote(acc))
    try:
        data = get_json(url)
    except Exception:                                          # noqa: BLE001
        return {}
    for a in data.get("data", []):
        if a.get("accession_number") != acc:
            continue
        return _rec(a)
    return {}


def _rec(a):
    img = (a.get("images") or {}).get("web") or {}
    creator = ""
    for c in a.get("creators") or []:
        if c.get("role") == "artist" and c.get("description"):
            creator = c["description"]
            break
    return {
        "source": "cma",
        "remote": img.get("url") or "",
        "page": a.get("url") or "",
        "title": a.get("title") or "",
        "creator": creator or ", ".join(a.get("culture") or []),
        "date": a.get("creation_date") or "",
        "medium": a.get("technique") or a.get("type") or "",
        "license": "CC0",
        "holding": "The Cleveland Museum of Art",
        "accession": a.get("accession_number") or "",
    }


def cleveland(query, require=(), exclude=()):
    url = ("https://openaccess-api.clevelandart.org/api/artworks/"
           "?cc0=1&has_image=1&limit=20&q=" + urllib.parse.quote(query))
    try:
        data = get_json(url)
    except Exception as e:                                    # noqa: BLE001
        return {"error": f"cma: {e}"}
    for a in data.get("data", []):
        if a.get("share_license_status") != "CC0":
            continue
        img = (a.get("images") or {}).get("web") or {}
        if not img.get("url") or img["url"] in exclude:
            continue
        if require and not any(r.lower() in _text(a) for r in require):
            continue
        creator = ""
        for c in a.get("creators") or []:
            if c.get("role") == "artist" and c.get("description"):
                creator = c["description"]
                break
        return {
            "source": "cma",
            "remote": img["url"],
            "page": a.get("url") or "",
            "title": a.get("title") or "",
            "creator": creator or ", ".join(a.get("culture") or []),
            "date": a.get("creation_date") or "",
            "medium": a.get("technique") or a.get("type") or "",
            "license": "CC0",
            "holding": "The Cleveland Museum of Art",
            "accession": a.get("accession_number") or "",
        }
    return {}


# ------------------------------------------------------- Art Institute Chicago
def aic(query, require=(), exclude=()):
    url = ("https://api.artic.edu/api/v1/artworks/search?q=" + urllib.parse.quote(query)
           + "&limit=8&fields=id,title,image_id,is_public_domain,artist_title,date_display,medium_display,credit_line")
    try:
        data = get_json(url)
    except Exception as e:                                    # noqa: BLE001
        return {"error": f"aic: {e}"}
    for a in data.get("data", []):
        if not a.get("is_public_domain") or not a.get("image_id"):
            continue
        remote = f"https://www.artic.edu/iiif/2/{a['image_id']}/full/843,/0/default.jpg"
        if remote in exclude:
            continue
        if require:
            blob = " ".join(str(a.get(k) or "") for k in
                            ("title", "medium_display", "classification_title", "artist_title")
                            ).lower()
            if not any(r.lower() in blob for r in require):
                continue
        return {
            "source": "aic",
            "remote": remote,
            "page": f"https://www.artic.edu/artworks/{a['id']}",
            "title": a.get("title") or "",
            "creator": a.get("artist_title") or "",
            "date": a.get("date_display") or "",
            "medium": a.get("medium_display") or "",
            "license": "Public domain",
            "holding": "Art Institute of Chicago",
            "accession": str(a.get("id") or ""),
        }
    return {}


def credit_line(rec):
    bits = [rec.get("creator"), rec.get("title"), rec.get("date")]
    bits = [b for b in bits if b]
    return "，".join(bits) + f"（{rec['holding']}，{rec['license']}）"


def thumb_webp(raw):
    """返回 (webp bytes, w, h)；同时给出宽高，前端才能预留位置避免跳动。"""
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > THUMB or im.height > THUMB:
        im.thumbnail((THUMB, THUMB), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=QUALITY, method=6)
    return buf.getvalue(), im.width, im.height


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)

    queries = json.loads(QUERIES.read_text(encoding="utf-8"))["queries"]
    wanted = set(x for x in args.only.split(",") if x)

    styles = json.loads(STYLES.read_text(encoding="utf-8"))
    known = {e["id"] for e in styles["entries"]}
    missing = [k for k in queries if k not in known]
    if missing:
        print("ERROR: query keys are not entry ids:", missing, file=sys.stderr)
        return 1

    gallery = json.loads(GALLERY.read_text(encoding="utf-8"))
    manifest = {}
    if MANIFEST.exists():
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if not args.dry_run:
        IMGDIR.mkdir(exist_ok=True)

    hits, misses = [], []
    used = {v.get("remote") for v in gallery["map"].values() if v.get("remote")}
    for eid, spec in sorted(queries.items()):
        if wanted and eid not in wanted:
            continue
        if isinstance(spec, str):
            spec = {"query": spec}
        q = spec.get("query") or f"accession:{spec.get('accession')}"
        require = tuple(spec.get("require") or ())
        if spec.get("accession"):
            rec = cleveland_by_accession(spec["accession"])
            if rec and not rec.get("remote"):
                rec = {}
        else:
            rec = cleveland(q, require, used) or aic(q, require, used)
        if not rec or rec.get("error"):
            misses.append((eid, q, (rec or {}).get("error", "no licence-clean hit")))
            continue
        used.add(rec["remote"])
        rec.update({"id": eid, "query": q, "kind": "original", "match": "原作",
                    "credit": credit_line(rec)})
        local_rel = f"img/{eid}.webp"
        rec["local"] = local_rel
        hit = f"{rec['source']} · {rec['title'][:52]}"
        if args.dry_run:
            hits.append((eid, q, hit))
            continue
        try:
            raw = get_bytes(rec["remote"])
            webp, tw, th = thumb_webp(raw)
        except Exception as e:                                # noqa: BLE001
            misses.append((eid, q, f"download failed: {e}"))
            continue
        (ROOT / local_rel).write_bytes(webp)
        rec["bytes"] = len(webp)
        rec["w"], rec["h"] = tw, th
        rec["src_bytes"] = len(raw)
        manifest[eid] = {k: rec[k] for k in
                         ("source", "remote", "page", "title", "creator", "date",
                          "license", "holding", "accession", "credit", "local", "bytes")}
        gallery["map"][eid] = rec
        hits.append((eid, q, f"{hit} · {len(webp)//1024} KB"))

    for eid, q, msg in hits:
        print(f"  OK   {eid:34s} [{q[:34]:34s}] {msg}")
    for eid, q, msg in misses:
        print(f"  MISS {eid:34s} [{q[:34]:34s}] {msg}")
    print(f"\n{len(hits)} hits, {len(misses)} misses")

    if args.dry_run:
        return 0
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True),
                        encoding="utf-8")
    gallery.setdefault("source", {})["cma"] = {
        "name": "Cleveland Museum of Art · Open Access",
        "page": "https://www.clevelandart.org/open-access",
        "policy": "仅收录 share_license_status=CC0 的作品；图片与元数据均为公有领域，可下载、可缓存、可再分发。",
        "image_license": "CC0 1.0",
    }
    gallery["source"]["aic"] = {
        "name": "Art Institute of Chicago · Public Domain",
        "page": "https://api.artic.edu/docs/",
        "policy": "仅收录 is_public_domain=true 的作品；图片为公有领域。",
        "image_license": "Public domain",
    }
    GALLERY.write_text(json.dumps(gallery, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)} and {GALLERY.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
