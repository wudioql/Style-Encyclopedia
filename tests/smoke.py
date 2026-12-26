#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke tests (stdlib only). Run from repo root: python3 tests/smoke.py

Checks: build validation passes; built index.html is in sync with data;
licence scope statement is present and the unscoped commercial claim is
gone; reference-image provenance is present in data; inline JS parses
(if node is installed).

Document counts are deliberately NOT asserted here: numbers live in data/
and build output, docs may lag cosmetically without failing the build
(the former doc-count asserts made every data change drag four markdown
files along — removed 2026-12-26, see the first-principles final review).
"""
import json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


data = json.loads(read("data/styles.json"))
E, M, T, A = data["entries"], data["modifiers"], data["content_tags"], data["variant_archive"]
n_entries = len(E)
n_mega = sum(1 for x in E + M + A if x.get("origin") == "MegaStyle 筛选改写")

# 1. build validation
r = subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--check"], capture_output=True, text=True)
check("build --check passes", r.returncode == 0, r.stderr[-400:])

# 2. built page in sync with data
html = read("index.html") if (ROOT / "index.html").exists() else ""
check("index.html exists", bool(html))
check("index.html embeds current entry count", f'"entries": {n_entries}' in html or f'"entries":{n_entries}' in html)

# 3. licence protection
readme = read("README.md")
check("README states MegaStyle research-only carve-out", "仅限研究与教育用途" in readme and "125 项" in readme)
check("commercial-use clause is scoped to original content only", readme.count("可以复制、改编与商用") == 1 and re.search(r"原创编辑内容[^\n]*可以复制、改编与商用", readme) is not None)
check("MegaStyle-origin count is 125 as documented", n_mega == 125, f"computed {n_mega}")

# 4. reference images: provenance is enforced, not promised
gm = json.loads(read("data/gallery_map.json"))["map"]
orig = {k: v for k, v in gm.items() if v.get("kind") == "original"}
man = json.loads(read("img/manifest.json"))
check("original images >= 80", len(orig) >= 80, f"computed {len(orig)}")
check("manifest covers exactly the originals", set(man) == set(orig), f"manifest {len(man)} vs gallery {len(orig)}")
check("every original carries licence + credit + source page + accession",
      all(v.get("license") in ("CC0", "Public domain") and v.get("credit") and v.get("page") and v.get("accession")
          for v in orig.values()))
check("every original has a local fallback on disk",
      all((ROOT / v["local"]).is_file() for v in orig.values()))
check("local fallbacks are small (no full-res pulls)",
      max((ROOT / v["local"]).stat().st_size for v in orig.values()) <= 60_000)
check("img/ total stays under 2 MB", sum(f.stat().st_size for f in (ROOT / "img").glob("*.webp")) < 2_000_000)
check("images are lazy-loaded with reserved space",
      'loading="lazy"' in html and 'data-local=' in html and 'decoding="async"' in html)

# 5. inline JS parses
node = shutil.which("node")
if node and (ROOT / "index.html").exists():
    m = re.search(r"<script>(.*?)</script>", html, re.S)
    tmp = pathlib.Path("/tmp/_smoke_inline.js")
    tmp.write_text(m.group(1), encoding="utf-8")
    r = subprocess.run([node, "--check", str(tmp)], capture_output=True, text=True)
    check("inline JS parses", r.returncode == 0, r.stderr[-300:])
else:
    print("SKIP inline JS (node not installed or no index.html)")

print(f"\n{'FAILED' if fails else 'OK'}: {len(fails)} failing")
sys.exit(1 if fails else 0)
