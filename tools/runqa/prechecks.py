"""Pre-check routines for formatting, lint auto-fixing, and index updates."""

import subprocess
import sys
from pathlib import Path


def auto_format_codebase(*, separator: str, demo_python: str) -> None:
    """Auto-format and auto-fix simple lint issues before running verification.

    Args:
        separator: Visual separator string for terminal printing.
        demo_python: Python executable path for the demo_game environment.
    """
    print(f"\n{separator}")
    print("  Pre-Check: Auto-Formatting & Auto-Fixing (Ruff)")
    print(separator)

    # Framework auto-format in root
    framework_targets = ["src/", "tests/", "tools/"]
    existing_framework = [t for t in framework_targets if Path(t).exists()]
    if existing_framework:
        print(f"  Formatting framework targets: {', '.join(existing_framework)}")
        subprocess.run([sys.executable, "-m", "ruff", "format", *existing_framework], cwd=".")
        subprocess.run([sys.executable, "-m", "ruff", "check", "--fix", *existing_framework], cwd=".")

    # Demo game auto-format in demo_game/ context
    demo_targets = ["src/", "tests/"]
    existing_demo = [t for t in demo_targets if (Path("demo_game") / t).exists()]
    if existing_demo:
        print(f"  Formatting demo_game targets: {', '.join(existing_demo)}")
        subprocess.run([demo_python, "-m", "ruff", "format", *existing_demo], cwd="demo_game")
        subprocess.run([demo_python, "-m", "ruff", "check", "--fix", *existing_demo], cwd="demo_game")


def auto_update_code_index(*, separator: str) -> None:
    """Auto-update codebase index (docs/product/architecture/code_index.json).

    Args:
        separator: Visual separator string for terminal printing.
    """
    print(f"\n{separator}")
    print("  Pre-Check: Auto-Updating Codebase Index")
    print(separator)
    update_script = Path("scripts") / "update_code_index.py"
    if update_script.exists():
        subprocess.run([sys.executable, str(update_script)], cwd=".")


def auto_update_test_index(*, separator: str) -> None:
    """Auto-update test codebase index (docs/product/architecture/test_index.json).

    Args:
        separator: Visual separator string for terminal printing.
    """
    print(f"\n{separator}")
    print("  Pre-Check: Auto-Updating Test Codebase Index")
    print(separator)
    update_script = Path("scripts") / "update_test_index.py"
    if update_script.exists():
        subprocess.run([sys.executable, str(update_script)], cwd=".")


def auto_update_module_map(*, separator: str) -> None:
    """Auto-update architectural module map (docs/product/architecture/module_map.md).

    Args:
        separator: Visual separator string for terminal printing.
    """
    print(f"\n{separator}")
    print("  Pre-Check: Auto-Updating Module Map")
    print(separator)
    update_script = Path("scripts") / "update_module_map.py"
    if update_script.exists():
        subprocess.run([sys.executable, str(update_script)], cwd=".")


def run_quiet_prechecks(*, demo_python: str) -> None:
    """Run formatting and index update pre-checks quietly without terminal banners.

    Args:
        demo_python: Python executable path for the demo_game environment.
    """
    framework_targets = ["src/", "tests/", "tools/"]
    existing_framework = [t for t in framework_targets if Path(t).exists()]
    if existing_framework:
        subprocess.run(
            [sys.executable, "-m", "ruff", "format", *existing_framework],
            cwd=".",
            capture_output=True,
        )
        subprocess.run(
            [sys.executable, "-m", "ruff", "check", "--fix", *existing_framework],
            cwd=".",
            capture_output=True,
        )

    demo_targets = ["src/", "tests/"]
    existing_demo = [t for t in demo_targets if (Path("demo_game") / t).exists()]
    if existing_demo:
        subprocess.run(
            [demo_python, "-m", "ruff", "format", *existing_demo],
            cwd="demo_game",
            capture_output=True,
        )
        subprocess.run(
            [demo_python, "-m", "ruff", "check", "--fix", *existing_demo],
            cwd="demo_game",
            capture_output=True,
        )

    update_code_script = Path("scripts") / "update_code_index.py"
    if update_code_script.exists():
        subprocess.run([sys.executable, str(update_code_script)], cwd=".", capture_output=True)

    update_test_script = Path("scripts") / "update_test_index.py"
    if update_test_script.exists():
        subprocess.run([sys.executable, str(update_test_script)], cwd=".", capture_output=True)

    update_map_script = Path("scripts") / "update_module_map.py"
    if update_map_script.exists():
        subprocess.run([sys.executable, str(update_map_script)], cwd=".", capture_output=True)
