#!/usr/bin/env python3
"""
Generate sprite(s) from frame folder(s).

Usage:
    python generate_sprites.py <frames_folder>           # Single folder
    python generate_sprites.py <folder1> <folder2>       # Multiple folders
    python generate_sprites.py <parent_folder>           # All subfolders

Options:
    --as-folder                              Export as extracted folder (default: WAN)
    --min-density <float>                    Minimum row/column density (default: 0.5)
    --displace-x <int>                       Sprite X displacement (default: 0)
    --displace-y <int>                       Sprite Y displacement (default: 0)
    --no-intra-scan                          Disable intra-frame chunk scanning
    --no-inter-scan                          Disable inter-frame chunk scanning
    --sprite-category <category>             Sprite category (default: 4bpp_standalone)
    --tiles-mode                             Enable tiles mode
    --base-palette                           Use base sprite palette
"""

import sys
import argparse
from pathlib import Path

script_dir = Path(__file__).parent
if str(script_dir.parent) not in sys.path:
    sys.path.insert(0, str(script_dir.parent))

from pmd_wan import (
    sg_process_single,
    sg_process_multiple,
)

from pmd_wan.wan_tools import (
    DEFAULT_MIN_DENSITY,
    DEFAULT_SPRITE_CATEGORY,
)


def is_frames_folder(folder: Path) -> bool:
    return any(folder.glob("Frame-*.png")) or any(folder.glob("SheetLayer-*.png"))


def main():
    parser = argparse.ArgumentParser(
        description="Generate sprite(s) from frame folder(s)"
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="Frames folder(s) or parent folder containing frame folders",
    )

    parser.add_argument(
        "--as-folder",
        action="store_true",
        help="Export as extracted folder instead of WAN file (default: WAN)",
    )

    parser.add_argument(
        "--min-density",
        type=float,
        default=DEFAULT_MIN_DENSITY,
        help=f"Minimum row/column density threshold 0.0-1.0 (default: {DEFAULT_MIN_DENSITY})",
    )
    parser.add_argument(
        "--displace-x",
        type=int,
        default=0,
        help="Sprite X displacement offset (default: 0)",
    )
    parser.add_argument(
        "--displace-y",
        type=int,
        default=0,
        help="Sprite Y displacement offset (default: 0)",
    )

    parser.add_argument(
        "--no-intra-scan",
        action="store_true",
        help="Disable intra-frame chunk scanning",
    )
    parser.add_argument(
        "--no-inter-scan",
        action="store_true",
        help="Disable inter-frame chunk scanning",
    )

    parser.add_argument(
        "--sprite-category",
        choices=["4bpp_base", "4bpp_standalone", "8bpp_base", "8bpp_standalone"],
        default=DEFAULT_SPRITE_CATEGORY,
        help=f"Sprite category (default: {DEFAULT_SPRITE_CATEGORY})",
    )
    parser.add_argument(
        "--tiles-mode",
        action="store_true",
        help="Enable tiles mode (load all chunks into tile map)",
    )
    parser.add_argument(
        "--base-palette",
        action="store_true",
        help="Use base sprite palette for additional colors",
    )

    args = parser.parse_args()

    export_as_wan = not args.as_folder

    displace_sprite = [args.displace_x, args.displace_y]

    sprite_properties = {
        "sprite_category": args.sprite_category,
        "use_tiles_mode": args.tiles_mode,
        "used_base_palette": args.base_palette,
    }

    for path_str in args.paths:
        input_path = Path(path_str).resolve()

        if not input_path.exists():
            print(f"[ERROR] Path does not exist: {input_path}")
            continue

        if not input_path.is_dir():
            print(f"[ERROR] Path is not a directory: {input_path}")
            continue

        if is_frames_folder(input_path):
            sg_process_single(
                input_path,
                min_row_column_density=args.min_density,
                displace_sprite=displace_sprite,
                intra_scan=not args.no_intra_scan,
                inter_scan=not args.no_inter_scan,
                export_as_wan=export_as_wan,
                sprite_properties=sprite_properties,
            )
        else:
            sg_process_multiple(
                input_path,
                min_row_column_density=args.min_density,
                displace_sprite=displace_sprite,
                intra_scan=not args.no_intra_scan,
                inter_scan=not args.no_inter_scan,
                export_as_wan=export_as_wan,
                sprite_properties=sprite_properties,
            )


if __name__ == "__main__":
    main()
