#!/usr/bin/env python3
"""Count consolidation violations per file and per area, and enforce a ratchet.

A violation is one regex match in a scanned file that lies outside the allowed
home. The census is the program's single progress number: run it at charter,
after every wave, and in CI as the ratchet.

Examples:

  # Project no CSS: every className outside components/ui
  census.py --root apps/web-app/src --include '*.tsx' \
      --home components/ui --exclude '*.stories.tsx' --exclude '*.test.tsx' \
      --pattern 'className=' --group-depth 2 --json census.json

  # Admin tables: every raw table or third-party grid under the admin routes
  census.py --root apps/web-app/src --include 'app/(auth)/admin/*.tsx' \
      --include 'components/admin/*.tsx' --home components/ui \
      --pattern '<table\\b' --pattern 'DataGrid' --group-depth 4

  # Ratchet: fail if any file has more violations than the committed baseline
  census.py ... --baseline consolidation/no-css.baseline.json --check

  # After a wave: shrink the baseline to the current counts (never grows it)
  census.py ... --baseline consolidation/no-css.baseline.json --tighten

Globs use fnmatch, where * also matches "/": "*.tsx" means every .tsx file at
any depth, and "app/admin/*.tsx" means everything below app/admin.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {"node_modules", ".next", ".git", "dist", "build", ".turbo", "coverage"}


def matches_any(rel: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, g) for g in globs)


def scan(args: argparse.Namespace) -> dict[str, int]:
    root = Path(args.root)
    patterns = [re.compile(p) for p in args.pattern]
    home = [h.rstrip("/") + "/" for h in args.home]
    counts: dict[str, int] = {}
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        rel = path.relative_to(root).as_posix()
        if not matches_any(rel, args.include):
            continue
        if matches_any(rel, args.exclude) or any(rel.startswith(h) for h in home):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        n = sum(len(p.findall(text)) for p in patterns)
        if n:
            counts[rel] = n
    return counts


def group(counts: dict[str, int], depth: int) -> list[tuple[str, int, int]]:
    areas: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for rel, n in counts.items():
        parts = rel.split("/")
        key = "/".join(parts[: min(depth, len(parts) - 1)]) or "."
        areas[key][0] += 1
        areas[key][1] += n
    return sorted(((k, v[0], v[1]) for k, v in areas.items()), key=lambda r: -r[2])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="directory to scan; all globs are relative to it")
    ap.add_argument("--include", action="append", required=True, help="glob of files to scan (repeatable)")
    ap.add_argument("--exclude", action="append", default=[], help="glob of files to skip (repeatable)")
    ap.add_argument("--home", action="append", default=[], help="allowed home directory; matches there are not violations (repeatable)")
    ap.add_argument("--pattern", action="append", required=True, help="regex for one violation (repeatable)")
    ap.add_argument("--group-depth", type=int, default=2, help="path segments that name an area")
    ap.add_argument("--json", help="write {total, files, areas, counts} here")
    ap.add_argument("--baseline", help="baseline JSON (file -> count) for --check or --tighten")
    ap.add_argument("--check", action="store_true", help="exit 1 if any file exceeds its baseline count")
    ap.add_argument("--tighten", action="store_true", help="rewrite baseline to min(baseline, current)")
    ap.add_argument("--write-baseline", action="store_true", help="create the baseline from current counts")
    args = ap.parse_args()

    counts = scan(args)
    areas = group(counts, args.group_depth)
    total = sum(counts.values())

    print(f"total violations: {total} in {len(counts)} files")
    print(f"{'area':60} {'files':>6} {'hits':>7}")
    for key, files, hits in areas:
        print(f"{key[:60]:60} {files:>6} {hits:>7}")

    if args.json:
        Path(args.json).write_text(json.dumps({
            "total": total,
            "files": len(counts),
            "areas": [{"area": k, "files": f, "hits": h} for k, f, h in areas],
            "counts": dict(sorted(counts.items())),
        }, indent=2) + "\n")

    if not args.baseline:
        return 0
    bpath = Path(args.baseline)

    if args.write_baseline:
        bpath.parent.mkdir(parents=True, exist_ok=True)
        bpath.write_text(json.dumps(dict(sorted(counts.items())), indent=2) + "\n")
        print(f"baseline written: {bpath} ({total})")
        return 0

    baseline: dict[str, int] = json.loads(bpath.read_text())

    if args.check:
        grew = [(f, baseline.get(f, 0), n) for f, n in counts.items() if n > baseline.get(f, 0)]
        if grew:
            print("\nRATCHET FAILED: these files gained violations.")
            print("Use the shared components instead of adding new ones here.")
            for f, was, now in sorted(grew):
                print(f"  {f}: {was} -> {now}")
            return 1
        print(f"\nratchet ok: {total} <= {sum(baseline.values())}")

    if args.tighten:
        tightened = {f: min(n, counts.get(f, 0)) for f, n in baseline.items()}
        tightened = {f: n for f, n in sorted(tightened.items()) if n > 0}
        bpath.write_text(json.dumps(tightened, indent=2) + "\n")
        print(f"baseline tightened: {sum(baseline.values())} -> {sum(tightened.values())}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
