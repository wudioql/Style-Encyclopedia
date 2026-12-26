#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P2 checks: external reference image (load / switch / unreachable fallback),
favorites + recent copies persisted in localStorage, deep links #e=<id>.
Run with the page served (see docs/ROADMAP.md section 6). Env: SE_URL."""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("SE_URL", "http://127.0.0.1:8010/index.html")
GALLERY = json.load(open(os.path.join(ROOT, "data/gallery_map.json"), encoding="utf-8"))["map"]
MAPPED = "cel-shaded-anime"               # mapped entry, family 赛璐璐与平涂 (collapsed by default)
assert MAPPED in GALLERY
ok_all = True

def check(name, ok, detail=""):
    global ok_all
    ok_all = ok_all and bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail != "" else ""))

def open_entry(pg, eid):
    pg.evaluate(f"location.hash='#e={eid}'")
    pg.wait_for_timeout(350)

with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------- 1. reference image loads from the external source ----------
    ctx = b.new_context(viewport={"width": 1280, "height": 860})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL + f"#e={MAPPED}", wait_until="load")
    pg.wait_for_timeout(600)
    img = pg.locator(".edetail.open figure.shot img")
    check("deep link opens mapped entry with reference figure", img.count() == 1, img.count())
    src = img.get_attribute("src") if img.count() else ""
    check("reference image src is the declared external source", src.startswith(GALLERY[MAPPED]["url"][:60]), src[:90])
    loaded = pg.evaluate("(() => { const i=document.querySelector('.edetail.open figure.shot img'); return i ? i.complete && i.naturalWidth : 0; })()")
    check("reference image actually loads (network reachable)", loaded and loaded > 0, loaded)
    cap = pg.locator(".edetail.open figure.shot figcaption").inner_text() if img.count() else ""
    check("caption states source and that it is not the standard sample", "图源：clio-style-preview" in cap and "不代表本条目的标准样张" in cap, cap[:60])
    check("hash reflects open entry", pg.evaluate("location.hash") == f"#e={MAPPED}", pg.evaluate("location.hash"))

    # ---------- 2. switch off hides the figure; persists across reload ----------
    pg.locator("label:has(#shotToggle)").click()
    pg.wait_for_timeout(300)
    check("reference switch off removes figures", pg.locator("figure.shot").count() == 0)
    pg.reload(wait_until="load"); pg.wait_for_timeout(500)
    check("switch state persists after reload (off)", pg.evaluate("document.getElementById('shotToggle').checked") is False)
    pg.locator("label:has(#shotToggle)").click(); pg.wait_for_timeout(300)

    # ---------- 3. favorites: toggle, memo strip, persistence ----------
    open_entry(pg, MAPPED); pg.wait_for_timeout(200)
    pg.locator(".edetail.open [data-fav]").first.click(); pg.wait_for_timeout(150)
    fav = pg.evaluate("JSON.parse(localStorage.getItem('se.memo.v1')||'{}').fav||[]")
    check("favorite stored in localStorage", MAPPED in fav, fav)
    check("favorite button flips to 已收藏", "已收藏" in pg.locator(".edetail.open [data-fav]").first.inner_text())
    pg.reload(wait_until="load"); pg.wait_for_timeout(500)
    check("favorite survives reload (memo strip shows it)", pg.locator("#memo [data-deeplink]", has_text="赛璐璐平涂动画").count() == 1)
    pg.locator("#memo [data-deeplink]").first.click(); pg.wait_for_timeout(300)
    check("memo chip deep-links to the entry", pg.locator(f".edetail.open[data-detail='{MAPPED}']").count() == 1)

    # ---------- 4. recent copies ----------
    pg.locator(f"[data-detail='{MAPPED}'] [data-copy]").first.click(); pg.wait_for_timeout(150)
    rec = pg.evaluate("JSON.parse(localStorage.getItem('se.memo.v1')||'{}').recent||[]")
    check("copy records recent entry", rec[:1] == [MAPPED], rec)
    pg.reload(wait_until="load"); pg.wait_for_timeout(400)
    check("recent list survives reload", pg.locator("#memo", has_text="最近复制").count() == 1)

    # ---------- 5. unreachable external host: figure removed, no page error ----------
    ctx2 = b.new_context(viewport={"width": 1280, "height": 860})
    p2 = ctx2.new_page()
    errs2 = []
    p2.on("pageerror", lambda e: errs2.append(str(e)))
    p2.route("https://lumenastrum.github.io/**", lambda route: route.abort())
    p2.goto(URL + f"#e={MAPPED}", wait_until="load")
    p2.wait_for_timeout(900)
    check("unreachable reference host -> figure removed (graceful)", p2.locator("figure.shot").count() == 0,
          p2.locator("figure.shot").count())
    check("unreachable host causes no page error", not errs2, errs2[:2])
    check("entry still usable offline (detail rows present)", p2.locator(f"[data-detail='{MAPPED}']").count() == 1)

    # ---------- 6. deep link to an unmapped entry in a collapsed family ----------
    ctx3 = b.new_context(viewport={"width": 1280, "height": 860})
    p3 = ctx3.new_page()
    p3.goto(URL + "#e=wet-on-wet-watercolor", wait_until="load"); p3.wait_for_timeout(500)
    check("deep link opens family of an entry in another branch", p3.locator(".fam.open", has_text="水彩与透明系").count() == 1)
    check("deep link opens detail of that entry", p3.locator("[data-detail='wet-on-wet-watercolor'].open").count() == 1)
    p3.goto(URL + "#e=does-not-exist", wait_until="load"); p3.wait_for_timeout(300)
    check("unknown deep link is ignored without error", p3.locator(".fam").count() > 0)

    # ---------- 7. favorite reachable on mobile width ----------
    ctx4 = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    p4 = ctx4.new_page()
    p4.goto(URL + f"#e={MAPPED}", wait_until="load"); p4.wait_for_timeout(500)
    overflow = p4.evaluate("document.documentElement.scrollWidth - 390")
    check("mobile: no horizontal overflow with reference image", overflow <= 1, overflow)
    p4.screenshot(path=os.path.join(os.environ.get("SE_SHOTS", "/tmp"), "p2_mobile_detail.png"))

    # ---------- 8. original works: local-first, remote fallback ----------
    ORIG = "ukiyo-e-woodblock"
    assert GALLERY[ORIG].get("kind") == "original"
    ctx5 = b.new_context(viewport={"width": 1280, "height": 860})
    p5 = ctx5.new_page()
    seen = []
    p5.on("request", lambda r: seen.append(r.url))
    p5.goto(URL + f"#e={ORIG}", wait_until="load"); p5.wait_for_timeout(1200)
    oimg = p5.locator(".edetail.open figure.shot img")
    check("original figure present", oimg.count() == 1, oimg.count())
    osrc = oimg.get_attribute("src") if oimg.count() else ""
    check("original src is the local webp (local-first)", osrc == GALLERY[ORIG]["local"], osrc)
    oloaded = p5.evaluate("(() => { const i=document.querySelector('.edetail.open figure.shot img'); return i ? i.complete && i.naturalWidth : 0; })()")
    check("original local image loads", bool(oloaded and oloaded > 0), oloaded)
    check("no remote museum request on local hit", not any("clevelandart" in u or "artic.edu" in u for u in seen), [u[:60] for u in seen if "cleveland" in u or "artic" in u][:3])
    ctx6 = b.new_context(viewport={"width": 1280, "height": 860})
    p6 = ctx6.new_page()
    p6.route("**/img/ukiyo-e-woodblock.webp", lambda route: route.abort())
    p6.goto(URL + f"#e={ORIG}", wait_until="load"); p6.wait_for_timeout(2500)
    fsrc = p6.evaluate("(() => { const i=document.querySelector('.edetail.open figure.shot img'); return i ? i.src : ''; })()")
    check("missing local falls back to remote original", fsrc.startswith(GALLERY[ORIG]["remote"][:50]), fsrc[:90])

    b.close()

print("ALL PASS" if ok_all else "SOME FAIL")
sys.exit(0 if ok_all else 1)
