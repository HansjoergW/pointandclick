"""Standalone module entry point for launching the LPC Sprite Creator dialog."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from pacdesigner.sprite_creator.dialog import LpcSpriteCreatorDialog


def main(*, argv: list[str] | None = None) -> None:
    """Parse CLI arguments and execute LpcSpriteCreatorDialog."""
    parser = argparse.ArgumentParser(description="LPC Sprite Creator")
    parser.add_argument("--assets-dir", type=Path, required=True)
    parser.add_argument("--definition", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args(args=argv)

    app = QApplication.instance() or QApplication(sys.argv)
    dialog = LpcSpriteCreatorDialog(
        assets_dir=args.assets_dir,
        default_dir=args.output or Path.cwd(),
        definition_path=args.definition,
    )
    dialog.exec()
    app.processEvents()


if __name__ == "__main__":
    main()

