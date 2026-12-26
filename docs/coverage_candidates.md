# 覆盖候选清单（待分类，未入库）

> 目的：记录三份外部清单与现有数据对比后的候选，供逐条分类：**别名 / 新条目候选（需用户确认）/ 不收录**。
> 本文件只保存名称与分类结论，不复制任何来源的描述文字。来源与许可见下方第 3 节。
> 对比方法是字面或词元匹配，有误报（如 "analog film grain" 实际已有 film grain 相关条目），每条需要人工复核。
> 状态：本文为初判快照，部分候选此后已入库（各条有状态注）；现行覆盖程度以 `tests/independent_coverage.py` 与 `tests/coverage_probe.py` 的实测为准，不要把本清单当现行计数。

## 1. 三方对比来源

| 来源 | 规模 | 对比方式 | 脚本 |
|---|---|---|---|
| clio-style-preview 风格名称（仅名称） | 414 | 词元匹配，165 条能对上 | `tests/independent_coverage.py` |
| Krea 3549 moodboard 提示词文本（非标题） | 3549 | 高频短语（≥25 条提示词），223 条未在记录中出现 | 作者本地脚本（未入库） |
| Wikidata 艺术运动（CC0） | 1584 个标签，其中 600 有中文标签 | 英文或中文标签匹配 | 作者本地脚本（未入库） |

## 2. 候选分类（初判，未入库）

### 2.1 摄影技法与镜头（最大缺口，三方都出现）
候选：fisheye / 鱼眼、chromatic aberration / 色差、lens distortion / 镜头畸变、low-angle / high-angle 仰拍与俯拍、wide-angle / 广角、intentional camera movement / 主动相机移动、shutter drag / 快门拖影、backlighting / 逆光、halation / 光晕、cross process / 交叉冲洗、bleach bypass / 漂白旁路、kodachrome、Dutch angle / 荷兰角、butterfly lighting / 蝴蝶光、night photography、selfie、cosplay 摄影、vogue 杂志风、sitcom still。
状态：A 类 fisheye、cross process、bleach bypass、halation 已入库（光晕与交叉冲洗为 B 类家族）；逆光、蝴蝶光、荷兰角、仰拍、俯拍、对称构图、三分法构图已作为修饰入库（后五者在「构图」组，见 ROADMAP 决策日志）。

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

## 6. clio 未命中 218 名逐条分类（2026-12-26 第二遍）

> **状态（2026-12-26）：已确认并全部落数据。** 新条目 7（B 类 cloisonnism、tattoo flash 经第一性原理复核升为立项：画面可辨、不与现有条目重复、被 clio 收录视为需求信号；每轮 ≤15 条上限内）、修饰 3——其中 dutch angle 按所有者裁定单开「构图」组（光影改变受光、构图改变机位画框，两维度独立；build 枚举与模板分组名单已同步扩列）、别名 138（含随新条目立项的 3 名）。落数据后 `independent_coverage` 词元覆盖 196→353/414（85%），剩余 61 名为本表已裁定不收录项为主。搜索基准 138→169 条、首条集 48→57 条同步扩充。

背景：`tests/independent_coverage.py` 显示 clio 414 名中 196 名已有词元覆盖、218 名未命中（token-missing）。本节逐条处置，口径为 §4 六项准入标准。分类结论：

| 处置 | 名数 | 说明 |
|---|---:|---|
| 别名 | 138 | 人名/IP 指向最接近的现存条目（高 31 · 中 70 · 低 37 置信）；其中 3 名落点为拟新增条目，立项后才落数据 |
| 新条目候选 | 6 | 另有 3 名（Junji Ito、Granblue Pin-Up、2020s Pin-Up）以别名形式指向 2 条拟新增条目；合计建议立项 7 条（见 6.1），在每轮 ≤15 条上限内 |
| 修饰候选 | 3 | 光影 2（backlit、butterfly lighting）+ 构图 1（dutch angle，归组待定） |
| 不收录 | 71 | fluff 堆叠、品牌/模型/checkpoint 名、拍摄类短语、出版商品牌、小众画师、§4 D 类历史派系 |

统一规则（本遍执行）：① 人名/IP 只进别名，落点取「画面最接近的现存条目」；纯出版商/频道品牌（Marvel、DC、Nickelodeon 等）无单一画面，不收录。② 职业画师只有在名字本身常被当作风格提示词搜索时才进别名（如 Moebius、Loish、Artgerm），其余不收录，避免低价值别名噪声。③ 程度词堆叠（Hyper-Stylized、Absolute、Ultrarealistic+X 类）不收录。④ 图库来源名（条目已有图但词元不在条目字段内，如 Western Cel-Shaded、Ben-Day Dots）补别名，置信度高。

### 6.1 新条目建议（7 条，六问判定，待所有者确认）

| 拟新增条目 id | 覆盖外部名 | 建议级别 | 六问要点 |
|---|---|---|---|
| corporate-memphis-flat-illustration | Corporate Memphis | A 立项 | 粗扁平几何人物+有限配色，画面可辨；clio 及常见清单均有；与 memphis-pattern-illustration（80 年代波普拼贴图案）不重复 |
| lowbrow-pop-surrealism | Lowbrow Style | A 立项 | 波普超现实怪诞幽默，画面可辨；与 psychedelic-poster-art、surreal-collage-painting 不重复 |
| horror-manga-illustration | Junji Ito Style（别名落点） | A 立项 | 浓墨恐怖漫画，画面可辨、搜索需求明确；与 monochrome-manga-screentone（网点技法条目）类型不同（题材画风 vs 技法） |
| vintage-pin-up-poster-illustration | Granblue Fantasy Pin-Up Style、2020s Pin-Up（别名落点）；Polished Ultrarealistic Anime Pin-Up 本身不收录 | A 立项 | 中世纪 pin-up 海报画面可辨；clio 内 3 名出现；name_en 可复制（vintage pin-up poster illustration） |
| giallo-grindhouse-poster-illustration | Giallo Poster Art、Grindhouse Poster Illustration | A 立项 | 剥削电影手绘海报（浓艳拼贴+血红字），与迷幻/昭和海报不同源 |
| cloisonnism-painting | Cloisonnism | B 待核 | 深色粗轮廓平涂如景泰蓝掐丝，画面可辨；第二清单需求待核 |
| tattoo-flash-illustration | Vignette Tattoo Design (Flat Print Format) | B 待核 | 纹身闪光图画面明确；需求量待第二清单核 |

### 6.2 修饰候选说明

- `butterfly-lighting`（蝴蝶光）：正面顶光人像布光法，光影组，独立于现有轮廓光修饰。
- `backlit-portrait-lighting`（逆光人像）：主体逆光剪影+轮廓，与 rim-light-volume（轮廓光体积）近邻但构图不同，建议单立修饰。
- `dutch-angle`（荷兰角）：构图法；现有修饰只有光影/材质/复古三组，归组需拍板（并入光影组或不收），本遍仅登记。

### 6.3 别名映射表（138 名：高置信 31 · 中 70 · 低 37）

| 外部名 | 别名落点（条目 id） | 置信度 | 理由 |
|---|---|---|---|

| Akira Style | theatrical-high-detail | 中 | 影片级精细赛璐璐的代表 |
| Akira Toriyama Style | comedy-exaggerated | 中 | 圆润搞笑系造型 |
| Attack on Titan Style | grounded-seinen | 中 | 黑暗写实青年向 |
| Chainsaw Man Style | modern-clean-flat | 中 | 现代TV清透作画 |
| Jujutsu Kaisen Style | modern-clean-flat | 中 | 现代TV清透作画 |
| Berserk Manga Style | grounded-seinen | 中 | 黑暗写实青年向墨线 |
| Frieren Style | semi-painterly-air | 中 | 柔和半厚涂奇幻作画 |
| Boichi Style | grounded-seinen | 低 | 高细节青年向墨线，泛落点 |
| Granblue Fantasy Pin-Up Style | (新)vintage-pin-up-poster-illustration | 低 | IP名，落点为拟新增pin-up条目 |
| Katsuya Terada Style | anime-ink-brush | 低 | 浓墨勾线+水彩，泛落点 |
| Murata Hyperrealism | grounded-seinen | 中 | 高细节写实青年漫 |
| Shindol Style | webtoon-soft-render | 低 | 韩式柔和半厚涂，泛落点 |
| Solo Leveling Art | korean-webtoon-clean | 中 | 韩漫清透代表作 |
| Yoshitaka Amano Style | semi-painterly-air | 中 | 梦幻半厚涂水彩感 |
| Yoshitaka Amano Fine Art | semi-painterly-air | 中 | 同人名变体 |
| Death Note Style | modern-clean-flat | 中 | 现代TV清透作画 |
| JoJo's Bizarre Adventure Style | form-sculpted-anime | 中 | 雕塑感形体与夸张姿态 |
| Sailor Moon Style | shojo-manga-illustration | 高 | 少女漫画代表 |
| Junji Ito Style | (新)horror-manga-illustration | 中 | 恐怖漫画可独立成条 |
| CLAMP Style | shojo-manga-illustration | 中 | 少女漫画代表团体 |
| Naruto Style | cel-shaded-anime | 中 | TV赛璐璐代表 |
| Yoshiyuki Sadamoto Style | retro-90s-anime | 中 | 90年代动画作画 |
| Osamu Tezuka Style | cel-shaded-anime | 低 | 开创性漫画家，泛落点 |
| Satoshi Urushihara Style | retro-90s-anime | 中 | 80-90年代科幻动画 |
| Naoki Urasawa Style | grounded-seinen | 中 | 写实青年漫 |
| Hiroyuki Okiura Style | theatrical-high-detail | 中 | 剧场版写实作画 |
| Attack on Titan (WIT Studio) Style | grounded-seinen | 中 | 同IP分工作室变体 |
| Attack on Titan (MAPPA) Style | grounded-seinen | 中 | 同IP分工作室变体 |
| Gainax Style | retro-90s-anime | 低 | 工作室≈90年代动画风格 |
| Invader Zim Style | thick-outline-cartoon | 低 | 棱角卡通泛落点 |
| Rick and Morty Style | thick-outline-cartoon | 中 | 粗线扁平卡通 |
| Simpsons Style | thick-outline-cartoon | 高 | 粗线美式卡通代表 |
| South Park Style | layered-paper-cut | 高 | 纸片剪贴动画 |
| Steven Universe Style | retro-cartoon-pastel | 中 | 扁平粉彩卡通 |
| Adventure Time Style | retro-cartoon-pastel | 中 | 扁平粉彩卡通 |
| Hanna-Barbera Style | rubberhose-vintage-cartoon | 中 | 复古电视卡通 |
| Family Guy Style | thick-outline-cartoon | 中 | 粗线扁平卡通 |
| Cyberpunk: Edgerunners Style | cel-shaded-anime | 中 | 霓虹赛璐璐动画 |
| Bruce Timm Noir | hardboiled-ink-comic | 高 | 装饰艺术暗影硬派墨线 |
| Toon Shader | toon-shaded-3d | 高 | 同义概念，词形差异 |
| Tex Avery Style | rubberhose-vintage-cartoon | 中 | 复古影院卡通 |
| Gravity Falls Style | thick-outline-cartoon | 中 | 粗线扁平卡通 |
| Futurama Style | thick-outline-cartoon | 中 | 粗线扁平卡通 |
| Peanuts Cartoon Style | ligne-claire-comic | 中 | Schulz式清线极简 |
| Genndy Tartakovsky Style | thick-outline-cartoon | 中 | 几何棱角造型卡通 |
| X-Men: The Animated Series Style | bold-comic-book | 低 | 90年代漫画风TV动画，泛落点 |
| Dexter's Laboratory Style | thick-outline-cartoon | 中 | 粗线扁平卡通 |
| Powerpuff Girls Style | thick-outline-cartoon | 中 | 粗线扁平卡通 |
| Alex Ross Style | graphic-novel-realism | 高 | 照片写实绘画式漫画封面 |
| American Comic Realism | graphic-novel-realism | 高 | 同义概念 |
| Comic Européen Prestige | ligne-claire-comic | 中 | 欧式专辑漫画传统 |
| American Pulp Illustration | vintage-comic-offset-print | 中 | 复古杂志印刷美术 |
| Frank Miller Style | hardboiled-ink-comic | 高 | 黑白硬派墨线代表 |
| Franco-Belgian Ultradetailed Comics | ligne-claire-comic | 低 | 法语专辑漫画传统，泛落点 |
| Enki Bilal-Inspired Comic and Digital Painting | graphic-novel-realism | 低 | 绘画式图像小说，泛落点 |
| Hellboy Style | bold-comic-book | 高 | Mignola式大黑平涂 |
| Bande Dessinée (Hergé/Goscinny Tradition) | ligne-claire-comic | 高 | 该条目图库来源名 |
| Milo Manara Style | ligne-claire-comic | 低 | 优雅墨线欧漫，泛落点 |
| Moebius-Inspired Illustration | ligne-claire-comic | 中 | 法式清线传统源头 |
| Vintage Comics | vintage-comic-offset-print | 高 | 同义泛称 |
| Photorealistic Comic Ink-and-Paint Hybrid | graphic-novel-realism | 高 | 同义概念 |
| Gris Grimly Style | dark-fantasy-digital | 中 | 哥特叙事插画 |
| Tim Burton Style | dark-fantasy-digital | 低 | 哥特怪诞氛围，泛落点 |
| Crayola Colored-Book Style | crayon-children-illustration | 高 | 蜡笔儿童绘本近义 |
| Bookplate Illustration | art-nouveau-ornamental | 中 | 藏书票装饰传统 |
| Poe-Inspired Illustration | victorian-gothic-painting | 低 | 哥特文学氛围，泛落点 |
| Very Simplistic Doodle | uniform-line-doodle-print | 高 | 简笔涂鸦近义 |
| Beatrix Potter Style | paper-grain-watercolor-painting | 中 | 柔和水彩绘本最接近落点 |
| Beatrix Potter Style (2) | paper-grain-watercolor-painting | 中 | 同名重复 |
| Pastel-Toned Cute Illustration (Western-Korean Hybrid) | chibi-kawaii-sticker | 低 | 粉彩可爱系，泛落点 |
| Glen Keane Style | thick-outline-cartoon | 低 | 迪士尼手绘长片传统，泛落点 |
| Western Cel-Shaded Illustration | hard-band-cel-rendering | 高 | 该条目图库来源名 |
| Annie Leibovitz Portraiture | fashion-editorial-photography | 高 | 时尚编辑摄影代表 |
| Hitchcockian Photo | low-key-studio-photography | 低 | 悬疑暗调棚拍近义，泛落点 |
| Peter Lindbergh–inspired photography style | fashion-editorial-photography | 高 | 时尚编辑摄影代表 |
| Hyper Synthwave | vaporwave-retrowave | 高 | 该条目图库来源名 |
| Stranger Things-Inspired Art | vaporwave-retrowave | 低 | 80年代复古未来氛围，泛落点 |
| Brett Weston Photography | architectural-photography | 中 | 锐利精确的黑白建筑摄影 |
| John Wick-Inspired Neon Photography | cyberpunk-neon-noir | 中 | 霓虹夜景动作摄影氛围 |
| Butcher Billy Style | pop-art-screenprint | 低 | 波普拼贴海报，泛落点 |
| Minecraft Style | voxel-cube-rendering | 高 | 方块体素堆砌 |
| LEGO Minifigure | interlocking-brick-toy-rendering | 中 | 积木玩具渲染 |
| Wallace and Gromit Style | clay-texture-stop-motion-rendering | 高 | 黏土定格代表 |
| Zelda Wind Waker Style | toon-shaded-3d | 高 | 卡通渲染3D |
| Breath of the Wild Style | painterly-anime | 低 | 厚涂半写实开放世界，泛落点 |
| Variable-Size Ben-Day Dots Illustration | halftone-pop-comic | 高 | 该条目图库来源名 |
| Fortnite Style | stylized-3d-cartoon | 低 | 风格化塑料感3D游戏，泛落点 |
| Coraline Stop-Motion Style | felt-stop-motion-scene | 高 | 该条目图库来源名 |
| Kurzgesagt Style | flat-vector-illustration | 中 | 扁平矢量科普动画 |
| Modern Super Mario (Nintendo) Style | stylized-3d-cartoon | 中 | 圆润风格化3D |
| Star Wars: The Clone Wars Style | stylized-3d-cartoon | 中 | 风格化3D动画 |
| 1960s Psychedelic Poster Art | psychedelic-poster-art | 高 | 迷幻海报近义 |
| Alex Grey Style | psychedelic-poster-art | 中 | 迷幻视觉艺术 |
| The Mitchells vs. The Machines animation Style | stylized-3d-cartoon | 中 | 混合媒材3D动画 |
| Spider-Verse Style | halftone-pop-comic | 高 | Ben-Day网点印刷感 |
| Jean-Gabriel Domergue Style | art-deco-decorative | 中 | 巴黎装饰海报画家 |
| Overwatch Concept Art | stylized-3d-cartoon | 低 | 风格化3D键艺，泛落点 |
| Playmobil | interlocking-brick-toy-rendering | 低 | 玩具人偶渲染泛落点 |
| Camille Walala Style | memphis-pattern-illustration | 中 | 高饱和几何图案 |
| C.F.A. Voysey illustration | art-nouveau-ornamental | 中 | 工艺美术花鸟图案 |
| PS1 Screenshot | low-res-retro-3d-rendering | 高 | 低分辨率复古3D |
| Animal Crossing Style | stylized-3d-cartoon | 低 | 柔和3D小世界，泛落点 |
| Partial Wireframe 3D | glowing-wireframe-holographic-rendering | 高 | 概念已覆盖 |
| Octopath Traveler HD-2D Style | hd2d-pixel-depth | 高 | HD-2D像素立体景深 |
| Street Fighter IV Style | toon-shaded-3d | 中 | 卡通渲染3D格斗 |
| Castlevania Concept Art | dark-fantasy-digital | 低 | 哥特游戏键艺泛落点 |
| Sakimichan Style | semi-realistic-anime | 中 | 提示词圈高频半写实名 |
| Scribble Fine Art | uniform-line-doodle-print | 低 | 松动涂 scribble 线条，泛落点 |
| Gris Grimly-Inspired Hyperrealism | dark-fantasy-digital | 低 | 同画师变体 |
| Artgerm Style | graphic-novel-realism | 中 | 封面写实数字绘画，提示词圈高频名 |
| Bastien Lecouffe-Deharme Fantasy | dark-fantasy-digital | 低 | 黑暗奇幻绘画，泛落点 |
| Bernie Wrightson Gothic | victorian-gothic-painting | 高 | 该条目图库来源名 |
| Brassaï Night Photography | street-documentary-photography | 中 | 夜街纪实 |
| Charlie Bowater Style | dark-fantasy-digital | 低 | 奇幻数字绘画，泛落点 |
| Hades Style | digital-palette-knife-painting | 中 | 厚涂堆色游戏键艺 |
| Robin Eley Style | digital-portrait-painting-realistic | 中 | 超写实肖像绘画 |
| Splatterpunk Horror Illustration | dark-fantasy-digital | 低 | 恐怖插画泛落点 |
| James Jean Style | graphic-novel-realism | 中 | 精细绘画式漫画 |
| Kay Nielsen Style | art-nouveau-ornamental | 中 | 金色童话插画装饰传统 |
| Loish Ultrarealism | semi-realistic-anime | 中 | 柔和半写实数字绘画高频名 |
| J.C. Leyendecker Style | vintage-comic-offset-print | 低 | 20世纪杂志封面插画，现存条目中最接近落点（近似） |
| Aleksi Briclot and Sparth-Inspired Art | cinematic-matte-painting | 中 | 科幻概念美术 |
| Marvel Rivals Character Design (Painterly Comic Illustration) | graphic-novel-realism | 低 | 绘画式漫画键艺，泛落点 |
| Ilya Kuvshinov Style | semi-realistic-anime | 中 | 半写实插画高频名 |
| Tom Bagshaw-Inspired Digital Painting | dark-fantasy-digital | 中 | 哥特奇幻数字绘画 |
| Agnes Cecile Style | paper-grain-watercolor-painting | 低 | 松动水彩肖像，泛落点 |
| Alphonse Mucha Masterwork | art-nouveau-ornamental | 高 | 该条目图库来源名 |
| Anato Finnstark Style | dark-fantasy-digital | 低 | 奇幻插画，泛落点 |
| Ashley Wood Illustration | indie-comic-texture | 中 | 粗粝绘画式漫画 |
| Bill Sienkiewicz Expressionism | indie-comic-texture | 中 | 表现主义绘画式漫画 |
| Boris Vallejo Style | dark-fantasy-digital | 低 | 英雄奇幻油画；若pin-up条目立项可复核其落点 |
| 2020s Pin-Up | (新)vintage-pin-up-poster-illustration | 中 | 复古pin-up海报拟新增条目 |
| Hyperrealism | digital-portrait-painting-realistic | 中 | 通用词落最接近写实条目 |
| Ultrarealism | digital-portrait-painting-realistic | 中 | 同上 |
| Carne Griffiths Style | paper-grain-watercolor-painting | 低 | 墨水+水彩细密混合，泛落点 |
| Salvador Dalí Style | surreal-collage-painting | 高 | 图库来源名；含重音符致词元未命中，补ascii别名 |
| Norman Rockwell Style | vintage-comic-offset-print | 低 | 20世纪杂志插画，现存条目中最接近落点（近似） |
| Modern Klimt-Inspired Flat Collage Art | art-nouveau-ornamental | 低 | 金饰扁平装饰，泛落点 |

### 6.4 新条目候选（6 名 → 建议立项，见 6.1）

| 外部名 | 拟新增条目 | 理由（六问要点见 6.1） |
|---|---|---|

| Corporate Memphis | (新条目)corporate-memphis-flat-illustration | 扁平企业矢量插画：粗形少细节、长着长肢的人物；画面可辨，两清单以上出现，不与孟菲斯图案（80年代波普拼贴）重复 |
| Lowbrow Style | (新条目)lowbrow-pop-surrealism | 低俗艺术/波普超现实：怪诞幽默+街头pop元素，画面可辨，与迷幻海报拼合超现实均不重复 |
| Vignette Tattoo Design (Flat Print Format) | (新条目B待核)tattoo-flash-illustration | 纹身闪光图画面明确可辨；需求量需第二清单核后定A/B |
| Giallo Poster Art | (新条目)giallo-grindhouse-poster-illustration | 意大利剥削恐怖电影手绘海报：浓艳拼贴+血红标题字，画面可辨，与迷幻/昭和海报不重复 |
| Grindhouse Poster Illustration | (新条目)giallo-grindhouse-poster-illustration | 同上合并条目（美式剥削电影海报同源） |
| Cloisonnism | (新条目)cloisonnism-painting | 深色粗轮廓+平涂色块如景泰蓝掐丝，画面可辨；§2.4已列较值得，现有条目无覆盖 |

### 6.5 修饰候选（3 名）

| 外部名 | 拟新增修饰 | 理由 |
|---|---|---|

| Backlit Portraiture | (新修饰)backlit-portrait-lighting | 逆光人像光法，可辨认、独立于轮廓光 |
| Butterfly Lighting | (新修饰)butterfly-lighting | 蝴蝶光人像布光法 |
| Dutch Angle Photography | (新修饰)dutch-angle | 荷兰角构图法；现有三组（光影/材质/复古）无构图组，归组待定 |

### 6.6 不收录（71 名）

| 外部名 | 理由 |
|---|---|

| Atsushi Ohkubo Style | 个人画风依附具体作品，无单一落点 |
| Euromanga Style | 欧漫/日漫混合标签，无可辨画面 |
| MidJourney Niji-Inspired Digital Illustration | 模型名 |
| Pony 2.5D Realism | checkpoint模型名 |
| Pony/Illustrious Checkpoint Style | checkpoint模型名 |
| Polished Ultrarealistic Anime Pin-Up | 程度词堆叠fluff |
| Khyleri Style | 西方数字画师，无单一落点 |
| Nickelodeon Animation Style | 频道品牌，跨数十年多风格 |
| Comics Style | 泛词，概念已由美式漫画条目覆盖 |
| Alternative Comics Style | 类别泛词 |
| Amanda Conner Illustration | 职业画师，非高频风格提示词名 |
| Bengal Illustration | 小众画师 |
| Frank Cho Style | 职业画师名 |
| Archie Comics Style | 出版商品牌 |
| Mark Brooks / Manapul Style | 职业画师 |
| Marvel Comics Style | 出版商品牌，无单一画面 |
| Marvel Cover Art | 出版商品牌 |
| Psychological Thriller Pulp Digital Painting | 题材+媒材堆叠fluff |
| DC Comics Style | 出版商品牌 |
| Zenescope Illustration | 出版商品牌 |
| Ryan Benjamin Style | 职业画师 |
| Travis Charest Style | 职业画师 |
| Adi Granov Style | 职业画师 |
| Joe Quesada Style | 职业画师 |
| Hyperrealistic Colored-Pen Sketch | 程度词+媒材堆叠fluff |
| Jarek Kubicki Style | 小众数字画师 |
| Wojak/Meme-Sketch Style | meme角色，非画风 |
| Boulet Graphic Illustration | 小众画师 |
| Saul Steinbeck Art | 小众漫画家（名疑误Steinberg） |
| Adobe Lightroom Masterpiece | 修图软件名+fluff |
| Full Body Photo | 拍摄指令，非画风 |
| GQ Photoshoot | 杂志品牌（§4 D类） |
| Instagram Model Glamour Photography | 平台词+glam fluff，近selfie类 |
| Photoshoot | 泛词 |
| Playboy / Maxim-Style Photoshoot | 品牌名 |
| Selfie Photo | §4 D类明示不收录 |
| Streamer Glam Selfie Realism | selfie类堆叠 |
| Supermodel Photoshoot | 拍摄泛词 |
| LinkedIn Pro Portrait | 用途指令 |
| Sitcom Still | §4 D类明示不收录 |
| Vogue Magazine | §4 D类明示品牌 |
| Ethereal Memorial Portrait Photography | fluff堆叠 |
| Translucency-Focused Photography | fluff |
| Cosplay Photography | §4 D类明示不收录 |
| Outer Form Inner Imagery Interplay | AI提示词fluff |
| Imperfections-Driven Photography | fluff |
| Wes Anderson Photography | 导演名，特征在构图不在摄影媒介，无落点 |
| Mexico Color Grading | 地域调色标签fluff |
| Hyper-Stylized Illustration | 程度副词fluff |
| Ornamental Patterns Hyperrealism Portrait | 堆叠fluff |
| Cinematic Final Fantasy 3D Render | 特定IP+渲染泛词 |
| Muppets Style | 布偶IP，非画风 |
| Vignette-Framed Central Composition | 构图描述fluff |
| Icon/Emoticon Vignette | fluff |
| Unreal Engine | 引擎品牌名 |
| Neon Halftone Retro-Thriller Illustration | 堆叠fluff |
| The Sims Game Screenshot | 特定游戏截图 |
| Dead or Alive Style | 格斗游戏IP，无独立画面 |
| Absolute Painterly Style | 程度fluff |
| ArtStation Masterpiece | 平台名+fluff |
| Interplay of Shadow and Light | 明暗fluff，光影修饰已覆盖概念 |
| Kekai Kotaki Style | 小众概念画师 |
| Hyper-Stylized Digital Painting | 程度fluff |
| RossDraws Style | 小众画师 |
| Ismail Inceoglu Style | 小众画师 |
| Melancholic Hyperrealism | 情绪+程度堆叠 |
| MTG (Magic: The Gathering) Style | 卡牌品牌，内部画风万千 |
| Adventure Illustration | 泛词无落点 |
| Casey Baugh Style | 数字画师小众名 |
| Ashcan School Style | 历史派系，§4 D类倾向不收录 |
| Charles Tunnicliffe Style | 小众野生动物插画家 |
