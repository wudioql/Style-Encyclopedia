import os
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A4: 收起 in search results must work; tag/modifier detail renders; sidebar family jump."""
import sys
from playwright.sync_api import sync_playwright
URL = os.environ.get("SE_URL","http://127.0.0.1:8010/index.html")
SHOT = os.environ.get("SE_SHOTS","/tmp")
ok_all = True
def check(name, ok, detail=""):
    global ok_all
    ok_all = ok_all and bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail != "" else ""))
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load")
    pg.fill("#q", "水彩")
    pg.wait_for_timeout(350)
    before = pg.locator(".erow[data-entry]").count()
    pg.locator(".famhead", has_text="收起").count()
    btn = pg.locator("button.mini", has_text="收起 ⌃").first
    check("search result has 收起 button", btn.count() == 1)
    btn.click()
    pg.wait_for_timeout(200)
    after = pg.locator(".erow[data-entry]").count()
    check("A4 收起 in search collapses rows", after < before, f"{before}->{after}")
    # reopen by clicking the header
    pg.locator(".fam.tile .tname").first.click()
    pg.wait_for_timeout(200)
    check("A4 header click reopens in search", pg.locator(".erow[data-entry]").count() >= before, pg.locator(".erow[data-entry]").count())
    pg.fill("#q", "")
    pg.wait_for_timeout(300)
    # tag detail
    pg.evaluate("document.querySelector('[data-toggle-fam^=\"TAG|\"]').click()")
    pg.wait_for_timeout(200)
    tag = pg.locator(".erow[data-entry^='tag:']").first
    check("tag rows present", tag.count() == 1)
    tag.click(); pg.wait_for_timeout(120)
    check("tag detail opens with copy button", pg.locator(".edetail.open [data-copy]").count() >= 1)
    # sidebar family jump（默认大纲只到子类一级，先展开 A1 才渲染家族行）
    pg.evaluate("document.querySelector(\"[data-side-toggle-sub='A1']\").click()")
    pg.wait_for_timeout(150)
    pg.locator("#dtree [data-jump-fam]").nth(3).click()
    pg.wait_for_timeout(300)
    check("sidebar family jump opens the family in body", pg.locator(".fam.open").count() >= 1)
    check("no page errors", not errs, errs[:2])
    b.close()
print("ALL PASS" if ok_all else "SOME FAIL")
sys.exit(0 if ok_all else 1)
