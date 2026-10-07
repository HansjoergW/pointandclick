"""Canonical path constants shared by all test categories (CDE-TST-014).

This is the ONLY module under ``tests/`` allowed to derive locations from ``__file__``.
"""

from pathlib import Path
from typing import Final

REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
"""Absolute path of the repository root."""

SUPPORT_RESOURCES_DIR: Final[Path] = REPO_ROOT / "tests" / "functional" / "support" / "resources"
"""Synthetic test resources used by functional tests (CDE-TST-007)."""

SUPPORT_SCENES_DIR: Final[Path] = SUPPORT_RESOURCES_DIR / "data" / "scenes"
"""Synthetic scene definitions."""

SUPPORT_ITEMS_FILE: Final[Path] = SUPPORT_RESOURCES_DIR / "data" / "items.json"
"""Synthetic inventory item database."""

SUPPORT_STORY_FILE: Final[Path] = SUPPORT_RESOURCES_DIR / "story" / "main_story.json"
"""Synthetic compiled Ink story."""
