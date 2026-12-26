# Style Encyclopedia · 公开数据集

由 `data/styles.json` 与 `data/taxonomy.json` 构建生成，**不要手改这个目录里的文件**：改 `data/`，然后 `python3 tools/build.py`。

> **状态（2026-12-26）**：本目录与 `mcp/server.py` 已冻结为 experimental——不单独发文、不维护版本号、检索规则不再随网页端同步更新。构建仍顺带导出以保持产物一致，CI 中相关测试为 non-blocking。正式对外发布时再行解冻。

| 文件 | 内容 |
|---|---|
| `styles.json` | 全部 360 条风格 + 76 项修饰 + 74 个题材标签 + 分类骨架 + 许可声明 |
| `schema.json` | JSON Schema（draft 2020-12），校验上面这份数据集 |
| `presets.json` | 生成器拼接约定 + 4 套平台模板（不含逐风格数据，避免第二个真相源） |
| `styles-commercial.json` | **可商用子集**：剔除全部 MegaStyle 来源记录（即风格 360 → 250、修饰 7 项被剔除），结构同上 |

## 数据结构（每条风格）

```json
{
  "id": "shin-hanga-woodblock",
  "name_zh": "新版画",
  "name_en": "shin hanga woodblock",
  "impression_zh": "用浮世绘的技法画现代风景：夜色里的灯、雪与月，渐变晕染干净利落，气氛安静抒情。",
  "texture_phrase_en": "shin hanga woodblock print, bokashi gradient sky, fine keyblock linework, lyrical night scene",
  "aliases": ["新版画", "新浮世绘", "shin-hanga", "new woodblock print", "xinbanhua"],
  "branch": "C", "sub_id": "C1", "family": "日本传统·浮世绘与琳派",
  "tags": [], "variants": [],
  "visual_zh": {"构图": "竖幅景深", "色彩": "冷蓝渐变", "光线": "夜色与灯火", "质感": "木版渐变"},
  "origin": "常识补全"
}
```

- `impression_zh` 是给人看的观感描述；`texture_phrase_en` 是给模型看的、可直接复制的短语（不含主体、不含具体色名）。
- `aliases` 同时收中文口语说法、英文同义词与拼音整串（`xinbanhua`），检索对拼音做子串匹配。
- `variants` 是折叠进来的近义条目，只有名称索引，全文在仓库内 `data/styles.json` 的 `variant_archive`。

## 校验

```bash
python3 tools/build.py --check      # 计数、唯一性、家族≥4 条、图片许可
python3 tests/test_dataset.py       # 本目录三个文件：schema 校验 + 与 data/ 无漂移 + 许可声明
```

## 许可

数据整体为 **CC BY 4.0**，但标记 `origin: "MegaStyle 筛选改写"` 的 **125 项**（条目 110、修饰 7、变体档案 8）源自 MegaStyle 数据集，其官方条款只允许研究与教育用途；商业或生产用途须先剔除这些记录。为此每条记录都带 `commercial_ok` 布尔值，顶层另有 `restricted_ids`（风格）与 `restricted_counts`（三个池子的数量）；直接拿 `styles-commercial.json` 就是已剔除的版本，不需要自己筛。署名建议：

```
Style Encyclopedia · 画风百科（CC BY 4.0；MegaStyle 来源记录受限）
```

## 在 AI 客户端里直接用（MCP）

仓库自带一个零依赖的 MCP server（stdio JSON-RPC），把这份数据接到 Claude Desktop / Cursor 等客户端：

```json
{
  "mcpServers": {
    "style-encyclopedia": {
      "command": "python3",
      "args": ["/绝对路径/Style-Encyclopedia/mcp/server.py"]
    }
  }
}
```

提供 5 个工具：`search_styles`（中英文/别名/拼音检索）、`get_style`（取完整记录）、`list_families`（看覆盖面）、`compose_prompt`（风格 + 修饰组装提示词）、`random_style`（随机抽一条，可按大类/家族过滤）。
