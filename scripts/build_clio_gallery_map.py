#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the clio part of data/gallery_map.json (entry id -> external preview thumb, clio-style-preview gallery).
Re-runnable: fetches the public manifest (cached under work_data/, gitignored) and keeps the Commons entries.
Only hand-judged pairs. match: 同风格 (same look) | 近似参考 (related look, not the same style).
The clio subject is a fixed prompt (see manifest subject_prompt); images are never copied into the repo."""
import json, pathlib, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = 'https://lumenastrum.github.io/clio-style-preview/gallery/'
MANIFEST_URL = BASE + 'manifest.json'
CACHE = ROOT / 'work_data' / 'clio_manifest.json'
if not CACHE.exists():
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(MANIFEST_URL, headers={'User-Agent': 'StyleEncyclopedia-gallery-map/1.0'})
    CACHE.write_bytes(urllib.request.urlopen(req, timeout=60).read())
man = json.loads(CACHE.read_text(encoding='utf-8'))
by_style = {i['style']: i['thumb'] for i in man['sections']['krea2']['images']}
d = json.load(open(ROOT / 'data/styles.json', encoding='utf-8'))
ids = {e['id'] for e in d['entries']}

S, A = '同风格', '近似参考'
PAIRS = [
 ('cel-shaded-anime', 'Cel Shading', S), ('chibi-kawaii-sticker', 'Chibi Anime', A),
 ('semi-realistic-anime', 'Crisp Semi-Realistic Anime Illustration', A), ('toon-shaded-3d', 'Toon Shader', S),
 ('dark-fantasy-digital', 'Dark Fantasy Illustration', A), ('low-poly-voxel', 'Low Poly', S),
 ('flat-vector-illustration', 'Flat Illustration', S), ('pixel-art-16bit', '8-Bit Style', A),
 ('wet-on-wet-watercolor', 'Wet-on-Wet Watercolor Ink Painting', S), ('charcoal-tonal-drawing', 'Charcoal Rendering', S),
 ('woodcut-relief-print', 'Woodcut', S), ('etching-intaglio', 'Etching', S),
 ('chinese-ink-freehand', 'Chinese Ink Drawing', A), ('ukiyo-e-woodblock', 'Contemporary Ukiyo-E', A),
 ('cubist-fragmentation', 'Cubism', S),
 ('layered-paper-cut', 'Paper Cutout', S), ('mixed-media-collage', 'Collage', A),
 ('stained-glass-mosaic', 'Stained Glass Flat Art', A), ('impasto-oil-technique', 'Thick Brushstrokes Painting', A),
 ('impressionist-broken-color', 'Monet Style', A), ('neoclassical-academic', 'Academic Precision Realism', A),
 ('drip-action-painting', 'Jackson Pollock Style', A), ('fauvist-flat-brush-painting', 'Henri Matisse Style', A),
 ('minimalist-geometric-painting', 'Minimalism', A), ('op-art-swirl-painting', 'Op-Art Style', S),
 ('bauhaus-geometric-illustration', 'Bauhaus', S), ('art-deco-decorative', 'Art Deco Gold Highlights', A),
 ('art-nouveau-ornamental', 'Alphonse Mucha Masterwork', A), ('spray-paint-mural', 'Graffiti Painting', S),
 ('mosaic-tile-art', 'Mosaic Art', S), ('constructivist-propaganda-poster', 'Soviet Propaganda Poster', A),
 ('isometric-room-render', 'Isometric 3D Graphic', S), ('steampunk-victorian-industrial', 'Steampunk', S),
 ('anime-background-painting', 'Ghibli Style', A), ('dry-layered-watercolor', 'Watercolor Painting', A),
 ('anime-watercolor-bloom', 'Watercolor Anime Illustration', A), ('anime-marker-render', 'Traditional Marker Illustration', A),
 ('hazard-striped-mecha', 'Mecha Anime Style', A), ('theatrical-high-detail', 'Cinematic Anime', A),
 ('cinematic-matte-painting', 'Atmospheric Matte Painting', S), ('monochrome-manga-screentone', 'Manga Style', A),
 ('bold-comic-book', 'Bold Contour Style', A), ('graphic-novel-realism', 'Graphic Novel', S),
 ('webtoon-soft-render', 'Manhwa Ultradetailed Art', A), ('ligne-claire-comic', 'Bande Dessinée (Hergé/Goscinny Tradition)', A),
 ('halftone-pop-comic', 'Variable-Size Ben-Day Dots Illustration', A), ('rubberhose-vintage-cartoon', 'Rubber Hose Cartoon', S),
 ('thick-outline-cartoon', 'Cartoon Style', A), ('stylized-3d-cartoon', 'Pixar  Animation', A),
 ('high-key-studio-photography', 'High-Key Lighting Photography', S), ('low-key-studio-photography', 'Low-Key Photography', S),
 ('documentary-photojournalism-art', 'Black And White Documentary', S), ('underwater-photography', 'Underwater Photography', S),
 ('fashion-editorial-photography', 'Editorial Photography', A), ('motion-blur-action-art', 'Motion Blur Photography', S),
 ('astrophotography-night-sky', 'Night Photography', A), ('hdr-exposure-art', 'HDR Photography', S),
 ('vaporwave-retrowave', 'Hyper Synthwave', A), ('cyberpunk-neon-noir', 'Neon Photography', A),
 ('graphite-pencil-sketch', 'Sketch', A), ('soft-pastel-drawing', 'Conté Pastel', A),
 ('uniform-line-doodle-print', 'Doodle', A), ('ink-on-paper-print', 'Ink Pen Drawing', S),
 ('crosshatch-ink-print', 'Crosshatched Graphic Novel', A), ('blueprint-technical-print', 'Blueprint', A),
 ('crayon-children-illustration', "Children's Book Drawing", A), ('memphis-pattern-illustration', 'Playful Retro Pop', A),
 ('felt-stop-motion-scene', 'Coraline Stop-Motion Style', A), ('clay-texture-stop-motion-rendering', 'Claymation', A),
 ('surreal-collage-painting', 'Salvador Dalí Style', A),
 ('frutiger-aero-aesthetic', 'Frutiger Aero', S),
 ('quilled-paper-filigree', 'Quilling', A),
 ('geometric-origami-art', 'Origami', A),
 ('tessellation-pattern-art', 'Tessellation-Based Illustration', S),
 ('topographic-contour-lines', 'Topographic Linework Illustration', S),
 ('negative-space-illustration', 'Negative Space Focused Illustration', A),
 ('cctv-surveillance-still', 'Surveillance Camera Photo', A),
 ('kodachrome-film-look', 'Kodachrome', S),
 ('blacklight-uv-poster', 'Blacklight Style', A),
 ('x-ray-radiograph', 'X-Ray Style', A),
 ('kintsugi-repair-art', 'Kintsugi-Inspired Digital Art', A),
 ('shojo-manga-illustration', 'Classic Shojo Illustration', A),
 ('psychedelic-poster-art', 'Psychedelia Style', A),
 ('editorial-concept-illustration', 'Editorial Illustration', A),
 ('victorian-gothic-painting', 'Contemporary Gothic Art', A),
 ('digital-palette-knife-painting', 'Impasto', A),
 ('airbrush-digital-painting', 'Airbrush Fantasy', A),
 ('hard-band-cel-rendering', 'Western Cel-Shaded Illustration', A),
 ('guofeng-semi-real-cg', 'Glossy Semi-Realistic', A),
 ('pop-art-screenprint', 'Andy Warhol Style', A),
 ('blueprint-line-concept-painting', 'Technical Drawing', A),
 ('vector-line-icon-illustration', 'Vector Art', A),
 ('neon-particle-urban-art', 'Cyberpunk Photography', A),
]
out, seen = {}, set()
for eid, style, match in PAIRS:
    assert eid in ids, f'unknown entry {eid}'
    assert eid not in seen, f'duplicate {eid}'
    assert style in by_style, f'style not in manifest: {style}'
    seen.add(eid)
    rel = by_style[style]                     # e.g. krea2/thumbs/Anime Style.jpg
    url = BASE + urllib.parse.quote(rel)
    out[eid] = {'kind': 'render', 'style': style, 'match': match, 'url': url}
GMAP = ROOT / 'data' / 'gallery_map.json'
prev = json.loads(GMAP.read_text(encoding='utf-8')) if GMAP.exists() else {}
commons = {k: v for k, v in prev.get('map', {}).items() if v.get('source') == 'commons'}
# 保留公有领域原作层（kind=original，由 fetch_style_images.py 维护）：重跑本脚本不再冲掉原作（2026-12-26 修正）。
originals = {k: v for k, v in prev.get('map', {}).items() if v.get('kind') == 'original'}
assert not set(commons) & set(out), 'entry has both clio and commons images'
# 与原作同 id 时 originals 在合并时胜出（PAIRS 中被原作覆盖的旧配对保留作历史映射，不删）
doc = {
  'source': {
    'name': 'Clio Style Library · gallery (clio-style-preview)',
    'page': 'https://lumenastrum.github.io/clio-style-preview/gallery/',
    'repo': 'https://github.com/lumenastrum/clio-style-preview',
    'code_license': 'MIT（仓库 LICENSE）；风格描述文字来自 Reddit u/Dear-Spend-2865，作者声明不在 MIT 下主张',
    'image_license': '未声明。样图为作者以固定测试主体渲染，许可状态未知；本项目不下载、不复制，仅外链引用并逐条注明来源',
    'subject': man['subject_prompt'],
    'seed': man['seed'],
  },
  'match_levels': {'同风格': '与条目描述的画风相同', '近似参考': '同一方向但不是同一风格，仅供参考',
                   '关键词首条': 'Commons 关键词搜索第一条结果，未核对是否为同一风格，仅供参考'},
  'map': {**out, **commons, **originals},
}
if 'rejected_commons' in prev: doc['rejected_commons'] = prev['rejected_commons']
if 'commons' in prev.get('source', {}): doc['source']['commons'] = prev['source']['commons']
GMAP.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
print('clio mapped', len(out), '; same-style', sum(1 for v in out.values() if v['match']==S), '; commons kept', len(commons))
