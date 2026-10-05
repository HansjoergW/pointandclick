"""Entry point and application lifecycle for pacdesigner."""

import argparse
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.document_context import DocumentContext


def main() -> None:
    """Launch the standalone pacdesigner application."""
    parser = argparse.ArgumentParser(description="pacdesigner — Point & Click Scene Designer")
    parser.add_argument(
        "-s",
        "--scene",
        type=str,
        default=None,
        help="Path to initial scene YAML or JSON file to open.",
    )
    args = parser.parse_args()

    app = QApplication.instance()
    if not isinstance(app, QApplication):
        app = QApplication(sys.argv)

    context = DocumentContext()
    if args.scene:
        target_path = Path(args.scene).resolve()
        if target_path.exists():
            context.load_scene(path=target_path)

    window = MainWindow(context=context)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
