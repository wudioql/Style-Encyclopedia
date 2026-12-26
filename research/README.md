# 研究与归档脚本

这里的脚本是**一次性生产链**的存档，用来把 MegaStyle 候选池加工成当前这份数据。它们不参与日常构建，也不需要每次改动后重跑：

| 脚本 | 作用 |
|---|---|
| `download_sources.py` | 下载候选池原始文件到 `work_data/`（已 gitignore） |
| `extract_buckets.py` | 按关键词把候选切成桶 |
| `analyze_buckets.py` | 统计桶分布，产出家族候选 |
| `screen_candidates.py` | 按显式规则筛选候选成规格（Spec） |
| `materialize_specs.py` | 把规格物化成条目，并入 `data/styles.json` |

**仍在用的脚本留在 `scripts/`**（会随站点更新而重跑）：

| 脚本 | 作用 |
|---|---|
| `fetch_style_images.py` | 按 `data/image_queries.json` 从博物馆开放接口取公有领域原作，压成 400px WebP |
| `build_clio_gallery_map.py` | 重建 clio-style-preview 渲染图的映射 |
| `gallery_commons.py` | 取 Wikimedia Commons 关键词首条（逐张人工核对） |

完整流程说明见 `docs/production.md`。归档脚本保留是为了「这套数据是怎么来的」可复现，不是为了继续跑。
