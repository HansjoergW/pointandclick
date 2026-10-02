"""Tests for Undo/Redo command system in EditorContext."""

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.editor.state.commands import CommandHistory
from pacframework.editor.state.editor_context import EditorContext, ElementType


def test_command_history_basic() -> None:
    """Test CommandHistory stack limits and push/undo/redo mechanics."""
    history = CommandHistory(max_depth=2)
    assert not history.can_undo
    assert not history.can_redo
    assert not history.undo()
    assert not history.redo()

    executed: list[int] = []
    undone: list[int] = []

    class DummyCmd:
        def __init__(self, val: int) -> None:
            self.val = val

        def execute(self) -> None:
            executed.append(self.val)

        def undo(self) -> None:
            undone.append(self.val)

    history.push(command=DummyCmd(1))
    history.push(command=DummyCmd(2))
    assert history.can_undo
    assert not history.can_redo

    # Exceed max_depth
    history.push(command=DummyCmd(3))
    assert history.can_undo
    assert history.undo()
    assert undone == [3]
    assert history.can_redo

    assert history.redo()
    assert executed == [3]

    history.clear()
    assert not history.can_undo
    assert not history.can_redo


def test_move_walkbox_vertex_undo_redo() -> None:
    """Test undoing and redoing walkbox vertex movement."""
    context = EditorContext.create_new(scene_id="cmd_scene")
    context.clear_dirty()
    assert not context.is_dirty

    original_pt = context.scene.player.walkbox.vertices[0]
    new_pt = Point(x=120.0, y=130.0)

    # Move vertex
    context.move_walkbox_vertex(index=0, new_point=new_pt)
    assert context.scene.player.walkbox.vertices[0] == new_pt
    assert context.command_history.can_undo
    assert not context.command_history.can_redo

    # Undo move
    assert context.undo()
    assert context.scene.player.walkbox.vertices[0] == original_pt
    assert context.command_history.can_redo

    # Redo move
    assert context.redo()
    assert context.scene.player.walkbox.vertices[0] == new_pt


def test_insert_and_remove_walkbox_vertex_undo_redo() -> None:
    """Test undoing and redoing walkbox vertex insertion and removal."""
    context = EditorContext.create_new(scene_id="cmd_scene")
    orig_count = len(context.scene.player.walkbox.vertices)

    insert_pt = Point(x=250.0, y=100.0)
    context.insert_walkbox_vertex(after_index=0, point=insert_pt)
    assert len(context.scene.player.walkbox.vertices) == orig_count + 1
    assert context.scene.player.walkbox.vertices[1] == insert_pt
    assert context.selection.element_type == ElementType.WALKBOX_VERTEX
    assert context.selection.sub_index == 1

    # Undo insert
    assert context.undo()
    assert len(context.scene.player.walkbox.vertices) == orig_count
    assert context.scene.player.walkbox.vertices[1] != insert_pt

    # Redo insert
    assert context.redo()
    assert len(context.scene.player.walkbox.vertices) == orig_count + 1

    # Remove vertex
    assert context.remove_walkbox_vertex(index=1)
    assert len(context.scene.player.walkbox.vertices) == orig_count

    # Undo removal
    assert context.undo()
    assert len(context.scene.player.walkbox.vertices) == orig_count + 1
    assert context.scene.player.walkbox.vertices[1] == insert_pt

    # Redo removal
    assert context.redo()
    assert len(context.scene.player.walkbox.vertices) == orig_count


def test_move_hotspot_vertex_undo_redo() -> None:
    """Test undoing and redoing hotspot polygon vertex movement."""
    context = EditorContext.create_new(scene_id="cmd_scene")
    hotspot = HotspotModel(
        id="door",
        name="Door",
        polygon=Polygon(
            vertices=[
                Point(x=10, y=10),
                Point(x=50, y=10),
                Point(x=50, y=100),
                Point(x=10, y=100),
            ]
        ),
        actions={"look": "Look at door"},
    )
    context.scene.hotspots.append(hotspot)
    orig_hs = context.get_hotspot_by_id(hotspot_id="door")
    assert orig_hs is not None
    assert orig_hs.polygon is not None
    orig_pt = orig_hs.polygon.vertices[0]
    new_pt = Point(x=22.0, y=22.0)

    context.move_hotspot_vertex(hotspot_id="door", vertex_index=0, new_point=new_pt)
    hs_after_move = context.get_hotspot_by_id(hotspot_id="door")
    assert hs_after_move is not None
    assert hs_after_move.polygon is not None
    assert hs_after_move.polygon.vertices[0] == new_pt

    # Undo
    assert context.undo()
    hs_after_undo = context.get_hotspot_by_id(hotspot_id="door")
    assert hs_after_undo is not None
    assert hs_after_undo.polygon is not None
    assert hs_after_undo.polygon.vertices[0] == orig_pt

    # Redo
    assert context.redo()
    hs_after_redo = context.get_hotspot_by_id(hotspot_id="door")
    assert hs_after_redo is not None
    assert hs_after_redo.polygon is not None
    assert hs_after_redo.polygon.vertices[0] == new_pt


def test_remove_walkbox_vertex_enforces_triangle_minimum() -> None:
    """Test that removing vertices cannot break the minimum triangle requirement."""
    context = EditorContext.create_new(scene_id="cmd_scene")
    # default has 4 vertices
    assert context.remove_walkbox_vertex(index=0)
    assert len(context.scene.player.walkbox.vertices) == 3

    # Attempting to remove below 3 returns False and records nothing
    assert not context.remove_walkbox_vertex(index=0)
    assert len(context.scene.player.walkbox.vertices) == 3
