# 路线图与状态记录

> 本文件是仓库内的长期计划与决策日志。每项写明状态、证据与验证命令。完成一项就更新它的状态，不另起文档。
> 审读与实施的完整原文（含内嵌截图）在 `docs/reports/`；这里只记录结论与可复现的命令。

## 0. 当前快照（2026-12-26）

| 项 | 数值 | 复现命令 |
|---|---|---|
| 条目 / 家族 | 360 / 43 | `python3 tools/build.py --check` |
| 大类分布 | A 151 · B 59 · C 118 · D 32 | 同上 |
| 修饰 / 题材标签 | 85 / 74 | 同上 |
| 变体别名 / 变体档案 | 85 / 86 | `python3 tests/smoke.py` |
| 来源（条目） | 常识补全 163 · MegaStyle 筛选改写 110 · 项目补写 87 | `python3 tests/audit_data.py` |
| MegaStyle 来源记录（许可受限） | 125（条目 110 + 修饰 7 + 档案 8） | `python3 tests/smoke.py` |
| 覆盖率探针（88 条，由作者手写，非社区调查，有循环偏差） | 88 / 88（100%） | `python3 tests/coverage_probe.py` |
| 搜索基准 | 182 例，门槛 90%（2026-12-26 新增 8 例动势/光学修饰查询，本地以页面内嵌搜索脚本复核首位命中；浏览器全量结果以 CI 为准） | `python3 tests/browser_search_cases.py` |
| 参考图 | 171 / 360 条有图：公有领域原作 94 · clio 渲染 73 · Commons 关键词首条 4 | `python3 tools/build.py --check` |
| 原作缓存体积 | `img/` 94 个 WebP（400px q72）共 1.1 MB，平均 12 KB/张 | `du -sh img` |
| 搜索零结果率（332 条基准） | 当前 8%（英文 5% · 中文 7% · 中英混输 11% · 错字 0% · clio 长句 17%，2026-12-26 终审复测），门禁上限 15%；P0-1′ 之前为 36% |
| 首条相关率（57 条人工标注集，P0-A） | Top1 93%（53/57，门禁 ≥85%）· Top3 98%（56/57，门禁 ≥95%）；已知未命中：二次元/错拼 shuicai/马赛克（第2）、果冻半透修饰（第9）。泛词接受集按「条目中文名含查询词」口径扩收（厚涂/漫画，2026-12-26） |
| 独立覆盖（clio 414 名，词元口径） | 353 / 414（85%）；剩余 61 名为已裁定不收录项为主（fluff/品牌/拍摄类，见 coverage_candidates §6.6） | `tests/independent_coverage.py` |
| 检索耗时 | 页面内 `runQuery` 中位约 7 ms，最慢约 90 ms（2026-12-26 复测，每次运行小幅浮动） | `python3 tests/bench_zero_result.py` 末尾两行 |
| 测试总量 | smoke 14 · UI 44 · 搜索用例 182 · 零结果+首条门禁 1（332+57 条）；dataset/MCP 测试随实现移除（终审 D3） | `tests/` |
| 浏览器检查 | UI 32 / 32；搜索 ALL PASS；P2 20 项 ALL PASS | `tests/browser_ui.py`、`tests/browser_search.py`、`tests/browser_p2.py` |
| Lighthouse（本地） | 无障碍 1.0 · 最佳实践 1.0 · SEO 1.0 | `python3 tests/lighthouse_gate.py` |

## 1. 已完成

| 编号 | 内容 | 结果 |
|---|---|---|
| 第一性原理终审执行（2026-12-26） | 所有者批准终审 D1–D6 全部采纳并逐项落地：Pages 改走 Actions artifact 工作流（推送与 Settings 一步待所有者完成）；smoke 删文档计数断言、CI 合并 browser+lighthouse；taxonomy 计数出源文件、条目标签构建派生（删过期 meta/modifier_groups）；dataset/MCP 冻结实现移除；research/ 缩编至仅留物化脚本（并修其失效引用）；移动端 390px 截断修复并断言化；原作图改本地优先；许可证拆分 MIT/CC BY + og 元信息 | 见《第一性原理终审与部署方案》附执行记录 |
| 所有者裁定（2026-12-26） | 不做图片生成：自有样图试点否决、试点图已移除；参考图只用真实来源（AGENTS「本站不生成图片」）。A 支补图只走 clio 映射与 PD 原作查询 | 见《决策执行报告》§4 |
| 218 分类落地（2026-12-26） | 所有者确认 coverage_candidates §6 后执行：新条目 7（corporate memphis、lowbrow、horror manga、pin-up、giallo/grindhouse、cloisonnism、tattoo flash；B 类两条经第一性原理复核升立项）+ 修饰 3（butterfly lighting、backlit portrait lighting 入光影色调组；dutch angle 单开「构图」组，build 枚举 + 模板三处同步）+ 别名 138 落数据；搜索基准 138→169、首条集 48→57；独立覆盖 47%→85% | `tests/independent_coverage.py`；见 coverage_candidates §6 状态行 |
| 决策执行（2026-12-26） | 用户批准续审六个决策点并全部按建议执行：P0-A 首条门禁（零结果上限 25%→15% + Top1/Top3 门禁，反向验证权重拍平后 Top1 90%→79% 破线）；P0-B 构建双向引用校验（补 `light-painting-trails` 档案）+ 色彩规则单实现；P0-D 移动端首条 699→266px 并断言化；P1-B 碎片降层（6 条入修饰、8 条折变体）+ 修饰去二次元化（35 条，构建门禁）；P1-C 别名治理（≥3 目标归零）；P1-D 新增 5 条（美柔汀/灰色单色画/夜视/X光/卫星影像）+ 故事板标签；P1-E 家族配额改证据制（2 家族豁免登记）；P1-A clio 扩映射 +28（23 目视新选 + 5 历史配对回填）（自有样图试点后经所有者否决、图已移除，见上行）；P2-A MCP/dataset 冻结 experimental；P2-C 文档计数收敛与本表对账 | 见《决策执行报告-2026-12-26》；`build --check` warnings=0、138/138 用例、bench 首条门禁全绿 |
| P0-1 ~ P0-3 | 顶栏偏移、家族吸顶（去掉 `.fam` 的 `overflow:hidden`）、搜索态收起与回顶 | 浏览器实测通过 |
| P0-4 | 审计脚本转正进仓库（`tests/`）；冒烟测试与 CI | 冒烟测试本地通过；CI 尚未在 GitHub 实跑 |
| P1-1 | 检索：分词 AND、同义词、复合词切分、自有字段优先、家族名回退、高亮、拼音可搜 | 「水彩 透明」11 条、「日系动画」10 条、「shuicai」7 条 |
| P0-1′ | 检索重做：字段加权 BM25（8 字段，名称权重 4.0）+ 中文二元组（不分词）+ 同义词降权扩展（×0.45）+ 拼音子串命中 + 编辑距离兜底 + 覆盖率加成；结果按家族相关度排序，不再按 A/B/C/D 目录序；零结果时自动降级为「部分命中」 | 332 条基准零结果率 36% → 17%；`browser_search_cases.py` 仍 78/78；单次 4.7 ms | 
| P2-2′ | 许可流：网页详情给 125 项受限记录加红色「许可受限」标记；数据集每条记录带 `commercial_ok`，顶层出 `restricted_ids` / `restricted_counts`；构建同时导出 `dataset/styles-commercial.json`（剔净后 252 风格 + 60 修饰，零受限记录），两份文件用同一份 schema 校验 | `tests/test_dataset.py` 12 项全绿；实测受限条目详情页可见标记 |
| P2-1′ | 数据集发布：`tools/build.py` 导出 `dataset/`（styles + schema + presets + commercial）、零依赖 MCP server（5 工具）、CI 增两步（dataset / MCP） | `tests/test_dataset.py`、`tests/test_mcp.py` 全绿；MCP 实测 initialize/tools/list/5 个工具返回正常 |
| P8′ | 工作区归并：项目外的散落物全部收进仓库或删除——四份报告的 md/html 与作者原始方案进 `docs/reports/`（html 内嵌截图由 JPEG 转 WebP，1711 KB → 918 KB），`gzserve.py` → `tools/serve_gzip.py`，332 条检索基准脚本转正为 `tests/bench_zero_result.py`（零结果率与耗时首次可从仓库内复现），随后删除 `audit/`、`audit2/`、`proto/`、`proto2/`、`work/` 共约 48 MB 一次性脚本、原型与截图；仓库外只余 Playwright 缓存（不入快照） | 仓库排除 `.git` 后 5.5 MB（含 `docs/reports/` 的 1.0 MB）；`/home/user` 顶层只剩 `Style-Encyclopedia/`；全量测试绿；2026-12-26 neat-freak 复核：`/home/user` 顶层另有原始 zip 备份与本次审计截图目录，均在项目文件夹外、不入仓，项目运行不依赖它们 |
| P7′ | **数据集定位拍板**：`dataset/` 就是「站点内容的机器可读副本」，随仓库走、不单独发文、不发 Release、不维护版本号；只在 `data/` 改动导致体积或结构变化时才回头看它（判据见 `dataset/README.md`） | `tests/test_dataset.py` 增加 README 计数漂移检查（本次即抓到 `352` / `242` 两处过期数字）；仓库排除 `.git` 后 3.6 MB |
| P6′ | 数据集去重：`presets.json` 从 246 KB 收到 1.2 KB——不再逐条抄 `texture_phrase_en`（那是第二个真相源），只保留拼接约定与 4 套平台模板 | `tests/test_dataset.py` 断言 presets < 8 KB 且含四个平台；有图 143/362，原作 94 |
| P5′ | 开纯手写条目的口子：新增 10 条无可核对公共领域图、但确实存在且常用的风格（少女漫画、金缮、密铺、等高线线描、负空间、监控视角、柯达克罗姆、石版画、像素立体景深、黑光荧光海报），搜索用例 111 → 128 | `--check` 362/67/73/77/77，128/128 通过；石版画补到原作 1926.140.6 |
| P4′ | 新条目配图 + 覆盖率复测：11 条新条目补上原作（哈德逊河 2011.43、光亮派 2004.35、色调主义 1956.578、象征主义 1928.8、达达 2026.37、风格主义 1994.4、铂金印相 1987.26、画意摄影 1985.203、哥特祭坛画 1929.920、素人艺术 1949.186、工艺美术运动 1937.699），逐张目视核对；有图 131 → 142 | 见 `docs/reports/img/v4_new11.webp` |
| P4″ | 检索精度：家族/子类名改为只加分、不单独构成命中（旧实现会把整族拖出来） | 搜「故障」24→2 条、「像素」24→4、「数字」49→10、「摄影」54→21、「漫画」15→11；88 个探针词 86→88 全中；111/111 用例仍全绿 |
| P3′ | 瘦身：一次性生产链脚本归档到 `research/`（新增 `research/README.md`），`scripts/` 只留在用的图源脚本；`git gc --prune=now` 后 `.git` 6.7 MB → 2.5 MB | `du -sh .git`；文档与脚本 docstring 路径同步 |
| P1-2′ | 移动端信息架构：顶栏压缩为图标（☰ / ↑），按钮文案随断点切换（展开全部↔展开）；触控目标提到 36–40px；抽屉宽度 min(88vw,340px)、树行 38px；面包屑占位改为「大纲总览 / 搜索「x」」；修复家族跳转与深链在重渲染后落空（改为算绝对位置 + rAF/90/320ms 三次校正 + 高亮闪一下），110/111 用例与 UI/P2 全绿 | 390 / 320 / 768 / 1180 四档实测，横向溢出 0；家族跳转后标题落在吸顶条下方 103px 处 |
| P1-1′ | 内容补缺：新增 25 条（摄影光学 5 · 复古数字与故障 5 · 艺术运动 10 · 平面装饰 3 · 其他 2），全部沿用现有家族、不新建家族；光绘并入长曝光光轨作变体；镜头色差、荷兰角、仰拍等改判为修饰层不收；搜索用例 78 → 111 | `--check` 计数 352/67/73/77/77，家族 ≥4 条规则仍满足，111/111 通过 |
| P0-2′ | 原作层：`scripts/fetch_style_images.py` 从 Cleveland/AIC 的公有领域接口取 82 张原作（人工逐张目视核对，剔除 12 条无合适原作的条目），400px WebP 缓存进 `img/`；详情页在线优先、仓库兜底、都失败就整块移除；`loading="lazy"` + 宽高属性，冷启动 0 张图片请求 | 131/327 条目有图（原 83）；`--check` 校验许可/来源页/本地文件；断网实测回落本地副本 |
| P1-1 余项（覆盖） | 覆盖率由 78/90 提到 83/90：为 13 个条目补 16 个别名（黏土定格、孟菲斯设计、无描线、丁达尔光、浮世绘风景、墨比斯、儿童绘本、矢量扁平、swiss style、rembrandt、ghibli、pixar 等） | 无碰撞；只改别名，不新增条目、不改结构（2026-12-25 由 agent 判定，见第 5 节） |
| P1-1 余项（基准） | 搜索基准集 `tests/search_cases.json`，原计划 60 条；现为 78 条（2026-12-25 补齐） | 78 / 78 通过 |
| P1-2 | 别名：51 条无别名条目全部补齐；主流叫法补进别名；全部条目补拼音 | 无别名条目 0 |
| P1-3 | 悬空 `from_family` 117 → 0；近义对 6 组合并（3 组保留并写明理由）；25 个画风化标签裁决 | `audit_data.py` 悬空引用 0 |
| P1-4 | 补写 11 条（蒸汽朋克、白描、唐卡、羊毛毡、衍纸、景泰蓝、湿版、锡版、色域、硬边、至上主义） | 条目 303 → 314 |
| P1.5 / ⑤ 许可 | 原「可商用」表述删除；125 条 MegaStyle 来源记录标注为仅研究与教育用途 | 用户决定：不商用（见第 3 节） |
| ② 题材分组 | 题材标签新增 `group`（6 个题材域） | 67 条全覆盖 |
| ④ 视觉要素（c） | 314 条写入 `visual_zh`（构图/色彩/光线/质感） | 构建必填校验通过 |
| ③ 分类 | 数字原生（像素/故障/复古）移入 A 支为 A4；D 改为「平面装饰与图形」独立大类；D 并入开关删除；bucket_map 4 条路由修正 | 页面检查 31/31 |
| 构建硬化 | 来源、变体处置、题材/修饰分组、from_family、visual_zh、图库映射的枚举与引用校验 | `build.py --check`：OK，6 条非阻断警告 |
| P2-1(b) 外链参考图 | 详情页可选显示 clio-style-preview 图库的参考图（72 条），带图源与「图片许可未声明」说明；页面开关默认开启，断网或加载失败自动隐藏 | `browser_p2.py` 通过（含断网降级、移动端无横向溢出） |
| P2-2 轻持久化 | localStorage `se.memo.v1`：收藏（≤200）、最近复制（≤8）、参考图开关；URL 深链 `#e=<id>`、搜索词 `?q=` | `browser_p2.py` 通过 |
| P2-3 无障碍与分享 | h1、meta description、og 标签、toast aria-live；2026-12-26 四 skill 审计补齐可见焦点、减动效、键盘展开与焦点保持、搜索播报、`?q=` 分享链接；本地 Lighthouse 三项 1.0（修复 `.etag` 对比度） | `lighthouse_gate.py` 通过（本地）；`browser_ui.py` 44 项含无障碍断言 |

## 2. 未完成与待复核

| 编号 | 缺口 | 证据（复现命令） | 下一步 |
|---|---|---|---|
| 覆盖（已处置） | 探针四词复核结案（2026-12-26）：琉璃、青绿山水、渐变网格、纸箱手工均已有落点条目（glazed-porcelain-ceramic-art、mineral-pigment-painting、flat-vector-illustration、paper-craft-fold-art），无需新增；浮世绘师、莫奈等名人别名已补（2026-12-25） | `coverage_probe.py` | 无。注：渐变网格中文查词首条仍为霓虹网格类条目、英文 gradient mesh 首条直达扁平矢量插画（已知小偏差，不为单个词改检索算法） |
| 覆盖·广度 | 独立检查的未命中里，多数是人名、IP、游戏与品牌名（按 AGENTS 只进别名，不必全补）。真正的概念缺口集中在两类：①摄影技法与镜头类（halation 光晕、cross process 交叉冲洗、bleach bypass 漂白旁路、kodachrome、fish-eye 鱼眼、dutch angle 荷兰角、butterfly lighting 蝴蝶光、backlit 逆光人像、night photography、selfie、vogue 杂志、cosplay、sitcom still）；②复古 3D 与游戏视觉（PS1 / N64 风格、partial wireframe、Unreal 渲染感）；另有 lowbrow / pop surrealism、caricature 漫画、hyperrealism 超写实、blacklight 黑光、lithography 石版画、topographic 等高线、tessellation 镶嵌、marble 大理石雕塑、giallo 与 grindhouse 海报、pin-up 女郎画、Corporate Memphis、kintsugi 金缮、Soviet poster | `tests/independent_coverage.py` | 已落数据（2026-12-26）：别名 138 + 新条目 7 + 修饰 3（荷兰角单开构图组）；clio 词元覆盖 85%，剩余 61 名以已裁定不收录项为主 |
| 覆盖·方法 | 探针 90 条是作者凭记忆写的，问的是作者已经想到的风格，所以结论有循环偏差；不能说是"社区常用"。下一步：以外部清单（clio 名称、3549 标题）为主，人工分类，而不是继续扩展手写探针 | 同上 | 已由 P0-A 首条相关率门禁替代（57 条人工标注）；外部清单 218 条分类已落地（2026-12-26：别名 138 + 新条目 7 + 修饰 3），剩余未覆盖为已裁定不收录项 |
| 覆盖·方法（已处置） | `criança` 与 `脏辫` 已从探针剔除（探针实现 88 词，2026-12-26 复测 88/88）；该手写探针已退役为历史附件，不再作覆盖门禁，覆盖改看首条相关率（P0-A，`tests/ref/top1_cases.json` 57 条）与外部清单人工分类 | `tests/coverage_probe.py`、`tests/bench_zero_result.py` | 无 |
| 基准 | 搜索基准 170 条（2026-12-26 两轮扩充：新条目/别名落点/新修饰/轻小说标签） | `tests/search_cases.json` | 后续新增条目时同步补用例 |
| P1-3 余项（已结案） | 同族高重叠对 5 组已人工复核（2026-12-26），全部保留、不合并 | `audit_data.py` 第 10 节 | 无。逐对理由：扁平矢量插画 vs 扁平企业插画（泛类 vs 人物弯肢专用子类）；日系厚涂绘画感 vs 赛璐璐厚涂结合（无描线纯厚涂 vs 平涂底+厚涂点缀）；巴洛克油画 vs 纪实风俗油画（聚光动势 vs 日常写实铺陈）；半写实二次元 vs 国风半写实CG（通用二次元体积 vs 仙侠CG建模质感）；高调棚拍摄影 vs 低调戏剧棚拍（明暗相反，Jaccard 假阳性）。audit §10 保留为报告项，阈值命中不自动触发合并 |
| P1-3 余项（已结案） | 题材标签 light-novel-illustration 已改写为格式标签：name_zh 轻小说封面插画、name_en light novel cover art、impression/texture 改为格式语义（竖版封面+标题留白），audit §7 复测 0/74 | `audit_data.py` 第 7 节 | 无。判定依据：标签层承载格式+典型完成度（先例：游戏宣传立绘、主视觉图、电视动画风），原字段的"插画风"表述读作越层风格短语，故改写而非删除/升格条目 |
| 构建警告（已清零） | 6 条 name_en 色彩词已去掉：cyberpunk-neon-noir、neon-grid-vaporwave-art、neon-particle-urban-art、lacquer-painting、high-key-studio-photography、albumen-print；旧名写入 aliases，搜索基准 46/46 不变 | `build.py --check` 警告 0 | 无 |
| P0-4 余项（已处置） | CI 已在 GitHub 实跑（2026-12-26 远端首推，旧基线）：build-and-smoke 与 browser 任务通过；lighthouse 失败于 CHROME_PATH 配置错误（env 指向存路径的文本文件本身，spawn EACCES），已修复并本地以同一错误配置复现验证 PASS（三项均 1.0） | `tests/lighthouse_gate.py`、`.github/workflows/ci.yml` | 统一历史（rebase 至远端 .gitignore 提交之上）推送后在 GitHub 复跑确认；actions 主版本同步升 v7、Node 升 24，消除 Node 20 弃用警告 |
| P0-4 余项（已解决） | 仓库已有完整提交历史，CI 的 `git diff --exit-code` 步骤有意义 | `git log --oneline` | 无（GitHub 实跑仍待推送后确认，见上行） |

## 3. 许可决定（已定）

- 用户决定（2026-12-25）：项目仅用于个人兴趣与研究教育，不商用，也不会用于商用。
- MegaStyle 来源的 125 条记录，官方条款限定为「研究与教育用途、不得用于商业或生产用途」。项目现在的用途不涉及商用，因此不需要改写数据。
- 外链参考图（P2-1）的范围：
  - 来源仅限 clio-style-preview 图库（`data/gallery_map.json` 声明）。该仓库代码为 MIT，但样图未声明许可，且 styles.json 描述归原作者所有、不在 MIT 范围内。
  - 只做热链接，不下载、不复制进仓库；每张图的说明文字注明图源与「图片许可未声明」；页面可关闭。
  - 未采用 civitai 的 ray-style-switching-extension 样图：社区反馈多条预览链接 404（未经本项目核实）、图片无许可声明、风格集不同（397 或 3549 条，与 clio 的 414 条不一致）、下载接口返回 307。
- 仍需保留：README「许可」与 `docs/provenance.md` 第 1 节的范围说明。若将来改变用途，三条路径见 `docs/provenance.md`。

## 4. 后续阶段

### P2 · 产品跃迁

| 编号 | 内容 | 状态 | 说明 |
|---|---|---|---|
| P2-1(c) | 结构化视觉要素 `visual_zh` | **已完成** | — |
| P2-1(b) | 可选外链参考图（clio 图库 72 条；Wikimedia Commons 关键词首条 11 条） | **已完成** | 见第 1 节与第 3 节；用户已接受外链；Commons 规则见 2026-12-25 决策 |
| P2-1(a) | 每条配 1 张自有样图（约 +3–5MB，WebP base64 内嵌） | **已否决** | 所有者已裁定不做自有样图：AI 生成有偏置、人工拍摄成本高；参考图只用真实来源三类（见第 1 节首行与《决策执行报告》§4） |
| P2-2 | 轻持久化：收藏、最近复制、深链 `#e=<id>`、参考图开关 | **已完成** | 见第 1 节 |
| P2-3 | 无障碍与分享，Lighthouse 进 CI | **已完成（CI 待实跑）** | `.github/workflows/ci.yml` 的 `lighthouse` 任务，门槛 ≥0.9；本地三项 1.0 |

### P3 · 维护与资产化

| 编号 | 内容 | 状态 | 说明 |
|---|---|---|---|
| P3-1 | 生产链归档：`scripts/` 的一次性导入脚本移入 `research/` | **已完成** | 已归档至 `research/`（见 §1 P3′）；保留作研究层重跑能力 |
| P3-2 | 移除 neat-freak 技能目录（`.agents/skills/neat-freak/`） | **延后**（用户：不急） | **删除性操作**，需要用户明确同意后再做 |
| P3-3 | 数据资产化：以受控词表发布（HF dataset / Zenodo） | **已移除（终审 D3 选项 A）**，正式发布另行拍板 | `data/*.json` 本身即数据集（origin 标记许可）；原 dataset 导出与 MCP 已删，需要时从 git 历史恢复 |
| P3-4 | 两个事实源（`styles.json`、`taxonomy.json`）的结构校验进 CI | **已完成（2026-12-26 改版）** | JSON Schema 方案随 dataset 移除；现由 `tools/build.py --check` 硬校验字段、唯一性、引用完整性与家族证据制 |

## 5. 决策日志

| 日期 | 决策 | 依据 |
|---|---|---|
| 2026-12-26 | 借鉴外部提示词手册 §12 动势与光学效果，横向层新增 5 项修饰：速度线与运动线、残影拖影（构图组）、光学色差、烛光照明、雾气氛围（光影色调组）；修饰总数 80→85；该手册 §11 场景/道具/风险分级与 §12 氛围情绪词不收（场景词与情绪词不构成可叠加技法属性，见准入标准第 4、5 条）；速度线源头条目 `manhwa-speed-action` 为韩漫完整配方，新修饰去题材绑定、只留线条动效本身 | 所有者批准的五项名单；规格 `work_data/motion-optics-modifiers-specs.json`（不入仓）；检索基准新增 8 例 `tests/search_cases.json` |
| 2026-12-26 | 「构图」组补齐四项修饰：仰拍视角、俯拍视角、对称构图、三分法构图（所有者批准的扩充名单；中心构图/负空间/广角/特写因与对称重叠或已有条目而不收）；修饰总数 76→80；顺带修物化脚本分组白名单缺「构图」（与 build/模板枚举同源） | 规格 `work_data/composition-modifiers-specs.json`（不入仓）；检索基准新增 4 例 `tests/search_cases.json` |
| 2026-12-26 | 四设计 skill（Vercel / Anthropic frontend-design / taste-skill / ui-ux-pro-max）对照审计并落地无障碍与 UX 批：可见焦点、减动效、跳过链接、条目/标题键盘可达、`aria-expanded` 同步与焦点保持、搜索 srCount 播报、`?q=` URL 同步、缺尺寸图片兜底、触控目标与小字底线；随后 neat-freak 收尾对齐文档 | 审计报告 `docs/reports/Style-Encyclopedia-skills审计与优化-2026-12-26.md`；验证：browser_ui 44/44、搜索基准 170/170、Lighthouse 三项 1.0 |
| 2026-12-26 | 第一性原理终审 D1–D6 全部采纳并执行：部署改走 Actions artifact；删 dataset/MCP 冻结实现；taxonomy 计数与条目标签退出源文件（payload 派生）；原作图本地优先；移动端截断修复；报告停止双份 html；以真实用户任务测试（上线后）替代自出题基准作为下一把尺子 | 终审报告 §3 实测：线上 404 未部署、原作远程中位 288 KB vs 本地 10 KB、29 提交中文档 churn 量化；逐批提交见 git log（b2dea60 起） |
| 2026-12-26 | 发布前整理提交历史：26 → 19 个提交，统一作者身份与 `<type>(<scope>):` 前缀，纯文档计数同步的碎提交并入相邻提交；内容零改动（`HEAD^{tree}` 整理前后同为 `275a9ba`） | 仓库即将公开，历史是给外人看的界面；三条不同的作者身份与每两小时一次「计数同步」提交只会稀释真正的变更。对照表见 `docs/reports/README.md` |
| 2026-12-26 | 项目边界收敛到仓库一个文件夹：四份实施报告与作者原始方案进 `docs/reports/`（原方案一字不改、只换位置），仓库外的一次性脚本/原型/截图删除；被引用的度量改为仓库内可复现（`tests/bench_zero_result.py`） | 「项目本身就是那个文件夹」——报告是证据不是产物，留在仓库外迟早与代码脱节；同时按 neat-freak 规则消灭所有指向不存在路径的文档引用 |
| 2026-12-25 | 近义对合并 6 组、保留 3 组，理由写入审读记录 | 逐条读全文后判定；Jaccard 为假阳性的两组保留 |
| 2026-12-25 | 25 个画风化标签：题材标签改为用途名词短语；保留 `tag` 池 | AGENTS 教义：tag name_en = 题材/用途名词短语 |
| 2026-12-25 | 视觉样本层先做 (c) 结构化文字 | 零成本，不依赖外部资源 |
| 2026-12-25 | D 支并入开关删除；像素/故障/复古归入 A4 | 用户同意；D 的配方由版式与平面构成定义 |
| 2026-12-25 | MegaStyle 125 条：暂不商用，保留范围说明 | 用户选择；项目非商用 |
| 2026-12-25 | 覆盖率缺口先于 P2 处理，且只用别名补齐（不新增条目、不改结构）；达到 83/90 后再开 P2 | agent 判定：16 个别名零结构风险，且 P2 的参考图与搜索都依赖别名质量；缺口中真正的新条目候选仍待确认 |
| 2026-12-25 | 接受外链参考图（clio 图库），AGENTS 与 README 的「零外链」承诺改为「仅可选外链参考图」 | 用户明确接受；默认开启、可关闭、断网降级；civitai 来源不用（见第 3 节） |
| 2026-12-25 | 确认 P2-2（轻持久化）与 P2-3（Lighthouse 进 CI）；P3-2 延后 | 用户指示 |
| 2026-12-25 | 覆盖缺口：按 agent 判断，对已有条目补别名 8 组（浮世绘师、莫奈、梵高、蒙克、沃霍尔、波洛克、马蒂斯、穆夏、tenebrism、Funko），搜索基准加 5 条；不新增条目 | 画家名与品牌名只进别名（AGENTS）；别名指向的条目需人工判断大致对应，Dalí 与 Corporate Memphis 未补（前者无对应条目，后者与 memphis 不完全等同） |
| 2026-12-25 | 参考图新增图源规则：Wikimedia Commons 等带明确许可元数据的公共库，仅限 CC0、公有领域、CC-BY、CC-BY-SA；热链接（不下载、不复制）；每张图记录作者、许可、来源页与署名；逐张核对图片体现该画风且链接可访问；图库数据结构须支持多图源 | 用户接受（第二轮）；搜索结果直接取第一张图不符合规则 |
| 2026-12-25 | 第一批 A 类新增 11 条（项目补写，tags 补写）：鱼眼镜头摄影、交叉冲洗胶片、漂白旁路胶片、光晕胶片光（B）；孔版印刷颗粒、复印机噪点（D1）；复古低模三维（PS1/N64 合并，A3）、积木玩具渲染（乐高为别名，A3）；太阳朋克（A1）；前拉斐尔派油画（C2）；夸张漫画像（A1）。按六项准入标准逐条核对，家族与分支字段从同家族现有条目复制 | 用户确认（按建议执行）；每条都有别名与搜索用例 |
| 2026-12-25 | 未决项的判断（不再等待用户）：①复古未来新增为一条（A4，`retrofuturism-illustration`），柴油朋克、原子朋克作为别名并入；生物朋克不收，视觉锚点与太阳朋克重叠且使用少 | 复古未来是 1950–80 年代未来想象的父类，多个清单都出现；拆成四条会过载 ②超写实不新增：它描述的是精细程度，不是风格，已由写实类条目与摄影条目承担 ③延时摄影作为长曝光光轨的别名：画面结果是运动轨迹，与长曝光一致 ④pixel sorting 作为像素错位故障的别名 |
| 2026-12-25 | C 类加入方式（用户指示：先明确怎么加）：①氛围与亚文化（暗黑学院风、田园小屋风、仙境精灵风、垃圾摇滚风、梦核、废墟过渡空间）→ 题材标签新题材域「氛围与亚文化」，origin 项目补写，from_family 留空；②低保真 → 修饰「复古劣化」，蓝调时刻 → 修饰「光影色调」；③情绪词（忧郁、诡异、孤独等）不收：没有可辨认的画面 | 氛围与亚文化是主题名词，不是可叠加的视觉处理，且 AGENTS 规定修饰的 name_en 不能写场景词；新题材域只改 `build.py` 的枚举，是唯一的结构改动 |
| 2026-12-25 | 新增 `pvc-collectible-rendering`（手办收藏光泽，A3，origin 项目补写，tags 补写）：用户确认；现有玩具类条目未覆盖带底座的 PVC/树脂收藏手办质感；无图 | 用户确认；别名含 手办、公仔、figure |
| 2026-12-25 | 3549 图源暂不采用（用户要求重新斟酌后复核）：两者都是为 Krea 2 Turbo 做的提示词库。clio：414 条，固定主体与种子，可直接对照，图片由 clio 作者用 Krea 2 Turbo 渲染，代码 MIT，描述文字归 u/Dear-Spend-2865。3549：Krea AI 公开 moodboard 目录的缩略图（CDN optim-images.krea.ai），主题各不相同，无法统一对照；文字由 Andro-Meta 重写（声明非官方）；图片无许可声明。按标题词元只能与 242 条无图条目中的 8 条对上，补充价值有限。结论：clio 仍是唯一外链图源；3549 若要用，须逐条人工核对。
| 2026-12-25 | 第二图源 Wikimedia Commons 落地（用户授权由 agent 选定来源）：`scripts/gallery_commons.py` 只取关键词搜索的第一条；取到后逐张目视核对，与技法不符的整条去掉、不换用后面的结果（剔除 8 条，理由记入 `gallery_map.rejected_commons`）；无结果或许可不合规的 25 条留空。保留 11 条，标注「关键词首条」，写明作者、许可与来源页 | 与 2026-12-25 第二轮规则一致（“直接取第一张不符合规则”，因此逐张核对）；首条的价值在于可复现，核对的价值在于不误导；Commons 的许可是逐文件标注的，所以可以机器核对 |
| 2026-12-26 | 内容补缺按六项准入标准过筛，25 条入库、6 类候选不入库（光绘并入变体、镜头色差与构图/打光手法归修饰、拍摄类短语无人名不可复制、低频流派、情绪词） | 准入标准见 `docs/coverage_candidates.md` 第 4 节；判断依据是「有人用 × 画面可辨认 × 不与现有重复 × 类型正确 × name_en 可复制 × 有上限」 |
| 2026-12-26 | 原作缩略图提交进仓库（首次突破「图片不入库」）：仅限 CC0/公有领域的博物馆开放接口（Cleveland Open Access、Art Institute of Chicago），只存 400px WebP 缩略图（平均 13 KB），在线优先、仓库兜底；每条在 `img/manifest.json` 与 `gallery_map.json` 里记录来源接口、来源页、馆藏号、作者、年代、材质、许可，`build.py --check` 强制校验，缺一项即构建失败 | 用户批准（第二轮）：在线资源会失效，需要兜底；同时要求来源可追溯，因此把 provenance 变成构建门槛而不是文档承诺 |
| 2026-12-26 | 图片按需加载：`loading="lazy"` + `decoding="async"` + 显式宽高；详情页默认折叠，冷启动实测 0 个图片请求 | 用户要求可见内容按需加载（尤其图片），不得一开站就拉几 MB |
| 2026-12-26 | 图源只加不减：clio 渲染与 Commons 关键词首条保留（未获得原作的条目仍用它们），新增的 `kind=original` 覆盖同一条目的旧渲染 | 原作优先是因为许可明确、可核对；旧来源仍能覆盖 49 条无处取原作的条目 |
| 2026-12-26 | 宁缺勿滥：12 条目视核对后确认公共领域库里没有合适的原作，直接留空，不换用第二候选 | 关键词检索的 `require` 过滤仍会让「木匣」「瓷碗」冒充「木刻」「瓷绘」；视觉核对是唯一可靠的闸门 |
| 2026-12-25 | 手办：不新增题材标签。`pvc-collectible-rendering` 已存在，并已在别名中收录“手办”，再建一条标签会与之重复 | 用户选了“题材标签”，但选项基于“尚无手办条目”的前提；前提不成立，因此保持现状 |
| 2026-12-25 | 复古未来英文名 `retrofuturism illustration` 改为 `retrofuturist aesthetic`；条目 id 不变（id 永不变更） | AGENTS：name_en 不含媒介词 |
| 2026-12-25 | C 类题材标签的英文名（如 cottagecore、fairycore、dreamcore、grunge）保留 | 题材标签的名称就是题材名词，“aesthetic”仅作名词补语，不构成完整画风定义（AGENTS 只禁止 `... style rendering` 式写法）；这些名称要靠题材词被搜到，改掉会丢失检索依据 |
| 2026-12-25 | clio 映射脚本迁入仓库 `scripts/build_clio_gallery_map.py`；清单从公开地址取得并缓存到 `work_data/`（已忽略），不再依赖 /tmp | 产物可复现；输出与旧映射逐条一致（83 条） |
| 2026-12-25 | 探针剩余未命中的处理：青绿山水补到岩彩矿物颜料画（石青石绿设色，同一矿物色配方）；浮世绘师补到浮世绘木版画（画师身份，指向同一流派）；琉璃（无对应画风，彩色玻璃镶嵌不同工艺）、渐变网格（矢量工具功能，不是画风）、纸箱手工（材料工艺，无稳定视觉配方）不补，硬凑会误导搜索；criança 与脏辫不是风格词，已从探针中剔除 | agent 判定：别名只在指向的配方确实相同时补；不新增条目（新条目需 4 个可区分配方）；搜索用例 +2（78 条） |
| 2026-12-25 | Lighthouse 门槛 ≥0.9（无障碍、最佳实践、SEO）；修复 `.etag` 对比度 | 本地实测三项 1.0 |

## 6. 验证命令（统一入口）

```bash
python3 tools/build.py --check        # 结构与引用校验（失败即阻断）
python3 tools/build.py                # 生成 index.html
python3 tests/smoke.py                # 许可范围、产物同步、参考图本地副本、内联 JS 语法
python3 tests/audit_data.py           # 数据审计（报告）
python3 tests/coverage_probe.py       # 覆盖率探针（报告）
# 浏览器与 Lighthouse 检查（需先：python3 -m http.server 8010 --bind 127.0.0.1，在仓库根目录执行）
pip install playwright && python3 -m playwright install chromium
python3 tests/browser_ui.py
python3 tests/browser_search.py
python3 tests/browser_p2.py           # P2：参考图、收藏、最近复制、深链、断网降级、移动端
python3 tests/browser_search_cases.py # 搜索基准（182 条，门槛 90%）
SE_URL=http://127.0.0.1:8010/index.html python3 tests/bench_zero_result.py # 零结果率（≤15%）+ 首条相关率（Top1≥85%/Top3≥95%）
CHROME_PATH=/path/to/chrome python3 tests/lighthouse_gate.py   # 需要 npx 与 Chrome
```

## 7. 维护规则提醒

- 分类结构只在 `data/taxonomy.json` 定义；源文件不存计数，条目不存 branch_label/sub_label（均构建派生）。
- 合并、删除、大类调整须用户确认。
- 新增条目必须写明 `origin`，且与实际来源一致；IP/品牌/艺术家名只进别名。
- 外链图片只允许 `data/gallery_map.json` 声明的来源（clio 图库、Wikimedia Commons）；再新增图源须用户确认。
- 每次数据变更后同步：README 计数、`docs/provenance.md`、`AGENTS.md`、本文件第 0 节。
