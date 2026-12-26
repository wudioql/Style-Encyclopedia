#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2 browser verification: P0 fixes + search + visual rendering + mobile."""
import json, os, sys
from playwright.sync_api import sync_playwright

URL = os.environ.get("SE_URL","http://127.0.0.1:8010/index.html")
SHOT = os.environ.get("SE_SHOTS","/tmp")
results = []

def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + str(detail) if detail else ""))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(300)
    check("no console/page errors on load", not errs, errs[:3])
    check("h1 present", pg.locator("h1").count() == 1)
    check("meta description present", pg.locator('meta[name=description]').count() == 1)
    check("aria-live toast", pg.get_attribute("#toast", "aria-live") == "polite")
    # 默认展开状态（2026-12-26 所有者反馈）：正文不展开任何家族；大纲只到子类一级（家族行不渲染、横向层收起）
    check("default: no family expanded on load", pg.locator(".fam.open").count() == 0 and pg.locator(".erow[data-entry]").count() == 0)
    dfl = pg.evaluate("[document.querySelectorAll('#dtree .dfam').length, document.querySelectorAll('#dtree .dsubrow').length, document.querySelectorAll('#dtree .dbranchrow').length]")
    check("default drawer shallow: sub rows shown, no family rows, H collapsed", dfl[0] == 0 and dfl[1] >= 10 and dfl[2] == 5, dfl)

    # A1 sticky family header: open a family, scroll, header must stick under contextbar
    pg.evaluate("document.querySelector('[data-toggle-fam]').click()")
    pg.wait_for_timeout(200)
    fam_open = pg.locator(".fam.open").first
    check("family opens (open section exists)", fam_open.count() == 1)
    fam_top = pg.evaluate("document.querySelector('.fam.open').getBoundingClientRect().top + window.scrollY")
    fam_h = pg.evaluate("document.querySelector('.fam.open').getBoundingClientRect().height")
    pg.evaluate(f"window.scrollTo(0, {fam_top} + 200)")
    pg.wait_for_timeout(250)
    top_head = pg.evaluate("""() => { const h=document.querySelector('.fam.open .famhead');
        if(!h) return null; const r=h.getBoundingClientRect(); return Math.round(r.top); }""")
    ctx_bottom = pg.evaluate("document.getElementById('contextbar').getBoundingClientRect().bottom")
    check("A1 sticky famhead sits under contextbar", top_head is not None and abs(top_head - ctx_bottom) <= 2,
          f"head top={top_head} ctx bottom={ctx_bottom}")

    # A2 (2026-12-26 redesign): branch chips hidden on desktop (persistent outline covers branch jumps);
    # on mobile the strip is a horizontal scroll container (asserted in the mobile section below).
    strip_disp = pg.evaluate("() => { const s=document.querySelector('.strip'); return s ? getComputedStyle(s).display : null; }")
    check("A2 branch chips hidden on desktop by design", strip_disp == "none", strip_disp)

    # A3 single-hit search block shows rows (not empty)
    def search(q):
        pg.fill("#q", q)
        pg.wait_for_timeout(350)
        return pg.evaluate("""() => { const h=document.querySelector('.reshead b'); return h?h.textContent:'NONE'; }""")
    s = search("水彩 透明")
    check("A5 multi-word '水彩 透明' finds results", "找到 0" not in s, s)
    s = search("日系动画")
    check("A5 concept '日系动画' finds results", "找到 0" not in s, s)
    s = search("shuicai")
    check("A5 pinyin 'shuicai' finds results", "找到 0" not in s, s)
    s = search("蒸汽朋克")
    check("new entry '蒸汽朋克' found", "找到 0" not in s, s)
    s = search("白描")
    check("new entry '白描' found", "找到 0" not in s, s)
    s = search("表现主义")
    check("alias '表现主义' found", "找到 0" not in s, s)
    s = search("立体派")
    check("alias '立体派' found", "找到 0" not in s, s)
    s = search("涂鸦")
    check("alias '涂鸦' found", "找到 0" not in s, s)
    s = search("zzqxnothing")
    check("nonsense query shows empty state", "没有匹配" in pg.content(), s)

    # A6 family-name flooding: '故障' should not list every family member
    s = search("故障")
    rows = pg.locator(".erow").count()
    check("A6 '故障' result is bounded (rows < 30)", rows < 30, f"rows={rows} head={s}")

    # A3: a single-hit query renders at least one visible row with content
    s = search("蒸汽朋克")
    vis = pg.locator(".erow .ename", has_text="蒸汽朋克").count()
    check("A3 single-hit search renders a row with the name", vis >= 1, vis)

    # A4: 收起 button exists in search results and works
    pg.fill("#q", "")
    pg.wait_for_timeout(300)
    # back to outline
    check("search cleared returns outline", pg.locator(".reshead").count() == 0)

    # highlight in search
    search("水彩")
    check("search highlight <mark> present", pg.locator("mark").count() >= 1)
    # search result scrolls to top
    pg.evaluate("window.scrollTo(0,900)")
    pg.fill("#q", "")
    pg.wait_for_timeout(300)
    search("水彩")
    pg.wait_for_timeout(300)
    check("A7 typing search scrolls to top", pg.evaluate("window.scrollY") <= 5, pg.evaluate("window.scrollY"))
    pg.fill("#q", "")
    pg.wait_for_timeout(300)

    # visual_zh rendering + detail（默认无展开家族：尚无 .fam.open 时才展开第一个家族，避免把已展开的关掉）
    if pg.locator(".fam.open").count() == 0:
        pg.evaluate("document.querySelector('[data-toggle-fam]').click()")
        pg.wait_for_timeout(150)
    first = pg.locator(".erow[data-entry]").first
    first.click()
    pg.wait_for_timeout(150)
    vz = pg.locator(".edetail.open dl.vz dt").count()
    check("visual_zh rendered in detail (4 dt)", vz == 4, vz)
    pick = pg.locator(".edetail.open [data-base]").first
    check("base pick button present", pick.count() == 1)

    # aliases shown + clickable (alias search)
    pg.screenshot(path=os.path.join(SHOT, "v2_desktop_detail.png"))

    # reclassification: D-merge toggle removed; A4 digital-native lives under A; D standalone
    check("D-merge toggle removed", pg.locator("#dmergeBar").count() == 0)
    check("A4 subgroup present in outline", pg.locator("#dtree", has_text="A4 · 数字原生").count() == 1)
    pg.evaluate("document.querySelector(\"[data-side-toggle-sub='A4']\").click()")  # 默认大纲只到子类一级，展开 A4 才渲染其家族行
    pg.wait_for_timeout(150)
    check("A4 family 像素艺术 present", pg.locator("#dtree", has_text="像素艺术").count() >= 1)
    check("D branch standalone heading", pg.locator("h2", has_text="D 平面装饰与图形").count() == 1)

    # sidebar: 默认只到子类一级（无家族行）；展开 A1 子类后家族行出现，收起 A 支后消失
    pg.evaluate("document.querySelector(\"[data-side-toggle-sub='A1']\").click()")
    pg.wait_for_timeout(150)
    before = pg.locator("#dtree .dfam").count()
    pg.locator("#dtree [data-side-toggle-branch='A']").first.click()
    pg.wait_for_timeout(150)
    after = pg.locator("#dtree .dfam").count()
    check("sidebar per-level collapse hides families", before > 0 and after == 0, f"{before}->{after}")
    pg.screenshot(path=os.path.join(SHOT, "v2_desktop_sidebar.png"))

    # skills 审计批（2026-12-26）：焦点可见/减动效/键盘可达/URL 状态/搜索播报
    css_all = pg.evaluate("[...document.querySelectorAll('style')].map(s=>s.textContent).join('')")
    check("focus-visible CSS present", ":focus-visible" in css_all)
    check("prefers-reduced-motion CSS present", "prefers-reduced-motion" in css_all)
    check("skip link present", pg.locator("a.skiplink").count() == 1)
    # 条目键盘切换：focus 保留 + aria-expanded 同步翻转（不重渲染路径）
    pg.evaluate("document.querySelector('.erow .ename').focus()")
    before = pg.evaluate("document.activeElement.getAttribute('aria-expanded')")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(150)
    mid = pg.evaluate("[document.activeElement.getAttribute('aria-expanded'), document.activeElement.classList.contains('ename')]")
    check("entry keyboard toggle flips aria-expanded, focus retained",
          mid[0] != before and mid[1] is True, f"{before}->{mid[0]} focus_ename={mid[1]}")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(150)
    # 大类标题键盘切换：重渲染后焦点回到新 h2
    pg.evaluate("document.querySelector('.branchhead h2').focus()")
    b_before = pg.evaluate("document.activeElement.getAttribute('aria-expanded')")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(250)
    b_state = pg.evaluate("[document.activeElement.tagName, document.activeElement.getAttribute('aria-expanded')]")
    check("branch head keyboard toggle flips aria-expanded, focus back on h2",
          b_state[1] != b_before and b_state[0] == "H2", f"{b_before}->{b_state}")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(250)  # 还原展开状态
    # 大纲箭头键盘切换：buildDrawer 重建后焦点回到同一箭头
    pg.evaluate("document.querySelector(\"#dtree [data-side-toggle-branch='B']\").focus()")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(200)
    check("drawer chevron keeps focus after rebuild",
          pg.evaluate("document.activeElement.hasAttribute('data-side-toggle-branch')") is True)
    pg.keyboard.press("Enter"); pg.wait_for_timeout(200)  # 还原
    # 搜索词同步到 URL（可分享/刷新不丢）+ srCount 播报
    pg.fill("#q", "shuicai"); pg.wait_for_timeout(500)
    check("search query synced to ?q= URL", "q=shuicai" in pg.url, pg.url)
    check("srCount announces result count",
          pg.evaluate("document.getElementById('srCount').textContent").startswith("找到"), pg.evaluate("document.getElementById('srCount').textContent"))
    pg.goto(URL + "?q=%E6%B0%B4%E5%BD%A9", wait_until="load"); pg.wait_for_timeout(400)
    check("?q= deep link restores search", pg.input_value("#q") == "水彩", pg.input_value("#q"))
    pg.fill("#q", ""); pg.wait_for_timeout(400)
    check("clearing search removes ?q=", "q=" not in pg.url, pg.url)
    pg.close()

    # mobile 390px
    m = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    merr = []
    m.on("pageerror", lambda e: merr.append(str(e)))
    m.goto(URL, wait_until="load")
    m.wait_for_timeout(300)
    overflow = m.evaluate("""() => { const c=document.getElementById('contextbar'); return c.scrollWidth - c.clientWidth; }""")
    check("A9 mobile contextbar no horizontal clipping", overflow <= 1, f"overflow={overflow}")
    ctl = m.evaluate("""() => {
      const r = s => { const el=document.querySelector(s); if(!el) return null; const b=el.getBoundingClientRect(); return {right:b.right, w:b.width}; };
      const strip=document.querySelector('.strip');
      return {toggle:r('#shotToggle'), top:r('#btnTop'), stripOx: strip?getComputedStyle(strip).overflowX:null, vw: innerWidth};
    }""")
    check("mobile shot toggle + top button fully on-screen",
          bool(ctl["toggle"]) and ctl["toggle"]["right"] <= ctl["vw"] + 1 and bool(ctl["top"]) and ctl["top"]["right"] <= ctl["vw"] + 1, ctl)
    check("mobile branch chips scroll horizontally (not clipped)", ctl["stripOx"] == "auto", ctl.get("stripOx"))
    docw = m.evaluate("document.documentElement.scrollWidth")
    check("mobile no page horizontal scroll", docw <= 391, docw)
    check("mobile default: no family expanded", m.locator(".fam.open").count() == 0)
    m.evaluate("document.querySelector('[data-toggle-fam]').click()")
    m.wait_for_timeout(200)
    first_top = m.evaluate("""() => { const el=document.querySelector('[data-entry]'); return el ? el.getBoundingClientRect().top : -1; }""")
    check("mobile first entry above 450px (first screen not eaten by nav)", 0 <= first_top < 450, f"top={first_top:.0f}")
    m.screenshot(path=os.path.join(SHOT, "v2_mobile.png"))
    check("mobile page errors none", not merr, merr[:2])
    m.close()

    b.close()

fails = [r for r in results if not r[1]]
print(f"\n{len(results)-len(fails)}/{len(results)} passed")
sys.exit(1 if fails else 0)
