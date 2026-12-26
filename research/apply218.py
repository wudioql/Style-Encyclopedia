# -*- coding: utf-8 -*-
"""Apply 218-classification: 7 new entries, 3 new modifiers, 135 alias additions."""
import json, collections, shutil, pathlib

ROOT = pathlib.Path('/home/user/Style-Encyclopedia')
sp = ROOT/'data/styles.json'
raw = sp.read_text(encoding='utf-8')
data = json.loads(raw)
# formatting probe: redump unmodified and compare
redump = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
print("format match (indent=1):", redump == raw)
shutil.copy(sp, '/home/user/backup_styles_pre218.json')

entries = data['entries']; modifiers = data['modifiers']
by_family = {}
for e in entries: by_family.setdefault(e['family'], e)

def tmpl(family):
    t = by_family[family]
    return {k: t[k] for k in ('branch','branch_label','sub_id','sub_label')}

# (id, family, name_zh, name_en, impression, texture, aliases, visual)
NEW = [
 ("corporate-memphis-flat-illustration","海报·矢量·绘本图形","扁平企业插画","corporate memphis flat vector illustration",
  "人物被压成几块大色面，长着橡皮管一样的长手长脚，画面像科技公司的官网头图，亲切圆滑，永远在微笑。",
  "flat vector corporate illustration, bold simplified geometric figures, long bendy limbs, minimal detail, smooth solid shapes, friendly tech marketing art",
  ["corporate memphis","企业插画","扁平人物插画","memphis企业风","bianpingqiye"],
  {"构图":"大色块人物居中","色彩":"有限明亮平涂","光线":"无光影平光","质感":"纯矢量平滑表面"}),
 ("lowbrow-pop-surrealism","现代艺术运动","波普超现实主义","lowbrow pop surrealism painting",
  "怪诞小人、复古卡通脸和甜腻糖果色拼在一起，像地下漫画和广告画的私生子，越看越不对劲，又移不开眼。",
  "pop surrealism painting, grotesque cute characters, vintage cartoon mashup, glossy candy color, underground comix attitude, detailed surreal composition",
  ["lowbrow","lowbrow style","pop surrealism","波普超现实","低俗艺术","bopuchaoshixian"],
  {"构图":"怪诞主体满幅","色彩":"糖果高饱和撞色","光线":"戏剧化聚光","质感":"油画厚涂与印刷感混合"}),
 ("horror-manga-illustration","黑白漫画与网点","恐怖漫画","horror manga illustration",
  "密密麻麻的排线把恐惧一根根勒出来，眼睛嘴巴被夸张到失控，网点阴影像淤青一样漫上皮肤，读的时候后背发凉。",
  "horror manga ink illustration, dense crosshatching, distorted faces, creeping screentone shadows, unsettling monochrome linework, claustrophobic panel tension",
  ["junji ito","伊藤润二","恐怖漫画墨线","kongbumanhua"],
  {"构图":"压迫特写与格内留白","色彩":"纯墨与网点灰阶","光线":"高反差硬光阴影","质感":"钢笔排线与网点颗粒"}),
 ("vintage-pin-up-poster-illustration","海报·矢量·绘本图形","复古女郎海报","vintage pin-up poster illustration",
  "五十年代的日历女郎踩着高跟鞋回眸，皮肤吹弹可破，画面甜美明艳，带着旧广告纸的温度。",
  "vintage pin-up poster illustration, mid-century calendar art, cheerful glamorous woman pose, smooth airbrushed skin, retro advertising print texture, playful expression",
  ["pin-up","pinup","女郎画","复古女郎","2020s pin-up","granblue fantasy pin-up","fulunvlanghaibao"],
  {"构图":"女郎单人居中回眸","色彩":"明艳复古印刷色","光线":"棚拍式柔光","质感":"网点印刷纸面"}),
 ("giallo-grindhouse-poster-illustration","海报·矢量·绘本图形","Giallo剥削电影海报","giallo grindhouse poster illustration",
  "浓艳到刺眼的拼贴配大号标题字，刀、尖叫和霓虹灯挤满整张纸，六七十年代的剥削电影海报又土又上头。",
  "painted exploitation movie poster, lurid collage composition, bold hand-lettered title typography, sensational horror thriller imagery, aged pulp print texture",
  ["giallo poster art","grindhouse poster illustration","剥削电影海报","giallo","giallohaibao"],
  {"构图":"满版拼贴标题压顶","色彩":"浓艳撞色","光线":"海报式戏剧光","质感":"手绘颜料与旧纸印刷"}),
 ("cloisonnism-painting","现代艺术运动","克洛瓦松主义","cloisonnism flat painting",
  "每种颜色都被深色粗线圈起来，像景泰蓝掐丝一样互不串味，画面安静而坚硬，装饰意味压过写实。",
  "cloisonnism painting, dark heavy outlines enclosing flat color areas, enamel-like unmodulated fills, decorative partition composition, flat synthetist planes",
  ["cloisonnism","克洛瓦松","掐丝平涂","keluawasonzhuyi"],
  {"构图":"轮廓分区平铺","色彩":"大块平涂色域","构图v":"x","光线":"无体积平光","质感":"搪瓷般平滑色面"}),
 ("tattoo-flash-illustration","海报·矢量·绘本图形","纹身闪光图","tattoo flash illustration",
  "粗轮廓把骷髅、玫瑰和老鹰一笔锁死，颜色填得平平整整像贴纸，一整版图案排排站，等着被选走上身。",
  "tattoo flash sheet illustration, bold contour linework, flat limited color fills, traditional americana tattoo motifs, clean print design",
  ["tattoo flash","纹身图案","纹身设计","vignette tattoo design","wenshenshanguangtu"],
  {"构图":"单图案居中成版排列","色彩":"有限色平涂","光线":"无光平光","质感":"平滑印刷色面"}),
]
# fix accidental extra key in cloisonnism visual (defensive)
for item in NEW:
    item[7].pop("构图v", None)

new_entries = []
for (eid, fam, zh, en, imp, tex, aliases, vis) in NEW:
    assert eid not in {e['id'] for e in entries}, eid
    e = {"id": eid, "name_zh": zh, "name_en": en, "impression_zh": imp, "texture_phrase_en": tex,
         "origin": "项目补写", "aliases": aliases}
    e.update(tmpl(fam)); e["family"] = fam; e["tags"] = ["补写"]; e["variants"] = []; e["visual_zh"] = vis
    new_entries.append(e)

NEWMOD = [
 ("butterfly-lighting","蝴蝶光布光","butterfly lighting",
  "光从正上方偏前落下来，眼窝下留一小片倒三角阴影，鼻梁和下巴像被雕出来一样立体。",
  "butterfly lighting portrait setup, frontal overhead key light, small triangle shadow under each eye, sculpted facial modeling, glamour portrait illumination",
  ["蝴蝶光","butterfly lighting","hudieguang"],"光影色调","人像与棚拍光"),
 ("backlit-portrait-lighting","逆光人像","backlit portrait lighting",
  "主体被身后的光推成剪影，只剩发丝和肩线烧出一圈亮边，脸藏在暗里，故事感一下就满了。",
  "backlit portrait lighting, subject in shadow against bright background, glowing hair rim edge, atmospheric silhouetted figure, hazy backlight flare",
  ["逆光人像","逆光肖像","backlit portraiture","nigguangrenxiang"],"光影色调","人像与棚拍光"),
 ("dutch-angle","荷兰角","dutch angle",
  "画面整个斜着切下去，地平线歪了，人物像要从画里滑出来，紧张和失衡感扑面而来。",
  "dutch angle tilted framing, diagonal horizon line, dynamic canted composition, off-kilter perspective tension, skewed cinematic framing",
  ["荷兰角","倾斜构图","dutch angle photography","helanjiao"],"构图",""),
]
new_mods = []
for (mid, zh, en, imp, tex, aliases, grp, ff) in NEWMOD:
    assert mid not in {m['id'] for m in modifiers}, mid
    new_mods.append({"id": mid, "name_zh": zh, "name_en": en, "impression_zh": imp,
                     "texture_phrase_en": tex, "origin": "项目补写", "aliases": aliases,
                     "group": grp, "from_family": ff})

# ---- alias batch ----
M = json.load(open('/tmp/class218.json', encoding='utf-8'))
OVERRIDES = {
 "Peter Lindbergh–inspired photography style": "peter lindbergh",
 "Attack on Titan (WIT Studio) Style": "attack on titan wit studio",
 "Attack on Titan (MAPPA) Style": "attack on titan mappa",
 "Modern Super Mario (Nintendo) Style": "modern super mario",
 "The Mitchells vs. The Machines animation Style": "the mitchells vs the machines",
 "Marvel Rivals Character Design (Painterly Comic Illustration)": "marvel rivals character design",
 "Pastel-Toned Cute Illustration (Western-Korean Hybrid)": "pastel-toned cute illustration",
 "Salvador Dalí Style": "salvador dali",
 "Brassaï Night Photography": "brassai night photography",
 "Aleksi Briclot and Sparth-Inspired Art": "aleksi briclot and sparth",
 "Enki Bilal-Inspired Comic and Digital Painting": "enki bilal",
 "Tom Bagshaw-Inspired Digital Painting": "tom bagshaw",
 "Gris Grimly-Inspired Hyperrealism": "gris grimly hyperrealism",
}
def derive(name):
    if name in OVERRIDES: return OVERRIDES[name]
    s = name.strip()
    if s.endswith(" (2)"): s = s[:-4].strip()
    if s.lower().endswith(" style"): s = s[:-6].strip()
    if s.endswith(" (2)"): s = s[:-4].strip()
    return s.lower()

# global alias index incl. new entries
all_entries = entries + new_entries
index = {}
for e in all_entries:
    for a in (e.get('aliases') or []):
        index.setdefault(a.lower(), set()).add(e['id'])
name_index = {}
for e in all_entries:
    name_index[e['name_en'].lower()] = e['id']; name_index[e['name_zh'].lower()] = e['id']

batch = []  # (alias, host)
problems = []
for name, (cat, host, conf, why) in M.items():
    if cat != "别名" or host.startswith("(新)"): continue
    al = derive(name)
    if al in index and host not in index[al]:
        problems.append(f"alias exists elsewhere: {al!r} -> {index[al]} (want {host} via {name})")
    if al in name_index and name_index[al] != host:
        problems.append(f"alias clashes name of {name_index[al]}: {al!r} (via {name} -> {host})")
    batch.append((al, host, name))
if problems:
    print("COLLISIONS:"); [print(" ", p) for p in problems]; raise SystemExit(1)
print("batch aliases:", len(batch), "unique strings:", len({a for a,_,_ in batch}))

# ---- apply ----
by_id = {e['id']: e for e in all_entries}
added = 0
for al, host, name in batch:
    e = by_id[host]
    if al not in [a.lower() for a in (e.get('aliases') or [])]:
        e.setdefault('aliases', []).append(al); added += 1
print("aliases actually appended:", added)

# insert new entries after last same-family entry
for e in new_entries:
    idx = max(i for i, x in enumerate(entries) if x['family'] == e['family'])
    entries.insert(idx+1, e)
modifiers.extend(new_mods)

sp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding='utf-8')
print("entries:", len(entries), "| modifiers:", len(modifiers))
print("branches:", collections.Counter(e['branch'] for e in entries))
print("origins entries:", collections.Counter(e['origin'] for e in entries))
print("origins modifiers:", collections.Counter(m['origin'] for m in modifiers))
print("alias batch applied OK")
