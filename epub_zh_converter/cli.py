from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .converter import convert_epub, default_output_path, resolve_mode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert Chinese text inside an EPUB between Traditional and Simplified.",
    )
    parser.add_argument("input", type=Path, help="Source EPUB file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output EPUB path. Defaults to a direction-based filename.",
    )
    parser.add_argument(
        "--direction",
        choices=("t2s", "s2t"),
        default="t2s",
        help="Conversion direction: t2s (Traditional→Simplified) or s2t (Simplified→Traditional)",
    )
    parser.add_argument(
        "--config",
        help="Optional OpenCC config override, for example t2s, s2t, s2tw, or s2hk.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    mode = resolve_mode(direction=args.direction, config=args.config)
    input_path = args.input.resolve()
    output_path = (args.output or default_output_path(input_path, mode)).resolve()

    if not input_path.is_file():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1
    if input_path == output_path:
        print("Output path must be different from input path.", file=sys.stderr)
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    stats = convert_epub(input_path=input_path, output_path=output_path, mode=mode)

    print(f"Created: {output_path}")
    print(f"Direction: {mode.direction}")
    print(f"Config: {mode.opencc_config}")
    print(f"Converted files: {stats.converted_files}")
    print(f"Processed characters: {stats.processed_characters}")
    return 0
