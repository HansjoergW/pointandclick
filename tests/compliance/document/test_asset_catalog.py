"""Compliance tests for asset catalog and schema validation."""

import json
from pathlib import Path

import jsonschema
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("DOC-AST-001-C-01")
def test_asset_catalog_schema_validation() -> None:
    """Verifies that the global asset database validates against the asset schema."""
    schema_path = PROJECT_ROOT / "data" / "schemas" / "asset.schema.json"
    assets_path = PROJECT_ROOT / "data" / "assets.json"

    assert schema_path.exists(), f"Asset schema not found at: {schema_path}"
    assert assets_path.exists(), f"Asset database not found at: {assets_path}"

    with open(schema_path, encoding="utf-8") as f:
        schema = json.load(f)

    with open(assets_path, encoding="utf-8") as f:
        assets_data = json.load(f)

    try:
        jsonschema.validate(instance=assets_data, schema=schema)
    except jsonschema.exceptions.ValidationError as e:
        pytest.fail(f"Asset catalog validation failed against schema: {e.message}")
