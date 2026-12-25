#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Search benchmark (tests/search_cases.json): each query must surface its expected record in the rendered results.
Pass threshold: 90%. Run with the page served. Env: SE_URL."""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("SE_URL", "http://127.0.0.1:8010/index.html")
cases = json.load(open(os.path.join(ROOT, "tests/search_cases.json"), encoding="utf-8"))["cases"]
THRESH = 0.9

def row_id(expected):
    if expected.startswith("mod:"): return expected
    if expected.startswith("tag:"): return expected
    return expected

fails = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(300)
    for query, expected in cases:
        pg.fill("#q", "")
        pg.wait_for_timeout(180)
        pg.fill("#q", query)
        pg.wait_for_timeout(330)
        hit = pg.locator(f'[data-entry="{row_id(expected)}"]').count() > 0
        if not hit:
            fails.append((query, expected))
    b.close()

n = len(cases); ok = n - len(fails); rate = ok / n
for q, e in fails:
    print("MISS", repr(q), "->", e)
print(f"search benchmark: {ok}/{n} = {rate:.1%} (threshold {THRESH:.0%})")
if errs:
    print("page errors:", errs[:2])
sys.exit(0 if (rate >= THRESH and not errs) else 1)
