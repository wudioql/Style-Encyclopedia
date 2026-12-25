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

# 1. build validation
r = subprocess.run([sys.executable, str(ROOT / "build/build.py"), "--check"], capture_output=True, text=True)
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
check("AGENTS entry count", f"（当前 {n_entries}）" in read("AGENTS.md"))
check("production entry count", f"{n_entries} 条条目" in read("docs/production.md"))

# 4. licence protection
check("README states MegaStyle research-only carve-out", "仅限研究与教育用途" in readme and "125 项" in readme)
check("commercial-use clause is scoped to original content only", readme.count("可以复制、改编与商用") == 1 and re.search(r"原创编辑内容[^\n]*可以复制、改编与商用", readme) is not None)
check("MegaStyle-origin count is 125 as documented", n_mega == 125, f"computed {n_mega}")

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
