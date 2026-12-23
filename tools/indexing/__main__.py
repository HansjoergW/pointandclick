"""CLI entry point for tools.indexing (`poetry run python -m tools.indexing`)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tools.indexing.code_index import update_code_index_file, verify_code_index_sync
from tools.indexing.module_map import update_module_map_file, verify_module_map_sync
from tools.indexing.test_index import update_test_index_file, verify_test_index_sync


def main(*, argv: list[str] | None = None) -> int:
    """CLI orchestrator for codebase indizes and module map."""
    parser = argparse.ArgumentParser(
        description="Generate or verify pacframework codebase indizes and architectural module map."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify if code_index, test_index, and module_map are synchronized without modifying them.",
    )
    args = parser.parse_args(argv)
    repo_root = Path.cwd()

    if args.check:
        print("Checking index synchronization...")
        map_errors = verify_module_map_sync(root_dir=repo_root)
        code_errors = verify_code_index_sync(root_dir=repo_root)
        test_errors = verify_test_index_sync(root_dir=repo_root)

        all_errors = map_errors + code_errors + test_errors
        if all_errors:
            for err in all_errors:
                print(f"  [ERROR] {err}", file=sys.stderr)
            return 1
        print("All indizes and module map are synchronized.")
        return 0

    print("Updating module map and indizes...")
    map_changed = update_module_map_file()
    code_changed = update_code_index_file()
    test_changed = update_test_index_file()

    print(
        f"Done. (module_map: {'updated' if map_changed else 'unchanged'}, "
        f"code_index: {'updated' if code_changed else 'unchanged'}, "
        f"test_index: {'updated' if test_changed else 'unchanged'})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
