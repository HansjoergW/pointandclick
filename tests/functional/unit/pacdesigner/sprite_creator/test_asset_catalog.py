"""Unit tests for LpcAssetCatalog scanning and filtering."""

from __future__ import annotations

from pathlib import Path

import pytest

from pacdesigner.sprite_creator.asset_catalog import LpcAssetCatalog


def _touch_png(base: Path, rel: str) -> None:
    """Create an empty placeholder PNG file at the given relative path."""
    target = base / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"")


class TestLpcAssetCatalog:
    """Tests for LpcAssetCatalog."""

    def test_scan_and_filter_by_body_type_and_search(self, tmp_path: Path) -> None:
        """Body-mesh layers filter strictly by body_type while hair is shared."""
        _touch_png(tmp_path, "torso/jacket/trench/male/dark_gray.png")
        _touch_png(tmp_path, "torso/jacket/trench/female/dark_gray.png")
        _touch_png(tmp_path, "hair/buzzcut/adult/black.png")
        _touch_png(tmp_path, "hair/long/female/blonde.png")

        catalog = LpcAssetCatalog(assets_dir=tmp_path)
        catalog.scan()

        male_jackets = catalog.list_assets(
            main_folder="torso",
            sub_layer="jacket",
            body_type="male",
            search_text="trench",
        )
        assert [e.layer_path for e in male_jackets] == ["torso::jacket::trench::male::dark_gray"]

        hair_for_male = catalog.list_assets(
            main_folder="hair",
            sub_layer="",
            body_type="male",
        )
        assert len(hair_for_male) == 2

    def test_scan_missing_directory_is_safe(self, tmp_path: Path) -> None:
        """Scanning a non-existent directory produces an empty catalog without raising."""
        catalog = LpcAssetCatalog(assets_dir=tmp_path / "missing")
        catalog.scan()
        assert catalog.list_assets(main_folder="body", sub_layer="bodies", body_type="male") == []


@pytest.mark.spec("F-DSN-LPC-SPRITE-CREATOR-003-C-002")
def test_species_variant_filtering_allows_species_folders_and_head_layers(tmp_path: Path) -> None:
    """Verify species folders under body and shared head layers remain available across body types."""
    (tmp_path / "body" / "bodies" / "skeleton").mkdir(parents=True)
    (tmp_path / "body" / "bodies" / "skeleton" / "white.png").write_bytes(b"png")
    (tmp_path / "head" / "heads" / "human" / "male").mkdir(parents=True)
    (tmp_path / "head" / "heads" / "human" / "male" / "light.png").write_bytes(b"png")

    catalog = LpcAssetCatalog(assets_dir=tmp_path)
    catalog.scan()
    head_assets = catalog.list_assets(main_folder="head", sub_layer="heads", body_type="female")
    assert any("light.png" in str(a) for a in head_assets)
