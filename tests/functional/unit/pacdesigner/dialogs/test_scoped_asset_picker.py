"""Unit tests for ScopedAssetPicker and ThumbnailCache."""

from pathlib import Path

import pytest
import yaml
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from pacdesigner.dialogs.scoped_asset_picker import AssetSelection, ScopedAssetPicker
from pacdesigner.dialogs.thumbnail_cache import ThumbnailCache
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-002", hash="9702d")
def test_thumbnail_cache_generation(tmp_path: Path, qapp: QApplication) -> None:
    """Test generating and caching thumbnails from image files."""
    img_path = tmp_path / "test_img.png"
    img = QImage(200, 100, QImage.Format.Format_RGB32)
    img.fill(0xFF0000)
    img.save(str(img_path))

    cache = ThumbnailCache(max_size=64)
    pix = cache.get_thumbnail(file_path=img_path)
    assert not pix.isNull()
    assert pix.width() <= 64
    assert pix.height() <= 64

    # Cached retrieval
    pix2 = cache.get_thumbnail(file_path=img_path)
    assert pix2 == pix

    icon = cache.get_icon(file_path=img_path)
    assert not icon.isNull()


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-001", hash="87a0d")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-002", hash="9702d")
def test_scoped_asset_picker_lists_and_selects(tmp_path: Path, qapp: QApplication) -> None:
    """Test ScopedAssetPicker directory browsing and selection."""
    assets_dir = tmp_path / "assets" / "backgrounds"
    assets_dir.mkdir(parents=True)
    img1 = assets_dir / "bg1.png"
    img2 = assets_dir / "bg2.png"

    for p in (img1, img2):
        im = QImage(64, 64, QImage.Format.Format_RGB32)
        im.fill(0x00FF00)
        im.save(str(p))

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    picker = ScopedAssetPicker(
        context=context,
        scope_dir="assets/backgrounds",
        current_asset="backgrounds/bg2.png",
    )
    assert picker.get_selected_asset() == "backgrounds/bg2.png"


def test_scoped_asset_picker_directory_switching(tmp_path: Path, qapp: QApplication) -> None:
    """Verify ScopedAssetPicker supports switching asset directories and selects assets outside initial scope."""
    bg_dir = tmp_path / "assets" / "backgrounds"
    spr_dir = tmp_path / "assets" / "sprites"
    bg_dir.mkdir(parents=True)
    spr_dir.mkdir(parents=True)

    im = QImage(64, 64, QImage.Format.Format_RGB32)
    im.fill(0x00FF00)
    im.save(str(bg_dir / "bg.png"))
    im.save(str(spr_dir / "anim.png"))

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    picker = ScopedAssetPicker(
        context=context,
        scope_dir="assets/backgrounds",
    )
    # Check directory dropdown allows navigating across asset folders
    assert picker.current_scope_dir == "assets/backgrounds"
    picker.set_scope_dir(scope_dir="assets/sprites")
    assert picker.get_selected_asset() == "sprites/anim.png"


@pytest.mark.feature("F-DSN-INSPECTOR-007", hash="e864e")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-001", hash="87a0d")
def test_scoped_asset_picker_import_action(tmp_path: Path, qapp: QApplication) -> None:
    """Verify ScopedAssetPicker external import."""
    from unittest.mock import patch

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    scope = tmp_path / "assets" / "objects"
    scope.mkdir(parents=True, exist_ok=True)
    picker = ScopedAssetPicker(context=context, scope_dir="assets/objects")
    outside_file = tmp_path / "outside.png"
    outside_file.write_bytes(b"fake_image_bytes")
    with patch("PySide6.QtWidgets.QFileDialog.getOpenFileName", return_value=(str(outside_file), "Images (*.png)")):
        picker._on_import_clicked()
        assert (scope / "outside.png").exists()


@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-008", hash="7ecb5")
@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-009", hash="fc4be")
def test_scoped_asset_picker_expands_object_sheets_suppresses_backing_and_searches(
    tmp_path: Path, qapp: QApplication, caplog: pytest.LogCaptureFixture
) -> None:
    """Verify inline Object-Sheet expansion, backing PNG suppression, search, malformed YAML skip, and preselection."""
    objects_dir = tmp_path / "assets" / "objects"
    objects_dir.mkdir(parents=True)

    # Backing sheet image (must be suppressed from standalone tiles)
    sheet_png = objects_dir / "shop_sheet.png"
    img = QImage(64, 48, QImage.Format.Format_RGB32)
    img.fill(0x336699)
    img.save(str(sheet_png))

    # Standalone image (must remain visible)
    standalone_png = objects_dir / "lantern.png"
    img.save(str(standalone_png))

    # Valid Object-Sheet Manifest
    manifest_yaml = objects_dir / "shop_sheet.yaml"
    manifest_yaml.write_text(
        yaml.safe_dump(
            {
                "sheet_id": "wild_west_shop",
                "image": "shop_sheet.png",
                "objects": {
                    "barrel": {"x": 0, "y": 0, "width": 20, "height": 24},
                    "crate": {"x": 20, "y": 0, "width": 16, "height": 16},
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    # Malformed YAML (must be skipped with warning)
    (objects_dir / "broken.yaml").write_text(":::not_valid_yaml:::\n[", encoding="utf-8")

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    with caplog.at_level("WARNING"):
        picker = ScopedAssetPicker(
            context=context,
            scope_dir="assets/objects",
            current_asset="objects/shop_sheet.yaml",
            current_object_id="crate",
        )

    assert any("Skipping invalid Object-Sheet Manifest" in rec.message for rec in caplog.records)

    # 2 expanded sheet objects + 1 standalone lantern.png (shop_sheet.png suppressed)
    assert picker._asset_list.count() == 3
    labels = [picker._asset_list.item(i).text() for i in range(picker._asset_list.count())]
    assert not any("shop_sheet.png" in lbl for lbl in labels)
    assert any("barrel" in lbl and "wild_west_shop" in lbl and "20x24" in lbl for lbl in labels)
    assert any("crate" in lbl and "16x16" in lbl for lbl in labels)
    assert any("lantern.png" in lbl for lbl in labels)

    # Pre-selection restored (asset_path, object_id)
    assert picker.get_selected_asset_selection() == AssetSelection(
        asset_path="objects/shop_sheet.yaml",
        object_id="crate",
    )
    assert picker.get_selected_object_id() == "crate"

    # Search by object_id
    picker._search_edit.setText("barrel")
    visible_labels = [
        picker._asset_list.item(i).text()
        for i in range(picker._asset_list.count())
        if not picker._asset_list.item(i).isHidden()
    ]
    assert len(visible_labels) == 1
    assert "barrel" in visible_labels[0]

    # Search by sheet_id
    picker._search_edit.setText("wild_west_shop")
    visible_sheet = [
        picker._asset_list.item(i).text()
        for i in range(picker._asset_list.count())
        if not picker._asset_list.item(i).isHidden()
    ]
    assert len(visible_sheet) == 2

    # Selecting standalone returns object_id=None
    picker._search_edit.setText("")
    for i in range(picker._asset_list.count()):
        item = picker._asset_list.item(i)
        if item.text() == "lantern.png":
            picker._asset_list.setCurrentItem(item)
            break
    assert picker.get_selected_asset_selection() == AssetSelection(
        asset_path="objects/lantern.png",
        object_id=None,
    )


@pytest.mark.feature("F-FW-PROJECT-LAYOUT-007", hash="02c72")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-007-C-001", hash="dfcb7")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-007-C-002", hash="a0275")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-007-C-003", hash="e5720")
def test_scoped_asset_picker_scene_bundle_scope_shortcuts_and_serialization(tmp_path: Path, qapp: QApplication) -> None:
    """Verify Scene-Bundle default scope, one-click Scene/Shared toggle, and local vs shared serialization."""
    bundle = tmp_path / "assets" / "scenes" / "town" / "saloon_int"
    (bundle / "backgrounds").mkdir(parents=True)
    (bundle / "objects").mkdir(parents=True)
    shared_objs = tmp_path / "assets" / "shared" / "objects"
    shared_objs.mkdir(parents=True)

    im = QImage(32, 32, QImage.Format.Format_RGB32)
    im.fill(0x112233)
    im.save(str(bundle / "backgrounds" / "l1_sky.png"))
    im.save(str(bundle / "objects" / "stool.png"))
    im.save(str(shared_objs / "barrel.png"))

    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)

    picker = ScopedAssetPicker(
        context=context,
        scope_dir="assets/backgrounds",
        scene_bundle_dir=bundle,
    )
    assert picker.current_scope_dir == "assets/scenes/town/saloon_int/backgrounds"
    assert picker.get_selected_asset() == "backgrounds/l1_sky.png"

    # Quick-switch to Scene: Objects
    picker._scene_obj_btn.click()
    assert picker.current_scope_dir == "assets/scenes/town/saloon_int/objects"
    assert picker.get_selected_asset() == "objects/stool.png"

    # Quick-switch to Shared: Objects -> serialized as shared/objects/barrel.png
    picker._shared_obj_btn.click()
    assert picker.current_scope_dir == "assets/shared/objects"
    assert picker.get_selected_asset() == "shared/objects/barrel.png"

    # Explicit inherit_context_bundle=False suppresses active scene bundle even when context has a loaded scene
    (bundle / "scene.yaml").write_text("id: saloon_int\n", encoding="utf-8")
    context._file_path = bundle / "scene.yaml"
    bundleless = ScopedAssetPicker(
        context=context,
        scope_dir="assets/scenes/town/saloon_int/backgrounds",
        inherit_context_bundle=False,
    )
    assert not bundleless._scene_bg_btn.isEnabled()
    assert bundleless.get_selected_asset() == "scenes/town/saloon_int/backgrounds/l1_sky.png"
