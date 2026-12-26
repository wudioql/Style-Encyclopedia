# 第二阶段实施报告 · 第二批：内容、移动端、数据集、许可、瘦身

> 证据说明：本文引用的 `/home/user/audit2/` 等路径是写作时的本地路径，已于 2026-12-26 清理；度量改由 `tests/` 下的脚本复现，内嵌截图保留在 HTML 版。见 `docs/reports/README.md`。

**日期** 2026-12-26 · **仓库** `/home/user/Style-Encyclopedia` · **提交** `6d4416b` `f9a1cd3` `e316603` `7bac039` + 两次 chore
对应《第一性原理复审》§5 的 P1-1、P1-2、P2-1、P2-2、P3。第二批全部完成，全套测试绿。

---

## 1. P1-1 内容补缺：327 → 352 条（+25）

按 `docs/coverage_candidates.md` 第 4 节的六项准入标准逐条过筛，25 条入库，**全部沿用现有家族**（不新建家族，避免选择过载）：

| 家族 | 新增 |
|---|---|
| A4 复古数字与故障 | 显像管扫描线、VHS 录像带劣化、数据摩什压缩失真、字符画网格、单比特抖动渲染 |
| A3 材质特效 | 红蓝立体分色 |
| B 纪实·时尚·光学实验 | 多重曝光叠影、超广角透视 |
| B 暗房与古典工艺 | 针孔摄影、铂金印相、画意摄影柔焦 |
| C1 东方传统 | 新版画、哥特祭坛画 |
| C2 古典油画与学院 / 现代艺术运动 | 风格主义拉长人体、达达拼贴、素人艺术、哈德逊河画派、光亮派、象征主义、日本主义、色调主义、社会主义现实主义 |
| D1 平面装饰与图形 | 工艺美术运动、风格派网格、迷幻海报 |

**没入库的**（都写进了 `coverage_candidates.md` 第 6 节）：光绘并入「长曝光光轨」作折叠变体（同族 `name_en` 词元 Jaccard 0.6，视觉结果重叠）；镜头色差、荷兰角、仰俯拍、蝴蝶光改判为「修饰层」，不占条目位；自拍/vogue/cosplay 类短语的 `name_en` 离不开拍摄对象；低频流派与情绪词不收。

验证：`--check` 计数 352 / 67 / 73 / 77 / 77，家族 ≥4 条规则仍满足；搜索用例 78 → 111 条，**111/111 通过**。

---

## 2. P1-2 移动端信息架构 + 修一个真 bug

改了什么（390 / 320 / 768 / 1180 四档实测）：

- 顶栏压缩为图标按钮（☰ / ↑），上下文条按钮按断点切换文案（展开全部 ↔ 展开）；触控目标 36–40px。
- 抽屉宽度 `min(88vw,340px)`，树行 38px；面包屑占位从一长句改为「大纲总览」或「搜索「水彩」」。
- **修掉一个一直存在的 bug**：家族跳转与深链 `#e=<id>` 在重渲染后会落空（点击后停在顶部）。原因是 `scrollIntoView` 在布局稳定前调用。现在统一走 `scrollToEl()`：算绝对位置 + rAF/90ms/320ms 三次校正 + 目标短暂高亮。桌面与移动端都实测落在吸顶条下方 103px。

| 检查 | 结果 |
|---|---|
| 横向溢出（320 / 390 / 768 / 1180） | 0 |
| `browser_ui.py` | 31 / 31 |
| `browser_search.py` / `browser_p2.py` | ALL PASS |
| 家族跳转落点 | 标题在 y=103（吸顶条之下） |

---

## 3. P2-1 数据集 + MCP：让这份数据能被别人消费

构建时同时导出 `dataset/`（与 `index.html` 同级，CI 校验无漂移）：

| 文件 | 内容 |
|---|---|
| `styles.json` | 352 条风格 + 67 修饰 + 73 题材 + 分类骨架 + 许可声明（420 KB） |
| `schema.json` | JSON Schema draft 2020-12，`$defs` 区分 style / modifier / content_tag |
| `presets.json` | 每条风格的「可复制短语」+ 4 套平台模板（generic / midjourney / stable_diffusion / comfyui）。**不编造** steps、cfg、采样器——不同模型差异太大 |
| `styles-commercial.json` | 可商用子集（见第 4 节） |

`mcp/server.py`：零依赖 stdio JSON-RPC，5 个工具，检索规则与网页端同源（中文二元组 + 字段加权 BM25 + 拼音子串）：

```
$ echo '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"compose_prompt",
        "arguments":{"style_ids":["crt-scanline-render"],"modifier_ids":["blue-hour-twilight-lighting"],"subject":"a cat"}}}' | python3 mcp/server.py

组合：显像管扫描线 + 修饰 蓝调时刻光
正向：a cat, horizontal scanline overlay, phosphor glow bloom, slight color fringe, dark vignette corners,
      low resolution raster, soft deep blue ambient light, cool shadows, warm practical light accents,
      gentle twilight gradient
负向：low quality, blurry, watermark
```

测试：`tests/test_dataset.py` 16 项（schema 校验、与 `data/` 无漂移、许可与受限数、预设覆盖、不编造参数）、`tests/test_mcp.py` 12 项（握手、工具清单、五个工具实际返回、未知 id 与未知方法的降级）全绿。CI 增两步。

---

## 4. P2-2 许可流：从「文档承诺」变成「结构约束」

- 网页详情：125 项 MegaStyle 来源记录带红色标记「许可受限 · 仅研究与教育用途，商用前须剔除」。
- 数据集：每条记录派生 `commercial_ok`（由 `origin` 推出，不手填），顶层另有 `restricted_ids` 与 `restricted_counts`（条目 110 / 修饰 7 / 档案 8）。
- 构建同时产出 `dataset/styles-commercial.json`：**242 条风格 + 60 项修饰，零受限记录**，与全量文件共用同一份 schema，直接拿去商用即可，不需要自己筛。
- 断言：可商用文件里不存在 `commercial_ok=false` 的记录；两份文件都通过同一 schema。

---

## 5. P3 瘦身

- 五个一次性生产链脚本 `git mv` 到 `research/`，新增 `research/README.md` 说明「存档不参与构建」；`scripts/` 只留还在用的三个图源脚本；AGENTS / README / production.md 与脚本自身 docstring 路径同步。
- `git gc --prune=now`：`.git` **6.7 MB → 2.5 MB**。
- 工作树现状：`img/` 1.1 MB、`dataset/` 993 KB、`index.html` 491 KB，合计 6.0 MB。

---

## 6. 全套验收（一条条跑出来的）

```
python3 tools/build.py --check
  check OK: entries 352, modifiers 67, content_tags 73, variant_aliases 77, variant_archive 77
  by_branch={A:162 B:54 C:112 D:24} images={render:45, keyword:4, original:82} warnings=0
python3 tests/smoke.py            OK: 0 failing        (13 → 21 项，含图片与来源断言)
python3 tests/test_dataset.py     OK: 0 failing        (16 项)
python3 tests/test_mcp.py         OK: 0 failing        (12 项)
tests/browser_ui.py               31/31 passed
tests/browser_search.py           ALL PASS
tests/browser_p2.py               ALL PASS
tests/browser_search_cases.py     111/111 = 100.0%
```

`file://` 直开同样验过：搜索可用；原作在线加载正常（`naturalWidth=705`）；屏蔽博物馆 CDN 后自动回落到 `img/ukiyo-e-woodblock.webp`（`data-fallback=1`，`naturalWidth=313`）；控制台零错误。

---

## 7. 现在的状态与下一步

方案 §5 的 P0/P1/P2/P3 全部落地。还剩两件可选的后续：

1. **给新条目配图**：25 条新条目暂无参考图，多数（CRT、datamosh、ASCII、de Stijl 之类）在公共领域库里找不到合适原作，能补的大概是哈德逊河画派、光亮派、色调主义、象征主义、达达、哥特祭坛画这几条写实/版画类，做法与 P0-2 相同（手挑馆藏号 + 逐张目视核对）。
2. **覆盖率再探一次**：新增 25 条后重跑 `tests/independent_coverage.py` 与 `coverage_probe.py`，看缺口是否收敛到摄影与复古数字两类。
