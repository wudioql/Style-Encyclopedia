#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Search gates: zero-result rate (332 queries) + top-1 relevance (tests/ref/top1_cases.json).

For each zero-result query it reads the result head ("找到 N 条风格 · M 项修饰 · K 个题材")
and counts queries where all three are 0. Gate: overall <= 15% (ceiling tightened from 25%
on 2026-12-26, P0-A). The top-1 gate then checks, for each curated query, whether an
acceptable record ranks first (gate >=85%) / within top 3 (>=95%) in the rendered order —
zero-result rate alone rewards wrong-but-nonempty results (e.g. "night vision" -> astronomy).
Historical baseline 36% (pre P0-1) is recorded in docs/ROADMAP.md. Run with the page served.
Env: SE_URL, SE_ZERO_LIMIT, SE_TOP1_MIN, SE_TOP3_MIN.
"""
import collections, json, os, statistics, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("SE_URL", "http://127.0.0.1:8010/index.html")
LIMIT = float(os.environ.get("SE_ZERO_LIMIT", "0.15"))  # overall zero-result ceiling (P0-A tightening)
TOP1_MIN = float(os.environ.get("SE_TOP1_MIN", "0.85"))
TOP3_MIN = float(os.environ.get("SE_TOP3_MIN", "0.95"))
queries = json.load(open(os.path.join(ROOT, "tests/ref/zero_result_queries.json"), encoding="utf-8"))
top1_cases = json.load(open(os.path.join(ROOT, "tests/ref/top1_cases.json"), encoding="utf-8"))["cases"]

READ = """() => {
  const b = document.querySelector('.reshead b');
  if (!b) return {s: 0, m: 0, t: 0};
  const m = b.textContent.match(/找到 (\\d+) 条风格 · (\\d+) 项修饰 · (\\d+) 个题材/);
  return m ? {s: +m[1], m: +m[2], t: +m[3]} : {s: 0, m: 0, t: 0};
}"""

TIME = """(qs) => qs.map(q => { const t = performance.now(); runQuery(q); return performance.now() - t; })"""
ORDER = """() => [...document.querySelectorAll('[data-entry]')].map(el => el.getAttribute('data-entry'))"""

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
    top_rows = []
    for case in top1_cases:
        pg.fill("#q", case["q"])
        pg.wait_for_timeout(180)
        order = pg.evaluate(ORDER)
        acc = case["accept"]
        if acc and (acc[0].startswith("mod:") or acc[0].startswith("tag:")):
            seq = order
        else:
            seq = [x for x in order if not x.startswith("mod:") and not x.startswith("tag:")]
        rank = next((i + 1 for i, x in enumerate(seq) if x in acc), None)
        top_rows.append((case["q"], rank))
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

top1 = sum(1 for _, r in top_rows if r == 1); top3 = sum(1 for _, r in top_rows if r is not None and r <= 3)
top1_rate = top1 / max(1, len(top_rows)); top3_rate = top3 / max(1, len(top_rows))
print(f"TOP1      {len(top_rows):4d} {top1_rate:11.0%}  (gate {TOP1_MIN:.0%})   TOP3 {top3_rate:.0%} (gate {TOP3_MIN:.0%})")
for q, r in top_rows:
    if r != 1:
        print(f"  top-miss {q!r}: rank={r}")
if errs:
    print("pageerrors:", errs[:3])
    sys.exit(1)
sys.exit(0 if overall <= LIMIT and top1_rate >= TOP1_MIN and top3_rate >= TOP3_MIN else 1)
