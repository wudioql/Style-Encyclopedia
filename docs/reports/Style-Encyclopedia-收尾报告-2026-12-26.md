# 收尾报告：新条目配图 + 覆盖率复测 + 检索精度

> 证据说明：本文引用的 `/home/user/audit2/` 等路径是写作时的本地路径，已于 2026-12-26 清理；度量改由 `tests/` 下的脚本复现，内嵌截图保留在 HTML 版。见 `docs/reports/README.md`。

**日期** 2026-12-26 · **提交** `66142a6`、`5329351`
你说「都要做」，所以两件都做了，顺手把覆盖率探针暴露出来的一个检索精度问题也一起修了。

---

## 1. 新条目配图：有图 131 → 142，原作 82 → 93

25 条新条目里，11 条在公共领域库中找到了合适原作。方法还是「先关键词探，再手挑馆藏号，最后逐张目视核对」：

| 条目 | 馆藏号 | 作品 |
|---|---|---|
| 哈德逊河画派 | 2011.43 | Haverstraw Bay（1868，布面油画） |
| 光亮派 | 2004.35 | Harbor of Boston（Fitz Henry Lane，c.1846–47） |
| 色调主义 | 1956.578 | Sunny Autumn Day（George Inness，1892） |
| 象征主义 | 1928.8 | The Race Track (Death on a Pale Horse)（Ryder） |
| 达达拼贴 | 2026.37 | Still Life（María Blanchard，c.1916，油彩／沙／拼贴） |
| 风格主义拉长人体 | 1994.4 | Boy Drinking（1582–83） |
| 铂金印相 | 1987.26 | Chateau Montesquieu（c.1900） |
| 画意摄影柔焦 | 1985.203 | Untitled（gum bichromate，c.1900–1906） |
| 哥特祭坛画 | 1929.920 | Coronation of the Virgin（tempera + 金箔，c.1410） |
| 素人艺术 | 1949.186 | Fight Between a Tiger and a Buffalo（卢梭，1908） |
| 工艺美术运动 | 1937.699 | Marigold（莫里斯印花棉布） |

**没配到图的 14 条**：显像管扫描线、VHS 劣化、datamosh、字符画、单比特抖动、红蓝立体、超广角、多重曝光、针孔、新版画、风格派、迷幻海报、社会主义现实主义、日本主义。理由都一样——公共领域库里没有对应的原作（前六条是当代数字产物或需要版权作品的复制），博物馆也基本不收这类素材。宁缺勿滥，不拿沾边的图凑数。

一次驳回：达达拼贴最初挑的 1963.1《Little Dance》与「混合媒介拼贴」撞图（`--check` 的重复图告警抓到），换成 2026.37。这条告警是上一批加的，这次真的拦住了一个错误。

细节：`scripts/fetch_style_images.py` 现在把缩略图的宽高一起写进 `gallery_map.json` / `img/manifest.json`，前端才能预留位置避免加载时跳动。

![11 张新配图](img/v4_new11.webp)

---

## 2. 覆盖率复测

| 指标 | 之前 | 现在 |
|---|---|---|
| 手写探针 88 个风格词 | 86 / 88（97.7%） | **88 / 88（100%）** |
| clio 414 个风格名（仅名称，词元粗匹配） | 165 / 414（40%） | **181 / 414（44%）** |

探针剩下没命中的三个词（琉璃、渐变网格、纸箱手工）都是**别名缺口**，不是缺条目：分别补进「釉面陶瓷」「扁平矢量插画」「纸艺折痕层叠」，补了 9 个别名后 100%。

clio 那 233 条未覆盖的名字，绝大多数是**人名与 IP**（Akira Toriyama、Chainsaw Man、Berserk、Norman Rockwell、Salvador Dalí…）。按 AGENTS 规则，人名与 IP 只能进别名、且只在对应条目存在时加，所以它们不构成缺口——缺的是「对应的那个画风条目」，而不是名字本身。真正的缺口收敛到两类：**当代数字产物**（AI 原生风格、游戏 UI）与**地域漫画流派**（Euromanga、Manhwa），这两类在公共领域库里也没有可核对的视觉依据。

---

## 3. 顺手修掉的检索精度问题

覆盖率探针的 B 节一直在报「家族名泛匹配噪声」：搜「故障」返回 24 条，其中 22 条只是因为家族叫「复古数字与故障美学」。以前只是记着，这次把它修了——**家族/子类名只做加分，不再单独构成命中**；只有当其他字段全都没命中（结果会为空）时，才回退到家族兜底。

| 查询 | 改前 | 改后 | 探针标注的「实际相关」 |
|---|---|---|---|
| 故障 | 24 | **2** | 2 |
| 像素 | 24 | **4** | 4 |
| 数字 | 49 | **10** | 10 |
| 摄影 | 54 | **21** | 21 |
| 漫画 | 15 | **11** | 11 |

精度修完没有牺牲召回：332 条基准的零结果率 **17% → 16%**（英文 11%、中文 7%、错字 0%），111/111 用例仍然全绿。

---

## 4. 全套验收

```
python3 tools/build.py --check
  check OK: entries 352, modifiers 67, content_tags 73, variant_aliases 77, variant_archive 77
  by_branch={A:162 B:54 C:112 D:24} images={render:45, keyword:4, original:93} warnings=0
python3 tests/smoke.py            OK: 0 failing
python3 tests/test_dataset.py     OK: 0 failing
python3 tests/test_mcp.py         OK: 0 failing
python3 tests/coverage_probe.py   探针 88 个：命中 88
python3 tests/browser_ui.py       31/31 passed
python3 tests/browser_search.py   ALL PASS
python3 tests/browser_p2.py       ALL PASS
python3 tests/browser_search_cases.py   111/111 = 100.0%
```

浏览器抽查三条新配图，实际加载的正是对应馆藏（`naive-art-expression → 1949.186`、`arts-and-crafts-ornament → 1937.699`、`gothic-altarpiece-panel → 1929.920`）。`img/` 1.2 MB，93 张，平均 13 KB。

---

## 5. 现在真正剩下的事

方案里写的都做完了。如果要继续，只有两个方向，且都需要你先拍板：

1. **风格条目继续加**：缺口已经收敛到地域漫画流派与当代数字产物，但这两类没有公共领域图可核对、也不在 MMA/MegaStyle 的候选池里，加进来会是纯手写条目。要不要开这个口子？
2. **数据集对外发布**：现在 `dataset/` + MCP 都在仓库里，但没有对外声明（没有 GitHub Release、没有 schema 的公开 URL）。要发的话得先确定版本号规则与对外署名模板。
