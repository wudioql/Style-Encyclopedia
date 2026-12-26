# 条目生产流程：从规格到词条

Style Encyclopedia 的 360 条条目按本文流程生产：先写规格（Spec），过校验后物化进 `data/styles.json`，再由 `tools/build.py` 生成站点。日常扩条走路线①（规格直入）；路线②（MegaStyle 候选池切桶筛选）是历史生产链，自 2026-12-26 起脚本已移除，只保留本节概要，需要重跑时从 git 历史恢复。

范围说明：

- 日常查词与发布只需要 `tools/build.py`，不下载任何大数据；
- 规格文件与中间产物放在 `work_data/`（已加入 `.gitignore`，不入仓库）；
- 全部脚本仅用 Python 标准库，可逐个复制运行。

## 路线①：规格直入（当前扩条方式）

1. 按准入标准逐条判定（见下「准入判定」与 `docs/coverage_candidates.md` §4），写全字段规格；
2. `python3 research/materialize_specs.py --dry-run` 预检（逐条校验 + 在副本上跑站点级校验）；
3. 通过后 `python3 research/materialize_specs.py` 写入 `data/styles.json` 并重建 `index.html`；
4. 补搜索用例（`tests/search_cases.json`），跑 `tests/smoke.py` 与浏览器门禁（见 `AGENTS.md` §6）后提交。

规格字段（`materialize_specs.py` 的输入契约，JSON 数组）：

| 字段 | 要求 |
|---|---|
| `action` | `entry` / `modifier` / `tag` / `variant` |
| `id` | kebab-case，全局唯一，发布后不变更 |
| `name_zh` / `name_en` | 中英主流说法（非直译）；`name_en` 禁 "in the style of"、句号、具体色名与主体/场景词 |
| `impression_zh` | 一句中文观感（可写颜色光感，不进复制文本） |
| `texture_phrase_en` | 逗号分隔的技法碎片：材料、笔触、表面、边缘、光影关系 |
| `aliases` | 中文简称/黑话与英文同义变体、拼音整串，宁缺毋滥 |
| `origin` | `MegaStyle 筛选改写` / `常识补全` / `项目补写`，必须与实际来源一致 |
| 归属字段 | 条目：`family`（大类/子类由分类文件派生）；修饰：`group`；标签：`from_family`；变体：`host_id` |

`materialize_specs.py` 失败闭合：逐条校验规格（id 唯一、必填文本、`name_en` 硬规则、查重、归属存在），在副本上应用整批并跑站点级校验（家族证据制、计数对平、池间 id 唯一等，规则见 `tools/build.py` 与 `AGENTS.md` §6），全部通过才写入；任一失败什么都不写。主体/场景词与词数异常只给警告，由人判断。

## 准入判定（写规格前先过）

1. **是画风/技法吗？**（“怎么画”才立条目）完整画面风格配方 → `entry`；只有光影/色调/材质属性 → `modifier`；题材、用途、格式（立绘、主视觉、设定图等）→ `tag`；同一技法轴的近义项 → `variant` 折叠。
2. **和同族已有条目一句话能区分吗？** 把候选 `name_en + texture_phrase_en` 与同族逐条并排读：没有对方没有的新技法词，就按合并/折叠处理。
3. **是主流说法吗？** 中文圈有通行叫法优先（赛璐璐、厚涂、三渲二、浮世绘等）；没有的用「修饰词＋核心词」自拟，并把同义词放进 `aliases`。

合并与折叠细则见 `AGENTS.md` §7：一根技法轴一个条目；折叠/合并须同步 `variant_archive` 与宿主 `variants` 索引；不足证据的家族不新建。

## 路线②：MegaStyle 候选池（历史，已归档）

360 条条目的基底来自 MegaStyle 候选池：下载来源表 → 按归一化风格头切桶 → 经 `data/bucket_map.json` 显式路由（不猜分类）→ 人工/LLM 按桶填写规格 → 物化入闸。原 7 个脚本（download_sources / extract_buckets / analyze_buckets / screen_candidates / classify218 / apply218 / transform_data）已于 2026-12-26 移除（见终审报告 P2-2），需要时从被移除前的 git 历史恢复。来源构成与许可边界见 `docs/provenance.md`。

## 一个完整例子（路线①示意）

新增条目「镜面高光材质」：确认它与同族条目在表面反射轴上可区分后，填写规格 `action=entry`、`id=specular-highlight-rendering`、`name_en="specular highlight rendering"`、`texture_phrase_en` 写镜面反射与表面细节、`origin="项目补写"`、`family` 填目标家族名，经 `materialize_specs.py --dry-run` 预检与物化后入库存。大类/子类字段由构建从分类文件派生，规格里不写。
