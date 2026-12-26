#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-26 决策执行：数据治理一次性变换（续审报告 P1-B/C/D 与 P0-B 的 light-painting）。
运行后直接改写 data/styles.json + data/gallery_map.json + tests/search_cases.json。
备份写在 /home/user/transform_backup_styles.json（仓库外）。"""
import json, re, collections, pathlib, shutil

ROOT = pathlib.Path('/home/user/Style-Encyclopedia')
SP = ROOT/'data/styles.json'
d = json.loads(SP.read_text(encoding='utf-8'))
shutil.copy(SP, '/home/user/transform_backup_styles.json')
entries, mods, tags, arch = d['entries'], d['modifiers'], d['content_tags'], d['variant_archive']
by_id = {e['id']: e for e in entries}

def dedupe_aliases(pool):
    n = 0
    for r in pool:
        seen, out = set(), []
        for a in r.get('aliases', []):
            if a.lower() not in seen:
                seen.add(a.lower()); out.append(a)
        n += len(r.get('aliases', [])) - len(out)
        r['aliases'] = out
    return n
print('alias dedup removed:', sum(dedupe_aliases(p) for p in (entries, mods, tags, arch)))

# --- 0) light-painting-trails 补档案（P0-B：宿主索引有而档案无） ---
if not any(a['id'] == 'light-painting-trails' for a in arch):
    arch.append({
        'id': 'light-painting-trails', 'name_zh': '光绘', 'name_en': 'light painting exposure',
        'impression_zh': '黑暗中挥动光源，长曝光把光的运动写成流动的轨迹与图案，像在夜里用光画画。',
        'texture_phrase_en': 'long exposure light painting, flowing ribbons of light, dark night background, smooth continuous glow streaks',
        'origin': '常识补全',
        'aliases': ['光绘', '光影涂鸦', 'light painting', 'guanghui'],
        'disposition': 'variant', 'host_id': 'long-exposure-trails',
    })
    print('light-painting archive added')

# --- 1) 碎片降层：6 条 -> 修饰（材质组） ---
MOVES = {  # id -> (group, new_name_en or None)
    'luminous-skin-shading': ('材质', None),
    'dewy-fresh-anime': ('材质', None),
    'porcelain-skin-anime': ('材质', None),
    'jelly-texture-anime': ('材质', 'jelly translucent rendering'),
    'impasto-anime-strokes': ('材质', 'impasto brushwork'),
    'wet-blend-anime': ('材质', 'wet blended painting'),
}
for eid, (group, new_en) in MOVES.items():
    e = by_id.pop(eid)
    mods.append({
        'id': e['id'], 'name_zh': e['name_zh'], 'name_en': new_en or e['name_en'],
        'impression_zh': e['impression_zh'], 'texture_phrase_en': e['texture_phrase_en'],
        'origin': e['origin'], 'aliases': e.get('aliases', []),
        'group': group, 'from_family': e['family'],
    })
    print('moved to modifier:', eid)
d['entries'] = entries = [e for e in entries if e['id'] in by_id]

# --- 2) 碎片折叠：8 条 -> 宿主变体（全文入档案，名称+别名进宿主） ---
FOLDS = {
    'ghibli-line-softness': 'anime-background-painting',
    'hand-ink-over-digital': 'anime-background-painting',
    'ghibli-painterly-nature': 'anime-background-painting',
    'manhwa-flat-color': 'korean-webtoon-clean',
    'manhwa-sculpted-shade': 'korean-webtoon-clean',
    'hair-volume-render': 'semi-realistic-anime',
    'silky-hair-and-fabric-rendering': 'semi-realistic-anime',
    'ambient-occlusion-shading': 'soft-anime-3d',
}
# gallery 转移（folded id 有图且宿主无图时过户）
GP = ROOT/'data/gallery_map.json'
gdoc = json.loads(GP.read_text(encoding='utf-8'))
for eid, host_id in FOLDS.items():
    e = by_id.pop(eid)
    host = by_id[host_id]
    host.setdefault('variants', []).append({'id': e['id'], 'name_zh': e['name_zh'], 'name_en': e['name_en']})
    have = {a.lower() for a in host.get('aliases', [])}
    for a in e.get('aliases', []):
        if a.lower() not in have:
            host['aliases'].append(a); have.add(a.lower())
    arch.append({
        'id': e['id'], 'name_zh': e['name_zh'], 'name_en': e['name_en'],
        'impression_zh': e['impression_zh'], 'texture_phrase_en': e['texture_phrase_en'],
        'origin': e['origin'], 'aliases': e.get('aliases', []),
        'disposition': 'variant', 'host_id': host_id,
    })
    if eid in gdoc['map']:
        if host_id not in gdoc['map']:
            v = gdoc['map'].pop(eid)
            if v.get('style') == 'Ghibli Style':
                v['match'] = '近似参考'
            gdoc['map'][host_id] = v
            print('gallery transferred:', eid, '->', host_id)
        else:
            del gdoc['map'][eid]
            print('gallery dropped (host already has image):', eid)
    print('folded:', eid, '->', host_id)
d['entries'] = entries = [e for e in entries if e['id'] in by_id]
GP.write_text(json.dumps(gdoc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

# --- 3) 修饰去二次元化：name_en 剥离 anime/japanese（检索词保留在别名/中文名） ---
MOD_MAP = {
    'high-contrast-anime': 'dramatic high-contrast lighting',
    'vignette-atmosphere': 'atmospheric vignette',
    'soft-focus-dreamy': 'soft-focus dreamy finish',
    'particulate-glow': 'particulate glow effects',
    'neon-glow-coloring': 'neon glow coloring',
    'heavy-shadow-anime': 'heavy shadow rendering',
    'vivid-saturated': 'vivid saturated color',
    'muted-low-sat': 'muted low-saturation finish',
    'glowing-outline': 'glowing outline style',
    'volumetric-light-shafts': 'volumetric light shaft',
    'depth-of-field-focus': 'depth-of-field focus',
    'plastic-sheen-surface': 'plastic sheen surface',
    'translucent-glass-render': 'translucent glass rendering',
    'liquid-gloss-surface': 'liquid gloss surface',
    'cloth-drape-volume': 'cloth drape volume',
    'soft-vinyl-texture': 'soft vinyl texture',
    'beveled-hard-surface': 'beveled hard-surface form',
    'specular-pop-highlights': 'specular pop highlights',
    'environment-reflection': 'environment reflection',
    'wet-look-surface': 'wet-look surface',
    'translucent-layer-overlay': 'translucent layer overlay',
    'inner-glow-material': 'inner glow material',
    'gem-facet-sparkle': 'gem facet sparkle',
    'veil-tonal-anime': 'veiled tonal overlay',
    'seventies-anime-film': 'vintage seventies film texture',
    'dithered-anime-gradient': 'dithered gradient finish',
    'anime-reissue-remaster': 'cleaned remaster finish',
    'cyber-anime-hud': 'holographic HUD overlay',
    'low-contrast-air': 'low-contrast airy finish',
    'early-cd-rom-anime': 'early cd-rom rendering',
    'analog-broadcast-anime': 'analog broadcast texture',
    'cyber-neon-wireframe': 'glowing wireframe overlay',
    'retro-anime-print-tone': 'retro print toning',
    'anime-film-grain': 'film grain texture',
    'theatrical-emotion-light': 'emotional theatrical lighting',
}
for m in mods:
    if re.search(r'\b(anime|japanese)\b', m['name_en'], re.I):
        assert m['id'] in MOD_MAP, f"unmapped anime modifier: {m['id']}"
        old = m['name_en']; m['name_en'] = MOD_MAP[m['id']]
        print('de-anime:', m['id'], '|', old, '->', m['name_en'])

# --- 4) 别名治理（entries 池：指向 >=3 条目归零） ---
REMOVE_ALL = {'paper', 'texture', 'layered', 'geometric', 'digital', 'pixel', 'gilded',
              'collage', 'subsurface', 'blueprint', 'grain', 'grainy matte finish'}
KEEP_BEST = {
    '2.5d': 'semi-realistic-anime', '厚涂': 'painterly-anime',
    'digital painting': 'digital-painterly-core', 'pixel art': 'pixel-art-16bit',
    'impasto': 'impasto-oil-technique', 'watercolor': 'translucent-wash-watercolor-painting',
    '3d cartoon rendering': 'subsurface-cartoon-rendering', 'pixel grid': 'pixel-grid-art',
    'paper grain watercolor': 'paper-grain-watercolor-painting',
    'fine layered line': 'fine-layered-line-print',
}
def alias_targets():
    t = collections.defaultdict(list)
    for e in entries:
        for a in {x.lower() for x in e.get('aliases', [])}:
            t[a].append(e['id'])
    return t
def best_of(alias, ids):
    toks = [w for w in re.findall(r'[a-z0-9]+|[\u4e00-\u9fff]', alias)]
    best, best_score = ids[0], -1
    for i in ids:
        e = next(x for x in entries if x['id'] == i)
        blob = (e['name_en'] + ' ' + e['name_zh']).lower()
        s = sum(1 for w in toks if w in blob)
        if s > best_score:
            best, best_score = i, s
    return best
removed = 0
for alias, ids in sorted(alias_targets().items()):
    if len(ids) < 3 or alias in REMOVE_ALL:
        keep = set()
    elif alias in KEEP_BEST:
        keep = {KEEP_BEST[alias]}
    else:
        keep = {best_of(alias, ids)}
    if alias in REMOVE_ALL or len(ids) >= 3:
        for e in entries:
            if e['id'] not in keep and e['id'] in ids:
                e['aliases'] = [a for a in e['aliases'] if a.lower() != alias]
                removed += 1
        print('alias gov:', repr(alias), 'x', len(ids), 'keep', keep)
print('alias removals (entries touched):', removed)
left = {k: v for k, v in alias_targets().items() if len(v) >= 3}
print('remaining >=3 alias targets:', left)
assert all(e.get('aliases') for e in entries), 'entry left with no aliases!'

# --- 5) 新增 5 条真实概念缺口条目 + 1 题材标签（故事板） ---
def exemplar(fam):
    return next(e for e in entries if e['family'] == fam)
def new_entry(fam, **kw):
    ex = exemplar(fam)
    base = {'branch': ex['branch'], 'branch_label': ex['branch_label'], 'family': fam,
            'sub_id': ex['sub_id'], 'sub_label': ex['sub_label'], 'tags': ['补写'], 'variants': []}
    base.update(kw)
    return base
NEW = [
    new_entry('版画与印刷',
        id='mezzotint-print', name_zh='美柔汀版画', name_en='mezzotint tonal engraving print',
        impression_zh='铜版表面被摇得细密如绒，暗部像天鹅绒一样柔和堆起，画面在深黑与浅灰之间缓慢过渡。',
        texture_phrase_en='velvet-like mezzotint tonal gradation, rocked burr surface texture, deep soft blacks, smooth dark-to-light transitions',
        origin='项目补写', aliases=['美柔汀', 'mezzotint', '摇毯铜版', 'meiyoutingbanhua'],
        visual_zh={'构图': '满版暗调构图', '色彩': '单色深灰阶', '光线': '柔和散射光', '质感': '绒面铜版颗粒'}),
    new_entry('古典油画与学院',
        id='grisaille-painting', name_zh='灰色单色画', name_en='grisaille monochrome painting',
        impression_zh='整幅画只有分层的灰：从近黑的暗面到近白的高光，像用灰调先把体积全部推完。',
        texture_phrase_en='grisaille monochrome underpainting, layered gray tonal modelling, smooth tonal gradation, matte paint surface',
        origin='项目补写', aliases=['灰色单色画', 'grisaille', '灰调底画', 'huisedansehua'],
        visual_zh={'构图': '学院式人物主体', '色彩': '灰阶单色', '光线': '柔和棚内光', '质感': '哑光油彩薄层'}),
    new_entry('纪实·时尚·光学实验',
        id='night-vision-imaging', name_zh='夜视成像', name_en='night vision imaging',
        impression_zh='微弱的光被放大成满屏噪点，视野边缘收成圆形暗角，像透过夜视仪看世界。',
        texture_phrase_en='amplified low-light imaging, phosphor monochrome display, heavy sensor grain, vignetted circular field of view',
        origin='项目补写', aliases=['夜视', '夜视仪', 'night vision', 'yeshichengxiang'],
        visual_zh={'构图': '圆形视野构图', '色彩': '荧光单色', '光线': '微光放大', '质感': '粗颗粒噪点'}),
    new_entry('纪实·时尚·光学实验',
        id='x-ray-radiograph', name_zh='X光影像', name_en='x-ray radiograph imaging',
        impression_zh='皮肉退成半透明的灰影，只剩骨骼与内部结构亮着，画面像一张摊开的身体地图。',
        texture_phrase_en='x-ray radiograph, translucent overlapping internal structures, high-contrast monochrome tones, sharp skeletal silhouettes',
        origin='项目补写', aliases=['X光', 'x光片', 'radiograph', 'x-ray', 'xguangyingxiang'],
        visual_zh={'构图': '内部结构平铺', '色彩': '黑灰单色', '光线': '穿透式成像', '质感': '半透叠影'}),
    new_entry('纪实·时尚·光学实验',
        id='satellite-imaging', name_zh='卫星影像', name_en='satellite top-down imagery',
        impression_zh='从高空垂直俯瞰大地，田野、道路与海岸线拼成抽象的色块地图，细节却纤毫毕现。',
        texture_phrase_en='satellite top-down imagery, fine terrain texture detail, muted aerial tonal blocks, vast geographic patterns',
        origin='项目补写', aliases=['卫星影像', '卫星图', 'satellite imagery', 'weixingyingxiang'],
        visual_zh={'构图': '垂直俯瞰构图', '色彩': '大地色块', '光线': '正午顶光', '质感': '遥感纹理细密'}),
]
for e in NEW:
    entries.append(e); print('new entry:', e['id'])
tags.append({
    'id': 'storyboard-frames', 'name_zh': '故事板分镜', 'name_en': 'storyboard frames',
    'impression_zh': '按镜头顺序排开的草图序列，用简单线条交代景别、机位与动作，是影视制作的视觉脚本。',
    'texture_phrase_en': 'rough storyboard sketch frames, sequential panel layout, pencil linework, directional arrows and camera notes',
    'origin': '项目补写', 'aliases': ['故事板', '分镜', 'storyboard', 'gushibanfenjing'],
    'from_family': '', 'group': '动画与影视',
})
print('new tag: storyboard-frames')

SP.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

# --- 6) search_cases：ghibli 期望改宿主 + 新增用例 ---
CP = ROOT/'tests/search_cases.json'
cdoc = json.loads(CP.read_text(encoding='utf-8'))
cases = cdoc['cases']
for c in cases:
    if c[0] == 'ghibli' and c[1] == 'ghibli-line-softness':
        c[1] = 'anime-background-painting'; print('case ghibli -> host')
ADD = [['美柔汀', 'mezzotint-print'], ['mezzotint', 'mezzotint-print'],
       ['灰色单色画', 'grisaille-painting'], ['夜视', 'night-vision-imaging'],
       ['night vision', 'night-vision-imaging'], ['X光', 'x-ray-radiograph'],
       ['卫星影像', 'satellite-imaging'], ['satellite imagery', 'satellite-imaging'],
       ['storyboard', 'tag:storyboard-frames'], ['果冻半透', 'mod:jelly-texture-anime']]
have = {tuple(c) for c in cases}
for c in ADD:
    if tuple(c) not in have:
        cases.append(c)
CP.write_text(json.dumps(cdoc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('cases:', len(cases))

# 汇总
print('\nFINAL entries', len(d['entries']), 'mods', len(d['modifiers']), 'tags', len(d['content_tags']), 'arch', len(d['variant_archive']))
print('branch', collections.Counter(e['branch'] for e in d['entries']))
print('variants index', sum(len(e.get('variants', [])) for e in d['entries']))
print('mega total', sum(1 for x in d['entries']+d['modifiers']+d['variant_archive'] if x.get('origin')=='MegaStyle 筛选改写'))
print('family sizes <5:', {f: n for f, n in collections.Counter(e['family'] for e in d['entries']).items() if n < 5})
