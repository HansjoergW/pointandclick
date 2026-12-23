"""Unit tests for reversible Walkbox lifecycle and property QUndoCommands."""

import pytest

from pacdesigner.commands.walkbox_commands import (
    AddWalkboxCommand,
    DeleteWalkboxCommand,
    UpdateWalkboxPropertyCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import WalkboxModel


def _make_rect(x0: int, y0: int, x1: int, y1: int) -> PixelPolygon:
    return PixelPolygon(
        vertices=[
            PixelPoint(x=x0, y=y0),
            PixelPoint(x=x1, y=y0),
            PixelPoint(x=x1, y=y1),
            PixelPoint(x=x0, y=y1),
        ]
    )


class TestWalkboxCommands:
    """Tests for AddWalkboxCommand, UpdateWalkboxPropertyCommand, and DeleteWalkboxCommand."""

    @pytest.mark.constraint("F-DSN-HIERARCHY-008-C-002", hash="a33ab")
    def test_add_walkbox_command_redo_and_undo(self) -> None:
        """Adding a walkbox appends it, selects it, and cleanly removes it on undo."""
        scene = SceneIO.create_empty_scene(scene_id="room_test")
        ctx = DocumentContext(scene=scene)
        new_id = ctx.generate_unique_walkbox_id()
        assert new_id == "walkbox_1"

        wb = WalkboxModel(id=new_id, polygon=_make_rect(100, 100, 300, 200), enabled_if=None)
        ctx.push_command(command=AddWalkboxCommand(context=ctx, walkbox=wb))

        assert [w.id for w in ctx.scene.player.walkboxes] == ["main", "walkbox_1"]
        assert ctx.selected_item_id == "walkbox:walkbox_1"

        ctx.undo_stack.undo()
        assert [w.id for w in ctx.scene.player.walkboxes] == ["main"]
        assert ctx.selected_item_id is None

    @pytest.mark.constraint("F-DSN-HIERARCHY-008-C-003", hash="b33e0")
    def test_delete_walkbox_command_preserves_index_and_blocks_last_walkbox(self) -> None:
        """Deleting restores walkbox at exact index on undo and refuses to delete the last remaining walkbox."""
        scene = SceneIO.create_empty_scene(scene_id="room_test")
        scene.player.walkboxes.append(
            WalkboxModel(id="alcove", polygon=_make_rect(200, 50, 300, 150), enabled_if="door_open")
        )
        scene.player.walkboxes.append(WalkboxModel(id="patio", polygon=_make_rect(400, 50, 500, 150)))
        ctx = DocumentContext(scene=scene)
        ctx.set_selection(item_id="walkbox:alcove")

        ctx.push_command(command=DeleteWalkboxCommand(context=ctx, walkbox_id="alcove"))
        assert [w.id for w in ctx.scene.player.walkboxes] == ["main", "patio"]
        assert ctx.selected_item_id is None

        ctx.undo_stack.undo()
        assert [w.id for w in ctx.scene.player.walkboxes] == ["main", "alcove", "patio"]
        assert ctx.scene.player.walkboxes[1].enabled_if == "door_open"

        # Single walkbox cannot be deleted
        single_scene = SceneIO.create_empty_scene(scene_id="room_single")
        single_ctx = DocumentContext(scene=single_scene)
        assert single_ctx.remove_walkbox(walkbox_id="main") is None
        assert len(single_ctx.scene.player.walkboxes) == 1

    @pytest.mark.constraint("F-DSN-INSPECTOR-002-C-003", hash="a5b86")
    def test_update_walkbox_property_command_rename_preserves_selection_and_visibility(self) -> None:
        """Renaming a walkbox migrates selection and GuidePane visibility state and undoes cleanly."""
        scene = SceneIO.create_empty_scene(scene_id="room_test")
        ctx = DocumentContext(scene=scene)
        ctx.set_item_visibility(entity_id="walkbox:main", pane="guide", visible=False)
        ctx.set_selection(item_id="walkbox:main")

        old_wb = ctx.scene.player.walkboxes[0].model_copy(deep=True)
        new_wb = old_wb.model_copy(deep=True)
        new_wb.id = "street_center"
        new_wb.enabled_if = "has_key"

        ctx.push_command(command=UpdateWalkboxPropertyCommand(context=ctx, old_walkbox=old_wb, new_walkbox=new_wb))
        assert ctx.scene.player.walkboxes[0].id == "street_center"
        assert ctx.scene.player.walkboxes[0].enabled_if == "has_key"
        assert ctx.selected_item_id == "walkbox:street_center"
        assert ctx.get_item_visible(entity_id="walkbox:street_center", pane="guide") is False

        ctx.undo_stack.undo()
        assert ctx.scene.player.walkboxes[0].id == "main"
        assert ctx.scene.player.walkboxes[0].enabled_if is None
        assert ctx.selected_item_id == "walkbox:main"
        assert ctx.get_item_visible(entity_id="walkbox:main", pane="guide") is False
