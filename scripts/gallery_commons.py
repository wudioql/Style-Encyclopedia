#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Second image source: Wikimedia Commons, keyword search, FIRST HIT only.

Policy (see docs/provenance.md 外链图源, AGENTS 第 7 节):
- Only entries listed in KEYWORDS are queried (well-known art/photo techniques with a generic keyword).
- The first search result is the only candidate. If it is not an image or its licence is not one of
  CC0 / Public domain / CC BY / CC BY-SA, the entry gets no image (no fallback to the 2nd hit).
- Match level is always 关键词首条 (keyword first hit, not verified as the same style).
- Only external links are stored (thumb URL on upload.wikimedia.org, page URL, author, licence).
  Nothing is downloaded or copied into the repo.
Writes entries with source == "commons" into data/gallery_map.json, keeping clio entries untouched.
Usage: python3 scripts/gallery_commons.py            (network needed)
"""
import json, pathlib, sys, time, urllib.error, urllib.parse, urllib.request, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GMAP = ROOT / "data" / "gallery_map.json"
API = "https://commons.wikimedia.org/w/api.php"
UA = "StyleEncyclopedia-gallery-check/1.0 (research; external links only)"
MATCH = "关键词首条"

# entry id -> generic search keyword (no artist or IP names)
KEYWORDS = {
    "baroque-oil-painting": "baroque painting",
    "rococo-decorative": "rococo painting",
    "pointillist-divisionism": "pointillism painting",
    "gongbi-meticulous": "gongbi painting",
    "persian-miniature": "persian miniature painting",
    "pre-raphaelite-painting": "pre-raphaelite painting",
    "color-field-painting": "color field painting",
    "hard-edge-painting": "hard-edge painting",
    "suprematism-geometric-abstract": "suprematism painting",
    "dunhuang-mural-painting": "dunhuang mural",
    "thangka-buddhist-painting": "thangka painting",
    "cloisonne-enamel-craft": "cloisonne enamel",
    "lacquer-painting": "lacquerware painting",
    "batik-wax-resist": "batik textile",
    "macro-photography": "macro photography",
    "infrared-photography": "infrared photography",
    "fisheye-lens-photography": "fisheye lens photograph",
    "albumen-print": "albumen print photograph",
    "daguerreotype-plate-art": "daguerreotype photograph",
    "wet-collodion-wet-plate": "collodion wet plate photograph",
    "tintype-ferrotype-portrait": "tintype photograph",
    "cyanotype-blueprint-art": "cyanotype print",
    "tilt-shift-miniature-photography": "tilt-shift photography",
    "aerial-drone-photography": "aerial photography",
    "street-documentary-photography": "street photography",
    "lomography-light-leaks": "light leak film photograph",
    "swiss-international-typography": "swiss style poster",
    "mandala-geometric-line-painting": "mandala painting",
    "plaster-fresco-painting": "fresco painting",
    "geometric-origami-art": "origami",
    "folk-paper-cut-painting": "chinese paper cutting",
    "glazed-porcelain-ceramic-art": "blue and white porcelain",
    "embroidery-thread-art": "embroidery",
    "expressive-brushstroke-painting": "expressionism painting",
    "plein-air-brushwork-painting": "plein air painting",
    "sci-fi-concept-art": "concept art",
    "anime-background-painting": "anime background art",
    "long-exposure-trails": "long exposure photography",
    "star-trail-photography-art": "star trail photography",
    "grainy-monochrome-film": "black and white film photography",
    "instant-polaroid": "polaroid photograph",
    "retro-pc98-game-art": "pc-98 game",
    "vintage-comic-offset-print": "vintage comic book print",
    "risograph-print-texture": "risograph print",
}

# Entries whose first hit was reviewed by eye and does not depict the technique. Dropped, never swapped for a later hit.
REJECTED = {
    "anime-background-painting": "首条为动漫角色，非背景画",
    "color-field-painting": "首条为色条图表，非色域绘画",
    "lacquer-painting": "首条不能确认为漆画",
    "long-exposure-trails": "首条为农机，与长曝光无关",
    "pointillist-divisionism": "首条为梵高自画像，非点彩",
    "pre-raphaelite-painting": "首条为学院派油画，非前拉斐尔派",
    "retro-pc98-game-art": "首条为 PC-FX 主机，非游戏画面",
    "rococo-decorative": "首条为拉尔森画作，非洛可可"
}

ALLOWED = re.compile(r"^(CC0|Public domain|PD-|CC BY(-SA)?( \d\.\d)?$)")


def get(params):
    url = API + "?" + urllib.parse.urlencode(dict(params, format="json", formatversion=2))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):  # Commons rate-limits (HTTP 429); back off and retry
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as err:
            if err.code != 429:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("Commons API still rate-limited after retries")


def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def first_hit(keyword):
    data = get({
        "action": "query", "generator": "search", "gsrsearch": keyword,
        "gsrnamespace": 6, "gsrlimit": 1, "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime", "iiurlwidth": 640,
    })
    pages = sorted(data.get("query", {}).get("pages", []), key=lambda p: p.get("index", 0))
    if not pages:
        return None, "no result"
    p = pages[0]
    info = (p.get("imageinfo") or [{}])[0]
    if not info.get("mime", "").startswith("image/") or "thumburl" not in info:
        return None, "first hit is not a still image"
    meta = info.get("extmetadata", {})
    lic = meta.get("LicenseShortName", {}).get("value", "")
    if not ALLOWED.match(lic) or "NC" in lic or "ND" in lic:
        return None, f"licence not allowed: {lic or 'unknown'}"
    return {
        "style": p["title"],
        "match": MATCH,
        "source": "commons",
        "url": info["thumburl"],
        "page": info["descriptionurl"],
        "credit": strip(meta.get("Artist", {}).get("value", ""))[:120] or "作者见来源页",
        "license": lic,
        "query": keyword,
    }, None


def main():
    doc = json.loads(GMAP.read_text(encoding="utf-8"))
    entries = {e["id"] for e in json.loads((ROOT / "data/styles.json").read_text(encoding="utf-8"))["entries"]}
    m = doc["map"]
    for eid in list(m):
        if m[eid].get("source") == "commons":
            del m[eid]  # rebuild commons part from scratch; clio entries are untouched
    kept, skipped = 0, []
    for eid, kw in KEYWORDS.items():
        assert eid in entries, f"unknown entry {eid}"
        if eid in REJECTED:
            skipped.append((eid, "rejected on review: " + REJECTED[eid]))
            continue
        if eid in m:
            skipped.append((eid, "already has clio image"))
            continue
        hit, why = first_hit(kw)
        time.sleep(2)
        if hit:
            m[eid] = hit
            kept += 1
        else:
            skipped.append((eid, why))
    doc["rejected_commons"] = REJECTED
    doc["source"]["commons"] = {
        "name": "Wikimedia Commons（关键词首条）",
        "page": "https://commons.wikimedia.org/",
        "policy": "每条只取关键词搜索的第一条结果；许可须为 CC0 / 公有领域 / CC BY / CC BY-SA；仅外链，不下载、不复制；标注为「关键词首条」，不代表同风格。",
        "image_license": "逐张见 license 字段，作者与来源页逐条注明",
    }
    doc["match_levels"]["关键词首条"] = "Commons 关键词搜索第一条结果，未核对是否为同一风格，仅供参考"
    GMAP.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"commons kept {kept}; skipped {len(skipped)}")
    for eid, why in skipped:
        print("  skip", eid, "-", why)


if __name__ == "__main__":
    sys.exit(main())
