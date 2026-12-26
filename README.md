# Style Encyclopedia · 画风百科

按分类钻取画风、看中文印象确认、一键复制英文提示词的检索工具。面向 AI 图片生成的使用场景：找到对的画风，复制其英文风格描述，粘贴到你自己的生成工具里即可。

Style Encyclopedia 的条目以 MegaStyle 的风格与质感候选为基底，经人工筛选、改写与补全形成（每条数据带来源标记，详情页可查）：条目中 110 条源自 MegaStyle 候选筛选改写（许可受限，见下文「许可」）、163 条为常识补全、87 条为项目补写。完整来源逻辑见 [`docs/provenance.md`](docs/provenance.md)。

## 快速开始

- 直接用浏览器打开根目录的 `index.html` 即可使用（单文件、数据内嵌，离线可用）。详情页的参考图默认开启、可关闭、按需加载：优先用公有领域原作（CC0，仓库内 400px 缩略图优先、远程原图兜底），其余条目用 clio-style-preview 渲染图或 Wikimedia Commons 关键词首条（外链），均注明作者与许可，见下文「参考图与许可」。
- 或本地起服务：`python3 -m http.server 8000`，然后访问 `http://localhost:8000/`（想看 gzip 后的真实传输体积：`python3 tools/serve_gzip.py . 8000`）。

## 怎么用

- **搜索**：输入中文名、英文词、别名或已折叠变体名，结果按分类大纲归组显示；按 `/` 快速聚焦搜索，按 `Esc` 清除。
- **按大纲钻取**：左侧大纲树（大类 → 子类 → 家族）随时定位；正文里收起的家族是小磁贴（带前几条预览），点开看紧凑条目行，展开后标题吸顶方便收起。
- **复制**：条目行点「复制」复制英文风格名；展开详情可复制「风格名 + 质感短语」的完整提示。
- **组合提示词**：把任一条目设为基础风格，再到「横向层 · 修饰」里叠加光影、材质、胶片劣化等修饰词，页面底部生成组合串一键复制。
- **题材标签**：游戏立绘、角色设定、主视觉等是题材/用途标签，复制后拼到任意风格提示词之后。

## 分类骨架

四级结构：大类 → 子类 → 家族 → 条目。当前共 **360 条风格条目、43 个家族**，另有 76 项可叠加修饰、74 个题材标签、85 个已折叠变体别名（全文档案 86 条）。

| 大类 | 子类 | 条数 | 家族 |
|---|---|---:|---|
| 虚拟创作 · 2D → 2.5D → 3D | A1 · 2D 虚拟绘画 | 75 | 数字绘画与概念设定、赛璐璐与平涂、美式漫画与图像小说、日系厚涂与绘画感、清透半厚涂与空气感、剧场动画与背景光感、Q版与萌系、黑白漫画与网点、韩漫与条漫、手绘媒材二次元、卡通动画、暗黑与机甲 |
|  | A2 · 2.5D 半写实与三渲二 | 18 | 半写实二次元·角色渲染、三渲二、柔光二次元3D、手绘贴图风格化3D |
|  | A3 · 3D 虚拟与渲染 | 33 | 写实PBR与产品渲染、微缩·雕塑·数字立体物、低多边形·等距·体素、材质特效与生成渲染、风格化3D卡通 |
|  | A4 · 数字原生（像素/故障/复古） | 25 | 复古数字与故障美学、像素艺术 |
| 摄影影像 | 摄影影像 | 59 | 纪实·时尚·光学实验、胶片与颗粒、人像与棚拍光、长曝光与运动、暗房与古典工艺、题材摄影 |
| 传统绘画与手作 | C1 · 东方传统 | 21 | 日本传统·浮世绘与琳派、细密·宗教·民间、中国水墨与工笔 |
|  | C2 · 西方古典与近现代 | 39 | 现代艺术运动、古典油画与学院 |
|  | C3 · 媒材技法 | 38 | 水彩与透明系、素描·速写·钢笔、色粉·彩铅·干媒材、版画与印刷、水粉·丙烯·不透明媒材 |
|  | C4 · 手工实物 | 20 | 纸艺·拼贴·织物、陶瓷·玻璃·雕刻 |
| D 平面装饰与图形 | D1 · 平面装饰与图形传达 | 32 | 装饰艺术与平面构成、海报·矢量·绘本图形 |
| 横向层（不占家族） | 修饰 / 题材标签 | 76 / 74 | 光影色调、材质、复古劣化、构图；游戏立绘、视觉小说、IP 衍生、概念设定、氛围与亚文化等题材 |

说明：

- **虚拟是一条主轴（2D → 2.5D → 3D）**：按媒介出身归类；游戏、角色设定、科幻概念属于题材/用途，作为标签层存在，不冒充画风家族。
- **D 为独立大类**：平面装饰与图形传达（装饰艺术、海报与矢量绘本）。其配方由版式、符号与平面构成定义，与虚拟创作的角色绘制与渲染方式不同。数字原生的像素与故障类已归入 A4（同属数字生成，以像素网格或屏幕媒介定义风格）。交叉条目用标签双路可搜。
- **家族成立规则**：不足 4 条彼此可区分的配方不成家族——降为条目、变体别名或标签，名字仍可搜索到。

## 数据格式

条目只保留检索与复制需要的字段（示例节选自真实条目 `cel-shaded-anime`，`variants` 仅示其一，该条目实际有 9 个变体）：

```json
{
  "id": "cel-shaded-anime",
  "name_zh": "赛璐璐平涂动画",
  "name_en": "cel-shaded anime illustration",
  "impression_zh": "色块像老动画赛璐璐片一样平整均匀，明暗只有干净的两阶，边缘一道细黑线利落勾出。",
  "texture_phrase_en": "clean flat color fills, two-tone cel shading with crisp steps, uniform thin ink outlines, smooth matte cel surface",
  "aliases": ["赛璐璐", "平涂", "动画上色", "cel shading", "二次元平涂"],
  "origin": "常识补全",
  "branch": "A", "branch_label": "虚拟创作 · 2D → 2.5D → 3D",
  "family": "赛璐璐与平涂",
  "sub_id": "A1", "sub_label": "A1 · 2D 虚拟绘画",
  "tags": [],
  "variants": [{"id": "bold-outline-anime", "name_zh": "粗描线日系", "name_en": "bold outline anime style"}]
}
```

- `name_en`：可直接粘贴的英文风格提示词，只写技法与质感，不含具体主体、品牌或作品信息。
- `texture_phrase_en`：质感短语（材料、笔触、光影关系）。
- `impression_zh`：一句中文观感，用于人工确认，不进入复制文本。
- `origin`：来源类别（`MegaStyle 筛选改写` / `常识补全` / `项目补写`），定义见 `docs/provenance.md`。
- `variants`：已折叠变体的名称与英文名，保留可搜索性；变体全文存放在数据文件的 `variant_archive` 中（不进入页面）。
- `visual_zh`：构图 / 色彩 / 光线 / 质感四项短中文短语（条目详情页展示，构建时必填）。

## 构建与维护

```bash
python3 tools/build.py           # 校验 + 同步分类计数 + 生成 index.html
python3 tools/build.py --check   # 只校验，不写文件
```

- `data/taxonomy.json` 是分类结构事实源（大小类、子类、家族名称与顺序、说明文字）；计数由构建脚本生成，不要手改数字。
- `data/styles.json` 是内容事实源（条目、修饰、题材标签、变体档案）。
- `index.html` 是构建产物，**不要手改**——改内容改两个数据文件，改版式改 `tools/template.html`，然后重新运行构建。
- 协作与维护规则见 [`AGENTS.md`](AGENTS.md)。

## 仓库结构

```
docs/provenance.md              数据来源与制作方法说明
docs/production.md              条目生产流程：下载、切桶、筛选、合并与补充（含脚本）
dataset/                        公开数据集（构建产物，experimental 已冻结）：styles / schema / presets / styles-commercial
mcp/server.py                   MCP server（stdio，5 个工具，零依赖；experimental 已冻结，检索规则不再随网页端同步）
research/                       仅留 materialize_specs.py（规格物化入闸，见 research/README.md）
scripts/                        仍在用的图源脚本（fetch_style_images 等）
data/bucket_map.json            桶名到家族的显式路由映射（生产用配置）
index.html                      构建产物（单文件站点，经 .github/workflows/pages.yml 以 Actions 发布到 GitHub Pages）
data/taxonomy.json              分类骨架：大类 / 子类 / 家族 / 说明（计数由构建生成）
data/styles.json                内容：条目、修饰、题材标签、变体档案
tools/build.py                  校验、计数同步与页面生成（仅 Python 标准库）
tools/template.html             页面模板（数据经占位符注入）
tools/serve_gzip.py             本地预览服务器（按需 gzip，用来复现线上传输体积）
tests/bench_zero_result.py      检索度量：332 条零结果率与检索耗时（tests/ref/zero_result_queries.json）
docs/reports/                   过程记录：原始方案、复审与实施报告（md 与自包含 html 并存）+ 配图联系表
scripts/fetch_style_images.py   参考图抓取：按 data/image_queries.json 取公有领域原作并压成 400px WebP
data/image_queries.json         参考图查询规格：关键词 + 必须命中的证据 / 手挑馆藏号 / 留空理由
data/gallery_map.json           每条条目的参考图声明（原作 / clio 渲染 / Commons 关键词首条）
img/<id>.webp                   公有领域原作的仓库兜底缩略图（94 张，共 1.1 MB，平均 12 KB）
img/manifest.json               逐张来源记录：接口、来源页、馆藏号、作者、年代、材质、许可
.agents/skills/neat-freak/      文档与记忆同步 skill（会话收尾时使用）
AGENTS.md                       维护规则与硬边界
LICENSE + LICENSE-DATA          代码 MIT / 数据 CC BY 4.0
```

## 扩充条目（生产链，可选）

当前扩条走规格直入：按准入标准写规格 → `research/materialize_specs.py` 校验物化入闸（见 [`docs/production.md`](docs/production.md) 路线①）。MegaStyle 候选池路线是历史生产链（脚本已移除，仅留概要）。日常查词与发布不需要运行这些脚本。

## 发布到 GitHub Pages

部署由 `.github/workflows/pages.yml`（Actions）完成：推送到 `main` 后重新生成 `index.html`，只把 `index.html + img/ + LICENSE + LICENSE-DATA` 打成站点 artifact 发布（不发布仓库根目录）。一次性前置条件：仓库 `Settings → Pages → Build and deployment → Source` 选择 **GitHub Actions**。

本地等价模拟（在临时目录组装同样的发布内容，再起服务预览）：

```bash
python3 tools/build.py
mkdir -p _site && cp index.html _site/ && cp -r img _site/ && cp LICENSE LICENSE-DATA _site/ && touch _site/.nojekyll
python3 -m http.server 8000 --directory _site
```

## 参考图与许可

详情页的参考图默认开启、可关闭，全部 `loading="lazy"`：详情页是折叠的，打开首页不会请求任何图片，打开某条详情才拉那一张。171/360 条有图，分三类，均由 `data/gallery_map.json` 逐条声明，`python3 tools/build.py --check` 会校验来源域名、许可、来源页与本地文件：

- **公有领域原作**（94 条，`kind=original`，页面标「原作」）：Cleveland Museum of Art Open Access 与 Art Institute of Chicago 的公有领域馆藏，脚本 `scripts/fetch_style_images.py`，查询规格 `data/image_queries.json`。**仓库优先**（`img/<id>.webp`，宽 400 的 WebP，平均 12 KB）→ 本地缺失才用远程原图 → 都失败就整块移除。接口、来源页、馆藏号、作者、年代、材质、许可逐张记在 `img/manifest.json`。这是唯一复制进仓库的图片；理由是这些作品已在公有领域、馆方以 CC0 释放数字化影像，而外链会失效，一份要能用几年的离线站点必须有兜底。
- **clio-style-preview 图库**（73 条，`同风格`/`近似参考`）：固定测试主体的渲染，仅外链。样图未声明许可，页面标注「图片许可未声明」。映射由 `scripts/build_clio_gallery_map.py` 生成。
- **Wikimedia Commons 关键词首条**（4 条，`关键词首条`）：`scripts/gallery_commons.py` 只取关键词搜索的第一条；逐张目视核对，与技法不符的整条去掉、不换用后面的结果（理由记入 `rejected_commons`）。只接受 CC0、公有领域、CC BY、CC BY-SA。

图片是逐张目视核对后才留下的：`require` 关键词过滤能让「剪纸」返回「毛毡片」、「木刻」返回「木匣」，所以每条都要人看一眼。核对后确认公共领域库里没有合适原作的 12 条直接留空（理由记入 `data/image_queries.json` 的 `dropped`），不换用第二候选。许可细节见 [`docs/provenance.md`](docs/provenance.md)。

## 许可

许可证按内容拆分：代码（`tools/`、`tests/`、`scripts/`、`research/`、`.github/`）适用 MIT（见根目录 `LICENSE`）；数据内容（条目、修饰、题材标签、变体档案与仓库缩略图）适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（见 `LICENSE-DATA`）。

原创编辑内容（非 MegaStyle 来源的条目、结构与文档）按 CC BY 4.0：可以复制、改编与商用，但必须给出适当署名、附上许可证链接、并指明是否做过修改。

**例外：MegaStyle 来源记录不适用上述商用许可。** 来源标记为 `MegaStyle 筛选改写` 的记录共 **125 项**（条目 110 条、修饰 7 项、变体档案 8 条），源自 MegaStyle 数据集。MegaStyle 官方许可条款（[LICENSE.txt](https://github.com/Tencent/MegaStyle/blob/main/LICENSE.txt)）规定：仅限研究与教育用途，不得用于任何商业或生产用途。因此这 125 项仅可在研究与教育用途下使用；任何商业或生产用途须先去除这些记录。项目当前决定为暂不商用，这 125 项仅用于研究与教育。清单与理由见 `docs/provenance.md` 第 1 节「许可受限范围」。

**怎么用才算合规**：详情页里 125 项受限记录都带红色「许可受限」标记；数据层以 `origin` 字段为准——`origin` 不为 `MegaStyle 筛选改写` 的记录即为可商用子集（250 条风格 + 69 项修饰），自行按该字段过滤即可，不再另出导出文件：

```python
import json
d = json.load(open("data/styles.json"))
ok = [x for x in d["entries"] if x["origin"] != "MegaStyle 筛选改写"]
```

复用时请注明：`Style Encyclopedia · 画风百科（CC BY 4.0；MegaStyle 来源记录受限）`，许可细节见 `docs/provenance.md`。涉及 MegaStyle 的内容还请引用：Gao, J. et al. *MegaStyle: Constructing Diverse and Scalable Style Dataset via Consistent Text-to-Image Style Mapping.* arXiv:2604.08364。
