# Style Encyclopedia · 画风百科

按分类钻取画风、看中文印象确认、一键复制英文提示词的检索工具。面向 AI 图片生成的使用场景：找到对的画风，复制其英文风格描述，粘贴到你自己的生成工具里即可。

Style Encyclopedia 的条目以 MegaStyle 的风格与质感候选为基底，经人工筛选、改写与补全形成（每条数据带来源标记，详情页可查）：条目中 110 条源自 MegaStyle 候选筛选改写（许可受限，见下文「许可」）、142 条为常识补全、62 条为项目补写。完整来源逻辑见 [`docs/provenance.md`](docs/provenance.md)。

## 快速开始

- 直接用浏览器打开根目录的 `index.html` 即可使用（单文件、数据内嵌，离线可用）。详情页的参考图是可选外链（来自 clio-style-preview 图库，或 Wikimedia Commons 的关键词首条并逐张核对，均注明作者与许可，默认开启，可在页面关闭；断网时自动隐藏），见下文「参考图与许可」。
- 或本地起服务：`python3 -m http.server 8000`，然后访问 `http://localhost:8000/`。

## 怎么用

- **搜索**：输入中文名、英文词、别名或已折叠变体名，结果按分类大纲归组显示；按 `/` 快速聚焦搜索，按 `Esc` 清除。
- **按大纲钻取**：左侧大纲树（大类 → 子类 → 家族）随时定位；正文里收起的家族是小磁贴（带前几条预览），点开看紧凑条目行，展开后标题吸顶方便收起。
- **复制**：条目行点「复制」复制英文风格名；展开详情可复制「风格名 + 质感短语」的完整提示。
- **组合提示词**：把任一条目设为基础风格，再到「横向层 · 修饰」里叠加光影、材质、胶片劣化等修饰词，页面底部生成组合串一键复制。
- **题材标签**：游戏立绘、角色设定、主视觉等是题材/用途标签，复制后拼到任意风格提示词之后。

## 分类骨架

四级结构：大类 → 子类 → 家族 → 条目。当前共 **327 条风格条目、43 个家族**，另有 67 项可叠加修饰、73 个题材标签、76 个已折叠变体别名（全文档案 77 条）。

| 大类 | 子类 | 条数 | 家族 |
|---|---|---:|---|
| 虚拟创作 · 2D → 2.5D → 3D | A1 · 2D 虚拟绘画 | 84 | 数字绘画与概念设定、赛璐璐与平涂、美式漫画与图像小说、日系厚涂与绘画感、清透半厚涂与空气感、剧场动画与背景光感、Q版与萌系、黑白漫画与网点、韩漫与条漫、手绘媒材二次元、卡通动画、暗黑与机甲 |
|  | A2 · 2.5D 半写实与三渲二 | 21 | 半写实二次元·角色渲染、三渲二、柔光二次元3D、手绘贴图风格化3D |
|  | A3 · 3D 虚拟与渲染 | 32 | 写实PBR与产品渲染、微缩·雕塑·数字立体物、低多边形·等距·体素、材质特效与生成渲染、风格化3D卡通 |
|  | A4 · 数字原生（像素/故障/复古） | 19 | 复古数字与故障美学、像素艺术 |
| 摄影影像 | 摄影影像 | 49 | 纪实·时尚·光学实验、胶片与颗粒、人像与棚拍光、长曝光与运动、暗房与古典工艺、题材摄影 |
| 传统绘画与手作 | C1 · 东方传统 | 19 | 日本传统·浮世绘与琳派、细密·宗教·民间、中国水墨与工笔 |
|  | C2 · 西方古典与近现代 | 27 | 现代艺术运动、古典油画与学院 |
|  | C3 · 媒材技法 | 36 | 水彩与透明系、素描·速写·钢笔、色粉·彩铅·干媒材、版画与印刷、水粉·丙烯·不透明媒材 |
|  | C4 · 手工实物 | 19 | 纸艺·拼贴·织物、陶瓷·玻璃·雕刻 |
| D 平面装饰与图形 | D1 · 平面装饰与图形传达 | 21 | 装饰艺术与平面构成、海报·矢量·绘本图形 |
| 横向层（不占家族） | 修饰 / 题材标签 | 67 / 73 | 光影色调、材质、复古劣化；游戏立绘、视觉小说、IP 衍生、概念设定、氛围与亚文化等题材 |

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
python3 build/build.py           # 校验 + 同步分类计数 + 生成 index.html
python3 build/build.py --check   # 只校验，不写文件
```

- `data/taxonomy.json` 是分类结构事实源（大小类、子类、家族名称与顺序、说明文字）；计数由构建脚本生成，不要手改数字。
- `data/styles.json` 是内容事实源（条目、修饰、题材标签、变体档案）。
- `index.html` 是构建产物，**不要手改**——改内容改两个数据文件，改版式改 `build/template.html`，然后重新运行构建。
- 协作与维护规则见 [`AGENTS.md`](AGENTS.md)。

## 仓库结构

```
docs/provenance.md              数据来源与制作方法说明
docs/production.md              条目生产流程：下载、切桶、筛选、合并与补充（含脚本）
scripts/                        生产链脚本（可选研究层，见 docs/production.md）
data/bucket_map.json            桶名到家族的显式路由映射（生产用配置）
index.html                      构建产物（单文件站点，GitHub Pages 可直接发布根目录）
data/taxonomy.json              分类骨架：大类 / 子类 / 家族 / 说明（计数由构建生成）
data/styles.json                内容：条目、修饰、题材标签、变体档案
build/build.py                  校验、计数同步与页面生成（仅 Python 标准库）
build/template.html             页面模板（数据经占位符注入）
.agents/skills/neat-freak/      文档与记忆同步 skill（会话收尾时使用）
AGENTS.md                       维护规则与硬边界
LICENSE                         CC BY 4.0 许可证
```

## 扩充条目（生产链，可选）

条目从 MegaStyle 候选池筛选改写而来，完整流程（下载来源文件 → 切桶 → 显式路由 → 筛选规格 → 校验物化）与脚本用法见 [`docs/production.md`](docs/production.md)。日常查词与发布不需要运行这些脚本。

## 发布到 GitHub Pages

将仓库推送到 GitHub 后，在仓库 `Settings → Pages` 选择从默认分支根目录部署即可，站点入口为 `index.html`，无构建步骤。

## 许可

本作品以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布（见 `LICENSE`），适用于本项目原创编辑内容（非 MegaStyle 来源的条目、结构、代码与文档）：可以复制、改编与商用，但必须给出适当署名、附上许可证链接、并指明是否做过修改。

**例外：MegaStyle 来源记录不适用上述商用许可。** 来源标记为 `MegaStyle 筛选改写` 的记录共 **125 项**（条目 110 条、修饰 7 项、变体档案 8 条），源自 MegaStyle 数据集。MegaStyle 官方许可条款（[LICENSE.txt](https://github.com/Tencent/MegaStyle/blob/main/LICENSE.txt)）规定：仅限研究与教育用途，不得用于任何商业或生产用途。因此这 125 项仅可在研究与教育用途下使用；任何商业或生产用途须先去除这些记录。项目当前决定为暂不商用，这 125 项仅用于研究与教育。清单与理由见 `docs/provenance.md` 第 1 节「许可受限范围」。

复用时请注明：`Style Encyclopedia · 画风百科（CC BY 4.0；MegaStyle 来源记录受限）`，许可细节见 `docs/provenance.md`。涉及 MegaStyle 的内容还请引用：Gao, J. et al. *MegaStyle: Constructing Diverse and Scalable Style Dataset via Consistent Text-to-Image Style Mapping.* arXiv:2604.08364。
