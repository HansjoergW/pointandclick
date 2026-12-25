"""End-to-End tests for UC-FW-013: Scene-Bundle and Shared-Core Project Asset Layout."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from PIL import Image
from PySide6.QtWidgets import QApplication, QDialogButtonBox
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver

from pacdesigner.dialogs.audio_preview_picker import AudioPreviewPicker
from pacdesigner.dialogs.new_scene_dialog import NewSceneDialog
from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.project_resolver import ProjectResolver
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.json.loader import SceneLoader
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.preview_bootstrap import create_preview_environment
from pacframework.testing.validators_i18n import validate_i18n_key_references, validate_i18n_parity
from pacframework.testing.validators_scenes import validate_scene_bundles


def _write_png(*, path: Path) -> None:
    """Write a minimal valid 16x16 RGBA PNG image."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (16, 16), (120, 80, 40, 255)).save(path)


def _build_canonical_project(*, root: Path) -> Path:
    """Scaffold a canonical Scene-Bundle + Shared-Core project under root."""
    assets = root / "assets"
    (assets / "config").mkdir(parents=True)
    (assets / "config" / "game_config.yaml").write_text(
        "assets:\n  assets_dir: assets\ngameplay:\n  starting_scene: saloon_int\n",
        encoding="utf-8",
    )

    # Shared Core
    (assets / "shared" / "inventory").mkdir(parents=True)
    (assets / "shared" / "inventory" / "items.yaml").write_text("items: []\n", encoding="utf-8")
    (assets / "shared" / "sprites" / "player").mkdir(parents=True)
    _write_png(path=assets / "shared" / "sprites" / "player" / "player.png")
    (assets / "shared" / "sprites" / "player" / "player.yaml").write_text(
        "sprite_id: player\nimage: player.png\nframe_size:\n  width: 16\n  height: 16\n"
        "animations:\n  idle_south:\n    fps: 1\n    frames: [0]\n",
        encoding="utf-8",
    )
    _write_png(path=assets / "shared" / "objects" / "barrel.png")
    (assets / "shared" / "audio" / "music").mkdir(parents=True)
    (assets / "shared" / "audio" / "music" / "theme.ogg").write_bytes(b"OggS")
    (assets / "shared" / "story").mkdir(parents=True)
    (assets / "shared" / "story" / "main_story.json").write_text(
        '{"inkVersion": 21, "root": [["done", {"#f": 5, "#n": "g-0"}], null], "listDefs": {}}',
        encoding="utf-8",
    )
    (assets / "shared" / "i18n" / "en").mkdir(parents=True)
    (assets / "shared" / "i18n" / "de").mkdir(parents=True)
    (assets / "shared" / "i18n" / "i18n_manifest.yaml").write_text(
        "default_language: en\nlanguages:\n"
        "  - {code: en, name: English, english_name: English}\n"
        "  - {code: de, name: Deutsch, english_name: German}\n",
        encoding="utf-8",
    )
    (assets / "shared" / "i18n" / "en" / "common.yaml").write_text("ui.ok: OK\n", encoding="utf-8")
    (assets / "shared" / "i18n" / "de" / "common.yaml").write_text("ui.ok: OK\n", encoding="utf-8")

    # Ungrouped Scene Bundle (depth 0)
    intro = assets / "scenes" / "intro"
    _write_png(path=intro / "backgrounds" / "intro_bg.png")
    (intro / "scene.yaml").write_text(
        yaml.safe_dump(
            {
                "id": "intro",
                "title": "ui.ok",
                "player": {
                    "start_point": [10, 10],
                    "walkboxes": [{"id": "main", "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]}],
                },
                "scenery": {"background_image": "backgrounds/intro_bg.png"},
                "hotspots": [],
            }
        ),
        encoding="utf-8",
    )

    # Zone-grouped Scene Bundle (depth 1)
    saloon = assets / "scenes" / "town" / "saloon_int"
    _write_png(path=saloon / "backgrounds" / "saloon_bg.png")
    _write_png(path=saloon / "objects" / "stool.png")
    (saloon / "audio").mkdir(parents=True)
    (saloon / "audio" / "rain.ogg").write_bytes(b"OggS")
    (saloon / "i18n").mkdir(parents=True)
    (saloon / "i18n" / "en.yaml").write_text("scene.saloon.title: The Saloon\n", encoding="utf-8")
    (saloon / "i18n" / "de.yaml").write_text("scene.saloon.title: Der Saloon\n", encoding="utf-8")
    (saloon / "scene.yaml").write_text(
        yaml.safe_dump(
            {
                "id": "saloon_int",
                "title": "scene.saloon.title",
                "player": {
                    "start_point": [20, 20],
                    "walkboxes": [{"id": "main", "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]}],
                },
                "scenery": {
                    "background_image": "backgrounds/saloon_bg.png",
                    "drawings": [
                        {
                            "id": "shared_barrel",
                            "type": "static_img_object",
                            "image": "shared/objects/barrel.png",
                            "drawbox": {"bottom_left": [0, 0], "top_right": [16, 16]},
                        }
                    ],
                },
                "hotspots": [],
            }
        ),
        encoding="utf-8",
    )
    return root


def _verify_designer_bundle_ergonomics(*, root: Path) -> None:
    """Verify Scene Designer bundle discovery, NewSceneDialog Zone validation, and scene-scoped pickers."""
    app = QApplication.instance() or QApplication([])
    assert app is not None
    ctx = DocumentContext()
    ctx.set_project_root(project_root=root)
    ctx.load_scene(path=root / "assets" / "scenes" / "town" / "saloon_int" / "scene.yaml")

    labels = [ProjectResolver.format_bundle_label(bundle=b) for b in ctx.discover_scene_bundles()]
    assert labels == ["intro", "town / saloon_int"]

    new_dlg = NewSceneDialog(
        existing_scene_ids={b.scene_id for b in ctx.discover_scene_bundles()},
        existing_file_stems={b.scene_id for b in ctx.discover_scene_bundles()},
        existing_zones=ProjectResolver.list_zones(project_root=root),
        context=ctx,
    )
    ok_btn = new_dlg._button_box.button(QDialogButtonBox.StandardButton.Ok)
    assert ok_btn is not None
    new_dlg._scene_id_edit.setText("saloon_int")
    assert not ok_btn.isEnabled()
    new_dlg._scene_id_edit.setText("jail_int")
    new_dlg._zone_combo.setCurrentText("town")
    assert ok_btn.isEnabled()
    assert new_dlg.zone == "town"

    asset_picker = ScopedAssetPicker(context=ctx, scope_dir="assets/objects", scene_bundle_dir=ctx.scene_bundle_dir)
    assert asset_picker.current_scope_dir == "assets/scenes/town/saloon_int/objects"
    assert asset_picker.get_selected_asset() == "objects/stool.png"
    asset_picker._shared_obj_btn.click()
    assert asset_picker.get_selected_asset() == "shared/objects/barrel.png"

    audio_picker = AudioPreviewPicker(
        context=ctx,
        scope_dir="assets/shared/audio/music",
        scene_bundle_dir=ctx.scene_bundle_dir,
    )
    assert audio_picker.current_scope_dir == "assets/scenes/town/saloon_int/audio"
    assert audio_picker.get_selected_asset() == "audio/rain.ogg"
    audio_picker._shared_audio_btn.click()
    assert audio_picker.get_selected_asset() == "shared/audio/music/theme.ogg"


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-013")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-001", hash="3c97f")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-002", hash="38313")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-003", hash="244a5")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-004", hash="aff8c")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-005", hash="44c42")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-006", hash="d8fab")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-007", hash="02c72")
def test_e2e_scene_bundle_and_shared_core_project_layout(
    bootstrap_driver: BootstrapAppDriver,
    tmp_path: Path,
) -> None:
    """UC-FW-013: End-to-end Scene-Bundle + Shared-Core layout across framework, i18n, plugin, and designer."""
    driver = bootstrap_driver
    root = _build_canonical_project(root=tmp_path / "my_adventure")

    driver.step("Step 1: Load PACGameConfig via Scene-Bundle + Shared-Core convention defaults")
    cfg_path = PACGameConfig.find_config_in_project(project_root=root)
    config = PACGameConfig.from_file(path=cfg_path, base_dir=root)
    assert config.shared_dir == (root / "assets" / "shared").resolve()
    assert config.scenes_dir == (root / "assets" / "scenes").resolve()
    assert config.items_file == (root / "assets" / "shared" / "inventory" / "items.yaml").resolve()
    assert config.player_sprite == (root / "assets" / "shared" / "sprites" / "player" / "player.yaml").resolve()
    assert config.ink_story_file == (root / "assets" / "shared" / "story" / "main_story.json").resolve()
    assert config.i18n_dir == (root / "assets" / "shared" / "i18n").resolve()
    i18n_dir = config.i18n_dir
    assert i18n_dir is not None

    driver.step("Step 2: Discover Scene Bundles across 0 and 1 Zone levels and load by scene_id")
    bundles = SceneLoader.discover_scene_bundles(scenes_path=config.scenes_dir)
    assert [(b.zone, b.scene_id) for b in bundles] == [(None, "intro"), ("town", "saloon_int")]

    sm = SceneManager(scenes_path=config.scenes_dir, assets_path=config.assets_dir)
    scene = sm.load_scene(scene_id="saloon_int")
    assert scene.id == "saloon_int"
    assert sm.current_scene_bundle_dir == (root / "assets" / "scenes" / "town" / "saloon_int").resolve()

    driver.step("Step 3: Verify Scene-Local-First resolution, shared/ lookup, traversal guard, and staged preview")
    assert (
        config.resolve_scene_asset_path(
            asset_path="backgrounds/saloon_bg.png",
            scene_bundle_dir=sm.current_scene_bundle_dir,
        )
        == (root / "assets" / "scenes" / "town" / "saloon_int" / "backgrounds" / "saloon_bg.png").resolve()
    )
    assert (
        config.resolve_scene_asset_path(
            asset_path="shared/objects/barrel.png",
            scene_bundle_dir=sm.current_scene_bundle_dir,
        )
        == (root / "assets" / "shared" / "objects" / "barrel.png").resolve()
    )
    with pytest.raises(ValueError, match="escapes assets_dir"):
        config.resolve_scene_asset_path(
            asset_path="../../../../escape.txt",
            scene_bundle_dir=sm.current_scene_bundle_dir,
        )

    staged = root / ".pac" / "staging" / "saloon_int.staged.yaml"
    staged.parent.mkdir(parents=True)
    staged.write_text((root / "assets" / "scenes" / "town" / "saloon_int" / "scene.yaml").read_text(), encoding="utf-8")
    _, preview_view = create_preview_environment(
        project_root=root,
        scene_id="saloon_int",
        scene_file=staged,
        scene_bundle_dir=sm.current_scene_bundle_dir,
    )
    preview_view.setup()
    assert preview_view.context.scene_manager.current_scene_bundle_dir == sm.current_scene_bundle_dir

    driver.step("Step 4: Verify distributed scene i18n loading and pytest plugin bundle validation")
    loc = LocalizationManager(i18n_dir=i18n_dir, default_language="en", scenes_dir=config.scenes_dir)
    assert loc.t(key="scene.saloon.title") == "The Saloon"
    loc.set_language(lang_code="de")
    assert loc.t(key="scene.saloon.title") == "Der Saloon"

    validate_scene_bundles(config=config)
    validate_i18n_parity(i18n_dir=i18n_dir, default_language="en", scenes_dir=config.scenes_dir)
    validate_i18n_key_references(i18n_dir=i18n_dir, default_language="en", scenes_dir=config.scenes_dir)

    driver.step("Step 5: Verify Scene Designer bundle discovery, Zone validation, and scene-scoped pickers")
    _verify_designer_bundle_ergonomics(root=root)
