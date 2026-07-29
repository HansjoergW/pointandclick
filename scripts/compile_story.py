"""Ink Story Compiler Script.

Compiles dialogue/main_story.ink to dialogue/main_story.json using the inklecate compiler.
If inklecate is not found, prints instructions for manual compilation or installation.

Usage:
    poetry run python scripts/compile_story.py
"""

import os
import shutil
import subprocess
import sys


def main() -> None:
    """Find inklecate and compile the main story Ink script."""
    ink_file = os.path.join("dialogue", "main_story.ink")
    json_file = os.path.join("assets", "story", "main_story.json")

    if not os.path.exists(ink_file):
        print(f"Error: Source story file '{ink_file}' not found.", file=sys.stderr)
        sys.exit(1)

    os.makedirs(os.path.dirname(json_file), exist_ok=True)

    # Search for inklecate in PATH or local directory
    compiler_path = shutil.which("inklecate")

    if not compiler_path:
        # Check current directory, localtools, or subdirectories
        possible_paths = [
            os.path.join(os.getcwd(), "inklecate"),
            os.path.join(os.getcwd(), "inklecate.exe"),
            os.path.join("localtools", "inklecate", "inklecate"),
            os.path.join("localtools", "inklecate", "inklecate.exe"),
        ]
        for path in possible_paths:
            if os.path.exists(path):
                compiler_path = path
                break

    if not compiler_path:
        print("=" * 80)
        print("WARNING: 'inklecate' compiler executable not found in PATH or project directory.")
        print("To compile the story automatically, please:")
        print("  1. Download 'inklecate' from https://github.com/inkle/ink/releases")
        print("  2. Place it in your system PATH or directly in the project root directory.")
        print()
        print("Alternatively, you can manually export your story to JSON using the Inky editor:")
        print("  - Open 'dialogue/main_story.ink' in Inky.")
        print(f"  - Select File -> Export to JSON... and save it as '{json_file}'.")
        print("=" * 80)
        # We don't fail the build script hard so that clean environments can build other assets
        sys.exit(0)

    print(f"Compiling '{ink_file}' to '{json_file}' using {compiler_path}...")
    try:
        result = subprocess.run(
            [compiler_path, "-o", json_file, ink_file],
            check=True,
            capture_output=True,
            text=True,
        )
        print("Compilation successful.")
        if result.stdout:
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error compiling Ink story: {e}", file=sys.stderr)
        if e.stderr:
            print(e.stderr, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
