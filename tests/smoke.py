#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke tests (stdlib only). Run from repo root: python3 tests/smoke.py

Checks: build validation passes; built index.html is in sync with data;
docs state the same counts as data; licence scope statement is present and
the unscoped commercial claim is gone; inline JS parses (if node is installed).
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
n_entries, n_fams = len(E), len({(e["branch"], e["family"]) for e in E})
n_mod, n_tag = len(M), len(T)
n_var = sum(len(e.get("variants", [])) for e in E)
n_arch = len(A)
n_mega = sum(1 for x in E + M + A if x.get("origin") == "MegaStyle 筛选改写")
n_mega_styles = sum(1 for x in E if x.get("origin") == "MegaStyle 筛选改写")
n_mega_mod = sum(1 for x in M if x.get("origin") == "MegaStyle 筛选改写")

# 1. build validation
r = subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--check"], capture_output=True, text=True)
check("build --check passes", r.returncode == 0, r.stderr[-400:])

# 2. built page in sync with data
html = read("index.html") if (ROOT / "index.html").exists() else ""
check("index.html exists", bool(html))
check("index.html embeds current entry count", f'"entries": {n_entries}' in html or f'"entries":{n_entries}' in html)

# 3. docs carry the same numbers
readme = read("README.md")
check("README entry count", f"**{n_entries} 条风格条目、{n_fams} 个家族**" in readme)
check("README variant count", f"{n_var} 个已折叠变体别名" in readme)
check("README archive count", f"全文档案 {n_arch} 条" in readme)
prov = read("docs/provenance.md")
prov_arch_row = [l for l in prov.splitlines() if l.startswith("| 变体档案 |")]
check("provenance archive total", bool(prov_arch_row) and prov_arch_row[0].rstrip("|").split("|")[-1].strip() == str(n_arch), prov_arch_row)
agents = read("AGENTS.md")
check("AGENTS entry count", f"（当前 {n_entries}）" in agents)
check("AGENTS modifier count", f"可叠加修饰（光影、材质、复古劣化、构图，当前 {n_mod}）" in agents)
check("AGENTS content-tag count", f"题材/用途标签（当前 {n_tag}）" in agents)
check("production entry count", f"{n_entries} 条条目" in read("docs/production.md"))
check("README commercial subset size", f"只有 {n_entries - n_mega_styles} 条风格 + {len(M) - n_mega_mod} 项修饰" in readme)

# 4. licence protection
check("README states MegaStyle research-only carve-out", "仅限研究与教育用途" in readme and "125 项" in readme)
check("commercial-use clause is scoped to original content only", readme.count("可以复制、改编与商用") == 1 and re.search(r"原创编辑内容[^\n]*可以复制、改编与商用", readme) is not None)
check("MegaStyle-origin count is 125 as documented", n_mega == 125, f"computed {n_mega}")

# 5. reference images: provenance is enforced, not promised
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
n_render = sum(1 for v in gm.values() if v.get("kind") == "render")
n_keyword = sum(1 for v in gm.values() if v.get("kind") == "keyword")
check("README image counts match data",
      f"（{len(orig)} 条，`kind=original`" in readme and f"（{n_render} 条，`同风格`" in readme
      and f"（{n_keyword} 条，`关键词首条`" in readme,
      f"render {n_render} keyword {n_keyword}")

# 6. inline JS parses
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
