"""Tests for DocumentContext state management and native Qt Signals."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import HotspotModel


@pytest.mark.spec("F-DSN-COMMAND-UNDO-001-C-002", "F-DSN-PROJECT-IO-006-C-007")
def test_document_context_initialization(qapp: QApplication) -> None:
    """Test initial state of DocumentContext."""
    _ = qapp
    ctx = DocumentContext()
    assert ctx.scene.id == "new_scene"
    assert not ctx.is_dirty
    assert ctx.selected_item_id is None


def test_document_context_selection(qapp: QApplication) -> None:
    """Test updating selection emits selection_changed signal."""
    _ = qapp
    ctx = DocumentContext()
    selected: list[str | None] = []
    ctx.selection_changed.connect(lambda item_id: selected.append(item_id))

    ctx.set_selection(item_id="walkbox:main")
    assert ctx.selected_item_id == "walkbox:main"
    assert selected == ["walkbox:main"]

    # Redundant selection should not re-trigger
    ctx.set_selection(item_id="walkbox:main")
    assert len(selected) == 1


@pytest.mark.feature("F-DSN-PROJECT-IO-003", hash="561e1")
@pytest.mark.constraint("F-DSN-PROJECT-IO-003-C-001", hash="3f606")
@pytest.mark.constraint("F-DSN-PROJECT-IO-002-C-002", hash="60a57")
def test_document_context_mutations(qapp: QApplication, tmp_path: Path) -> None:
    """Test walkbox and hotspot modifications trigger dirty flag and granular signals."""
    _ = qapp
    ctx = DocumentContext()
    dirty_events: list[bool] = []
    walkbox_events: list[bool] = []
    hotspot_events: list[str] = []
    saved_events: list[bool] = []

    ctx.dirty_changed.connect(lambda d: dirty_events.append(d))
    ctx.walkbox_changed.connect(lambda: walkbox_events.append(True))
    ctx.hotspot_changed.connect(lambda hs_id: hotspot_events.append(hs_id))
    ctx.scene_saved.connect(lambda: saved_events.append(True))

    # Add a hotspot to the scene
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_1",
            name="Inspect Door",
            walk_to=PixelPoint(x=50, y=50),
            actions={},
        )
    )

    ctx.update_walkbox_vertices(vertices=[(0, 0), (200, 0), (200, 200), (0, 200)])
    assert ctx.is_dirty
    assert len(walkbox_events) == 1
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 4
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0] == PixelPoint(x=0, y=0)

    ctx.update_hotspot_properties(hotspot_id="hs_1", name="Secret Door")
    assert len(hotspot_events) == 1
    assert hotspot_events[0] == "hs_1"
    hs = ctx.get_hotspot(hotspot_id="hs_1")
    assert hs is not None
    assert hs.name == "Secret Door"

    ctx.update_hotspot_polygon(hotspot_id="hs_1", polygon=[(10, 10), (50, 10), (50, 50), (10, 50)])
    assert len(hotspot_events) == 2
    assert hotspot_events[1] == "hs_1"

    # Test non-existent updates
    assert ctx.update_hotspot_polygon(hotspot_id="non_existent", polygon=[(0, 0)]) is None
    assert ctx.update_hotspot_properties(hotspot_id="non_existent", name="ghost") is None
    ctx.update_hotspot_properties(hotspot_id="hs_1", walk_to=PixelPoint(x=10, y=20), actions={"look": "text"})
    assert hs.walk_to == PixelPoint(x=10, y=20)
    assert hs.actions == {"look": "text"}

    # Test delete_hotspot
    ctx.delete_hotspot(hotspot_id="hs_1")
    assert ctx.get_hotspot(hotspot_id="hs_1") is None
    assert ctx.delete_hotspot(hotspot_id="hs_1") is None

    # Save should clear dirty and emit scene_saved
    save_path = tmp_path / "saved_scene.yaml"
    ctx.save(path=save_path)
    assert not ctx.is_dirty
    assert len(saved_events) == 1
    assert save_path.exists()


@pytest.mark.feature("F-DSN-PROJECT-IO-001", hash="cb612")
@pytest.mark.constraint("F-DSN-PROJECT-IO-001-C-002", hash="a986c")
def test_document_context_project_root_and_scene_discovery(qapp: QApplication, tmp_path: Path) -> None:
    """Test project root setting, asset resolution, and scene file discovery."""
    _ = qapp
    ctx = DocumentContext()
    root_events: list[Path | None] = []
    ctx.project_root_changed.connect(lambda r: root_events.append(r))

    # Create dummy Scene-Bundle project structure
    project_root = tmp_path / "my_game"
    scenes_dir = project_root / "assets" / "scenes"
    (scenes_dir / "room_intro").mkdir(parents=True)
    (scenes_dir / "noir" / "room_street").mkdir(parents=True)
    bg_dir = project_root / "assets" / "shared" / "backgrounds"
    bg_dir.mkdir(parents=True)
    dummy_bg = bg_dir / "test_bg.png"
    dummy_bg.write_bytes(b"dummy")

    scene_1 = scenes_dir / "room_intro" / "scene.yaml"
    scene_2 = scenes_dir / "noir" / "room_street" / "scene.yaml"
    scene_1.write_text("id: room_intro\n", encoding="utf-8")
    scene_2.write_text("id: room_street\n", encoding="utf-8")

    # Set root
    ctx.set_project_root(project_root=project_root)
    assert ctx.project_root == project_root.resolve()
    assert len(root_events) == 1

    # Asset resolution against project root
    resolved_bg = ctx.resolve_asset_path(relative_path="shared/backgrounds/test_bg.png")
    assert resolved_bg is not None
    assert resolved_bg.exists()
    assert resolved_bg == dummy_bg.resolve()

    # Discover scenes
    discovered = ctx.discover_scenes()
    assert len(discovered) == 2
    assert [b.scene_id for b in ctx.discover_scene_bundles()] == ["room_intro", "room_street"]


def test_document_context_master_pane_and_entity_visibility(qapp: QApplication) -> None:
    """Test 3-pane master visibility toggles and granular entity visibility."""
    _ = qapp
    ctx = DocumentContext()

    pane_events: list[tuple[str, bool]] = []
    entity_events: list[tuple[str, bool]] = []
    ctx.pane_visibility_changed.connect(lambda p, v: pane_events.append((p, v)))
    ctx.entity_visibility_changed.connect(lambda eid, v: entity_events.append((eid, v)))

    assert ctx.game_pane_visible is True
    assert ctx.guide_pane_visible is True
    assert ctx.edit_pane_visible is True

    ctx.set_guide_pane_visible(visible=False)
    assert ctx.guide_pane_visible is False
    assert pane_events == [("guide", False)]

    # Redundant set should not re-trigger signal
    ctx.set_guide_pane_visible(visible=False)
    assert len(pane_events) == 1

    # Test game and edit pane toggles
    ctx.set_game_pane_visible(visible=False)
    assert ctx.game_pane_visible is False
    assert pane_events[-1] == ("game", False)

    ctx.set_edit_pane_visible(visible=False)
    assert ctx.edit_pane_visible is False
    assert pane_events[-1] == ("edit", False)

    # Entity visibility defaults to True
    assert ctx.get_entity_visible(entity_id="hs_door") is True
    ctx.set_entity_visible(entity_id="hs_door", visible=False)
    assert ctx.get_entity_visible(entity_id="hs_door") is False
    assert entity_events == [("hs_door", False)]

    # Auto-activate visibility upon selection
    ctx.set_selection(item_id="hs_door")
    assert ctx.get_entity_visible(entity_id="hs_door") is True
    assert entity_events[-1] == ("hs_door", True)
    assert ctx.selected_item_id == "hs_door"

    # Default foreground layer is hidden
    assert ctx.get_layer_visible(layer="foreground") is False
    assert ctx.get_layer_visible(layer="background") is True

    # Dual pane item visibility (game vs guide)
    item_events: list[tuple[str, str, bool]] = []
    ctx.item_visibility_changed.connect(lambda eid, p, v: item_events.append((eid, p, v)))

    assert ctx.get_item_visible(entity_id="lantern_1", pane="game") is True
    assert ctx.get_item_visible(entity_id="lantern_1", pane="guide") is True

    ctx.set_item_visibility(entity_id="lantern_1", pane="game", visible=False)
    assert ctx.get_item_visible(entity_id="lantern_1", pane="game") is False
    assert ctx.get_item_visible(entity_id="lantern_1", pane="guide") is True
    assert item_events == [("lantern_1", "game", False)]

    # Redundant set should not trigger duplicate signal
    ctx.set_item_visibility(entity_id="lantern_1", pane="game", visible=False)
    assert len(item_events) == 1

    ctx.set_item_visibility(entity_id="lantern_1", pane="game", visible=True)
    assert ctx.get_item_visible(entity_id="lantern_1", pane="game") is True
    assert item_events[-1] == ("lantern_1", "game", True)


@pytest.mark.spec("F-DSN-PROJECT-IO-002-C-003")
def test_save_validates_against_scene_schema(tmp_path: Path) -> None:
    """Test DocumentContext.save() validates serialized YAML against scene.schema.json."""
    ctx = DocumentContext()
    ctx.scene.id = "valid_scene"
    out_file = tmp_path / "valid_scene.yaml"
    ctx.save(path=out_file)
    assert out_file.is_file()

    # Invalid serialized payload triggers pydantic.ValidationError before writing
    from unittest.mock import patch

    from pydantic import ValidationError

    with (
        patch("pacdesigner.state.scene_io.SceneIO.scene_to_dict", return_value={"id": 123}),
        pytest.raises(ValidationError),
    ):
        ctx.save(path=tmp_path / "invalid_scene.yaml")


def test_viewport_dimensions_remains_virtual_resolution_with_world_bounds(tmp_path: Path) -> None:
    """DocumentContext.viewport_dimensions stays at project virtual resolution even when world_bounds is larger."""
    from pacframework.core.scene.models import WorldBoundsModel

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "game_config.yaml").write_text(
        "assets:\n  assets_dir: assets\n"
        "window:\n  width: 640\n  height: 360\n  title: Test\n"
        "resolution:\n  virtual_width: 640\n  virtual_height: 360\n"
        "gameplay:\n  starting_scene: room_test\n",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    ctx.scene.scenery.world_bounds = WorldBoundsModel(width=1920, height=360)

    assert ctx.viewport_dimensions == (640, 360)
    assert ctx.target_dimensions == (1920, 360)


def test_get_drawing_audio_emitter_and_mapping() -> None:
    """Verify DocumentContext resolves entity-bound AudioEmitterModel entries."""
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig

    ctx = DocumentContext()
    ctx.scene.audio = None
    assert ctx.get_drawing_audio_emitter(drawing_id="bat_patrol") is None
    assert ctx.get_drawing_audio_emitters() == {}

    static_em = AudioEmitterModel(
        id="stadium_cheering",
        file="assets/audio/ambience/cheering.wav",
        bus=AudioBus.AMBIENCE,
        position=PixelPoint(x=960, y=175),
    )
    bat_em = AudioEmitterModel(
        id="bat_emitter",
        file="assets/audio/sfx/bat_chirp.wav",
        bus=AudioBus.SFX,
        target_entity_id="bat_patrol",
    )
    ctx.scene.audio = SceneAudioConfig(emitters=[static_em, bat_em])

    assert ctx.get_drawing_audio_emitter(drawing_id="bat_patrol") == bat_em
    assert ctx.get_drawing_audio_emitter(drawing_id="unknown") is None
    assert ctx.get_drawing_audio_emitters() == {"bat_patrol": bat_em}


def test_static_audio_emitter_facade_and_visibility_rename() -> None:
    """Verify DocumentContext static audio emitter facade and VisibilityManager rename migration."""
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel

    ctx = DocumentContext()
    assert ctx.generate_unique_audio_emitter_id() == "emitter_1"
    assert ctx.is_audio_emitter_id_unique(candidate_id="emitter_1") is True

    em = AudioEmitterModel(
        id="emitter_1",
        file="",
        bus=AudioBus.AMBIENCE,
        position=PixelPoint(x=300, y=200),
    )
    ctx.add_static_audio_emitter(emitter=em)
    ctx.set_selection(item_id="audio_emitter:emitter_1")
    ctx.set_item_visibility(entity_id="audio_emitter:emitter_1", pane="guide", visible=False)
    ctx.set_item_visibility(entity_id="audio_emitter:emitter_1", pane="game", visible=False)
    ctx.set_entity_visible(entity_id="audio_emitter:emitter_1", visible=False)

    renamed = em.model_copy(update={"id": "wind_loop"})
    assert ctx.update_static_audio_emitter(emitter_id="emitter_1", updated=renamed) is True
    assert ctx.update_static_audio_emitter(emitter_id="missing", updated=renamed) is False
    assert ctx.selected_item_id == "audio_emitter:wind_loop"
    assert ctx.get_item_visible(entity_id="audio_emitter:wind_loop", pane="guide") is False
    assert ctx.get_item_visible(entity_id="audio_emitter:wind_loop", pane="game") is False

    removed = ctx.remove_static_audio_emitter(emitter_id="wind_loop")
    assert removed is not None
    assert ctx.selected_item_id is None
    assert ctx.remove_static_audio_emitter(emitter_id="wind_loop") is None


@pytest.mark.spec("F-DSN-PROJECT-IO-007-C-003")
def test_create_new_scene_sets_dirty_clears_path_and_undo_stack() -> None:
    """Verify create_new_scene initializes an unsaved dirty scene, clears undo stack, and emits scene_loaded."""
    from pacframework.core.navigation import PixelPoint, PixelPolygon
    from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel

    ctx = DocumentContext()
    loaded_events: list[bool] = []
    ctx.scene_loaded.connect(lambda: loaded_events.append(True))

    new_scene = SceneModel(
        id="room_fresh",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=100),
            walkboxes=[
                WalkboxModel(
                    id="walkbox_1",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=200, y=0),
                            PixelPoint(x=200, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
        ),
        scenery=SceneryModel(),
        hotspots=[],
    )
    ctx.create_new_scene(scene=new_scene)

    assert ctx.scene.id == "room_fresh"
    assert ctx.file_path is None
    assert ctx.is_dirty is True
    assert ctx.undo_stack.count() == 0
    assert len(loaded_events) == 1
