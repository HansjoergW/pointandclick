"""Tests for DocumentContext state management and event subscriptions."""

from pathlib import Path

from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import HotspotModel


def test_document_context_initialization() -> None:
    """Test initial state of DocumentContext."""
    ctx = DocumentContext()
    assert ctx.scene.id == "new_scene"
    assert not ctx.is_dirty
    assert ctx.selected_item_id is None


def test_document_context_selection() -> None:
    """Test updating selection notifies subscribers."""
    ctx = DocumentContext()
    selected: list[str | None] = []
    ctx.subscribe_selection_changed(callback=lambda item_id: selected.append(item_id))

    ctx.set_selection(item_id="walkbox")
    assert ctx.selected_item_id == "walkbox"
    assert selected == ["walkbox"]

    # Redundant selection should not re-trigger
    ctx.set_selection(item_id="walkbox")
    assert len(selected) == 1


def test_document_context_mutations(tmp_path: Path) -> None:
    """Test walkbox and hotspot modifications trigger dirty flag and scene callbacks."""
    ctx = DocumentContext()
    dirty_events: list[bool] = []
    scene_changed: list[bool] = []

    ctx.subscribe_dirty_changed(callback=lambda d: dirty_events.append(d))
    ctx.subscribe_scene_changed(callback=lambda: scene_changed.append(True))

    # Add a hotspot to the scene
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_1",
            name="Inspect Door",
            walk_to=Point(x=50, y=50),
            actions={},
        )
    )

    ctx.update_walkbox_vertices(vertices=[(0, 0), (200, 0), (200, 200), (0, 200)])
    assert ctx.is_dirty
    assert len(ctx.scene.player.walkbox.vertices) == 4
    assert ctx.scene.player.walkbox.vertices[0] == Point(x=0, y=0)

    ctx.update_hotspot_properties(hotspot_id="hs_1", name="Secret Door")
    hs = ctx.get_hotspot(hotspot_id="hs_1")
    assert hs is not None
    assert hs.name == "Secret Door"

    # Save should clear dirty
    save_path = tmp_path / "saved_scene.yaml"
    ctx.save(path=save_path)
    assert not ctx.is_dirty
    assert save_path.exists()


def test_document_context_project_root_and_scene_discovery(tmp_path: Path) -> None:
    """Test project root setting, asset resolution, and scene file discovery."""
    ctx = DocumentContext()
    root_events: list[Path | None] = []
    ctx.subscribe_project_root_changed(callback=lambda r: root_events.append(r))

    # Create dummy project structure
    project_root = tmp_path / "my_game"
    scenes_dir = project_root / "assets" / "data" / "scenes"
    scenes_dir.mkdir(parents=True)
    bg_dir = project_root / "assets" / "backgrounds"
    bg_dir.mkdir(parents=True)
    dummy_bg = bg_dir / "test_bg.png"
    dummy_bg.write_bytes(b"dummy")

    scene_1 = scenes_dir / "room_intro.yaml"
    scene_2 = scenes_dir / "room_street.yaml"
    scene_1.write_text("id: room_intro\n")
    scene_2.write_text("id: room_street\n")

    # Set root
    ctx.set_project_root(project_root=project_root)
    assert ctx.project_root == project_root.resolve()
    assert len(root_events) == 1

    # Asset resolution against project root
    resolved_bg = ctx.resolve_asset_path(relative_path="assets/backgrounds/test_bg.png")
    assert resolved_bg is not None
    assert resolved_bg.exists()
    assert resolved_bg == dummy_bg.resolve()

    # Discover scenes
    discovered = ctx.discover_scenes()
    assert len(discovered) == 2
    assert [p.name for p in discovered] == ["room_intro.yaml", "room_street.yaml"]

