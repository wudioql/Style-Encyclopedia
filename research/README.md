# 研究与归档脚本

这里只保留仍在用的一个脚本。原 MegaStyle 候选池生产链（下载/切桶/路由/筛选，共 7 个一次性脚本）已于 2026-12-26 移除，需要时从 git 历史恢复；完整流程见 `docs/production.md`。

| 脚本 | 作用 |
|---|---|
| `materialize_specs.py` | 把手写规格（Spec）校验后物化进 `data/styles.json` 并重建站点；失败闭合（任一校验失败则什么都不写），`--dry-run` 先预检 |

**仍在用的图源脚本留在 `scripts/`**（会随站点更新而重跑）：

| 脚本 | 作用 |
|---|---|
| `fetch_style_images.py` | 按 `data/image_queries.json` 从博物馆开放接口取公有领域原作，压成 400px WebP |
| `build_clio_gallery_map.py` | 重建 clio-style-preview 渲染图的映射 |
| `gallery_commons.py` | 取 Wikimedia Commons 关键词首条（逐张人工核对） |

`data/bucket_map.json`（桶名显式路由表）是历史配置，随仓库保留作记录，不再有脚本消费它。
