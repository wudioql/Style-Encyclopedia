# Style Encyclopedia · 决策执行报告

日期：2026-12-26 · 范围：续审报告（《第一性原理续审-2026-12-26》）§9 的六个决策点，用户确认「对于所有决策点，都按你的建议来」后全量执行。
基线：`6e0fd8e`（362 条）→ 执行后 353 条。所有度量均可由仓库内脚本一条命令复现。

## 0. 一句话结论

尺子修好了（首条相关率第一次成为门禁，且被反向验证过能抓错），数据层做了一轮治理（碎片降层、别名收敛、修饰去二次元化、家族改证据制），A 支配图从 17% 补到 46%（clio 扩映射 28 条，全部目视核对），MCP/dataset 冻结为 experimental，全部文档计数与数据对账。自有样图试点（6 张）已由项目所有者按内容逻辑确认采纳，任务测试门槛取消（见 §4 修订）；放量图入图库的设计待定。

## 1. 六个决策点的执行结果

| # | 决策 | 执行 | 验收 |
|---|---|---|---|
| 1 | MCP/dataset 冻结 | 代码保留；CI 中 dataset/MCP 测试改为 non-blocking（report-only）；构建仍顺带导出 dataset（成本近零）保持产物一致；`commercial_ok` 派生标记保留；README/AGENTS/dataset README/MCP 头注释同步标注 frozen | CI main gate 不再含两者；test_dataset/test_mcp 仍可手动跑（见 §3） |
| 2 | A 支补图 | ① clio 外部映射扩充：137 个词元候选逐一筛，24 个候选下载缩略图逐张目视，23 个合格合并（4 同风格 / 19 近似参考），1 个否决（Analog Photography 无 VHS 痕迹）；② 脚本重跑回填 5 个历史手选配对；③ 自有样图试点 6 张（3 风格 × 2 主体，见 §4） | renders 45 → 73；有图条目 143 → 171（48%）；`build --check` 校验域名/许可/本地兜底全过 |
| 3 | 碎片降层 | 14 条逐项处置：6 条入修饰（光泽肌肤、露感肌肤、果冻质感、厚涂笔触、水润融合、环境光遮蔽改写挂宿主）、8 条折叠为变体（全吉卜力系 3 条、韩漫 2 条、发丝 2 条、AO 1 条），全部全文进 `variant_archive`，别名并入宿主；另修 `light-painting-trails` 缺失档案 | variant_archive 共 86 条（变体 79 · 合并 6 · 标签别名 1）；双向引用校验入构建，缺档案即报错 |
| 4 | 家族配额改证据制 | <3 条硬拒绝；恰好 3 条须在 `FAMILY_EXEMPTIONS` 登记理由。现有 2 个 3 条家族（清透半厚涂与空气感、柔光二次元 3D）证据成立，登记豁免 | 构建门禁生效（负向测试注入假变体被拒）；AGENTS.md §7 同步改写 |
| 5 | 概念缺口补齐 | 新增 5 条真实概念：美柔汀版画（mezzotint-print）、灰色单色画（grisaille-painting）、夜视成像（night-vision-imaging）、X 光透视（x-ray-radiograph）、卫星影像（satellite-imaging），`origin=项目补写`、全字段；题材标签新增 `storyboard-frames`（故事板） | 浏览器实测：搜「夜视」首条命中新条目；搜 `storyboard` 返回「0 条风格 · 0 项修饰 · 1 个题材」 |
| 6 | neat-freak 搬出与报告双份 | 按建议后置（最低优先，未执行） | — |

## 2. 附带治理（P1/P2 批）

- **P0-A 首条门禁**（本轮最重要）：`tests/ref/top1_cases.json` 48 条人工标注（查询 → 可接受首条）；`bench_zero_result.py` 新增 Top1 ≥85% / Top3 ≥95% 门禁，零结果上限 25% → 15%。**反向验证**：把 `FIELDS` 权重拍平后 Top1 90% → 79% 破线，而 Top3 纹丝不动（96%）——证明这把尺子能抓到旧尺子抓不到的退化。
- **P0-B 构建盲点**：变体 ↔ 档案双向校验、色彩词规则单一实现（build 与 audit 共用 `color_hits()`，含 golden hour 豁免）、修饰名禁 anime/japanese 后缀门禁（负向测试验证）。
- **P0-D 移动端**：≤700px 规则（家族条 one-line 横滚、隐藏说明行、单行预览）；首条位置基线 699px → **266px**，并由 `browser_ui.py` 断言（<450px）。
- **P1-B 修饰去二次元化**：35 条修饰 `name_en` 改写（搜索词保留在 aliases）；另修 1 条误检（line art 例外白名单）。
- **P1-C 别名治理**：指向 ≥3 个目标的别名清零；删除纯装饰性别名 14 个（paper/texture/digital/pixel…）；`audit_data.py` §8 新增该项报告。
- **搜索家族加权**：查询命中家族名时该家族条目 ×1.35（修「水墨/厚涂/二次元」首条家族错位）；只排序不造假命中。
- **脚本双 bug 修复（顺带发现）**：`scripts/build_clio_gallery_map.py` 重跑会 ① 冲掉全部 `kind=original` 公有领域原作记录、② 丢掉渲染条目的 `kind` 字段（smoke 按字面 `kind` 计数因此报 render 0）。已修复并重跑验证：原作 94 条零丢失、kind 正规化（render 73 · keyword 4 · original 94）。
- **文档对账**：README / AGENTS.md / ROADMAP / provenance / production / dataset README 的全部计数（353 / 73 / 74 / 85 / 86 / 171 / 243 / 125）与数据一致，smoke 的逐项字符串断言全过。

## 3. 验收数字（最终态，全部可复现）

| 项 | 命令 | 结果 |
|---|---|---|
| 构建校验 | `python3 tools/build.py --check` | OK，warnings=0；353 条（A150·B59·C116·D28）、修饰 73、题材 74、变体 85、档案 86；图 render 73 · keyword 4 · original 94 |
| 数据自检 | `python3 tests/smoke.py` | 25 项全 PASS（含 MegaStyle 125、图数与 README 一致） |
| 数据审计 | `python3 tests/audit_data.py` | §5 色彩词 0；§8 别名 ≥3 目标 0 |
| 零结果 + 首条 | `SE_URL=http://127.0.0.1:8010/index.html python3 tests/bench_zero_result.py` | 零结果 14%（上限 15%）；**Top1 90%（43/48，≥85%）· Top3 96%（46/48，≥95%）**；中位约 7ms、最慢约 90ms（每次运行小幅浮动） |
| 搜索基准 | `tests/browser_search_cases.py` | 138/138（100%，门槛 90%） |
| 浏览器 UI | `tests/browser_ui.py` | 32/32（含移动端首条 266px < 450px 断言） |
| 浏览器搜索 / P2 | `tests/browser_search.py`、`tests/browser_p2.py` | ALL PASS |
| 覆盖探针 | `tests/coverage_probe.py` | 88/88（已退役为历史附件，不再作门禁） |
| dataset / MCP（frozen 手动跑） | `tests/test_dataset.py`、`tests/test_mcp.py` | 仍绿（冻结是停止维护承诺，不是删代码） |

首条未命中（5 条，已知且接受）：漫画（第 5）、二次元（第 2）、错拼 shuicai（第 2）、马赛克（第 2）属同义家族排序问题；果冻半透（修饰集第 9）为例外。

## 4. A 支自有样图试点（未入图库）

3 个最难区分的二次元家族（清透半厚涂 / 日系厚涂二次元 / 柔光二次元 3D）× 2 个主体（人像、猫），共 6 张，由本环境图像模型按各条 `visual_zh` 生成，存 `docs/reports/img/pilot-a-*.webp`（联系表 `pilot-a-contact.webp`）。

目视结论：猫题材三风格区分度好（厚涂的肌理堆积、软 3D 的哑光圆润一眼可分）；人像的清透半厚涂 vs 日系厚涂差异细微，靠边缘锐利度与发丝高光勉强可分。**所有者裁定（2026-12-26，覆盖原拟任务测试）**：人像三风格的差异可辨，不设任务测试门槛；标准是生成图与条目文字描述（`visual_zh`）的内容逻辑一致即可。试点 6 张采纳为合格样例。放量范围不搞全量铺满，按「文字描述最难区分的条目优先」选（同家族近邻条目、audit §10 高重叠对），生成图以本地文件入图库并在 `gallery_map` 披露为 AI 生成示意（kind 与页面标注设计单列一步，不混入原作层）。

## 5. 计数总览

- 条目 362 → 353（碎片降层与折叠 −14，新增收录 +5，净 −9；A 164→150 · B 56→59 · C 114→116 · D 28 不变）
- 修饰 67 → 73（+6 降层）；题材标签 73 → 74（+storyboard-frames）
- 变体别名 77 → 85；变体档案 86；家族 43（2 家族走证据豁免）
- 有图 171/353（48%）：原作 94 · clio 73 · Commons 4；A 支 69/150（46%，基线 28/150 = 19%）
- MegaStyle 受限仍 125（110 条目 · 7 修饰 · 8 档案），商用子集 243 条风格 + 66 修饰

## 6. 仍待办（不在本轮）

1. 自有样图放量：先设计 generated 图的入图库方式（本地 webp + kind + 页面披露标注 + smoke/build 校验同步），再按「文字最难区分优先」逐批生成 A 支缺图条目。
2. 外部清单 218 条未覆盖名的人工分类（约半天），按准入六问逐条裁决。
3. 决策#6（neat-freak 搬出、报告 md/html 单份化）后置。
4. GitHub 首推后确认 browser/lighthouse CI 任务实跑（ROADMAP P0-4 余项）。
