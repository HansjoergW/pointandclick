"""Unit tests for core.assets.models AssetCatalogModel and AssetItemModel."""

import pytest

from pacframework.core.assets.models import AssetCatalogModel, AssetItemModel


def test_asset_item_model_instantiation() -> None:
    """Verifies fields and defaults of AssetItemModel."""
    item = AssetItemModel(
        asset_id="bg_street",
        source_provider="opengameart",
        file_path="backgrounds/street.png",
        type="background",
        license="CC0",
    )

    assert item.asset_id == "bg_street"
    assert item.source_provider == "opengameart"
    assert item.file_path == "backgrounds/street.png"
    assert item.type == "background"
    assert item.license == "CC0"
    assert item.properties == {}


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-002-C-003", hash="856b0")
def test_asset_catalog_model_validation() -> None:
    """Verifies collection validation in AssetCatalogModel."""
    catalog = AssetCatalogModel(
        assets=[
            AssetItemModel(
                asset_id="hero_sheet",
                source_provider="lpc",
                file_path="sprites/player/hero.png",
                type="spritesheet",
                license="CC-BY 3.0",
                properties={"frame_width": 64, "frame_height": 64},
            )
        ]
    )

    assert len(catalog.assets) == 1
    assert catalog.assets[0].asset_id == "hero_sheet"
    assert catalog.assets[0].properties["frame_width"] == 64
