#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Repo-relative paths. Run: python3 tests/<file>.py
import os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build import color_hits  # 色彩词规则唯一实现（与 build --check 同口径）
import json, collections, re
d = json.load(open(str(ROOT)+'/data/styles.json'))
tax = json.load(open(str(ROOT)+'/data/taxonomy.json'))
fams = {f['name'] for b in tax['branches'] for sg in b['subgroups'] for f in sg['families']}
subs = {sg['id']: sg for b in tax['branches'] for sg in b['subgroups']}
branch_labels = {b['id']: b['label'] for b in tax['branches']}
entries, mods, tags, arch = d['entries'], d['modifiers'], d['content_tags'], d['variant_archive']

print("== 1. 修饰/标签的 from_family 是否指向存在的家族 ==")
bad_mod = [(m['id'], m.get('from_family')) for m in mods if m.get('from_family') and m['from_family'] not in fams]
bad_tag = [(t['id'], t.get('from_family')) for t in tags if t.get('from_family') and t['from_family'] not in fams]
print("修饰悬空 from_family:", len(bad_mod)); [print("  ", x) for x in bad_mod[:8]]
print("标签悬空 from_family:", len(bad_tag)); [print("  ", x) for x in bad_tag[:8]]
print("标签 from_family 取值分布:", collections.Counter(t.get('from_family') for t in tags).most_common(8))

print("\n== 2. 标签单一真相源（条目只存 id，标签由 taxonomy 派生；计数不入源文件） ==")
stored = [e['id'] for e in entries if 'branch_label' in e or 'sub_label' in e]
print("仍自带 branch_label/sub_label 的条目（应为 0）:", len(stored), stored[:3])
src_counts = sum(1 for b in tax['branches'] if 'count' in b) + sum(1 for b in tax['branches'] for sg in b.get('subgroups',[]) if 'count' in sg or any('count' in f for f in sg.get('families',[])))
print("taxonomy 源文件内残留 count（应为 0）:", src_counts)

print("\n== 3. variant_archive 完整性 ==")
entry_ids = {e['id'] for e in entries}
disp = collections.Counter(a.get('disposition') for a in arch)
print("disposition 分布:", disp)
bad_host = [a['id'] for a in arch if a.get('disposition')=='variant' and a.get('host_id') not in entry_ids]
print("host_id 悬空:", bad_host)
# 宿主 variants 索引 vs 档案 双向
host_var_ids = {v['id'] for e in entries for v in e.get('variants',[])}
arch_var_ids = {a['id'] for a in arch if a.get('disposition') in ('variant','merged')}
print("宿主索引有而档案无:", host_var_ids - arch_var_ids)
print("档案有而宿主索引无:", arch_var_ids - host_var_ids)
print("非variant disposition 记录:", [(a['id'],a.get('disposition')) for a in arch if a.get('disposition')!='variant'])

print("\n== 4. origin 合法性（构建是否校验？） ==")
VALID = {'MegaStyle 筛选改写','常识补全','项目补写'}
bad_origin = [(r['id'], r.get('origin')) for pool in (entries,mods,tags,arch) for r in pool if r.get('origin') not in VALID]
print("非法 origin:", bad_origin)

print("\n== 5. name_en 写作规则抽查（in the style of / 句号 / 色彩词，规则与 build 共用 color_hits） ==")
rule_hits = []
for pool,name in ((entries,'entries'),(mods,'modifiers'),(tags,'content_tags')):
    for r in pool:
        n = r['name_en']
        if 'in the style of' in n.lower() or n.strip().endswith('.'): rule_hits.append((name,r['id'],'phrase'))
        cw = color_hits(n)
        if cw: rule_hits.append((name,r['id'],'color:'+','.join(sorted(set(cw)))))
print("违规:", len(rule_hits)); [print("  ", x) for x in rule_hits[:10]]

print("\n== 6. 跨池近重复（同名/同短语） ==")
allrecs = [(p,r) for p,pool in (('E',entries),('M',mods),('T',tags)) for r in pool]
by_en = collections.defaultdict(list); by_zh = collections.defaultdict(list)
for p,r in allrecs:
    by_en[r['name_en'].lower()].append((p,r['id'])); by_zh[r['name_zh']].append((p,r['id']))
print("跨池同名 en:", {k:v for k,v in by_en.items() if len(v)>1})
print("跨池同名 zh:", {k:v for k,v in by_zh.items() if len(v)>1})
# name_zh 互为子串的跨池对（粗查概念重复）
near = []
for i,(p1,r1) in enumerate(allrecs):
    for p2,r2 in allrecs[i+1:]:
        if p1==p2: continue
        a,b = r1['name_zh'], r2['name_zh']
        if len(a)>=3 and len(b)>=3 and (a in b or b in a): near.append((p1,r1['name_zh'],p2,r2['name_zh']))
print("跨池中文名互为包含:", len(near)); [print("  ",x) for x in near[:12]]

print("\n== 7. 题材标签的 name_en 是否本身就是'画风短语'（分层教义检查） ==")
styleish = []
for t in tags:
    n=t['name_en'].lower()
    if any(w in n for w in ('rendering','illustration','painting','style','look','render')): styleish.append((t['id'],t['name_zh'],t['name_en']))
print("name_en 含画风性名词的标签:", len(styleish), "/", len(tags)); [print("  ",x) for x in styleish[:10]]

print("\n== 8. 搜索可用性：别名覆盖 ==")
noalias = [e['id'] for e in entries if not e.get('aliases')]
print("无别名条目:", len(noalias), noalias[:10])
ascii_alias = sum(1 for e in entries for a in e.get('aliases',[]) if re.search(r'[a-zA-Z]', a))
print("含英文别名总数:", ascii_alias)
alias_targets = collections.defaultdict(list)
for e in entries:
    for a in {x.lower() for x in e.get('aliases',[])}:
        alias_targets[a].append(e['id'])
multi3 = {k:v for k,v in alias_targets.items() if len(v)>=3}
print("别名指向 >=3 条目:", len(multi3))
for k,v in sorted(multi3.items(), key=lambda x:-len(x[1]))[:15]: print("  ", repr(k), v)

print("\n== 9. id 稳定性/格式 ==")
IDRX = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
bad_ids = [r['id'] for pool in (entries,mods,tags,arch) for r in pool if not IDRX.match(r['id'])]
print("非法 id:", bad_ids)

print("\n== 10. 家族内近义抽查：同族 name_en 词元 Jaccard 最高对 ==")
STOP={'the','and','of','with','a','style','art','illustration','rendering','render'}
def toks(s): return {w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in STOP}
pairs=[]
byfam=collections.defaultdict(list)
for e in entries: byfam[(e['branch'],e['family'])].append(e)
for k,es in byfam.items():
    for i in range(len(es)):
        for j in range(i+1,len(es)):
            a,b=toks(es[i]['name_en']),toks(es[j]['name_en'])
            if a and b:
                jac=len(a&b)/len(a|b)
                if jac>=0.5: pairs.append((round(jac,2),k[1],es[i]['name_zh'],es[j]['name_zh']))
pairs.sort(reverse=True)
print("同族高重叠对:", len(pairs)); [print("  ",x) for x in pairs[:10]]
