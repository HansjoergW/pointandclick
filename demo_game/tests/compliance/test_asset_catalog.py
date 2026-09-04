"""Compliance tests for demo game asset catalog validation."""

from pathlib import Path

import pytest

from pacframework.testing import validate_asset_catalog

GAME_ROOT = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = GAME_ROOT.parent


@pytest.mark.compliance("DOC-AST-001-C-01")
def test_demo_game_asset_catalog_schema_validation() -> None:
    """Verifies that the demo game asset database validates against the asset catalog model."""
    assets_yaml = GAME_ROOT / "assets" / "data" / "assets.yaml"
    assets_path = assets_yaml if assets_yaml.is_file() else (GAME_ROOT / "assets" / "data" / "assets.json")

    validate_asset_catalog(assets_json_path=assets_path)
