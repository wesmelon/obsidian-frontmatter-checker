from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .core import FrontmatterError, update_note_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="obsidian-frontmatter-checker",
        description="Check off named items in an Obsidian note's YAML frontmatter.",
    )
    parser.add_argument("path", help="Path to the Obsidian markdown file")
    parser.add_argument("names", nargs="+", help="Item names to mark checked, e.g. 'TOOK VITAMINS'")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        summary = update_note_file(args.path, args.names)
    except FrontmatterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
