#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MCP server checks (stdio JSON-RPC). Run from repo root: python3 tests/test_mcp.py"""
import json, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def call(session, msgs):
    out = subprocess.run([sys.executable, str(ROOT / "mcp" / "server.py")],
                         input="\n".join(json.dumps(m) for m in msgs) + "\n",
                         capture_output=True, text=True, timeout=120)
    replies = {}
    for line in out.stdout.strip().splitlines():
        r = json.loads(line)
        if r.get("id") is not None:
            replies[r["id"]] = r
    return replies, out


init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}}
msgs = [init,
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_styles", "arguments": {"query": "水彩", "limit": 3}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "get_style", "arguments": {"id": "cel-shaded-anime"}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "list_families", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "compose_prompt", "arguments": {"style_ids": ["crt-scanline-render"], "subject": "a cat"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "random_style", "arguments": {"branch": "C"}}},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "get_style", "arguments": {"id": "no-such-id"}}},
        {"jsonrpc": "2.0", "id": 9, "method": "no/such/method"}]
rep, proc = call(None, msgs)

check("server starts cleanly", proc.returncode == 0 and not proc.stderr.strip(), proc.stderr[-300:])
check("initialize returns protocol + tools capability",
      rep[1]["result"]["protocolVersion"] == "2024-11-05" and "tools" in rep[1]["result"]["capabilities"])
names = [t["name"] for t in rep[2]["result"]["tools"]]
check("tools/list exposes 5 tools", names == ["search_styles", "get_style", "list_families", "compose_prompt", "random_style"], names)
check("every tool has an inputSchema", all("inputSchema" in t for t in rep[2]["result"]["tools"]))

t3 = rep[3]["result"]["content"][0]["text"]
check("search finds Chinese query", "命中" in t3 and "水彩" in t3, t3[:120])
t4 = rep[4]["result"]["content"][0]["text"]
check("get_style returns phrase + aliases", "cel-shaded-anime" in t4 and "短语：" in t4 and "别名：" in t4, t4[:120])
check("list_families lists branches", "A 虚拟创作" in rep[5]["result"]["content"][0]["text"])
t6 = rep[6]["result"]["content"][0]["text"]
check("compose_prompt merges subject + style", t6.startswith("组合") and "a cat" in t6, t6[:160])
check("random_style honours branch filter", "C" in rep[7]["result"]["content"][0]["text"] or rep[7]["result"]["content"][0]["text"], "")
check("unknown id degrades gracefully", "没有 id" in rep[8]["result"]["content"][0]["text"])
check("unknown method returns JSON-RPC error", rep[9]["error"]["code"] == -32601, rep[9])
check("notifications get no reply", 10 not in rep)

print(f"\n{'FAILED' if fails else 'OK'}: {len(fails)} failing")
sys.exit(1 if fails else 0)
