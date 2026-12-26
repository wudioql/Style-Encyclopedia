# AGENTS.md — Style Encyclopedia 项目代理指引

> 开始任何工作前，先读本文件、`README.md` 与 `data/taxonomy.json`。本文件是维护规则手册：数据怎么改、结构怎么动、什么不能碰。

## 1. 项目简介与核心目标

「画风百科」（Style Encyclopedia）是按分类钻取、快速定位画风并复制英文提示词去 AI 生成工具的检索站。素材基底来自 MegaStyle 候选，经筛选改写并辅以常识补全与项目补写（来源类别见 `docs/provenance.md`，`origin` 必须如实填写）。

- 产出：`data/styles.json`（内容）+ `data/taxonomy.json`（分类）→ 单文件 `index.html`（数据内嵌；参考图三类来源见 `data/gallery_map.json`，其中公有领域原作另有仓库缩略图兜底）。
- 使用闭环：按大纲或搜索定位 → 看中文印象确认 → 复制英文风格名（或风格名 + 质感短语）→ 在用户自己的生成工具中使用。本站不生成图片，不替用户拼装题材内容。
- 核心目标是**可定位、可确认、可复制、选择不过载**，而不是凑满数量或做复杂检索算法。
- 虚拟创作（2D → 2.5D → 3D）是关注重点，精选深度可以更深；其余大类（摄影、传统、平面装饰）同样完整保留，不得因关注度差异删除或降格。

## 2. 技术栈与关键依赖

- 页面：原生 HTML / CSS / JavaScript，全部内联在构建产物中；无前端框架、无 CDN、无后端。
- 构建：Python 3 标准库脚本（`tools/build.py`），无第三方依赖、无包管理文件；CI 见 `.github/workflows/ci.yml`（构建校验 + 冒烟测试）。
- Node.js 仅用于可选的产物 JS 语法检查（见 §6）；没有 Node 时可跳过并说明。

## 3. 项目结构

```
index.html                  构建产物（生成，勿手改，改完重跑构建）
data/taxonomy.json          分类结构事实源：大类/子类/家族名称与顺序；不存计数（只在构建 payload 中）
data/styles.json            内容事实源：entries / modifiers / content_tags / variant_archive
tools/build.py              校验 + 标签/计数派生 + 页面生成
tools/template.html         页面模板与样式（仅版式与交互，不硬编码条目数据）
tools/serve_gzip.py         本地预览服务器（按需 gzip，用来复现线上传输体积）
tests/smoke.py              冒烟测试：构建校验、产物同步、许可范围、参考图本地副本、内联 JS 语法
tests/audit_data.py         数据审计（报告）；tests/coverage_probe.py 覆盖率探针（报告）；tests/independent_coverage.py 广度检查
tests/browser_{ui,search,p2}.py  浏览器检查：界面、搜索与详情、参考图/收藏/深链/断网降级（需先起本地服务）
tests/browser_search_cases.py    搜索基准（tests/search_cases.json，门槛 90%）
tests/bench_zero_result.py       332 条零结果率 + 首条相关率门禁与检索耗时（tests/ref/）
tests/lighthouse_gate.py    Lighthouse 门槛（需 CHROME_PATH）
docs/ROADMAP.md             路线图、状态、决策日志与验证命令（长期计划的唯一位置）
docs/provenance.md          数据来源说明：构成、方法、边界与引用
docs/production.md          条目生产全流程：下载/切桶/路由/筛选/物化/合并补充
docs/reports/               过程记录：原始方案、复审与实施报告（早期报告 md/html 并存，后续为 md）+ 配图联系表
research/                   仅留 materialize_specs.py（规格物化入闸）；原候选池生产链脚本已移除，见 docs/production.md 路线②
scripts/                    仍在用的图源脚本（fetch_style_images 等，仅标准库）
data/bucket_map.json        桶名显式路由映射（生产用配置，入仓库）
.agents/skills/neat-freak/  会话收尾的文档/记忆同步 skill
README.md / AGENTS.md       面向人的说明 / 面向代理的维护规则；LICENSE（代码 MIT）+ LICENSE-DATA（数据 CC BY 4.0）+ .gitignore
```

数据流：改 `data/*.json` → `tools/build.py` → 校验通过后生成 `index.html`（计数与条目标签只在 payload 中派生，不回写源文件）。

## 4. 常用命令（在仓库根目录执行）

```bash
# 完整构建（校验 + 派生计数/标签 + 生成页面）
python3 tools/build.py

# 只校验不写文件
python3 tools/build.py --check

# 本地预览
python3 -m http.server 8000
python3 tools/serve_gzip.py . 8000      # 同上，但按需 gzip（复现线上传输体积）

# 检索度量（需先起本地服务；SE_URL 指向页面）
SE_URL=http://127.0.0.1:8000/index.html python3 tests/bench_zero_result.py

# 条目扩充：写好规格后物化入闸（可选研究层，工作在 work_data/，见 docs/production.md）
python3 research/materialize_specs.py --dry-run
python3 research/materialize_specs.py
```

## 5. 数据模型

`data/styles.json` 四个池：

| 池 | 含义 | 页面呈现 |
|---|---|---|
| `entries` | 风格条目（当前 360） | 大纲树钻取的主体，复制风格名 / 完整提示 |
| `modifiers` | 可叠加修饰（光影、材质、复古劣化、构图，当前 80） | 横向层，与任一条目组合成提示词 |
| `content_tags` | 题材/用途标签（当前 74） | 横向层，拼在风格之后表题材 |
| `variant_archive` | 已折叠变体与被合并条目的全文档案（当前 86，`disposition` 取值 `variant` / `merged` / `tag_alias`） | 不渲染进页面；条目上只保留变体名称索引供搜索 |

条目字段：`id`（kebab-case，发布后永不变更）、`name_zh`、`name_en`、`impression_zh`、`texture_phrase_en`、`origin`（`MegaStyle 筛选改写` / `常识补全` / `项目补写`，定义见 `docs/provenance.md`）、`aliases`、`branch` / `family` / `sub_id`（`branch_label`/`sub_label` 不存，由构建从 taxonomy 派生）、`tags`、`variants`（元素为 `{id, name_zh, name_en}`）。

修饰与标签字段相同，另有 `group`（修饰分组）或 `from_family`（旧家族来源，须为现行家族名或留空；题材标签的 `group` 为 6 个题材域之一，用于侧栏分组）。

条目可选 `visual_zh`（构图/色彩/光线/质感，四项短中文短语，360 条全有，构建校验必填）。

`variant_archive.disposition`：`variant`/`merged` 的 `host_id` 必须是现存条目；`tag_alias` 的 `host_id` 指向题材标签（原为标签、现转为别名）。构建校验取值与宿主。

题材标签 `name_en` 的规则：用途或题材名词短语（可带轻微质感限定词），不得写成完整画风定义（如不写 `... style rendering`）。

## 6. 质量门禁

每次交付前必须运行并通过：

1. `python3 tools/build.py --check` —— 字段完整、三池与档案 id 全局唯一、家族存在于分类文件、家族证据制（≥3 条可区分配方，恰好 3 条须在 `FAMILY_EXEMPTIONS` 登记）、子类计数与大类总数对平。
2. `python3 tools/build.py` —— 重新生成 `index.html` （taxonomy 计数与条目标签只在 payload 中派生，不回写源文件）；检查输出条数与预期一致。
3. `python3 tests/smoke.py` —— 冒烟测试（MegaStyle 来源 125 项与许可范围声明在位、产物与数据同步、参考图本地副本）。
4. `SE_URL=http://127.0.0.1:8010/index.html python3 tests/bench_zero_result.py` —— 零结果率（≤15%）+ 首条相关率门禁（Top1 ≥85% / Top3 ≥95%），需先起本地服务（`python3 -m http.server 8010`）。
5. `tests/browser_ui.py` / `tests/browser_search.py` / `tests/browser_search_cases.py` / `tests/browser_p2.py`（同上 `SE_URL`）—— 浏览器套件，搜索基准通过率 ≥90%。
6. （可选）产物 JS 语法检查：把 `index.html` 里的 `<script>` 落盘为临时 `.js` 再 `node --check`；不要用进程替换。

内容验收标准（不需要生图实测，按内容与逻辑判断）：

- 归类合理：条目配方与所在家族一致，跨界条目用 `tags` 交叉标注而不是硬塞；
- 无重复冒充：同池不出现同名或同配方近义条目（近义变体应折叠进 `variants`）；
- 名实相符：家族名覆盖其全部条目（如以角色技法为主的家族应命名体现这一点）；
- 分层干净：修饰是可叠加的属性不是完整画风；标签是题材/用途不是画风；完整画风不得降级为标签；
- 提示词干净：`name_en` 与 `texture_phrase_en` 不含具体主体、品牌、作品名与人物名。

## 7. 分类与内容硬边界

- **分类结构以 `data/taxonomy.json` 为唯一事实源**：大类、子类、家族的名称与顺序只在这里定义；条目上的 `branch` / `family` / `sub_id` 必须与之逐字一致（构建会校验）。分类文件不存计数（只在构建 payload 中计算）；条目不存 `branch_label`/`sub_label`，存了会校验报错。
- **四级结构**：大类 → 子类 → 家族 → 条目。虚拟主轴为 A1 二维、A2 二点五维、A3 三维、A4 数字原生（像素/故障/复古）；其余大类按媒介出身分工（摄影=相机、传统=物理媒材、D 平面装饰=图形传达与版式约束）。
- **家族成立规则（证据制，2026-12-26 修订）**：家族须有至少 3 条彼此可区分的配方；恰好 3 条须在 `tools/build.py` 的 `FAMILY_EXEMPTIONS` 登记证据理由，少于 3 条不成家族。处理顺序不变：补足真正的独立配方 → 并入相邻家族做条目（打标签区分）→ 折叠为变体（进宿主条目 `variants`，全文进 `variant_archive`）。禁止为凑条数保留碎片条目。
- **合并与删除**：条目合并/删除必须有用户明确确认。合并保留原 `id` 与名称索引（搜索仍可命中）；删除须把全文移入 `variant_archive` 并注明 `disposition`，不得静默丢弃文本。禁止仅因“感觉重复”直接删条目。
- **分类归属（用户确认 2026-12-25）**：数字原生（像素/故障/复古）归 A 支 A4 子类；D 为独立的平面装饰与图形大类，页面不提供并入开关。再调整归属属于结构变更，须用户确认，并同步条目的 `branch`/`sub_id`/`family`、`taxonomy.json` 结构、README 分类表。
- **横向层不占家族**：修饰与题材标签不设家族、不可晋升大类；确属完整画风的修饰/标签须经确认后升格为条目并移池。
- **写作标准**：
  - `name_en` 是可直接粘贴的英文风格短语，只写技法、质感、光影关系；不含具体对象、场景主体、品牌、作品与人名，不含具体色名（“高饱和/低对比”这类关系词可以）；
  - `texture_phrase_en` 补充材料、笔触、表面质感；
  - `impression_zh` 一句中文观感（可写颜色光感，不进复制文本）；
  - 品牌/作品名只进 `aliases` 作检索入口，不进 `name_en`；
  - 新增条目在 `tags` 标 `补写`；`origin` 必须与实际来源一致——源自候选池筛选才填 `MegaStyle 筛选改写`，不得把常识补全冒充为数据集结果（定义见 `docs/provenance.md` §1）。
- **搜索友好**：新增或改名条目时同步维护 `aliases`（中英文常用同义说法）；变体折叠后宿主条目的 `variants` 必须包含变体中文名，确保原关键词仍能搜到。

## 8. 代码与模板规范

- 构建脚本仅用 Python 标准库，路径一律相对仓库根（`Path(__file__).resolve().parent.parent`）。
- 页面模板只负责版式与交互，禁止把条目数据硬编码进模板；数据经 `__DATA_JSON__` 占位符注入，且必须转义 `</` 防止脚本注入（构建脚本已处理，改模板时不要破坏该占位符）。
- `index.html` 不引 CDN、外部字体或外部脚本。参考图只允许 `data/gallery_map.json` 声明的三类来源，新增图源须用户确认：
  - `kind=original`：公有领域原作，**只允许** Cleveland Open Access 与 Art Institute of Chicago，许可仅 CC0/公有领域。必须同时给远程 URL 与仓库缩略图（`img/<id>.webp`，宽 400、WebP、≤60 KB）+ 来源页/馆藏号/作者/年代/材质/许可，`--check` 缺项即失败。这是唯一允许入库的图片。
  - `kind=render`：clio-style-preview 图库渲染图，仅外链，标注「图片许可未声明」。
  - `kind=keyword`：Wikimedia Commons 关键词首条，仅外链，许可须为 CC0/公有领域/CC BY/CC BY-SA，逐张核对。
- 图片必须 `loading="lazy"` + 显式宽高 + `decoding="async"`，并且能在页面关闭、断网时隐藏或回落本地副本；打开首页不得请求任何图片。`gallery_map` 无 `w/h` 时模板按类型兜底尺寸（render 512×512、keyword 800×533，均为抽样实测），新增图源须先实测真实尺寸。关键交互状态改动（`aria-expanded` 同步、DOM 重建后焦点保持、搜索词 `?q=` 同步）必须过 `tests/browser_ui.py` 的对应断言，不能只靠目视。
- 改版式只动 `tools/template.html`；改内容只动 `data/`；改完重跑构建，禁止直接编辑 `index.html` 作为交付手段。

## 8.5 数据集（即 data/*.json 本身）

- **状态**：独立 dataset 导出与 MCP server 已于 2026-12-26 终审移除（决策 D3 选项 A）：冻结中间态的维护成本（第二套检索引擎实现、两套测试、793 KB 入库产物）高于收益。需要恢复时从 git 历史取回当时的 `dataset/` 导出逻辑、`mcp/server.py` 与对应测试。
- `data/styles.json` 本身即机器可读数据集（四池：entries / modifiers / content_tags / variant_archive）；可商用子集 = `origin` 不为 `MegaStyle 筛选改写` 的记录，`origin` 字段即许可标记，不另设 `commercial_ok`（见 README「许可」）。
- 分类计数与条目标签只在页面 payload 中派生，不回写 `data/`（见 §7）。
## 9. Git 工作流与提交规范

- 提交前缀：`content:`（条目/分类数据）/ `fix:`（脚本或模板修复）/ `chore:`（文档与结构整理）。
- 数据或模板变更必须与重新生成的 `index.html` 一起提交；只改数据不提交产物视为未完成。
- 以下文件不入库：`__pycache__/`、`work_data/`（生产链下载的大文件与中间产物）、编辑器临时文件、本地预览日志（见 `.gitignore`）。
- 发布：推送到 GitHub 后由 `.github/workflows/pages.yml` 以 Actions artifact 部署 GitHub Pages（只发布 `index.html + img/ + LICENSE + LICENSE-DATA`，见 `README.md`）；一次性前置条件是 Settings → Pages → Source 选择 GitHub Actions。

## 10. AI 代理行为守则

- 先读本文件、`README.md`、`data/taxonomy.json` 再动手；分类归属、合并、删除这类产品决定先向用户确认（给证据与影响面），不自行拍板结构变更。
- 交付时说明校验结果、条目数变化与结构变更点；未完成的复核项要明说，不得用“已完成”代替验证。
- 用户的最新纠正立即生效并同步到数据与文档；长期决定沉淀进本文件或 README，过程流水写 `docs/reports/` 或 `docs/ROADMAP.md`，不进规则手册。
- 会话收尾用 neat-freak skill 同步文档与记忆（`.agents/skills/neat-freak/SKILL.md`）。
- 扩条有两条路（2026-12-26 修订，与现实对齐）：① 项目补写直入——按准入六问（`docs/coverage_candidates.md` §4）逐条判定，写全字段后过 `tools/build.py --check` 入闸，`origin` 如实标 `项目补写`；② MegaStyle 候选池路线（历史，脚本已移除）——见 `docs/production.md` 路线②概要；规格先行、物化脚本失败闭合的入闸方式不变。禁止绕过构建校验直接交付。
- 中文行文中「大类」不要缩写。

## 11. 常见陷阱

- 直接改 `index.html` → 下次构建被覆盖；往 `taxonomy.json` 手写 `count` 或往条目手写 `branch_label`/`sub_label` → 校验报错（计数与标签只在构建 payload 中派生）。
- 新增条目只写进数据、没在分类文件登记家族 → 校验报错；先登记家族（证据制：≥3 条可区分配方，恰好 3 条须登记豁免）再加条目。
- 修饰/标签误升为条目（或反之）→ 分层混乱；升降池按 §7 流程确认并同步所在池。
- 变体折叠忘记同步 `variant_archive` → 全文丢失；折叠必须同时留档案与宿主索引。
- 校验失败时不要绕过校验改数据，先看错误信息修结构或字段。

## 12. 文档指针

每份文档的职责见 §3 结构表。要加/改条目先读 `docs/production.md`，要动分类与边界先读 §7，要查「这项工作排到哪一步、当时凭什么」看 `docs/ROADMAP.md`（后续工作从这里开始），要追决定的过程与证据看 `docs/reports/README.md`。`LICENSE` 为代码 MIT 许可、`LICENSE-DATA` 为数据 CC BY 4.0；`origin = MegaStyle 筛选改写` 的 125 项仅限研究与教育用途，见 README「许可」与 `docs/provenance.md`。

<!-- neat-freak: initialized at 2026-12-25 -->
