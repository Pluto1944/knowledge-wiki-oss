#!/usr/bin/env python3
"""Search published technical knowledge and read a verified source version."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import yaml


ROOT = Path(__file__).resolve().parent
HISTORY = ROOT / "hermes"
EXCLUDED_TOPIC = "topic-731cd9532ec3"


def metadata(text):
    if not text.startswith("---\n"):
        return {}
    frontmatter, separator, _ = text[4:].partition("\n---\n")
    if not separator:
        raise ValueError("Unterminated YAML frontmatter")
    return yaml.safe_load(frontmatter) or {}


def search(query, limit):
    terms = query.casefold().split()
    if not terms:
        raise ValueError("Enter at least one search term")
    results = []
    for directory in ("topics", "hermes/compiled/topics", "hermes/formal/knowledge"):
        for path in sorted((ROOT / directory).rglob("*.md")):
            if path.stem == EXCLUDED_TOPIC:
                continue
            text = path.read_text()
            folded = text.casefold()
            if not all(term in folded for term in terms):
                continue
            info = metadata(text)
            if info.get("visibility") == "user_only" or info.get("status") in {
                "retracted", "withdrawn", "quarantined", "rejected", "stale", "draft"
            }:
                continue
            heading = next((line[2:] for line in text.splitlines() if line.startswith("# ")), path.stem)
            title = str(info.get("title") or heading)
            score = sum(term in title.casefold() for term in terms)
            results.append((score, directory == "topics", title, path.relative_to(ROOT)))
    results.sort(key=lambda row: (-row[0], -row[1], str(row[3])))
    return [{"title": title, "path": str(path)} for _, _, title, path in results[:limit]]


def read_source(version_id, start, end):
    catalog = json.loads((HISTORY / "catalog/source-catalog.json").read_text())
    matches = [
        version
        for entry in catalog["sources"].values()
        if entry["source_type"] == "document"
        for version in entry["versions"]
        if version["source_version_id"] == version_id
    ]
    if len(matches) != 1:
        raise ValueError("No unique archived document with that source version")
    version = matches[0]
    path = (HISTORY / version["path"]).resolve()
    if not path.is_relative_to(HISTORY / "raw/documents"):
        raise ValueError("Source is outside the document archive")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != version["raw_sha256"]:
        raise ValueError("Archived source hash does not match the catalog")
    text = data.decode("utf-8")
    if metadata(text).get("visibility") == "user_only":
        raise ValueError("Source is marked user_only")
    lines = text.splitlines()
    if start < 1 or end < start or end - start >= 200 or start > len(lines):
        raise ValueError("Specify an existing 1-based range of up to 200 lines")
    return {
        "source_version_id": version_id,
        "status": version["status"],
        "path": str(path.relative_to(ROOT)),
        "sha256": version["raw_sha256"],
        "lines": [{"line": number, "text": line} for number, line in enumerate(lines[start-1:end], start)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    lookup = commands.add_parser("search")
    lookup.add_argument("query")
    lookup.add_argument("--limit", type=int, choices=range(1, 51), default=10)
    source = commands.add_parser("read-source")
    source.add_argument("source_version_id")
    source.add_argument("--start", type=int, default=1)
    source.add_argument("--end", type=int, default=80)
    args = parser.parse_args()
    try:
        output = (search(args.query, args.limit) if args.command == "search"
                  else read_source(args.source_version_id, args.start, args.end))
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
