# Style Encyclopedia · 第一性原理终审与部署方案（2026-12-26）

> 基线：`a681ec0`（解压后工作区，与远端 `main` 一致）。本轮全部结论来自本机实跑与浏览器实测，命令见第 9 节。
> 这是第三次第一性原理复审（前两次：深度审读 12-25、复审+续审 12-26）。**本报告的第一个结论就是：停止再写复审报告。** 下文说明为什么，以及真正剩下的事是什么。

## 0. 开工记录

**解压与核验（按你的交办）**：上传文件去后缀 `.txt` 后为完整 ZIP（568 个条目，`unzip -t` 零错误）。解压后发现系统 `unzip` 把 11 个中文文件名按错误编码写出（locale 问题），已用 Python `zipfile` 按 ZIP 内 UTF-8 文件名回写修复；逐文件大小对账 **403/403 一致、缺失 0**，`git status` 干净后删除 `uploads/`。附带发现：该 ZIP 把整个 `.git/`（6.5 MB，占压缩包大头）和已被 `.gitignore` 忽略的 `work_data/clio_manifest.json` 一并打了进来——以后交接请用 `git archive`，不要打包工作目录。

**本轮已直接落地的改动**（未提交，留在工作区；推送需你的 GitHub 凭据，本沙箱没有）：

| 改动 | 文件 |
|---|---|
| 新增 GitHub Pages Actions 部署工作流（只发布 `index.html + img/ + LICENSE`） | `.github/workflows/pages.yml` |
| README/AGENTS 的发布说明改为与上行一致；本地模拟命令入 README | `README.md`、`AGENTS.md`、` .gitignore`（`_site/`） |
| 修正 5 处已过期数字/表述（见 §3.4） | `AGENTS.md`、`docs/provenance.md`、`docs/ROADMAP.md` |
| 本轮实测截图存档 | `docs/reports/img/fp-*.webp`（6 张，共 274 KB） |

## 1. 一句话结论

**产品已经做完了，差的只是「被用上」。** 360 条语料、单文件站、构建校验、十余项测试、Lighthouse 全绿——上线前该有的都有了；唯一的未完成项是部署本身：`https://wudioql.github.io/Style-Encyclopedia/` 返回 **404「Site not found」**，且仓库里没有任何 Pages 工作流。过去两天里 29 个提交全部发生在 12-26 一天内，文档文件的被改次数（ROADMAP 21、README 13、AGENTS 13、provenance 10）超过了产品代码（template 6、build 6）；已经产出过 3 份第一性原理复审和 3 份实施报告。**继续优化的边际收益已经低于「先上线、再拿真实使用反馈迭代」的收益——这是本轮最重要的判断。**

## 2. 第一性原理：这个系统到底是什么

把系统还原成三个任务（与续审的提法一致，本轮复测维持）：

1. **找到**：用户心里有个模糊的画风说法（中文、英文、拼音、错字），要能定位到条目；
2. **确认**：看到中文印象 + 参考图后，能判断「对，就是这个」；
3. **复制**：一键拿到可粘贴的英文风格名 / 完整提示。

由此推出三条硬结论：

- **真正的资产是语料判断，不是任何代码。** 360 条条目 + 76 修饰 + 74 标签，每条的 `name_en`、`texture_phrase_en`、`impression_zh`、`origin` 标记，是人工筛选改写的成果。代码（479 行构建 + 913 行模板）只是把这份资产送到用户手里的方式，换一种送法（单文件、数据集、MCP）资产不变。
- **交付层已经被实测证明足够好，不要再动。** 单文件 534 KB（gzip 139 KB）、冷启动 1 个请求 0 张图、检索中位 9 ms、构建可复现（见 §3.1）。在这套数字面前，换框架、拆多文件、加后端都是负收益。
- **系统真正的瓶颈不在代码，在「尺子」和「出口」。** 尺子：所有质量度量（零结果率、Top1、覆盖率、搜索基准）都由作者自己出题自己判分，优化的是度量而不是任务成功率（§3.3）。出口：做好了的东西没有上线通道（§3.2）。**先修出口，再换尺子，最后才谈内容增量。**

## 3. 本轮实测证据

### 3.1 全部可复现的绿灯（本机实跑结果）

| 项 | 结果 | 命令/方法 |
|---|---|---|
| 构建校验 | OK，warnings=0；360/76/74，变体别名 85、档案 86；A151·B59·C118·D32；图 94 原作+73 渲染+4 关键词 | `tools/build.py --check` |
| 可复现性 | 重跑构建后 `index.html`/`taxonomy.json`/`dataset/*.json` 的 SHA-256 **逐字节不变** | sha256sum 前后对比 |
| 冒烟 | 24/24 PASS | `tests/smoke.py` |
| 数据审计 | 悬空引用 0、跨池同名 0、无别名条目 0；5 对高重叠（Jaccard 0.5）与既有复核结论一致（全保留） | `tests/audit_data.py` |
| 浏览器 UI | 32/32（含移动端首条上沿 266 px、无横向溢出） | `tests/browser_ui.py` |
| 浏览器搜索/P2 | ALL PASS（深链、收藏、参考图加载/关闭/断网降级） | `tests/browser_search.py`、`tests/browser_p2.py` |
| 搜索基准 | 170/170（门槛 90%） | `tests/browser_search_cases.py` |
| 零结果率 | **8%**（en 5% · zh 7% · 混输 11% · 错字 0% · clio 长句 17%），门禁 ≤15% | `tests/bench_zero_result.py` |
| 首条相关率 | Top1 93%（53/57，门禁 85%）、Top3 98%（56/57，门禁 95%）；未命中 4 条：二次元（第2）、shuicai（第2）、马赛克（第2）、果冻半透（第9） | 同上 |
| dataset/MCP 测试 | 19/19、12/12（本地全绿；CI 中为 non-blocking） | `tests/test_dataset.py`、`tests/test_mcp.py` |
| Lighthouse | 无障碍 1.0 · 最佳实践 1.0 · SEO 1.0 | `tests/lighthouse_gate.py` |
| 冷启动 | **1 个请求、0 张图片**、DOM 1194 节点 | Playwright 网络计数 |
| 检索耗时 | 中位 9.0 ms、最慢 142 ms（332 条查询） | `bench_zero_result.py` 末行 |

结论：**技术栈（原生单文件 + Python 标准库构建）没有短板，无需迁移。** 续审「单文件不是问题，别拆」的结论维持。

### 3.2 出口：GitHub Pages 未部署（实测 404）

- `curl -I https://wudioql.github.io/Style-Encyclopedia/` → **HTTP 404**，页面标题「Site not found · GitHub Pages」。
- `.github/workflows/ci.yml` 只有 CI 三个 job，**没有 pages job、没有 `pages: write`/`id-token: write` 权限、没有 artifact 上传步骤**。
- README 旧说明写的是「Settings → 从默认分支根目录部署」——本轮已改为 Actions 方式（见 P0-1）。根目录方式的问题：会把整个仓库（173 个跟踪文件、约 5 MB，含 `tests/`、`research/`、`docs/reports/` 的 606 KB 单文件 HTML 等）原样公开，且无法在部署前重新构建校验。
- 子路径可行性已实测：服务以父目录为根打开 `/Style-Encyclopedia/index.html`，相对路径图片正常（`img/ukiyo-e-woodblock.webp` 200、7730 B）；浏览器侧阻断 Cleveland/AIC 域名后，详情页正确回落仓库本地缩略图（图 6）。模板没有 `<base>`、图库 `local` 字段全部相对（`img/…`），**project page 子路径无需改代码**。

### 3.3 过程开销已经超过产品代码（本轮量化）

| 类别 | 规模 |
|---|---|
| 产品代码（build 479 + template 913 + serve 17） | 1,409 行 |
| 冻结的第二实现 MCP | 312 行 |
| 测试 | 923 行 / 12 个文件 |
| 一次性生产链 `research/` | 1,537 行 / 8 个脚本 |
| 图源脚本 `scripts/` | 568 行 |
| 本地文档（不含报告） | 约 1,242 行 |
| 报告 md + html 双份 | 1,304 + 1,153 行，html 826 KB |

- **29 个提交全部在 2026-12-26 一天**；被改最多的是文档与构建产物（`index.html` 改了 17 次——每次数据改动都产生一个 522 KB 的巨型 diff）。
- **冒烟测试在强制文档计数同步**：`tests/smoke.py` 里有 6 项断言在校验 README/AGENTS/provenance/production 里写的数字与数据一致。数字一变就必须改 4 份文档——这正是过去一天文档 churn 的直接原因之一。测试在保鲜文档，但保鲜的方式是让每次数据变更都连带改文档。
- **尺子的循环偏差**：搜索基准 170 条、Top1 集 57 条、覆盖探针 88 词，全部作者手写（ROADMAP 自己也承认「由作者手写，非社区调查，有循环偏差」）。零结果率从 36% 压到 8%、Top1 93%——压的是自出题的分数。唯一带外部锚的是 clio 414 名词元覆盖（85%），但那也只比名称、不比排序对错。**上线后缺的不是第 4 把尺子，是真实用户跑一遍任务的记录。**

### 3.4 文档过期（已发现并部分就地修正）

本轮已修正：provenance「clio 渲染 45 条」→ 实际 73 条；ROADMAP 零结果率 14%/clio 45% → 本轮实测 8%/17%，并删去与新行重复的旧覆盖行（44%）；AGENTS「参考图仅外链」与「家族 ≥4 条」两处与正文/现状矛盾的表述；provenance「配套脚本在 scripts/」路径错误。

仍建议处理（P0-2）：ROADMAP §4 里 P2-1(a)「自有样图未开始」一行与同表「所有者已否决图片生成」一行自相矛盾；`dataset/schema.json` 的 `$id` 还指向旧的 `lumenastrum/style-encyclopedia`，与当前远端 `wudioql/Style-Encyclopedia` 不一致。

### 3.5 视觉实测（当前版本新截图）

![桌面首页](img/fp-desktop-home.webp)

桌面端整体可用，但导航出现三层重复（左侧大纲树、顶部大类 chips、页内大类标题），且收起的家族磁贴（「数字绘画与概念设定」）右侧留着整块空白网格。详情页信息完整（印象、视觉要素、完整提示、别名、变体），但别名行把 IP/人名别名（naruto、osamu tezuka…）与普通别名平铺，噪音偏大。

![移动端搜索](img/fp-mobile-search.webp)

移动端首屏已改善（首条上沿 266 px，测试通过），但 390 px 实测下顶栏右侧控件被截断：「参考图」只剩复选框和一个字、chips 行在右边沿被裁、「↑顶部」变成「1」。在 `tests/browser_ui.py` 的断言范围内（无横向溢出、首条位置）这些都过关——**断言没覆盖「控件文字完整可见」，属于尺子盲区**。

![详情页：原作回落](img/fp-subpath-offline-fallback.webp)

图源回落链路在子路径下实测正常（阻断 CDN 后本地图显示，来源说明完整）。

### 3.6 图像与外链（全量健康检查）

对全部 171 条外链图做了 HEAD 检查：**171/171 均返回 200**（今日快照）。但体积反差惊人：

| 图源 | 条数 | 远程体积中位数 | 仓库本地副本 |
|---|---:|---:|---|
| 公有领域原作 | 94 | **288 KB** | 中位 **10 KB**（共 1.15 MB） |
| clio 渲染（外链） | 73 | 47 KB | 无（许可未声明，不可入库） |
| Commons 首条 | 4 | 147 KB | 无 |

原作详情页实际展示宽度约 176 px，本地 400 px 副本已是 2.27 倍行宽——物理上足够。当前「远程优先」意味着每次看一张原作要从第三方域名拉约 288 KB（28 倍于本地），且依赖对方不改路径（至今全活，但这是别人的 CDN）。上轮决策选了远程优先求清晰度；以今日数字看，本地优先的收益（-96% 流量、-1 个第三方依赖）值得重新拍板（P1-4）。另外图像覆盖**严重偏科**：A 支（核心虚拟方向）仅 36/151 有图（24%，且全为渲染图）；C 支 97/118（82%，以原作充裕）。这不是 bug，是大类性质（虚拟风格无公有领域原作），但它意味着「确认」任务在最核心的大类上主要靠文字，建议上线后优先听这部分的反馈，而不是继续补 C 支原作。

### 3.7 架构耦合与重复真相

1. **构建产物入库三重**：`data/*.json`（源，595 KB）→ `index.html`（522 KB）+ `dataset/*.json`（793 KB）全部提交。每次数据改动 diff 噪音巨大（`index.html` 29 个提交里改了 17 次）。构建是确定性的（§3.1 已证），入库纯属方便，不是正确性需要。
2. **源文件兼任产物**：`data/taxonomy.json` 的计数由构建回写，源文件即输出文件；CI 专门加一步 `git diff --exit-code` 来防漂移——防的正是这个设计自己制造的问题。
3. **标签冗余**：每条条目自带 `branch_label`/`sub_label`，与 taxonomy 逐字重复（约 19 KB，360 份维护面）。构建校验能查不一致，但查不出「为什么要存两份」。
4. **`build.py` 是上帝对象**：校验页面数据 + 校验图库许可 + 回写分类计数 + 导出 dataset（含手写 schema、商用子集、presets）+ 渲染页面，479 行五件事；其中 dataset 导出在内存里给记录塞 `commercial_ok` 字段（源文件不受影响，但副作用隐蔽）。
5. **dataset 不是全量镜像**：`dataset/styles.json` 含 `counts.variant_archive=86`，却不含档案记录本身——消费者看到计数、拿不到全文。
6. **MCP 是第二套实现**：`mcp/server.py` 把模板里的 BM25/分词规则手工复制了一份（注释写着「与网页端保持一致」），而 AGENTS 又声明冻结后不再同步——两份手写的同一算法，漂移只是时间问题。

## 4. 逐项判决

| 子系统 | 判决 | 一句话理由 |
|---|---|---|
| 单文件静态站 + 原生 JS | **保留，勿动** | gzip 139 KB、检索 9 ms、冷启动 0 图，数字全面过关 |
| BM25 检索引擎 | **保留并冻结** | 已被基准验证；继续调参是磨自家尺子（见 §3.3） |
| `build.py --check` 校验 | **保留** | 失败闭合是数据质量的最后一道闸，成本极低 |
| `dataset/` + MCP | **中间态不可持续，二选一**（P2-1） | 冻结≠免费：793 KB 入库 + 第二实现 + 两份测试养着零已知使用者 |
| `research/` 生产链 | **缩编**（P2-2） | 1,537 行一次性脚本的任务已完成；保留入门的物化脚本即可 |
| 报告 html 双份 | **停止再产**（P2-3） | 826 KB 重复内容；md + img 已足够（本报告起只出 md） |
| `coverage_probe.py` | **退出 CI** | 已自认退役（循环偏差），还占着 report-only 步骤 |
| 文档计数断言（smoke 内） | **删除** | churn 的直接原因（§3.3） |
| `.agents/skills/neat-freak/` | **迁出仓库**（P3） | 88 KB 代理工具与产品无关；此前你已裁定「延后」，本轮不强推 |
| LICENSE（CC BY 套全部） | **待拆分**（P2-3） | CC 官方不建议给代码发证；代码与数据分开是标准做法 |

## 5. 方案（每项：措施 → 证据 → 收益 → 验证 → 成本）

### P0-1 · 上线 GitHub Pages（Actions artifact）—— 本轮已备好，待你推送

- **措施**：`.github/workflows/pages.yml` 已写入工作区（构建校验 → 重生成 index → 只打包 `index.html + img/ + LICENSE + .nojekyll` → `upload-pages-artifact`/`deploy-pages`）。你需要做三步：① 提交并推送本轮改动；② 仓库 Settings → Pages → Source 选 **GitHub Actions**（一次性，无法从代码完成）；③ 等 workflow 跑完开 `https://wudioql.github.io/Style-Encyclopedia/`。
- **证据**：§3.2（线上 404、无部署工作流）；子路径回落已本地实测通过（图 6）；发布内容本地组装 98 文件 1.9 MB。
- **收益**：产品第一次可达；部署面从根目录约 5 MB/173 文件（含测试、研究脚本、报告）缩到 1.9 MB/98 文件，且部署前强制构建校验、产物与源码一致（不吃已提交 `index.html` 的漂移）。
- **验证**：`curl -sI https://wudioql.github.io/Style-Encyclopedia/` 返回 200；移动/桌面各开一遍；阻断外链域名后开一条原作详情确认本地图显示；`SE_URL=<线上地址> python3 tests/lighthouse_gate.py`。
- **成本**：你 5 分钟（推送 + 设置）。风险：workflow 里 actions 版本用的是仓库现行大版本（checkout/setup-python v7）+ pages artifact v3/deploy-pages v4；若某 tag 不可用，Actions 报错会直接指出，改 tag 即可。

### P0-2 · 停掉文档计数 churn + 清理过期表述（本轮已做一半）

- **措施**：删 `tests/smoke.py` 中 6 项文档计数断言，改为只校验数据本身（计数以 `build --check` 输出为准，README 等只写结构不写数字）；清掉 §3.4 剩余两处（ROADMAP P2-1(a) 矛盾行、schema `$id` 旧地址）。
- **证据**：§3.3（29 提交中文档被改 13–21 次；断言逻辑）。
- **收益**：以后改一条数据 = 只改数据文件，文档不再连带；预计直接消掉过去一天一半以上的提交噪音。
- **验证**：`python3 tests/smoke.py` 全绿；随意改一条 `impression_zh` 跑构建+冒烟，不需要再碰任何 md。
- **成本**：约 30 分钟。

### P0-3 · 修移动端截断（尺子盲区）

- **措施**：390 px 下 contextbar 的「参考图」开关与「↑顶部」按钮改为图标-only（640 px 以下隐藏文字标签）；大类 chips 行加横向滚动+边缘渐隐；桌面 ≥1024 px 时隐藏 chips（左侧大纲已在，不必三层导航）。
- **证据**：§3.5 移动端截图；`browser_ui.py` 断言未覆盖文字完整性。
- **收益**：移动端首屏可用性（手机是这类工具的高频设备）；同时给 `browser_ui.py` 补一条「关键控件文本完整可见」断言。
- **验证**：Playwright 390/320 px 截图复查 + 新增断言通过；桌面截图确认 chips 消失无回归。
- **成本**：约 1 小时（只动 `tools/template.html` 的 CSS）。

### P1-1 · 生成物去入库（先 dataset，后 index 拍板）

- **措施**：`dataset/` 自冻结后无人消费、且构建可复现——从 git 移除跟踪，改为构建时生成（仍可随 Release 分发）；`index.html` 是否去入库请你拍板（见 D2）：去入库则克隆后需跑一次构建才能双击打开，入库则保留「clone 即用」但每次数据改动带 522 KB diff。
- **证据**：§3.1 确定性复现；§3.7 第 1 条；`dataset/` 目录 793 KB。
- **收益**：仓库跟踪面 -793 KB（若连 index 一起去，-1.3 MB）；diff 回归「人能读」的粒度；CI 的「产物同步」检查步可删。
- **验证**：干净 clone → `python3 tools/build.py && python3 tests/test_dataset.py` 全绿 → 与去入库前产物 SHA 比对一致。
- **成本**：约 30 分钟 + 一次较大提交（需你确认，属删除性操作）。

### P1-2 · taxonomy 计数出源文件、条目标签派生

- **措施**：`data/taxonomy.json` 只保留结构（删除 `count` 字段，计数仅在构建 payload 中计算）；条目的 `branch_label`/`sub_label` 删除，改为构建时从 taxonomy 派生注入 payload 与 dataset 导出。
- **证据**：§3.7 第 2、3 条（约 19 KB 冗余 × 360 维护面；CI 为防漂移专门设检查步）。
- **收益**：单一真相源；`git diff` 里 taxonomy 只在结构真变时动；新条目少写两字段，校验面缩小。
- **验证**：`build --check` + `smoke.py` 全绿；构建前后 `git diff data/taxonomy.json` 为空（除非结构变更）；payload 中标签字段仍在（派生后）。
- **成本**：半天（改 build + 一次性脚本洗数据 + research/scripts 里引用字段的脚本同步）。风险中等，需全量测试兜底。

### P1-3 · CI 瘦身

- **措施**：browser 与 lighthouse 两个 job 合并为一个（Playwright/Chromium 只装一次）；删 `coverage_probe.py`、`audit_data.py` 的 report-only CI 步骤（本地仍可跑）；build job 的 `setup-node` 若 dataset/MCP 退出（P2-1）后可删（Node 只为 smoke 的 JS 语法检查，browser job 里本有 Chromium 可替代执行）。
- **证据**：`.github/workflows/ci.yml` 现状（两处重复安装）；ROADMAP 自认探针退役。
- **收益**：每次推送省一次 Chromium 安装（约 1–3 分钟）与一个 job 的排队/启动开销；失败信号更清晰（report-only 全绿误导）。
- **验证**：Actions 三个 job 的耗时对比；合并后 browser+lighthouse 用例数不减（UI 32 + 搜索 + P2 + 基准 + bench + lighthouse 门槛）。
- **成本**：约 1 小时。

### P1-4 · 原作图改本地优先（建议拍板，附数据）

- **措施**：`kind=original` 时先加载仓库 400 px WebP（中位 10 KB），失败再试远程原图；caption 文案改为「优先仓库缩略图，远程原图兜底」。clio/Commons 外链策略不变。
- **证据**：§3.6（远程中位 288 KB vs 本地 10 KB；展示宽 176 px，400 px 副本够 2×）。
- **收益**：单张原作详情流量 -96%；94 条目不再依赖第三方 CDN 可用性；断网体验从「等待失败后回落」变为「即时显示」。
- **验证**：Playwright 统计开一条原作详情的网络字节（改前/改后对比）；阻断本地文件时远程兜底仍显示；`browser_p2.py` 补一条 original 分支用例。
- **成本**：约 1 小时。注意这是对 12-26「在线优先」决策的复议——当时没有体积对比数据，现在有了，故列为拍板项（D4）而非直接执行。

### P2-1 · dataset/MCP 存废（二选一，终结中间态）

- **背景**：2026-12-26 已决定冻结转 experimental，但「冻结」仍在付费：`tools/build.py` 导出逻辑 + 312 行 MCP + 31 项测试 + 793 KB 入库 + CI 步骤，而已知使用者为零。
- **选项 A（推荐）**：打个 tag（如 `dataset-frozen-2026-12-26`）后从仓库删除 `mcp/` 与 dataset 导出，`data/*.json` 本身即机器可读数据集（README 写明字段即可）。需要时从 tag 恢复。
- **选项 B**：正式解冻：把 JS/Python 两份搜索规则抽成一份生成规格（如构建生成 `search_spec.json` 供两端读取），恢复 CI 硬门禁，认真维护。
- **证据**：§3.7 第 5、6 条；两端规则漂移已是明文状态。
- **收益（A）**：`build.py` 瘦身约 150 行；跟踪文件 -793 KB；少一套测试要养。**验证**：构建+冒烟+浏览器全绿；`git ls-files` 无 dataset/mcp。**成本**：半天（含文档口径同步）。
- **收益（B）**：真有外部消费者时数据现成可达；**验证**：两端同一查询 Top1 一致率 100%（用 bench 的 57 条集跑 MCP）；**成本**：2–3 天。

### P2-2 · research/ 生产链缩编

- **措施**：保留 `materialize_specs.py`（物化校验，仍是新条目入闸工具）与 `bucket_map.json`；`download_sources`/`extract_buckets`/`analyze_buckets`/`screen_candidates` 及本轮一次性的 `classify218`/`apply218` 移出仓库（打进 tag 或独立存档）；`production.md` 改写为「路线①规格直入」为主、路线②只留概要与脚本出处。
- **证据**：1,537 行（≈产品代码的量级）服务一条已完成的生产线；其输入是 450 MB 外部下载 + 手工填桶，bit-rot 面包括 HF 接口与 pickle 白名单解析；近几轮扩条实际走的是补写直入与一次性分类脚本（见 ROADMAP §1）。
- **收益**：仓库认知负担骤降（新读者/agent 不再面对两条生产路线）；`production.md` 可从 164 行压到约 60 行。
- **验证**：删除后 `build --check`、冒烟、浏览器全绿；用路线①完整新增一条测试条目走通入闸（验证后还原）。
- **成本**：半天（需你批准删除性操作）。

### P2-3 · 许可证拆分 + 分享元信息

- **措施**：代码（build/mcp/tests/tooling）改 MIT，数据继续 CC BY 4.0、MegaStyle 125 项维持研究/教育限制，LICENSE 留说明页或拆 `LICENSE` + `LICENSE-DATA`；页面补 `og:url`（指向 Pages 地址）与 `og:image`（用一张已入库原作 WebP 作预览图，需进发布 artifact）。
- **证据**：现 `LICENSE` 为 CC BY 4.0 全文且覆盖代码（CC 官方明确许可不适用于软件）；模板 head 无 `og:url`/`og:image`（已核查）。
- **收益**：复用者（尤其把脚本抄进自己项目的人）法律清晰；链接在社交软件里有预览图，点击率是静态站少有的可观测信号。
- **验证**：上线后用预览调试工具抓取 `og:*`；`smoke.py` 里许可范围断言同步更新后全绿。
- **成本**：约 1 小时（+找律师？不需要，MIT/CC 模板即可；如求稳可标注「非正式法律意见」）。

### P3 · neat-freak 迁出（低优先，尊重既有裁定）

你此前裁定 P3-2「延后、不急」。第一性结论不变：这是代理工作流文件（88 KB），放在即将公开的产品仓库里只会增加读者困惑，且其 `sync-matrix` 等规则与本项目文档互为引用、持续产生维护面。建议迁到你个人代理配置目录，仓库只留一行指针。**被删的不是能力，是错位。** 等你哪天顺手处理即可，不阻塞上线。

## 6. 明确不做清单（省下的时间即收益）

- **不再写复审/续审报告**，直到上线后有真实使用记录（本报告是最后一份）。后续发现写进 ROADMAP 一行即可。
- **不换框架、不拆单文件、不加后端**：§3.1 的数字已封顶，迁移收益为负。
- **不继续调检索引擎参数**：Top1/零结果率的优化已进入自出题边际收益递减区；只用新增别名修数据（低成本、留在数据层）。
- **不做自有生成样图**：所有者已否决（偏置与许可），维持。
- **不加统计遥测**：静态站无服务器、无同意弹窗的干净形态是特性不是缺失；用人工任务测试替代（§8）。
- **不再扩审计脚本矩阵**：现有 12 个测试文件已覆盖主要风险；新风险先问「构建校验能不能挡」，不能再加测试。

## 7. 需要你拍板的决策点（按影响排序）

| # | 决策 | 推荐 | 影响 |
|---|---|---|---|
| D1 | 提交并推送本轮改动 + Settings→Pages 选 GitHub Actions | **立即执行**（P0-1） | 产品上线；其余项都不依赖它、但它依赖你这一步 |
| D2 | `dataset/` 去入库（P1-1）；`index.html` 是否跟随 | dataset 先去；index 暂留（保留 clone 即开） | 仓库 -793 KB 起 |
| D3 | dataset/MCP 存废 | **选项 A 删除归档**（P2-1） | build 瘦身、双实现漂移终结 |
| D4 | 原作图改本地优先（复议 12-26 决策） | **改**（P1-4，数据在 §3.6） | 详情流量 -96% |
| D5 | `research/` 缩编（P2-2） | 缩编，只留物化脚本 | 仓库认知负担骤降 |
| D6 | LICENSE 拆分 + og 元信息（P2-3） | 做 | 复用合规与分享预览 |

## 8. 如果只能做一件事 / 两件事

- **一件事**：P0-1，推送上线。此后所有优化都应在真实用户面前发生。
- **两件事**：再加 P0-2（删文档计数断言）。它花半小时，换来此后每次内容变更的清净——过去一天的教训就是它。

上线后建议的第一个验证动作（替代任何新尺子）：找 3 位没接触过这站的人，只给他们一个任务（「找一个你喜欢的画风，复制它的提示词」），记录他们用了多久、卡在哪一步、是否成功。30 分钟的人工测试能回答纯纸面复审回答不了的问题。若他们普遍找不到想要的画风，答案是补语料；若找不到入口，答案是改首页；若复制后在生成工具里不对味，答案是改 `texture_phrase_en` 的粒度——**按反馈再决定下一个 P0，而不是现在决定。**

## 9. 验收总表（全部可复现）

```bash
# 数据与构建
python3 tools/build.py --check                     # 校验（期望 warnings=0）
python3 tools/build.py                             # 重生成（与已提交产物比对可复现性）
python3 tests/smoke.py                             # 冒烟 24 项
python3 tests/audit_data.py                        # 数据审计（报告）

# 浏览器（先起服务：python3 -m http.server 8010 --bind 127.0.0.1）
SE_URL=http://127.0.0.1:8010/index.html \
  python3 tests/browser_ui.py                      # 32 项
SE_URL=http://127.0.0.1:8010/index.html \
  python3 tests/browser_search_cases.py            # 170 条，门槛 90%
SE_URL=http://127.0.0.1:8010/index.html \
  python3 tests/bench_zero_result.py               # 零结果 ≤15%、Top1 ≥85%、Top3 ≥95%

# Lighthouse 与上线后复查
SE_URL=<线上地址> CHROME_PATH=<chromium> python3 tests/lighthouse_gate.py   # 三项 ≥0.9
curl -sI https://wudioql.github.io/Style-Encyclopedia/ | head -n 1        # 期望 HTTP/2 200
```

## 附：本轮证据索引

- 解压核验：`unzip -t` 零错误；Python `zipfile` 按条目 `file_size` 逐文件对账 403/403；修复 11 个被系统 `unzip` 写错编码的中文文件名；`uploads/` 已删。
- 外链健康：171 条图源 HEAD 检查 171/171 返回 200（脚本为本轮临时脚本，结论可按 §9 的浏览器门禁在浏览器侧复现：开任意详情页看图是否加载）。
- 截图（本轮新拍，1440×900 / 390×844，阻断 CDN 的回落图为路由拦截后拍摄）：`img/fp-desktop-home.webp`、`img/fp-search-shuimo.webp`、`img/fp-detail-cel-render.webp`、`img/fp-mobile-home.webp`、`img/fp-mobile-search.webp`、`img/fp-subpath-offline-fallback.webp`。
- 未修改内容：`index.html`、`dataset/`、`data/` 本轮构建后与基线逐字节一致（SHA-256 比对通过）。

## 附二：执行记录（2026-12-26，D1–D6 全量落地）

所有者批准 §7 全部决策后逐批执行（基线提交 `b2dea60` 含上一轮的部署工作流与本报告本身）：

| 批次 | 提交 | 内容 | 验证 |
|---|---|---|---|
| research 缩编（P2-2） | `2c1a6ff` | 删 7 个一次性候选池脚本，仅留 `materialize_specs.py`；顺带修它两处失效引用（`build/`→`tools/` 路径、三元组解包，此前实际已损坏）；`production.md` 改写为路线①为主 | `materialize_specs.py --dry-run` 通过；smoke 全绿 |
| 单一真相源 + 删 dataset/MCP（P1-1/P1-2/P2-1A） | `6553a44` | taxonomy 删 100 个 `count` 与过期 `modifier_groups`；styles 删过期 `meta`（314≠360）与 720 个自带标签字段，构建派生注入 payload；删 `dataset/` 导出、`mcp/`、两套测试；`build.py` 479→350 行 | `build --check` warnings=0；payload 标签/计数核验；重建 SHA-256 不变；smoke/audit/探针全绿 |
| CI 与 smoke 瘦身（P0-2/P1-3） | `29f7737` | smoke 24→14 项（删 10 项文档计数断言）；CI 三 job 合并为二，删 report-only 步骤与单装 Node | smoke OK；YAML 校验通过 |
| 移动端修复（P0-3） | `8ad4bdb` | ≤460px 隐藏展开/收起全部（别处有同功能入口）、参考图开关保留文字；chips 横向滚动+渐隐；桌面隐藏 chips（常驻大纲已覆盖） | `browser_ui` 34/34（新增控件完整在屏断言，原 A2 断言同步新设计）；截图 `img/fp2-mobile-fixed.webp`、`img/fp2-desktop-home.webp` |
| 原作图本地优先（P1-4/D4） | `ca65c80` | `kind=original` 先加载仓库 WebP（中位 10 KB），本地缺失回落远程原图；外链图策略不变 | `browser_p2` §8：本地 src 直连、零博物馆请求、阻断本地后回落远程，全 PASS；子路径实测图 `img/fp2-subpath-localfirst.webp` |
| 许可证拆分 + og（P2-3/D6） | `0b9a833` | `LICENSE` 改 MIT（代码），原 CC BY 全文移入 `LICENSE-DATA`（数据）；页面补 `og:url`/`og:image`/`twitter:card`；Pages artifact 带两份许可证 | smoke 许可断言全绿；本地 staging 子路径 200 |
| 文档收尾（本节） | 本节所在提交 | README/AGENTS/ROADMAP 同步至新模型（删 dataset/MCP 章节、字段定义、状态行）；`fp2-*` 截图存档 | 全量门禁复跑全绿（见下） |

**最终全量复跑（本节提交前实测）**：`build --check` warnings=0；smoke 14/14；audit 悬空/残留计数全 0；`browser_ui` 34/34、`browser_search` ALL PASS、`browser_p2` ALL PASS（含 §8）、搜索基准 170/170、零结果率 8%、Top1 93%/Top3 98%、检索中位 9.6 ms；Lighthouse 无障碍/最佳实践/SEO 均 1.0；重建产物 SHA-256 与已提交一致。

**未执行、需所有者完成的一步**：D1 的推送与仓库 Settings → Pages → Source 选 GitHub Actions（沙箱无 GitHub 凭据）。在你的机器上 `git push origin main` 后于网页端完成该设置，Actions 的 pages 工作流即会发布。

**明确未动**：`.agents/skills/neat-freak/` 按既有「延后」裁定保留在仓库（P3）；`index.html` 仍入库（D2 采纳「dataset 先去、index 暂留」）；检索引擎参数与语料内容未改（Top-miss 四条维持已知状态）。
