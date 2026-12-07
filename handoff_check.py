#!/usr/bin/env python3
"""Create or check a SHA-256 manifest for a single local directory."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SCHEMA = "handoff-manifest-check/v1"


def scan(root):
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Choose an existing directory.")
    entries = {}
    dirs = [root]
    while dirs:
        directory = dirs.pop()
        for item in directory.iterdir():
            if item.is_symlink():
                raise ValueError("The directory contains a symbolic link.")
            if item.is_dir():
                dirs.append(item)
                continue
            if not item.is_file():
                raise ValueError("The directory contains a special file.")
            checksum = hashlib.sha256()
            with item.open("rb") as stream:
                for block in iter(lambda: stream.read(1048576), b""):
                    checksum.update(block)
            entries[item.relative_to(root).as_posix()] = checksum.hexdigest()
    return dict(sorted(entries.items()))


def read_manifest(path):
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or document.get("schema") != SCHEMA:
        raise ValueError("Invalid manifest schema.")
    entries = document.get("files")
    if not isinstance(entries, dict) or any(not isinstance(digest, str) or
            not re.fullmatch(r"[a-f0-9]{64}", digest) for digest in entries.values()):
        raise ValueError("Invalid manifest digest.")
    return entries


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("make").add_argument("directory", type=Path)
    check = actions.add_parser("check")
    check.add_argument("directory", type=Path)
    check.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)
    try:
        current = scan(args.directory)
        if args.action == "make":
            print(json.dumps({"schema": SCHEMA, "files": current}, indent=2))
            return 0
        expected = read_manifest(args.manifest)
        report = {"checked": len(current), "missing": sorted(expected.keys() - current.keys()),
                  "added": sorted(current.keys() - expected.keys()),
                  "changed": sorted(name for name in current.keys() & expected.keys()
                                    if current[name] != expected[name])}
        print(json.dumps(report, indent=2))
        return int(any(report[key] for key in ("missing", "added", "changed")))
    except (OSError, ValueError):
        print("Could not read a supported directory or manifest.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
