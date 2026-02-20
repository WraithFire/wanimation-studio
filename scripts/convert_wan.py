#!/usr/bin/env python3
"""
Convert between WAN files and extracted folders.

Usage:
    python convert_wan.py <wan_file>              # Extract single WAN
    python convert_wan.py <wan_folder>            # Extract all WANs or generate from subfolders
    python convert_wan.py <extracted_folder>      # Generate WAN from folder
"""

import sys
import argparse
from pathlib import Path

script_dir = Path(__file__).parent
if str(script_dir.parent) not in sys.path:
    sys.path.insert(0, str(script_dir.parent))

from pmd_wan import wc_process_single, wc_process_multiple


def is_extracted_folder(folder: Path) -> bool:
    return (folder / "spriteinfo.xml").exists() or (folder / "frames.xml").exists()


def main():
    parser = argparse.ArgumentParser(
        description="Convert between WAN files and extracted folders"
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="WAN file(s), extracted folder(s), or parent folder",
    )

    args = parser.parse_args()

    for path_str in args.paths:
        input_path = Path(path_str).resolve()

        if not input_path.exists():
            print(f"[ERROR] Path does not exist: {input_path}")
            continue

        if input_path.is_file() or is_extracted_folder(input_path):
            wc_process_single(input_path)
        else:
            wc_process_multiple(input_path)


if __name__ == "__main__":
    main()
