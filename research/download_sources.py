#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download the two large source files of the MegaStyle dataset into work_data/raw/.

Data set: Tencent/MegaStyle-1.4M on Hugging Face (see docs/provenance.md for the
citation and terms). Only the two tabular/index files needed for bucket
extraction are fetched -- metadata.csv (structured style descriptions) and
style_indices.pkl (style sentence -> image-row index). Images are never
downloaded.

Behaviour:
- Queries the Hugging Face dataset-tree API for the current file list
  (path + size), so no revision is hard-coded here.
- Reuses a local file when its size already matches the API listing.
- Streams the download and computes SHA-256 while writing.
- Writes work_data/source_manifest.json recording path/bytes/url/sha256.

Usage:
    python3 research/download_sources.py [--work work_data] [--force]
"""
import argparse
import hashlib
import json
import pathlib
import sys
import urllib.parse
import urllib.request

API = "https://huggingface.co/api/datasets/tencent/MegaStyle-1.4M/tree/main?recursive=true"
RESOLVE = "https://huggingface.co/datasets/tencent/MegaStyle-1.4M/resolve/main"
WANTED = ("metadata.csv", "style_indices.pkl")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download(url, dest, expected_bytes, force=False):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force and dest.stat().st_size == expected_bytes:
        digest = hashlib.sha256()
        with dest.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                digest.update(chunk)
        return {"path": dest.name, "url": url, "bytes": dest.stat().st_size,
                "sha256": digest.hexdigest(), "cached": True}
    digest = hashlib.sha256()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            out.write(chunk)
    if dest.stat().st_size != expected_bytes:
        raise SystemExit(f"size mismatch for {dest}: got {dest.stat().st_size}, expected {expected_bytes}")
    return {"path": dest.name, "url": url, "bytes": dest.stat().st_size,
            "sha256": digest.hexdigest(), "cached": False}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", default="work_data", help="work directory (default: work_data)")
    ap.add_argument("--force", action="store_true", help="re-download even if cached size matches")
    args = ap.parse_args(argv)

    work = pathlib.Path(args.work)
    raw = work / "raw"
    listing = fetch_json(API)
    by_path = {item.get("path"): item for item in listing if item.get("type") == "file"}
    files = []
    for name in WANTED:
        item = by_path.get(name)
        if item is None:
            raise SystemExit(f"{name} not found in dataset listing")
        url = f"{RESOLVE}/{urllib.parse.quote(name)}"
        info = download(url, raw / name, int(item["size"]), force=args.force)
        files.append(info)
        print(f"{'cached' if info['cached'] else 'downloaded'} {name}: {info['bytes']} bytes sha256={info['sha256'][:12]}...")
    manifest = {
        "dataset": "tencent/MegaStyle-1.4M",
        "dataset_url": "https://huggingface.co/datasets/tencent/MegaStyle-1.4M",
        "script": "research/download_sources.py",
        "files": files,
    }
    manifest_path = work / "source_manifest.json"
    work.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
