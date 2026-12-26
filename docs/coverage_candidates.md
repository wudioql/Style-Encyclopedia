# 覆盖候选清单（待分类，未入库）

> 目的：记录三份外部清单与现有数据对比后的候选，供逐条分类：**别名 / 新条目候选（需用户确认）/ 不收录**。
> 本文件只保存名称与分类结论，不复制任何来源的描述文字。来源与许可见下方第 3 节。
> 对比方法是字面或词元匹配，有误报（如 "analog film grain" 实际已有 film grain 相关条目），每条需要人工复核。

## 1. 三方对比来源

| 来源 | 规模 | 对比方式 | 脚本 |
|---|---|---|---|
| clio-style-preview 风格名称（仅名称） | 414 | 词元匹配，165 条能对上 | `tests/independent_coverage.py` |
| Krea 3549 moodboard 提示词文本（非标题） | 3549 | 高频短语（≥25 条提示词），223 条未在记录中出现 | 作者本地脚本（未入库） |
| Wikidata 艺术运动（CC0） | 1584 个标签，其中 600 有中文标签 | 英文或中文标签匹配 | 作者本地脚本（未入库） |

## 2. 候选分类（初判，未入库）

### 2.1 摄影技法与镜头（最大缺口，三方都出现）
候选：fisheye / 鱼眼、chromatic aberration / 色差、lens distortion / 镜头畸变、low-angle / high-angle 仰拍与俯拍、wide-angle / 广角、intentional camera movement / 主动相机移动、shutter drag / 快门拖影、backlighting / 逆光、halation / 光晕、cross process / 交叉冲洗、bleach bypass / 漂白旁路、kodachrome、Dutch angle / 荷兰角、butterfly lighting / 蝴蝶光、night photography、selfie、cosplay 摄影、vogue 杂志风、sitcom still。
状态：A 类 fisheye、cross process、bleach bypass、halation 已入库（光晕与交叉冲洗为 B 类家族）；逆光、仰俯角、荷兰角仍建议作为修饰，未入库。

### 2.2 复古媒介与数字故障（3549 高频）
候选：risograph / 孔版印刷（Riso）、xerox / 复印机噪点、lo-fi / 低保真、pixel sorting / 像素排序、CRT scanlines / 显像管扫描线、analog glitch / 模拟故障、distressed / 做旧破损、dreamcore、bioluminescent / 生物发光、mid-century / 中世纪现代、retro-futuristic / 复古未来。
初判：risograph、pixel sorting、CRT scanlines 与现有数字故障条目可能重叠，需先比对；mid-century、retro-futuristic 可能是修饰或题材。

### 2.3 复古 3D 与游戏视觉（clio 缺口）
候选：PS1 Graphics / PS1 截图感、Nintendo 64 风格、partial wireframe（局部线框）、Unreal Engine 渲染感。
初判：PS1 与 N64 适合新条目；partial wireframe 可能并入现有线框条目的别名。

### 2.4 艺术运动与流派（Wikidata 中有中文标签、较常用）
候选（仅列名称）：Mannerism 风格主义、Biedermeier 毕德麦耶尔、Pre-Raphaelite 前拉斐尔派、Neoclassicism 新古典主义、Romanesque 罗马式、Gothic art 哥特式、Dada 达达、Vorticism 漩涡主义、Rayonism 辐射主义、Luminism 光亮派、Hudson River school 哈德逊河画派、Japonisme 日本主义、pictorialism 画意摄影、shin-hanga 新版画、Ashcan School 垃圾箱画派、Les Nabis 纳比派、Pont-Aven 阿凡桥派、kitsch 媚俗、land art 大地艺术、Arte Povera 贫穷艺术、socialist realism 社会主义现实主义、Mexican muralism 墨西哥壁画、art brut 原生艺术、naive art 素人艺术、psychedelia 迷幻、Lettrism 字母主义。
初判：Neoclassicism、Gothic、Dada、Pre-Raphaelite、Mannerism、Japonisme、art brut、naive art、psychedelia 视觉特征明确，较值得做条目。其余多为历史或地方派系，视觉特征不明显，先作为别名候选或不收录。
注意：Wikidata 中有些标签已经有对应条目（如 Post-impressionism 与表现主义、印象派相关条目），需要先比对，避免重复。

### 2.5 不收录（或单独处理）
- **情绪与氛围词**（liminal、nocturnal、melancholic、uncanny、solitude、twilight、ghostly、mystical、dreamlike atmosphere）：属于修饰（modifiers）的范围，不是画风，按修饰体系另行判断。
- **颜色词**（amber、teal、cobalt、crimson、emerald 等）：AGENTS 规定 name_en 不含具体色名，只能作为修饰或调色描述的一部分，不单独立条目。
- **人名、IP、游戏与品牌名**（clio 与 Wikidata 中的大部分）：按 AGENTS 只进别名，且只有在对应条目确实存在时才加。
- **非风格名词**（rapping、hip hop culture、epic poem、Chen-style t'ai chi 等）：与画风无关，不收录。

## 3. 可参考的现成名称库

| 来源 | 许可与用法 | 适合做什么 |
|---|---|---|
| Wikidata（艺术运动，SPARQL 可访问） | CC0，可直接用于名称清单 | 主要名称来源，但多为历史流派，需筛选 |
| Wikipedia 条目 "List of art movements"、"Science of photography"、摄影术语条目 | CC BY-SA，名称清单可参考，引用时需注明来源 | 摄影技法与镜头术语的核对 |
| GitHub: vaulthunt3r/ComfyUI-Style-Prompts-Collection | 许可未核查，使用前须先看 LICENSE；只参考分类与名称 | 按类别（摄影、绘画、插画、服饰等）的名称核对 |
| 各类 AI 绘画风格博客与摄影术语词典 | 文字版权归作者，只能参考名称，不复制描述 | 名称交叉核对，不作为依据 |

原则：名称本身不受版权保护，但描述文字受保护。本项目只保留名称与分类结论，不保留第三方描述。

## 4. 第一性原理：什么值得入库（2026-12-25 判断；A 类与 C 类加入方式已于同日确定）

**目标回推。** 本站的价值是让人快速找到一个画风名，确认它的样子，然后复制到生成工具里。条目的价值 = 有人会去找它 × 它能产生一个可辨认的画面 × 它不与已有条目重复。选择不过载是明确目标，因此新增必须有门槛和上限，而不是追求覆盖率数字。

**六项准入标准（全部满足才新增条目）**
1. **有人用**：至少出现在两个独立的提示词清单中（clio、Krea 3549、常见风格词清单）。这是对需求量的近似，不是精确统计。
2. **有可辨认的画面**：能写出具体的线、色、质感、光或构图特征，而不只是一个历史标签。
3. **不与现有条目重复**：已有条目能覆盖的，只加别名，不新增。
4. **类型正确**：画风 → 条目；氛围、亚文化、情绪 → 修饰或题材标签；人名、IP、品牌 → 别名；颜色 → 不单独立条目。
5. **name_en 可直接复制**：不含主体、场景或具体色名（AGENTS 规则）。拍摄类短语（自拍、杂志风、cosplay）通常违反这一条，不收录为风格。
6. **有数量上限**：每轮新增不超过 15 条，先做最优先的一批。

**分级建议**

| 级别 | 内容 | 建议 |
|---|---|---|
| A 优先（约 12 条，符合六项） | fisheye 鱼眼摄影、cross process 交叉冲洗、bleach bypass 漂白旁路、halation 光晕、risograph 孔版印刷、xerox 复印噪点、PS1 / N64 低模 3D（合并为一条）、LEGO 积木渲染、solarpunk 太阳朋克、Pre-Raphaelite 前拉斐尔派、caricature 夸张漫画 | 作为第一批新增候选，需确认 |
| B 待查重（先比对再决定） | pixel sorting（与 glitch-distortion 可能重叠）、hyperrealism（与现有写实类可能重叠）、dieselpunk / atompunk / biopunk（可并入一条复古未来风格或别名）、time-lapse | 先与现有条目比对；能并入就不新增 |
| C 氛围与亚文化（不作为画风条目） | dark academia、cottagecore、fairycore、grunge、dreamcore、liminal、lo-fi、backrooms、blue hour | 倾向于放入修饰或题材标签，需要你决定是否开这个类型 |
| D 不收录 | 历史流派与地方画派（Mannerism、Biedermeier、Vienna Secession、Düsseldorf school 等）；拍摄类短语（selfie、vogue、cosplay、sitcom still）；人名、IP、品牌（只进别名）；颜色词；Wikidata 中大多数未在提示词清单出现的标签 | 不入库；人名与品牌只在对应条目存在时加别名 |

**对现有 2.4 节的修正。** Wikidata 的艺术运动名称大多属于 D 类。只有 Pre-Raphaelite、Gothic、Dada 之类视觉特征明确、又在提示词清单中出现的，才升入 A 或 B 类。

**结论。** 常用画派已经基本覆盖；真正的缺口在摄影技法、复古数字印刷和少数未来与复古美学。按这一标准，第一批新增约 12 条，比之前"覆盖更多名称"的思路小得多，也符合选择不过载的目标。

## 5. C 类（氛围与亚文化）的加入方式（2026-12-25 决定）

**分流规则**

| 候选 | 归属 | 理由 |
|---|---|---|
| 暗黑学院风、田园小屋风、仙境精灵风、垃圾摇滚风、梦核、废墟过渡空间 | 题材标签，新题材域「氛围与亚文化」 | 是主题名词（书房、田园、废墟等），不是可叠加的视觉处理。修饰的 name_en 只能写手法，写不进这些场景词 |
| 低保真质感 | 修饰，「复古劣化」 | 单一的劣化处理，可叠加 |
| 蓝调时刻光 | 修饰，「光影色调」 | 单一的光照处理，可叠加 |
| 忧郁、诡异、孤独、不安等情绪词 | 不收录 | 没有可辨认的画面，写进提示词只会让画面发糊 |

**执行记录（2026-12-25）**

- 新增题材标签 6 条：`dark-academia-aesthetic`、`cottagecore-aesthetic`、`fairycore-aesthetic`、`grunge-aesthetic`、`dreamcore-aesthetic`、`liminal-space-atmosphere`（backrooms 为别名）。
- 新增修饰 2 条：`lofi-low-fidelity-texture`、`blue-hour-twilight-lighting`。
- `tools/build.py` 的 `TAG_GROUPS` 枚举新增「氛围与亚文化」，这是唯一的结构改动；可以随时撤回，撤回时需要同步移除这一组的标签。
- 新增题材标签的 origin 为「项目补写」，因此 `docs/provenance.md` 的题材标签行新增了项目补写一列的计数。

## 6. 第二批入库记录（2026-12-26，P1-1）

按第 4 节六项准入标准逐条过筛后新增 **25 条**（327 → 352），全部 `origin=常识补全`，家族沿用现有家族（不新建家族）：

| 家族 | 新增条目 |
|---|---|
| A4 复古数字与故障美学 | 显像管扫描线`crt-scanline-render`、VHS 录像带劣化`vhs-tape-degradation`、数据摩什压缩失真`datamosh-compression-glitch`、字符画网格`ascii-art-render` |
| A4 像素艺术 | 单比特抖动渲染`one-bit-dither-render` |
| A3 材质特效与生成渲染 | 红蓝立体分色`anaglyph-red-cyan-3d` |
| B 纪实·时尚·光学实验 | 多重曝光叠影`double-exposure-photography`、超广角透视`ultra-wide-lens-perspective` |
| B 暗房与古典工艺 | 针孔摄影`pinhole-camera-photography`、铂金印相`platinum-palladium-print`、画意摄影柔焦`pictorialism-soft-focus` |
| C1 日本传统·浮世绘与琳派 | 新版画`shin-hanga-woodblock` |
| C1 细密·宗教·民间 | 哥特祭坛画`gothic-altarpiece-panel` |
| C2 古典油画与学院 | 风格主义拉长人体`mannerism-elongated-figure` |
| C2 现代艺术运动 | 达达拼贴`dada-collage`、素人艺术`naive-art-expression`、哈德逊河画派`hudson-river-school-landscape`、光亮派`luminism-light-atmosphere`、象征主义`symbolism-dream-allegory`、日本主义`japonisme-flat-pattern`、色调主义`tonalism-muted-landscape`、社会主义现实主义`socialist-realism-heroic` |
| D1 装饰艺术与平面构成 | 工艺美术运动`arts-and-crafts-ornament`、风格派网格`de-stijl-grid` |
| D1 海报·矢量·绘本图形 | 迷幻海报`psychedelic-poster-art` |

**没入库的与理由**

| 候选 | 处理 | 理由 |
|---|---|---|
| 光绘 light painting | 并入 `long-exposure-trails` 作折叠变体 + 别名 | 与「长曝光光轨」同族且 `name_en` 词元 Jaccard 0.6，视觉结果与既有条目重叠（标准 3） |
| 镜头色差 chromatic aberration | 未收 | 单一镜头缺陷，属可叠加的修饰而非画风（标准 4） |
| 荷兰角、仰拍俯拍、蝴蝶光 | 未收 | 是构图与打光手法，应进「修饰」体系，不该占条目位 |
| selfie / vogue / cosplay / sitcom still | 未收 | `name_en` 无法脱离拍摄对象（标准 5） |
| Biopunk、Atompunk、Vorticism、Rayonism、Biedermeier 等 | 未收 | 提示词清单里出现频次低或视觉特征不可辨认（标准 1、2） |
| 情绪词（nocturnal、melancholic、uncanny…） | 未收 | 写进提示词只会让画面发糊（第 5 节） |

新增条目均带中文观感、可直接复制的英文质感短语、中文别名与英文别名；搜索基准同步加 33 条用例（`tests/search_cases.json`，78 → 111 条，全部通过）。
