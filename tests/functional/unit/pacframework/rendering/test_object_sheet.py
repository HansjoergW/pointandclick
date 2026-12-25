"""Unit tests for Object-Sheet Manifest models, region resolution, and sub-region texture loading."""

from pathlib import Path
from unittest.mock import patch

import arcade
import pytest
import yaml
from PIL import Image
from pydantic import ValidationError

from pacframework.exceptions import AssetNotFoundError, InvalidAssetManifestError
from pacframework.rendering.object_sheet import (
    ObjectRegionModel,
    ObjectSheetManifestModel,
    clear_object_sheet_texture_cache,
    load_static_image_texture,
    resolve_object_sheet_region,
)


@pytest.fixture(autouse=True)
def _reset_object_sheet_cache() -> None:
    """Ensure Object-Sheet texture cache is clean before and after each test."""
    clear_object_sheet_texture_cache()


def _create_sheet_png(*, path: Path, width: int = 64, height: int = 48) -> Path:
    """Create a synthetic RGBA PNG sheet for cropped texture tests."""
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (width, height), (255, 0, 0, 255))
    img.save(path)
    return path


def _write_manifest(*, path: Path, payload: dict[str, object]) -> Path:
    """Write a YAML Object-Sheet Manifest to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return path


@pytest.mark.feature("F-FW-SCENE-RENDERING-007", hash="d7002")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-007-C-001", hash="ed0a7")
def test_object_sheet_manifest_and_region_validation() -> None:
    """Verify ObjectRegionModel and ObjectSheetManifestModel enforce DR-007 integer bounds."""
    region = ObjectRegionModel(x=0, y=10, width=32, height=24)
    assert (region.x, region.y, region.width, region.height) == (0, 10, 32, 24)

    manifest = ObjectSheetManifestModel(
        sheet_id="wild_west_shop",
        image="wild_west_shop.png",
        objects={"barrel": region},
    )
    assert manifest.sheet_id == "wild_west_shop"
    assert manifest.objects["barrel"].width == 32

    empty_objects = ObjectSheetManifestModel(sheet_id="empty_sheet", image="sheet.png")
    assert empty_objects.objects == {}

    with pytest.raises(ValidationError):
        ObjectRegionModel(x=-1, y=0, width=10, height=10)
    with pytest.raises(ValidationError):
        ObjectRegionModel(x=0, y=0, width=0, height=10)
    with pytest.raises(ValidationError):
        ObjectRegionModel(x=0, y=0, width=10, height=-5)
    with pytest.raises(ValidationError):
        ObjectRegionModel(x=1.5, y=0, width=10, height=10)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        ObjectRegionModel(x=True, y=0, width=10, height=10)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        ObjectSheetManifestModel(sheet_id="", image="sheet.png")
    with pytest.raises(ValidationError):
        ObjectSheetManifestModel(sheet_id="valid", image="")


@pytest.mark.feature("F-FW-SCENE-RENDERING-007", hash="d7002")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-007-C-002", hash="cb102")
def test_load_static_image_texture_crops_and_caches(tmp_path: Path) -> None:
    """Verify sub-region cropping returns exact dimensions and caches per (manifest_path, object_id)."""
    objects_dir = tmp_path / "assets" / "objects"
    _create_sheet_png(path=objects_dir / "shop_sheet.png", width=64, height=48)
    manifest_path = _write_manifest(
        path=objects_dir / "shop_sheet.yaml",
        payload={
            "sheet_id": "shop",
            "image": "shop_sheet.png",
            "objects": {"barrel": {"x": 8, "y": 4, "width": 20, "height": 16}},
        },
    )

    with patch("arcade.load_texture", wraps=arcade.load_texture) as spy_load:
        tex1 = load_static_image_texture(
            image="assets/objects/shop_sheet.yaml",
            object_id="barrel",
            assets_path=tmp_path / "assets",
        )
        tex2 = load_static_image_texture(
            image=str(manifest_path),
            object_id="barrel",
            assets_path=tmp_path / "assets",
        )
        assert tex1 is tex2
        assert tex1.width == 20
        assert tex1.height == 16
        assert spy_load.call_count == 1

    clear_object_sheet_texture_cache()
    tex3 = load_static_image_texture(
        image="assets/objects/shop_sheet.yaml",
        object_id="barrel",
        assets_path=tmp_path / "assets",
    )
    assert tex3 is not tex1
    assert tex3.width == 20


@pytest.mark.feature("F-FW-SCENE-RENDERING-007", hash="d7002")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-007-C-003", hash="d1124")
def test_object_sheet_errors_raise_explicit_engine_exceptions(tmp_path: Path) -> None:
    """Verify missing manifests, invalid schemas, unknown IDs, out-of-bounds regions, and raw PNGs raise errors."""
    assets_dir = tmp_path / "assets"
    objects_dir = assets_dir / "objects"
    sheet_png = _create_sheet_png(path=objects_dir / "sheet.png", width=32, height=32)

    # Missing manifest
    with pytest.raises(AssetNotFoundError):
        resolve_object_sheet_region(manifest_path=objects_dir / "missing.yaml", object_id="barrel")

    # Binary PNG passed as manifest (no raw PNG sniffing)
    with pytest.raises(InvalidAssetManifestError):
        resolve_object_sheet_region(manifest_path=sheet_png, object_id="barrel")

    # Invalid YAML schema
    bad_schema = _write_manifest(path=objects_dir / "bad_schema.yaml", payload={"sheet_id": ""})
    with pytest.raises(InvalidAssetManifestError):
        resolve_object_sheet_region(manifest_path=bad_schema, object_id="barrel")

    # Unknown object_id
    valid_manifest = _write_manifest(
        path=objects_dir / "valid.yaml",
        payload={
            "sheet_id": "shop",
            "image": "sheet.png",
            "objects": {"barrel": {"x": 0, "y": 0, "width": 16, "height": 16}},
        },
    )
    with pytest.raises(InvalidAssetManifestError, match="Unknown object_id"):
        resolve_object_sheet_region(manifest_path=valid_manifest, object_id="crate")

    # Missing backing image
    missing_img_manifest = _write_manifest(
        path=objects_dir / "missing_img.yaml",
        payload={
            "sheet_id": "shop",
            "image": "does_not_exist.png",
            "objects": {"barrel": {"x": 0, "y": 0, "width": 16, "height": 16}},
        },
    )
    with pytest.raises(AssetNotFoundError):
        resolve_object_sheet_region(manifest_path=missing_img_manifest, object_id="barrel")

    # Out-of-bounds region
    oob_manifest = _write_manifest(
        path=objects_dir / "oob.yaml",
        payload={
            "sheet_id": "shop",
            "image": "sheet.png",
            "objects": {"huge": {"x": 20, "y": 20, "width": 20, "height": 20}},
        },
    )
    with pytest.raises(InvalidAssetManifestError, match="exceeds backing image bounds"):
        load_static_image_texture(image=str(oob_manifest), object_id="huge")

    # Manifest without object_id
    with pytest.raises(InvalidAssetManifestError, match="requires a non-empty object_id"):
        load_static_image_texture(image=str(valid_manifest), object_id=None)

    # Whitespace object_id
    with pytest.raises(InvalidAssetManifestError, match="non-empty string"):
        load_static_image_texture(image=str(valid_manifest), object_id="   ")


def test_resolve_object_sheet_region_assets_path_fallback(tmp_path: Path) -> None:
    """Verify backing image resolves via assets_path fallback when not next to manifest."""
    assets_dir = tmp_path / "assets"
    shared_png = _create_sheet_png(path=assets_dir / "shared" / "props.png", width=32, height=32)
    manifest_path = _write_manifest(
        path=assets_dir / "objects" / "props.yaml",
        payload={
            "sheet_id": "props",
            "image": "assets/shared/props.png",
            "objects": {"mug": {"x": 2, "y": 2, "width": 8, "height": 8}},
        },
    )
    resolved_img, region = resolve_object_sheet_region(
        manifest_path=manifest_path,
        object_id="mug",
        assets_path=assets_dir,
    )
    assert resolved_img == shared_png
    assert region.width == 8


@pytest.mark.spec("F-FW-SCENE-RENDERING-004-C-005")
def test_load_static_image_texture_flip_x_flip_y_and_cache(tmp_path: Path) -> None:
    """Verify load-time horizontal/vertical mirroring for standalone and Object-Sheet textures with cache isolation."""
    clear_object_sheet_texture_cache()
    # Create an asymmetric 4x4 PNG (red top-left, green top-right, blue bottom-left, yellow bottom-right)
    img = Image.new("RGBA", (4, 4), (0, 0, 0, 255))
    img.putpixel((0, 0), (255, 0, 0, 255))
    img.putpixel((3, 0), (0, 255, 0, 255))
    img.putpixel((0, 3), (0, 0, 255, 255))
    img.putpixel((3, 3), (255, 255, 0, 255))
    png_path = tmp_path / "asym.png"
    img.save(png_path)

    tex_normal = load_static_image_texture(image=str(png_path))
    tex_flip_x = load_static_image_texture(image=str(png_path), flip_x=True)
    tex_flip_y = load_static_image_texture(image=str(png_path), flip_y=True)
    tex_flip_xy = load_static_image_texture(image=str(png_path), flip_x=True, flip_y=True)

    # Distinct cached instances per flip combination
    assert tex_normal is not tex_flip_x
    assert tex_normal is not tex_flip_y
    assert tex_flip_x is not tex_flip_xy
    assert load_static_image_texture(image=str(png_path), flip_x=True) is tex_flip_x

    # Verify Arcade 3.x UV vertex_order transform on each flipped Texture
    assert tex_normal._vertex_order == (0, 1, 2, 3)
    assert tex_flip_x._vertex_order == (1, 0, 3, 2)
    assert tex_flip_y._vertex_order == (2, 3, 0, 1)
    assert tex_flip_xy._vertex_order == (3, 2, 1, 0)

    # Also verify Object-Sheet Manifest sub-region mirroring + cache clearing
    manifest_path = _write_manifest(
        path=tmp_path / "asym.yaml",
        payload={
            "sheet_id": "asym",
            "image": "asym.png",
            "objects": {"tile": {"x": 0, "y": 0, "width": 4, "height": 4}},
        },
    )
    sheet_normal = load_static_image_texture(image=str(manifest_path), object_id="tile")
    sheet_flip_x = load_static_image_texture(image=str(manifest_path), object_id="tile", flip_x=True)
    assert sheet_normal is not sheet_flip_x
    assert sheet_normal._vertex_order == (0, 1, 2, 3)
    assert sheet_flip_x._vertex_order == (1, 0, 3, 2)
    assert load_static_image_texture(image=str(manifest_path), object_id="tile", flip_x=True) is sheet_flip_x

    clear_object_sheet_texture_cache()
    assert load_static_image_texture(image=str(png_path), flip_x=True) is not tex_flip_x
    assert load_static_image_texture(image=str(manifest_path), object_id="tile", flip_x=True) is not sheet_flip_x


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-002", hash="6b9c2")
def test_resolve_object_sheet_region_scene_local_first(tmp_path: Path) -> None:
    """Verify Object-Sheet Manifest resolves scene-local manifests first and manifest-relative images."""
    assets_dir = tmp_path / "assets"
    bundle_dir = assets_dir / "scenes" / "town" / "saloon"
    objects_dir = bundle_dir / "objects"
    objects_dir.mkdir(parents=True)

    img = Image.new("RGBA", (16, 16), (255, 0, 0, 255))
    local_png = objects_dir / "props.png"
    img.save(local_png)
    _write_manifest(
        path=objects_dir / "props.yaml",
        payload={
            "sheet_id": "saloon_props",
            "image": "props.png",
            "objects": {"stool": {"x": 0, "y": 0, "width": 8, "height": 8}},
        },
    )

    resolved_img, region = resolve_object_sheet_region(
        manifest_path=Path("objects/props.yaml"),
        object_id="stool",
        assets_path=assets_dir,
        scene_bundle_dir=bundle_dir,
    )
    assert resolved_img == local_png
    assert region.width == 8
