#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lighthouse gate: accessibility, best-practices and seo must each be >= 0.9 on index.html.
Env: SE_URL (default http://127.0.0.1:8010/index.html), CHROME_PATH (optional, system Chrome/Chromium)."""
import json, os, subprocess, sys, tempfile

URL = os.environ.get("SE_URL", "http://127.0.0.1:8010/index.html")
GATE = 0.9
# CHROME_PATH 也可能指向一个只含可执行路径的文本文件（CI 的 .chromium-path 写法），兼容两种形态
_cp = os.environ.get("CHROME_PATH", "")
if _cp and os.path.isfile(_cp) and not os.access(_cp, os.X_OK):
    _lines = [ln.strip() for ln in open(_cp, encoding="utf-8") if ln.strip()]
    if _lines and os.path.isfile(_lines[0]):
        os.environ["CHROME_PATH"] = _lines[0]
out = os.path.join(tempfile.mkdtemp(), "lh.json")
cmd = ["npx", "-y", "lighthouse", URL,
       "--only-categories=accessibility,best-practices,seo",
       "--chrome-flags=--headless=new --no-sandbox --disable-gpu",
       "--output=json", f"--output-path={out}", "--quiet"]
subprocess.run(cmd, check=False, timeout=600, stdout=subprocess.DEVNULL)
if not os.path.exists(out):
    print("lighthouse produced no report"); sys.exit(1)
r = json.load(open(out, encoding="utf-8"))
scores = {k: v["score"] for k, v in r["categories"].items()}
for k, v in scores.items():
    print(f"{k}: {v}")
bad = [k for k, v in scores.items() if v is None or v < GATE]
for a in r["audits"].values():
    if a.get("score") is not None and a["score"] < 1 and a.get("scoreDisplayMode") != "notApplicable":
        print("  open:", a["id"], "-", a.get("title"))
if bad:
    print("FAIL below", GATE, bad); sys.exit(1)
print("lighthouse gate: PASS")
