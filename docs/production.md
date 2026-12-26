# 条目生产流程：从候选池到词条

Style Encyclopedia 的 360 条条目按本文流程生产：MegaStyle 候选池 → 切桶 → 显式路由 → 筛选成规格（Spec）→ 校验物化 → 合并构建。后续扩条、补缺、替换条目都走同一条链，不直接手改最终数据文件里的条目正文。

> 注（2026-12-26）：本文是 MegaStyle 候选池路线（路线②）的流程说明。项目补写直入（路线①）按 `docs/coverage_candidates.md` §4 的准入六问执行，见 `AGENTS.md` §10。

范围说明：

- 日常查词与发布只需要 `tools/build.py`，不下载任何大数据；
- 生产脚本是可选研究层，工作目录 `work_data/`（已加入 `.gitignore`，原始大文件与中间产物不入仓库）；
- 全部脚本仅用 Python 标准库，可逐个复制运行；每一步的输入、输出、失败方式见下文。

## 总流程

```
research/download_sources.py   MegaStyle 数据集公开文件（metadata.csv / style_indices.pkl）
  → work_data/raw/ + source_manifest.json（字节数 + SHA-256）
research/extract_buckets.py    按归一化风格头切桶，统计 facet 分布
  → work_data/buckets.json
research/analyze_buckets.py    经 data/bucket_map.json 显式路由（不猜分类）
  → work_data/digest.md / unrouted.json / dropped.json
research/screen_candidates.py  路由桶 → 候选规格模板（文本留空待填）
  → work_data/candidate_specs.json
人工/LLM 按准入三问填写规格（见第 4 节）
research/materialize_specs.py  全量校验 → 物化进 data/styles.json → 重新构建站点
  → data/styles.json + index.html（失败则什么都不写）
```

一键命令（在仓库根目录）：

```bash
python3 research/download_sources.py
python3 research/extract_buckets.py
python3 research/analyze_buckets.py
python3 research/screen_candidates.py
# 填写 work_data/candidate_specs.json 的文本字段
python3 research/materialize_specs.py --dry-run   # 先预检
python3 research/materialize_specs.py             # 通过后写入并重建
```

## 第 1 步：下载来源文件

`research/download_sources.py` 通过 Hugging Face 数据集公开 API（`tencent/MegaStyle-1.4M`，引用见 `docs/provenance.md`）获取文件列表，只下载切桶所需的两个表文件：

| 文件 | 内容 | 量级 |
|---|---|---|
| `metadata.csv` | 结构化风格描述表：风格头 + 配色/光线/图案/表面/媒材/笔触/边缘等 facet 列 | 约 170 MB |
| `style_indices.pkl` | 风格句 → 图像行索引的字典（键为 "In the style of …" 句式） | 约 280 MB |

行为约定：本地已有同尺寸文件直接复用；下载时流式写入并计算 SHA-256；结果写入 `work_data/source_manifest.json`（路径/字节/URL/哈希）。`--force` 强制重下载。图像数据本身不需要、也不下载。

安全约定：`style_indices.pkl` 是 pickle 文件，解析时脚本使用白名单解包器（仅允许基础容器类型），拒绝任意类实例化。换数据源时沿用该约束，不要直接 `pickle.load`。

## 第 2 步：切桶（提取）

`research/extract_buckets.py` 把来源文件按**归一化风格头**聚合为“桶”：

- 归一化：小写、连字符/下划线/斜杠转空格、去标点、合并空白（`3d-cartoon rendering` 与 `3d cartoon rendering` 是同一个桶）；
- CSV 路径：优先按表头名定位 facet 列（`medium / brushwork / surface|texture / pattern / edge|outline / color / light`），无表头时回退到历史列位；
- PKL 路径：解析 "In the style of <头>, <配色>, <光线>, <媒材>, <肌理>, <笔触>" 句式取头与 facet；
- 只统计总出现次数 ≥ `--min-count`（默认 10）的桶；每桶保留各 facet 的高频值与至多 5 条示例组合。

输出 `work_data/buckets.json` 形如：

```json
{
  "cel shaded animation": {
    "count": 12841,
    "top_medium": ["digital painting"],
    "top_brushwork": ["smooth blending"],
    "top_surface": ["flat matte"],
    "top_pattern": [],
    "top_edge_outline": ["clean outlines"],
    "examples": [{"texture_parts": "medium: digital painting ; ...", "optional_light": "...", "optional_color": "..."}]
  }
}
```

桶只是候选池的切分单位：计数高只代表候选值得看，不代表自动成条（见第 4 节三问）。

## 第 3 步：路由与分析（显式映射，不猜分类）

`research/analyze_buckets.py` 依据 `data/bucket_map.json` 路由，格式为：

```json
{
  "schema_version": 1,
  "description": "归一化桶名 -> [大类, 家族]；未列出的桶进入 unrouted（节选）",
  "buckets": { "cel shaded animation": ["A", "风格化3D卡通"] },
  "dropped": { "some subject-specific bucket": "纯题材桶，无可迁移技法" }
}
```

规则：

- 映射内 → 进入对应家族的 digest；已声明抛弃（必须有非空理由）→ `dropped.json`；其余 → `unrouted.json` 待人工判断，绝不按关键词猜家族；
- 映射目标必须存在于 `data/taxonomy.json`，写错直接报错；
- 同一桶可提纯出多条不同技法轴的条目、归入不同家族（现有映射中如 `3d cartoon rendering`、`digital painting` 等少数桶），因此映射只是**建议归属**：筛选规格里确认的家族为准，多个家族都可从同一桶取材；
- 新增映射属于分类决策，须人工确认后写入 `bucket_map.json` 并入仓库；抛弃一个桶也要写明理由，留痕可复核。

输出：`digest.md`（按大类/家族分组的桶清单与 facet 摘要）、`unrouted.json`、`dropped.json`。

## 第 4 步：筛选成规格（挑选与补充的决策点）

`research/screen_candidates.py` 把已路由桶转成候选规格模板（`work_data/candidate_specs.json`）：预填桶名、次数、facet 摘要、建议大类/家族/子类、`origin=MegaStyle 筛选改写`，并自动计算两个提示——与现有条目的词元重叠（近重复风险）、桶名或 facet 中的主体/场景词。文本字段留空，由人或受控的 LLM 逐桶填写。

填写前先过**准入三问**，不满足就不写条目：

1. **是画风/技法吗？**（“怎么画”才立条目）
   - 完整画面风格配方 → `action: entry`；
   - 只有光影/色调/材质属性 → `action: modifier`（进横向层）；
   - 题材、用途、格式（立绘、主视觉、设定图等）→ `action: tag`；
   - 与已有条目同一技法轴的近义项 → `action: variant` 折叠（见第 6 节），不新开条目。
2. **和同族已有条目一句话能区分吗？** 把候选 `name_en + texture_phrase_en` 与同族逐条并排读：没有对方没有的新技法词，就按合并/折叠处理，不要改个词再立一条。
3. **是主流说法吗？** 中文圈有通行叫法优先（赛璐璐、厚涂、三渲二、浮世绘等）；没有的用「修饰词＋核心词」自拟，并把同义词放进 `aliases`。

**补充（候选池覆盖不到时的路径）**：家族缺口用手写规格补齐——`screen_candidates.py --supplement-family "家族名"` 会追加一张空白规格，`origin` 填 `常识补全`（依据通行知识）或 `项目补写`（项目内直接撰写并在 `tags` 标 `补写`），其余字段与校验规则相同。补条同样要过三问，尤其第 2 问：补的是缺失配方，不是给已有条目凑同义变体。

规格字段（物化脚本的输入契约）：

| 字段 | 要求 |
|---|---|
| `action` | `entry` / `modifier` / `tag` / `variant` |
| `id` | kebab-case，全局唯一，发布后不变更 |
| `name_zh` / `name_en` | 中英主流说法（非直译）；`name_en` 禁 "in the style of"、句号、具体色名与主体/场景词 |
| `impression_zh` | 一句中文观感（可写颜色光感，不进复制文本） |
| `texture_phrase_en` | 逗号分隔的技法碎片：材料、笔触、表面、边缘、光影关系 |
| `aliases` | 中文简称/黑话与英文同义变体，宁缺毋滥 |
| `origin` | `MegaStyle 筛选改写` / `常识补全` / `项目补写`，必须与实际来源一致 |
| 归属字段 | 条目：`branch/family/sub_id`（须在分类文件中存在）；修饰：`group`；标签：`from_family`；变体：`host_id` |

## 第 5 步：校验与物化（合并进数据集）

`research/materialize_specs.py` 失败闭合执行：

1. **逐条校验规格**：id 格式与全局唯一、必填文本、`name_en` 硬规则（无 "in the style of"、无句号结尾、无具体色名）、与现有条目的中文名/英文名查重、归属存在于分类文件、修饰分组合法、变体宿主存在。主体/场景词与词数异常只给警告，由人判断。
2. **在副本上应用批次**，再跑一遍站点级校验（家族 ≥4 条、计数对平、池间 id 唯一等，规则见 `AGENTS.md` §6）。
3. 全部通过才写入 `data/styles.json` 并重新构建 `index.html`；任一失败则什么都不写。用 `--dry-run` 先预检。
4. 物化后由构建脚本同步 `data/taxonomy.json` 计数；数据与产物一起提交。

## 第 6 步：合并、折叠与挑选细则

- **一根技法轴 = 一个条目**：明暗阶数、饱和度、描边粗细这类程度差异默认收敛为一条；只有在两根不同技法轴上都有实质差异时才拆条。
- **合并**（同义项）：保留宿主条目（`id` 不变，`name_en` 取更通行规范的形态）；被并项的全部名称进宿主 `aliases`，其英文名进 `variants` 索引，独有观察并入宿主印象或质感短语；全文移入 `variant_archive`，搜索旧名仍能命中宿主。
- **变体折叠**（`action: variant`）：与合并同理，但语义是“同一配方下的程度/实现变体”，宿主不变，不新增条目。不要把变体当条目凑家族数。
- **跨家族不自动合并**：分属不同家族多半检索场景不同，近邻允许共存；确需移动或合并，先由人确认新旧家族归属再改规格。
- **从一桶提纯多条**：一个桶的 facet 分布若在两根技法轴上都集中（如媒材轴与表面轴），可拆成多条规格分别立条、分属不同家族；反之，桶内 facet 高度分散、无可辨识主轴的，不立条（在 `bucket_map.json` 的 `dropped` 记录理由）。
- **家族补足顺序**：优先从已有路由桶中提纯缺口配方的条目；桶内无合适配方时走手写补充规格；仍不足 4 条独立配方的家族不新建——先修分类文件，按 `AGENTS.md` §7 的家族成立规则合并或降级，禁止靠同义变体凑数。

## 一个完整例子（示意）

桶 `minimalist 3d render` 在 `data/bucket_map.json` 中路由到 A · 写实PBR与产品渲染。人工读其 facet 摘要后判定：可独立成条的是“高光镜面表面”这一技法轴，于是填写规格 `action=entry`、`name_en="specular highlight rendering"`、`texture_phrase_en` 写镜面反射与表面细节、`origin="MegaStyle 筛选改写"`、`bucket="minimalist 3d render"`，经物化校验后入库存为「镜面高光材质」。同桶若还有别的技法轴成立，可另开规格分属其它家族——桶是素材池，不是条目模板。

## 脚本一览

| 脚本 | 职责 | 主要输入 → 输出 |
|---|---|---|
| `research/download_sources.py` | 下载两个来源大文件并留哈希清单 | 数据集公开 API → `work_data/raw/`、`source_manifest.json` |
| `research/extract_buckets.py` | 按风格头切桶、统计 facet | `metadata.csv` / `style_indices.pkl` → `buckets.json` |
| `research/analyze_buckets.py` | 显式映射路由 + 渲染 digest | `buckets.json` + `data/bucket_map.json` → `digest.md` 等 |
| `research/screen_candidates.py` | 桶 → 候选规格模板（含补充规格） | 路由结果 → `candidate_specs.json` |
| `research/materialize_specs.py` | 校验并物化规格进数据集 | `candidate_specs.json` → `data/styles.json` + 站点重建 |

`data/bucket_map.json` 是入仓库的配置（路由与抛弃留痕）；`work_data/` 下全部是可再生中间产物，不入库。
