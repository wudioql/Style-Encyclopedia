#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Repo-relative paths. Run: python3 tests/<file>.py
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
import json, re, collections
d = json.load(open(str(ROOT)+'/data/styles.json'))
entries = d['entries']; mods = d['modifiers']; tags = d['content_tags']

print("== A. 知名风格词覆盖率测试（社区/平台常见说法） ==")
# criança / 脏辫 removed: not style terms (2026-12-25). Remaining known misses are judged not to need coverage (see docs/ROADMAP.md).
probe = [
 ("水彩","watercolor"),("油画","oil painting"),("版画","woodcut"),("素描","sketch"),("水墨","ink wash"),
 ("浮世绘","ukiyo-e"),("赛璐璐","cel shading"),("像素","pixel art"),("低多边形","low poly"),("体素","voxel"),
 ("等距","isometric"),("蒸汽波","vaporwave"),("赛博朋克","cyberpunk"),("蒸汽朋克","steampunk"),
 ("故障艺术","glitch"),("色粉","pastel"),("粉笔","chalk"),("马克笔","marker"),("蜡笔","crayon"),
 ("剪纸","paper cut"),("拼贴","collage"),("黏土定格","claymation"),("微缩模型","miniature"),("乐高","lego"),
 ("刺绣","embroidery"),("马赛克","mosaic"),("彩色玻璃","stained glass"),("琉璃","glass art"),
 ("点彩","pointillism"),("印象派","impressionism"),("表现主义","expressionism"),("立体派","cubism"),
 ("超现实","surrealism"),("极简","minimalism"),("波普","pop art"),("装饰艺术","art deco"),("新艺术","art nouveau"),
 ("包豪斯","bauhaus"),("瑞士风格","swiss style"),("孟菲斯","memphis"),("孟菲斯设计",None),
 ("蒸汽波怀旧",None),("合成器浪潮","synthwave"),("Y2K","y2k"),("像素画","pixel art"),
 ("厚涂","impasto"),("平涂","flat color"),("描线","line art"),("无描线","lineless"),
 ("丁达尔光","tyndall"),("伦勃朗光","rembrandt"),("明暗对照","chiaroscuro"),("散景","bokeh"),
 ("胶片颗粒","film grain"),("宝丽来","polaroid"),("蓝晒","cyanotype"),("锡版","tintype"),
 ("工笔","gongbi"),("写意","xieyi"),("白描","baimiao"),("青绿山水",None),("浮世绘风景",None),
 ("吉卜力","ghibli"),("新海诚",None),("皮克斯","pixar"),("迪士尼","disney"),
 ("墨比斯","mobius"),("莫比斯漫画",None),
 ("厚涂风景",None),("儿童绘本","children's book"),("矢量扁平","flat vector"),("渐变网格",None),
 ("纸箱手工",None),("羊毛毡","felt"),("针织","knit"),("折纸","origami"),("衍纸","quilling"),
 ("景泰蓝",None),("漆器","lacquerware"),("青花瓷","blue and white porcelain"),("唐卡","thangka"),
 ("湿版","wet plate"),("达盖尔","daguerreotype"),("色域绘画","color field"),("硬边绘画","hard edge"),
 ("涂鸦","graffiti"),("街头艺术","street art"),("浮世绘师",None),
]
def hay_all(e): return " ".join([e['name_zh'],e['name_en']]+" ".join(e.get('aliases',[])) if False else [e['name_zh'],e['name_en']]+e.get('aliases',[])).lower()
allrec = entries+mods+tags
miss_zh, miss_en, hit = [], [], 0
for zh,en in probe:
    zh_hit = any(zh.lower() in hay_all(r) for r in allrec)
    en_hit = (any(en.lower() in hay_all(r) for r in allrec) if en else None)
    if zh_hit or en_hit: hit += 1
    if not zh_hit: miss_zh.append(zh)
    if en and not en_hit: miss_en.append(en)
print(f"探针 {len(probe)} 个：中文或英文命中 {hit} 个")
print("中文未命中:", miss_zh)
print("英文未命中:", miss_en)

print("\n== B. 搜索'家族名泛匹配'噪声量化 ==")
def own_fields(e): return " ".join([e['name_zh'],e['name_en'],e['id']]+e.get('aliases',[])+[v['name_zh']+" "+(v.get('name_en') or "") for v in e.get('variants',[])]+e.get('tags',[])).lower()
_tax = json.load(open(str(ROOT)+'/data/taxonomy.json'))
_sub_label = {sg['id']: sg.get('label','') for b in _tax['branches'] for sg in b.get('subgroups',[])}
def full_hay(e): return " ".join([own_fields(e), e.get('family',''), _sub_label.get(e.get('sub_id',''),''), e.get('from_family','')]).lower()
print("规则：家族/子类名只做加分，不再单独构成命中（2026-12-26 起）；第二列是旧行为，留作对照。")
for q in ["故障","像素","复古","数字","摄影","漫画"]:
    ql=q.lower()
    own = [e['id'] for e in entries if ql in own_fields(e)]
    full = [e['id'] for e in entries if ql in full_hay(e)]
    print(f"搜'{q}': 命中 {len(own)} 条（旧实现 {len(full)} 条，其中 {len(full)-len(own)} 条只因家族/子类名）")

print("\n== C. 别名搜索贡献度（若无别名，哪些常用查询会失败） ==")
queries = ["赛璐璐","二次元","平涂","厚涂","三渲二","水彩","水粉","版画","浮雕","做旧","颗粒","漏光","双重曝光","丁达尔","散景","逆光"]
for q in queries:
    ql=q.lower()
    hit_nameonly = [r['id'] for r in allrec if ql in (r['name_zh']+" "+r['name_en']).lower()]
    hit_withalias = [r['id'] for r in allrec if ql in hay_all(r)]
    if len(hit_withalias)>len(hit_nameonly):
        print(f"  '{q}': 仅名称命中{len(hit_nameonly)} → 加别名后{len(hit_withalias)}")

print("\n== D. 组合器与题材标签的实际复制文本抽查 ==")
for t in tags[:3]: print(" 标签复制 name_en:", t['name_zh'], '->', t['name_en'])
for m in mods[:3]: print(" 修饰复制 name_en:", m['name_zh'], '->', m['name_en'])

print("\n== E. 数据体积构成 ==")
import os
print("styles.json:", os.path.getsize(str(ROOT)+'/data/styles.json')//1024, "KB; index.html:", os.path.getsize(ROOT/'index.html')//1024, "KB")
arch_bytes = len(json.dumps(d['variant_archive'], ensure_ascii=False))
print("variant_archive 未进页面，体积:", arch_bytes//1024, "KB")
