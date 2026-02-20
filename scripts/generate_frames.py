#!/usr/bin/env python3
"""
Generate frames from WAN file(s) or extracted folder(s).

Usage:
    python generate_frames.py <wan_file>                 # Single WAN file
    python generate_frames.py <wan1> <wan2>              # Multiple WAN files
    python generate_frames.py <extracted_folder>         # Single extracted folder
    python generate_frames.py <parent_folder>            # All items in folder

Options:
    --avoid-overlap {none,palette,chunk}   Overlap handling mode (default: none)
    --base-sprite <path>                   Path to base sprite for shared palette
    --export-format {frames,sheet}         Output format (default: frames)
"""

import sys
import argparse
from pathlib import Path

script_dir = Path(__file__).parent
if str(script_dir.parent) not in sys.path:
    sys.path.insert(0, str(script_dir.parent))

from pmd_wan import (
    fg_process_single,
    fg_process_multiple,
)

from pmd_wan.wan_tools import (
    DEFAULT_AVOID_OVERLAP,
    DEFAULT_EXPORT_FORMAT,
)


def is_extracted_folder(folder: Path) -> bool:
    return (folder / "spriteinfo.xml").exists() or (folder / "frames.xml").exists()


def main():
    parser = argparse.ArgumentParser(
        description="Generate frames from WAN file(s) or extracted folder(s)"
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="WAN file(s), extracted folder(s), or parent folder",
    )
    parser.add_argument(
        "--avoid-overlap",
        choices=["none", "palette", "chunk"],
        default=DEFAULT_AVOID_OVERLAP,
        help=f"Overlap handling mode (default: {DEFAULT_AVOID_OVERLAP})",
    )
    parser.add_argument(
        "--base-sprite",
        type=str,
        default=None,
        help="Path to base sprite for shared palette (optional)",
    )
    parser.add_argument(
        "--export-format",
        choices=["frames", "sheet"],
        default=DEFAULT_EXPORT_FORMAT,
        help=f"Output format: 'frames' for individual files, 'sheet' for spritesheet (default: {DEFAULT_EXPORT_FORMAT})",
    )

    args = parser.parse_args()

    base_sprite_path = Path(args.base_sprite).resolve() if args.base_sprite else None

    for path_str in args.paths:
        input_path = Path(path_str).resolve()

        if not input_path.exists():
            print(f"[ERROR] Path does not exist: {input_path}")
            continue

        if input_path.is_file():
            if not input_path.suffix.lower() == ".wan":
                print(f"[ERROR] File is not a WAN file: {input_path}")
                continue
            fg_process_single(
                input_path,
                avoid_overlap=args.avoid_overlap,
                base_sprite_path=base_sprite_path,
                export_format=args.export_format,
            )
        elif is_extracted_folder(input_path):
            fg_process_single(
                input_path,
                avoid_overlap=args.avoid_overlap,
                base_sprite_path=base_sprite_path,
                export_format=args.export_format,
            )
        else:
            fg_process_multiple(
                input_path,
                avoid_overlap=args.avoid_overlap,
                base_sprite_path=base_sprite_path,
                export_format=args.export_format,
            )


if __name__ == "__main__":
    main()
