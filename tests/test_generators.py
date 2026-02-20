#!/usr/bin/env python3
"""
Tests the round-trip conversions using generators:
- External Files Based: frames -> external files -> frames
- WAN Files Based: frames -> WAN -> frames

Sprite Modes Tested:
  - 4bpp: Standard 4-bit per pixel sprites
  - 4bpp+tiles: 4bpp with tiles mode enabled
  - 4bpp+base: 4bpp with base palette
  - 4bpp+tiles+base: 4bpp with tiles and base palette
  - 8bpp: 8-bit per pixel sprites (256 colors)
  - 8bpp+tiles: 8bpp with tiles mode enabled
  - 8bpp+base: 8bpp with base palette
  - 8bpp+tiles+base: 8bpp with tiles and base palette
  - 4bpp_base: Base sprite generation category
  - 4bpp_base+tiles: Base sprite category with tiles
  - 8bpp_base: Base sprite generation category

Usage:
    # Run all tests using default folder (tests/demo-frames)
    python tests/test_generators.py

    # Run tests using a custom folder
    python tests/test_generators.py tests/demo-frames

    # Run only external files based test (all modes)
    python tests/test_generators.py --test-files

    # Run only WAN files based test (all modes)
    python tests/test_generators.py --test-wan

    # Run only specific sprite modes
    python tests/test_generators.py --4bpp --8bpp-base --4bpp-base-sprite

    # Combine options (test only 4bpp mode for WAN files)
    python tests/test_generators.py --test-wan --4bpp

    # Keep output folders for manual inspection (skip cleanup)
    python tests/test_generators.py --keep-output

Test Data:
    The test uses demo frames from tests/demo-frames/ directory (default).
    Each subfolder represents a separate test case with PNG images and config.json.

Exit Codes:
    0 - All tests passed
    1 - One or more tests failed
"""

import sys
import time
import shutil
import argparse
import numpy as np
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent))

from pmd_wan import (
    sg_process_multiple,
    sg_process_single,
    fg_process_single,
)
from pmd_wan.common import read_file_to_bytes, read_json_file, SECTION_SEPARATOR
from tests.utils import (
    print_step_header,
    safe_remove_folder,
    get_subfolders,
)


def is_spritesheet_folder(folder: Path) -> bool:
    png_files = list(folder.glob("*.png"))
    if not png_files:
        return False
    return png_files[0].stem.lower().startswith("sheetlayer")


def compare_images(img1_path: Path, img2_path: Path):
    try:
        with Image.open(img1_path) as img1, Image.open(img2_path) as img2:
            if img1.size != img2.size:
                return False

            if img1.mode != "P":
                img1 = img1.convert("P")
            if img2.mode != "P":
                img2 = img2.convert("P")

            arr1 = np.array(img1, dtype=np.uint8)
            arr2 = np.array(img2, dtype=np.uint8)
            if not np.array_equal(arr1, arr2):
                return False

            p1 = img1.getpalette()
            p2 = img2.getpalette()
            if p1 and p2:
                if len(p2) < len(p1):
                    return False
                return p1 == p2[: len(p1)]
            return p1 == p2
    except Exception as e:
        print(f"    [ERROR] Failed to compare {img1_path} and {img2_path}: {e}")
        return False


def find_all_files(folder: Path, exclude_dirs=None):
    exclude_dirs = exclude_dirs or set()
    files = {}
    folder_path = folder

    if not folder_path.exists():
        return files

    for file_path in folder_path.rglob("*"):
        if file_path.is_file():
            relative_path = file_path.relative_to(folder_path)
            path_parts = relative_path.parts
            if any(excluded_dir in path_parts for excluded_dir in exclude_dirs):
                continue
            files[relative_path.as_posix()] = file_path

    return files


def compare_json_files(json1_path: Path, json2_path: Path):
    try:
        data1 = read_json_file(json1_path)
        data2 = read_json_file(json2_path)

        if data1 is None or data2 is None:
            return False

        if isinstance(data1, dict) and isinstance(data2, dict):
            data1_normalized = {k: v for k, v in data1.items() if k != "frames_folder"}
            data2_normalized = {k: v for k, v in data2.items() if k != "frames_folder"}
            return data1_normalized == data2_normalized

        return data1 == data2
    except Exception as e:
        print(
            f"    [ERROR] Failed to compare JSON files {json1_path} and {json2_path}: {e}"
        )
        return False


def compare_file(original_path: Path, generated_path: Path, relative_path: str):
    ext = relative_path.lower()

    if ext.endswith(".png"):
        matches = compare_images(original_path, generated_path)
    elif ext.endswith(".json"):
        matches = compare_json_files(original_path, generated_path)
    else:
        try:
            matches = read_file_to_bytes(original_path) == read_file_to_bytes(
                generated_path
            )
        except Exception as e:
            return False, f"    [ERROR] Failed to compare {relative_path}: {e}"

    status = "matches" if matches else "does not match"
    return matches, f"    [{'OK' if matches else 'FAIL'}] {relative_path} {status}"


def compare_folders(original_folder: Path, generated_folder: Path, folder_name):
    original_files = find_all_files(original_folder, exclude_dirs={"DEBUG"})
    generated_files = find_all_files(generated_folder, exclude_dirs={"DEBUG"})

    details = []
    all_match = True

    original_keys = set(original_files.keys())
    generated_keys = set(generated_files.keys())

    missing_in_generated = original_keys - generated_keys
    extra_in_generated = generated_keys - original_keys

    if missing_in_generated:
        details.append(
            f"    [ERROR] Missing files in generated: {sorted(missing_in_generated)}"
        )
        all_match = False

    if extra_in_generated:
        details.append(
            f"    [WARNING] Extra files in generated: {sorted(extra_in_generated)}"
        )

    common_files = original_keys & generated_keys
    details.append(f"    [INFO] Comparing {len(common_files)} Files")

    for relative_path in sorted(common_files):
        matches, message = compare_file(
            original_files[relative_path], generated_files[relative_path], relative_path
        )
        details.append(message)
        if not matches:
            all_match = False

    return all_match, details


def run_process_with_error_handling(
    process_func, *args, error_message="Process failed", **kwargs
):
    try:
        process_func(*args, **kwargs)
        return True
    except Exception as e:
        print(f"[ERROR] {error_message}: {e}")
        return False


TEST_MODE_CONFIGS = [
    ("4bpp", "4bpp_standalone", False, False),
    ("4bpp+tiles", "4bpp_standalone", True, False),
    ("4bpp+base", "4bpp_standalone", False, True),
    ("4bpp+tiles+base", "4bpp_standalone", True, True),
    ("8bpp", "8bpp_standalone", False, False),
    ("8bpp+tiles", "8bpp_standalone", True, False),
    ("8bpp+base", "8bpp_standalone", False, True),
    ("8bpp+tiles+base", "8bpp_standalone", True, True),
    ("4bpp_base", "4bpp_base", False, True),
    ("4bpp_base+tiles", "4bpp_base", True, True),
    ("8bpp_base", "8bpp_base", True, True),
]

ALL_MODES = [m[0] for m in TEST_MODE_CONFIGS]


def mode_uses_base_palette(mode_config):
    return mode_config[3]


def is_base_category(mode_config):
    return mode_config[1].endswith("_base")


def get_base_category(mode_config):
    sprite_category = mode_config[1]
    if sprite_category == "4bpp_standalone":
        return "4bpp_base"
    elif sprite_category == "8bpp_standalone":
        return "8bpp_base"
    return None


def get_sprite_properties(mode_config):
    mode_name, sprite_category, use_tiles_mode, used_base_palette = mode_config
    return {
        "sprite_category": sprite_category,
        "use_tiles_mode": use_tiles_mode,
        "used_base_palette": used_base_palette,
    }


def get_base_sprite_properties(mode_config):
    mode_name, sprite_category, use_tiles_mode, _ = mode_config
    base_category = get_base_category(mode_config)
    return {
        "sprite_category": base_category,
        "use_tiles_mode": use_tiles_mode,
    }


def get_wan_extension(export_as_wan: bool) -> str:
    return ".wan" if export_as_wan else ""


def get_output_suffixes(mode_config) -> list:
    if mode_config[1] == "8bpp_base":
        return ["_image_base", "_animation_base"]
    return ["_sprite"]


def get_output_dir_name(mode_name: str, export_as_wan: bool) -> str:
    safe_name = mode_name.replace("+", "_")
    prefix = "isolated_wan" if export_as_wan else "generated_sprites"
    return f"{prefix}_{safe_name}"


def get_sprite_output_name(subfolder_name: str, mode_config) -> str:
    sprite_category = mode_config[1]
    if sprite_category == "8bpp_base":
        # 8bpp_base generates split outputs - return animation_base as primary
        return f"{subfolder_name}_animation_base"
    else:
        return f"{subfolder_name}_sprite"


def get_generated_frames_folder(
    output_dir: Path, sprite_name: str, export_as_wan: bool
) -> Path:
    if export_as_wan:
        return output_dir / f"{sprite_name}_frames"
    return output_dir / sprite_name / f"{sprite_name}_frames"


def cleanup_or_keep(output_dir: Path, mode_name: str, keep_output: bool, step_num: int):
    if keep_output:
        print_step_header(
            step_num + 1,
            f"Skipping cleanup of {mode_name} folder (--keep-output)",
        )
        print(f"[INFO] Keeping {output_dir} for manual inspection")
    else:
        print_step_header(step_num + 1, f"Cleaning up {mode_name} folder")
        if not safe_remove_folder(output_dir, str(output_dir)):
            print(f"[INFO] {output_dir} does not exist, skipping cleanup")


def generate_base_sprites(
    subfolders: list,
    frames_dir: Path,
    output_dir: Path,
    mode_config,
    export_as_wan: bool,
) -> dict:
    base_sprite_paths = {}
    base_sprite_props = get_base_sprite_properties(mode_config)
    base_category = get_base_category(mode_config)
    ext = get_wan_extension(export_as_wan)

    for subfolder_name in subfolders:
        subfolder_path = frames_dir / subfolder_name
        if not run_process_with_error_handling(
            sg_process_single,
            subfolder_path,
            export_as_wan=export_as_wan,
            sprite_properties=base_sprite_props,
            error_message=f"Base sprite generation failed for {subfolder_name}",
        ):
            continue

        if base_category == "4bpp_base":
            src = subfolder_path / f"{subfolder_name}_sprite{ext}"
            dest = (
                output_dir
                / f"{subfolder_name}_base{ext if export_as_wan else '_sprite'}"
            )
            if src.exists():
                shutil.move(src, dest)
                base_sprite_paths[subfolder_name] = dest
                print(f"[INFO] Generated base sprite: {dest.name}")
        else:  # 8bpp_base
            for suffix in ["_image_base", "_animation_base"]:
                src = subfolder_path / f"{subfolder_name}{suffix}{ext}"
                dest = output_dir / f"{subfolder_name}{suffix}{ext}"
                if src.exists():
                    shutil.move(src, dest)
                    if suffix == "_image_base":
                        base_sprite_paths[subfolder_name] = dest
                    print(f"[INFO] Generated base sprite: {dest.name}")

        debug_folder = subfolder_path / "DEBUG"
        safe_remove_folder(debug_folder, f"DEBUG from {subfolder_name}")

    return base_sprite_paths


def move_generated_outputs(
    subfolders: list,
    frames_dir: Path,
    output_dir: Path,
    mode_config,
    export_as_wan: bool,
    results_list: list,
) -> tuple:
    moved = []
    all_passed = True
    mode_name = mode_config[0]
    ext = get_wan_extension(export_as_wan)
    suffixes = get_output_suffixes(mode_config)

    for subfolder_name in subfolders:
        success = True
        for suffix in suffixes:
            src = frames_dir / subfolder_name / f"{subfolder_name}{suffix}{ext}"
            dest = output_dir / f"{subfolder_name}{suffix}{ext}"
            if src.exists():
                shutil.move(src, dest)
            else:
                success = False

        if success:
            label = f"{subfolder_name}{suffixes[0]}{ext}"
            print(f"[INFO] Moved {label} to {output_dir.name}")
            moved.append(subfolder_name)
        else:
            print(f"    [FAIL] Output not found for {subfolder_name}")
            all_passed = False
            results_list.append(
                (f"{subfolder_name} ({mode_name})", False, ["Output not generated"])
            )

    return moved, all_passed


def generate_frames_from_outputs(
    moved_items: list,
    output_dir: Path,
    base_paths: dict,
    mode_config,
    export_as_wan: bool,
    frames_dir: Path = None,
):
    sprite_category = mode_config[1]
    uses_base = mode_uses_base_palette(mode_config)
    ext = get_wan_extension(export_as_wan)

    for subfolder_name in moved_items:
        if sprite_category == "8bpp_base":
            input_path = output_dir / f"{subfolder_name}_animation_base{ext}"
            base_path = output_dir / f"{subfolder_name}_image_base{ext}"
        else:
            input_path = output_dir / f"{subfolder_name}_sprite{ext}"
            base_path = (
                base_paths.get(subfolder_name)
                if uses_base and not is_base_category(mode_config)
                else None
            )

        export_format = (
            "sheet"
            if frames_dir and is_spritesheet_folder(frames_dir / subfolder_name)
            else "frames"
        )

        run_process_with_error_handling(
            fg_process_single,
            input_path,
            base_sprite_path=base_path,
            export_format=export_format,
            error_message=f"Frame generation failed for {subfolder_name}",
        )


def compare_and_record(
    moved_items: list,
    frames_dir: Path,
    output_dir: Path,
    mode_config,
    export_as_wan: bool,
    results_list: list,
) -> bool:
    all_passed = True
    mode_name = mode_config[0]

    for subfolder_name in sorted(moved_items):
        test_type = "WAN round-trip" if export_as_wan else "External Files"
        print(f"[TEST] Testing {test_type} for {subfolder_name} ({mode_name})...")

        original_folder = frames_dir / subfolder_name
        sprite_name = get_sprite_output_name(subfolder_name, mode_config)
        generated_frames_folder = get_generated_frames_folder(
            output_dir, sprite_name, export_as_wan
        )

        if not generated_frames_folder.exists():
            print(
                f"    [ERROR] Generated frames folder not found: {generated_frames_folder}"
            )
            all_passed = False
            results_list.append(
                (
                    f"{subfolder_name} ({mode_name})",
                    False,
                    ["Generated frames folder not found"],
                )
            )
            continue

        success, details = compare_folders(
            original_folder, generated_frames_folder, subfolder_name
        )

        for detail in details:
            print(detail)

        status_msg = "All Files Match!" if success else "Files Do Not Match"
        print(
            f"    [{'SUCCESS' if success else 'FAIL'}] {subfolder_name} ({mode_name}) - {status_msg}"
        )

        if not success:
            all_passed = False

        results_list.append((f"{subfolder_name} ({mode_name})", success, details))

    return all_passed


def run_single_mode_test(
    mode_config,
    frames_dir: Path,
    test_dir: Path,
    export_as_wan: bool,
    keep_output: bool,
    results_list: list,
) -> bool:
    mode_name = mode_config[0]
    uses_base = mode_uses_base_palette(mode_config)
    step_num = 0
    all_passed = True

    test_type = "WAN" if export_as_wan else "External Files"

    print(SECTION_SEPARATOR)
    print(
        f"Testing {test_type} Round-Trip [{mode_name}]: frames -> {'WAN' if export_as_wan else 'files'} -> frames"
    )
    print(SECTION_SEPARATOR)
    print()

    subfolders = get_subfolders(frames_dir)
    if not subfolders:
        print("[ERROR] No subfolders found in frames directory")
        return False

    output_dir = test_dir / get_output_dir_name(mode_name, export_as_wan)
    if output_dir.exists():
        print(f"[INFO] Cleaning up existing {output_dir}...")
        safe_remove_folder(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    base_paths = {}
    if uses_base and not is_base_category(mode_config):
        step_num += 1
        print_step_header(step_num, f"Generating base sprites ({mode_name})")
        base_paths = generate_base_sprites(
            subfolders, frames_dir, output_dir, mode_config, export_as_wan
        )
        print()

    step_num += 1
    output_type = "WAN Files" if export_as_wan else "external files"
    print_step_header(step_num, f"Generating {output_type} from frames ({mode_name})")

    if not run_process_with_error_handling(
        sg_process_multiple,
        frames_dir,
        export_as_wan=export_as_wan,
        sprite_properties=get_sprite_properties(mode_config),
        error_message=f"Sprite generation failed ({mode_name})",
    ):
        return False
    print()

    step_num += 1
    print_step_header(step_num, "Cleaning up DEBUG folders")
    for subfolder_name in get_subfolders(frames_dir):
        debug_folder = frames_dir / subfolder_name / "DEBUG"
        safe_remove_folder(debug_folder, f"DEBUG folder from {subfolder_name}")
    print()

    step_num += 1
    print_step_header(step_num, f"Moving outputs to isolated folder ({mode_name})")
    moved, move_passed = move_generated_outputs(
        subfolders, frames_dir, output_dir, mode_config, export_as_wan, results_list
    )
    if not move_passed:
        all_passed = False

    if not moved:
        print(f"[ERROR] No outputs were moved for {mode_name}")
        return False

    print(f"[OK] Moved {len(moved)} output(s) to {output_dir}")
    print()

    step_num += 1
    print_step_header(step_num, f"Generating frames from {output_type} ({mode_name})")
    generate_frames_from_outputs(
        moved, output_dir, base_paths, mode_config, export_as_wan, frames_dir
    )
    print()

    step_num += 1
    print_step_header(
        step_num, f"Comparing generated frames with originals ({mode_name})"
    )
    compare_passed = compare_and_record(
        moved, frames_dir, output_dir, mode_config, export_as_wan, results_list
    )
    if not compare_passed:
        all_passed = False
    print()

    cleanup_or_keep(output_dir, mode_name, keep_output, step_num)
    print()

    return all_passed


def run_tests(
    keep_output=False,
    test_files=True,
    test_wan=True,
    modes_to_test=None,
    frames_dir=None,
):
    if modes_to_test is None:
        modes_to_test = ALL_MODES
    test_dir = Path(__file__).parent
    frames_files_dir = frames_dir if frames_dir else test_dir / "demo-frames"

    if not frames_files_dir.exists():
        print(f"[ERROR] Test directory not found: {frames_files_dir}")
        return False

    print(SECTION_SEPARATOR)
    print("Testing Generators...")
    print(SECTION_SEPARATOR)
    print()

    overall_start_time = time.perf_counter()

    test_results = []
    wan_test_results = []
    all_files_tests_passed = True
    all_wan_tests_passed = True

    test_modes = [m for m in TEST_MODE_CONFIGS if m[0] in modes_to_test]

    if test_files:
        for mode_config in test_modes:
            passed = run_single_mode_test(
                mode_config,
                frames_files_dir,
                test_dir,
                export_as_wan=False,
                keep_output=keep_output,
                results_list=test_results,
            )
            if not passed:
                all_files_tests_passed = False

    if test_wan:
        for mode_config in test_modes:
            passed = run_single_mode_test(
                mode_config,
                frames_files_dir,
                test_dir,
                export_as_wan=True,
                keep_output=keep_output,
                results_list=wan_test_results,
            )
            if not passed:
                all_wan_tests_passed = False

    overall_duration = time.perf_counter() - overall_start_time

    print(SECTION_SEPARATOR)
    print("Test Summary")
    print(SECTION_SEPARATOR)

    all_tests_passed = True
    total_passed = 0
    total_tests = 0

    if test_files:
        passed_count = sum(1 for _, success, _ in test_results if success)
        total_count = len(test_results)

        print("\nExternal Files Based Round-Trip (frames -> external files -> frames):")
        for subfolder_name, success, _ in test_results:
            status = "PASS" if success else "FAIL"
            print(f"  {status}: {subfolder_name}")

        print(f"\nResults: {passed_count}/{total_count} tests passed")

        if not all_files_tests_passed:
            all_tests_passed = False
        total_passed += passed_count
        total_tests += total_count

    if test_wan:
        wan_passed_count = sum(1 for _, success, _ in wan_test_results if success)
        wan_total_count = len(wan_test_results)

        print("\nWAN Files Based Round-Trip (frames -> WAN -> frames):")
        for subfolder_name, success, _ in wan_test_results:
            status = "PASS" if success else "FAIL"
            print(f"  {status}: {subfolder_name}")

        print(f"\nResults: {wan_passed_count}/{wan_total_count} tests passed")

        if not all_wan_tests_passed:
            all_tests_passed = False
        total_passed += wan_passed_count
        total_tests += wan_total_count

    print()

    print(f"Overall Results: {total_passed}/{total_tests} tests passed")

    print(f"\nTotal Time: {overall_duration:.2f}s")

    if total_tests == 0:
        print("[FAIL] No tests were run")
        return False

    if all_tests_passed:
        print("[SUCCESS] All tests passed!")
        return True
    else:
        print("[FAIL] Some tests failed")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Test script for Wanimation Studio generators. Tests round-trip conversions."
    )
    parser.add_argument(
        "--keep-output",
        action="store_true",
        help="Keep generated output folders (generated-sprites and isolated_wan_files) for manual inspection. Skips cleanup steps.",
    )
    parser.add_argument(
        "--test-files",
        action="store_true",
        help="Run only the external files based test (frames -> external files -> frames).",
    )
    parser.add_argument(
        "--test-wan",
        action="store_true",
        help="Run only the WAN files based test (frames -> WAN -> frames).",
    )
    MODE_ARG_MAP = [
        ("--4bpp", "mode_4bpp", "4bpp", "Test 4bpp mode (standard 4-bit sprites)."),
        (
            "--4bpp-tiles",
            "mode_4bpp_tiles",
            "4bpp+tiles",
            "Test 4bpp+tiles mode (4bpp with tiles mode enabled).",
        ),
        (
            "--4bpp-base",
            "mode_4bpp_base",
            "4bpp+base",
            "Test 4bpp+base mode (4bpp with base palette).",
        ),
        (
            "--4bpp-tiles-base",
            "mode_4bpp_tiles_base",
            "4bpp+tiles+base",
            "Test 4bpp+tiles+base mode (4bpp with tiles and base palette).",
        ),
        ("--8bpp", "mode_8bpp", "8bpp", "Test 8bpp mode (256 color sprites)."),
        (
            "--8bpp-tiles",
            "mode_8bpp_tiles",
            "8bpp+tiles",
            "Test 8bpp+tiles mode (8bpp with tiles mode enabled).",
        ),
        (
            "--8bpp-base",
            "mode_8bpp_base",
            "8bpp+base",
            "Test 8bpp+base mode (8bpp with base palette).",
        ),
        (
            "--8bpp-tiles-base",
            "mode_8bpp_tiles_base",
            "8bpp+tiles+base",
            "Test 8bpp+tiles+base mode (8bpp with tiles and base palette).",
        ),
        (
            "--4bpp-base-sprite",
            "mode_4bpp_base_sprite",
            "4bpp_base",
            "Test 4bpp_base mode (Base sprite generation category).",
        ),
        (
            "--4bpp-tiles-base-sprite",
            "mode_4bpp_tiles_base_sprite",
            "4bpp_base+tiles",
            "Test 4bpp_base+tiles mode (Base sprite category with tiles).",
        ),
        (
            "--8bpp-base-sprite",
            "mode_8bpp_base_sprite",
            "8bpp_base",
            "Test 8bpp_base mode (Base sprite generation category).",
        ),
    ]

    for flag, dest, _, help_text in MODE_ARG_MAP:
        parser.add_argument(flag, dest=dest, action="store_true", help=help_text)

    parser.add_argument(
        "folder",
        nargs="?",
        help="Optional folder path containing demo frames. If not specified, uses tests/demo-frames",
    )
    args = parser.parse_args()

    if not args.test_files and not args.test_wan:
        run_files = True
        run_wan = True
    else:
        run_files = args.test_files
        run_wan = args.test_wan

    modes = [mode_name for _, dest, mode_name, _ in MODE_ARG_MAP if getattr(args, dest)]
    if not modes:
        modes = ALL_MODES

    frames_dir = None
    if args.folder:
        frames_dir = Path(args.folder).resolve()
        if not frames_dir.exists():
            print(f"Directory not found: {frames_dir}")
            sys.exit(1)

    success = run_tests(
        keep_output=args.keep_output,
        test_files=run_files,
        test_wan=run_wan,
        modes_to_test=modes,
        frames_dir=frames_dir,
    )
    sys.exit(0 if success else 1)
