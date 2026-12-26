#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-result rate benchmark (tests/ref/zero_result_queries.json, 332 queries).

Report-only guard for the search layer: for each query it reads the result head
("找到 N 条风格 · M 项修饰 · K 个题材") and counts the queries where all three are 0.
The historical baseline (36% overall, before the P0-1 ranking fix) and the current
per-kind figures are recorded in docs/ROADMAP.md. Run with the page served. Env: SE_URL.
"""
import collections, json, os, statistics, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("SE_URL", "http://127.0.0.1:8010/index.html")
LIMIT = float(os.environ.get("SE_ZERO_LIMIT", "0.25"))  # overall zero-result ceiling
queries = json.load(open(os.path.join(ROOT, "tests/ref/zero_result_queries.json"), encoding="utf-8"))

READ = """() => {
  const b = document.querySelector('.reshead b');
  if (!b) return {s: 0, m: 0, t: 0};
  const m = b.textContent.match(/找到 (\\d+) 条风格 · (\\d+) 项修饰 · (\\d+) 个题材/);
  return m ? {s: +m[1], m: +m[2], t: +m[3]} : {s: 0, m: 0, t: 0};
}"""

TIME = """(qs) => qs.map(q => { const t = performance.now(); runQuery(q); return performance.now() - t; })"""

rows = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(400)
    for q in queries:
        pg.fill("#q", q["q"])
        pg.wait_for_timeout(120)
        r = pg.evaluate(READ)
        rows.append((q["kind"], q["q"], r["s"] + r["m"] + r["t"]))
    times = pg.evaluate(TIME, [q["q"] for q in queries])
    b.close()

times.sort()
lat_med = statistics.median(times)
lat_max = times[-1]

print(f"{'kind':6s} {'n':>4s} {'zero-result':>12s}")
by = collections.defaultdict(list)
for kind, q, total in rows:
    by[kind].append(total)
for kind in sorted(by):
    v = by[kind]
    print(f"{kind:6s} {len(v):4d} {sum(1 for x in v if x == 0) / len(v):11.0%}")
overall = sum(1 for _, _, t in rows if t == 0) / len(rows)
print(f"{'ALL':6s} {len(rows):4d} {overall:11.0%}  (ceiling {LIMIT:.0%})")
print(f"检索耗时（页面内 runQuery，同一批 {len(rows)} 条查询，各跑一次）："
      f"中位 {lat_med:.1f} ms，最慢 {lat_max:.1f} ms")

if errs:
    print("pageerrors:", errs[:3])
    sys.exit(1)
sys.exit(0 if overall <= LIMIT else 1)
