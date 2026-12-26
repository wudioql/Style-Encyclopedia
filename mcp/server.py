#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Style Encyclopedia MCP server (stdio, stdlib only).

暴露五个工具（experimental，2026-12-26 起冻结：检索规则不再与网页端同步更新，两端结果可能不一致），让 Claude Desktop / Cursor / 任何 MCP 客户端直接检索这份画风数据：
  search_styles   按关键词（中/英/别名/拼音）检索风格，返回 id、名称、可复制短语
  get_style       取一条风格的完整记录（含变体、别名、观感、质感短语）
  list_families   列出大类 / 子类 / 家族结构
  compose_prompt  把风格 + 修饰组装成一段可直接粘贴的提示词
  random_style    随机抽一条风格（可按大类/家族过滤）

启动（Claude Desktop 配置示例）：
  {"mcpServers": {"style-encyclopedia": {"command": "python3",
    "args": ["/绝对路径/Style-Encyclopedia/mcp/server.py"]}}}

协议：JSON-RPC 2.0，每行一条消息（MCP stdio 传输）。数据来自 dataset/styles.json。
"""
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "dataset" / "styles.json"
PROTOCOL = "2024-11-05"

# 字段权重与网页端保持一致（名称 4.0 / 别名 2.5 / 变体 1.8 / 题材 1.2 / 质感 1.0 / 家族 0.8 / 观感 0.7）
FIELDS = [("name_zh", 4.0), ("name_en", 4.0), ("aliases", 2.5), ("variants", 1.8),
          ("tags", 1.2), ("texture", 1.0), ("ctx", 0.8), ("impression", 0.7)]
K1, B = 1.2, 0.5
CJK = re.compile(r"^[\u4e00-\u9fff]+$")


def load_data():
    with open(DATA_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def field_text(d, f):
    if f == "name_zh": return d.get("name_zh") or ""
    if f == "name_en": return d.get("name_en") or ""
    if f == "aliases": return " ".join(d.get("aliases") or [])
    if f == "variants": return " ".join((v.get("name_zh") or "") + " " + (v.get("name_en") or "")
                                        for v in d.get("variants") or [])
    if f == "tags": return " ".join(d.get("tags") or [])
    if f == "texture": return d.get("texture_phrase_en") or ""
    if f == "ctx": return " ".join(x for x in (d.get("family"), d.get("sub_label")) if x)
    if f == "impression": return d.get("impression_zh") or ""
    return ""


def tokenize(text):
    """中文不分词：整段 + 字符二元组；英文按词。与网页端同一套规则。"""
    out = []
    for m in re.finditer(r"[\u4e00-\u9fff]+|[a-z0-9][a-z0-9.'-]*", (text or "").lower()):
        w = m.group(0)
        if CJK.match(w):
            out.append(w)
            out.extend(w[i:i + 2] for i in range(len(w) - 1))
        else:
            out.append(w)
    return out


class Index:
    def __init__(self, data):
        self.data = data
        self.docs = data["styles"]
        self.fields = []
        for name, weight in FIELDS:
            post = [dict() for _ in self.docs]
            df = {}
            lens = []
            for i, d in enumerate(self.docs):
                toks = tokenize(field_text(d, name))
                tf = {}
                for t in toks:
                    tf[t] = tf.get(t, 0) + 1
                for t in tf:
                    df[t] = df.get(t, 0) + 1
                post[i] = tf
                lens.append(len(toks))
            avg = max(1.0, sum(lens) / max(1, len(self.docs)))
            self.fields.append({"name": name, "w": weight, "post": post, "df": df, "len": lens, "avg": avg})
        # 拼音别名是整串（shihuafayunranshuicai），用户只打 shuicai → 子串命中兜底
        self.pinyin = ["|".join(a for a in (d.get("aliases") or []) if re.fullmatch(r"[a-z ]+", a)) for d in self.docs]

    def score(self, query):
        groups = [g for g in (query or "").lower().split() if g]
        if not groups:
            return []
        N = len(self.docs)
        hits = []
        for i in range(N):
            total, matched = 0.0, 0
            for g in groups:
                toks = tokenize(g)
                best = 0.0
                py = 0.0
                for f in self.fields:
                    tf = f["post"][i]
                    norm = 1 - B + B * (f["len"][i] / f["avg"])
                    for t in toks:
                        n = tf.get(t)
                        if not n:
                            continue
                        idf = math.log(1 + (N - f["df"].get(t, 0) + 0.5) / (f["df"].get(t, 0) + 0.5))
                        v = idf * (n * (K1 + 1)) / (n + K1 * norm) * f["w"]
                        if v > best:
                            best = v
                if not best:
                    for t in toks:
                        if len(t) >= 4 and t.isalpha() and t in self.pinyin[i]:
                            py = 5.0 * (0.6 + min(4, len(t)) / 10)
                            break
                s = best or py
                if s:
                    matched += 1
                    total += s
            if matched == len(groups):
                hits.append((total, i))
        hits.sort(reverse=True)
        return [(self.docs[i], score) for score, i in hits]


IDX = None


def idx():
    global IDX
    if IDX is None:
        IDX = Index(load_data())
    return IDX


# ----------------------------- tools -----------------------------
def tool_search_styles(args):
    q = str(args.get("query", "")).strip()
    limit = max(1, min(50, int(args.get("limit", 8))))
    if not q:
        return "需要 query 参数（中文名、英文名、别名或拼音，可空格分隔多个词）。"
    hits = idx().score(q)[:limit]
    if not hits:
        return f"没有匹配「{q}」的风格。试试更短的关键词，或英文名（如 watercolor、pixel）。"
    lines = [f"「{q}」命中 {len(hits)} 条："]
    for d, _ in hits:
        lines.append(f"- {d['id']}｜{d['name_zh']}（{d['name_en']}）｜{d['branch']} / {d['family']}\n"
                     f"  {d['impression_zh']}\n  短语：{d['texture_phrase_en']}")
    return "\n".join(lines)


def tool_get_style(args):
    sid = str(args.get("id", "")).strip()
    for d in idx().docs:
        if d["id"] == sid:
            parts = [f"{d['name_zh']}（{d['name_en']}） · {d['id']}",
                     f"位置：{d['branch']} 支 / {d.get('sub_label', '')} / {d['family']}",
                     f"观感：{d['impression_zh']}",
                     f"短语：{d['texture_phrase_en']}"]
            if d.get("visual_zh"):
                parts.append("画面：" + "；".join(f"{k} {v}" for k, v in d["visual_zh"].items()))
            if d.get("aliases"):
                parts.append("别名：" + "、".join(d["aliases"]))
            if d.get("variants"):
                parts.append("变体：" + "；".join(f"{v['name_zh']}（{v.get('name_en', '')}）" for v in d["variants"]))
            parts.append(f"来源：{d.get('origin', '')}")
            return "\n".join(parts)
    near = [d["id"] for d, _ in idx().score(sid)[:3]]
    return f"没有 id 为「{sid}」的条目。{'相近的有：' + '、'.join(near) if near else '可用 search_styles 先搜一下。'}"


def tool_list_families(args):
    data = idx().data
    lines = ["大类 / 子类 / 家族（括号内为条目数）："]
    for b in data["taxonomy"]["branches"]:
        lines.append(f"{b['id']} {b['label']}（{b['count']}）")
        for sg in b.get("subgroups") or []:
            lines.append(f"  {sg['label']}（{sg['count']}）")
            for f in sg.get("families") or []:
                lines.append(f"    - {f['name']}（{f['count']}）")
    lines.append(f"横向层：修饰 {data['counts']['modifiers']} 项 / 题材标签 {data['counts']['content_tags']} 个")
    return "\n".join(lines)


def tool_compose_prompt(args):
    ids = args.get("style_ids") or ([args["style_id"]] if args.get("style_id") else [])
    mods = args.get("modifier_ids") or []
    subject = str(args.get("subject", "")).strip()
    data = idx().data
    by_id = {d["id"]: d for d in data["styles"]}
    mod_by_id = {m["id"]: m for m in data["modifiers"]}
    missing = [i for i in ids if i not in by_id] + [i for i in mods if i not in mod_by_id]
    if missing:
        return "找不到这些 id：" + "、".join(missing) + "。先用 search_styles 查准确 id。"
    if not ids:
        return "至少给一个 style_id。"
    style_txt = ", ".join(by_id[i]["texture_phrase_en"] for i in ids)
    mod_txt = ", ".join(mod_by_id[i]["texture_phrase_en"] for i in mods)
    positive = ", ".join(x for x in [subject, style_txt, mod_txt] if x)
    names = " + ".join(by_id[i]["name_zh"] for i in ids)
    mod_names = "、".join(mod_by_id[i]["name_zh"] for i in mods)
    out = [f"组合：{names}" + (f" + 修饰 {mod_names}" if mod_names else ""),
           f"正向：{positive}",
           "负向：low quality, blurry, watermark",
           "提示：短语按“画面特征”描述，不含主体；主体请自行替换 subject。"]
    return "\n".join(out)


def tool_random_style(args):
    data = idx().data
    pool = data["styles"]
    if args.get("branch"):
        pool = [d for d in pool if d["branch"] == str(args["branch"]).upper()] or pool
    if args.get("family"):
        pool = [d for d in pool if args["family"] in d["family"]] or pool
    d = random.choice(pool)
    return f"{d['name_zh']}（{d['name_en']}） · {d['id']}\n{d['impression_zh']}\n短语：{d['texture_phrase_en']}"


TOOLS = [
    {"name": "search_styles",
     "description": "按关键词检索画风。支持中文名、英文名、别名、拼音片段；多个词用空格分隔并需同时命中。",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string", "description": "关键词，如「水彩」「赛博朋克」「shuicai」「cel shading」"},
         "limit": {"type": "integer", "description": "返回条数，默认 8，最大 50", "minimum": 1, "maximum": 50}},
         "required": ["query"]},
     "handler": tool_search_styles},
    {"name": "get_style",
     "description": "取一条画风的完整记录：观感、画面四要素、可直接复制的英文质感短语、别名与变体。",
     "inputSchema": {"type": "object", "properties": {"id": {"type": "string", "description": "条目 id，如 water-bloom-watercolor-painting"}},
                     "required": ["id"]},
     "handler": tool_get_style},
    {"name": "list_families",
     "description": "列出大类 / 子类 / 家族结构与条目数，用于了解覆盖面。",
     "inputSchema": {"type": "object", "properties": {}},
     "handler": tool_list_families},
    {"name": "compose_prompt",
     "description": "把一条或多条画风与可叠加修饰组装成一段可直接粘贴的提示词。",
     "inputSchema": {"type": "object", "properties": {
         "style_ids": {"type": "array", "items": {"type": "string"}, "description": "画风 id 列表"},
         "modifier_ids": {"type": "array", "items": {"type": "string"}, "description": "修饰 id 列表（可选）"},
         "subject": {"type": "string", "description": "主体描述（可选），会放在最前面"}},
         "required": ["style_ids"]},
     "handler": tool_compose_prompt},
    {"name": "random_style",
     "description": "随机抽一条画风，可按大类（A/B/C/D）或家族过滤。",
     "inputSchema": {"type": "object", "properties": {
         "branch": {"type": "string", "description": "A / B / C / D"},
         "family": {"type": "string", "description": "家族名片段"}},
         "required": []},
     "handler": tool_random_style},
]


# ----------------------------- JSON-RPC -----------------------------
def reply(mid, result):
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def error(mid, code, message):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


def handle(msg):
    method = msg.get("method")
    mid = msg.get("id")
    if method == "initialize":
        return reply(mid, {"protocolVersion": PROTOCOL,
                           "capabilities": {"tools": {"listChanged": False}},
                           "serverInfo": {"name": "style-encyclopedia", "version": "1.0.0"}})
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "ping":
        return reply(mid, {})
    if method == "tools/list":
        return reply(mid, {"tools": [{k: v for k, v in t.items() if k != "handler"} for t in TOOLS]})
    if method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        tool = next((t for t in TOOLS if t["name"] == name), None)
        if not tool:
            return error(mid, -32602, f"unknown tool: {name}")
        try:
            text = tool["handler"](params.get("arguments") or {})
        except Exception as exc:  # noqa: BLE001 - 工具内部错误要回给客户端而不是崩掉
            return reply(mid, {"content": [{"type": "text", "text": f"工具执行失败：{exc}"}], "isError": True})
        return reply(mid, {"content": [{"type": "text", "text": text}], "isError": False})
    if mid is None:
        return None
    return error(mid, -32601, f"method not found: {method}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            out = error(None, -32700, "parse error")
        else:
            out = handle(msg)
        if out is not None:
            sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
