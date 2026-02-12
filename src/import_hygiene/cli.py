from __future__ import annotations

import argparse
from pathlib import Path

from .analyzer import analyze_project, result_as_json, result_as_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="import-hygiene",
        description="Detect missing and potentially unused Python dependencies.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Project path (default: current directory)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if missing dependencies are detected",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    result = analyze_project(Path(args.path))

    if args.json:
        print(result_as_json(result))
    else:
        print(result_as_text(result))

    if args.strict and result.missing:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
