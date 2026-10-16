"""Unit tests for MoveDrawingCommand."""

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.commands.drawing_commands import MoveDrawingCommand
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    """Ensure QApplication instance exists."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app  # type: ignore[return-value]


def test_move_drawing_command_redo_and_undo(qapp: QApplication) -> None:
    """Verify MoveDrawingCommand applies translation on redo and reverts on undo."""
    context = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="lamp_post",
        image="assets/lamp.png",
        drawbox=BoundingBox(
            bottom_left=Point(x=100.0, y=50.0),
            top_right=Point(x=140.0, y=150.0),
        ),
    )
    context.scene.scenery.drawings = [drawing]

    cmd = MoveDrawingCommand(
        context=context,
        drawing_id="lamp_post",
        delta_x=25.0,
        delta_y=-10.0,
    )

    # Initial position
    target = context.get_drawing(drawing_id="lamp_post")
    assert target is not None
    assert target.drawbox is not None
    assert target.drawbox.bottom_left.x == 100.0
    assert target.drawbox.bottom_left.y == 50.0
    assert target.drawbox.top_right.x == 140.0
    assert target.drawbox.top_right.y == 150.0

    # Redo
    cmd.redo()
    assert target.drawbox.bottom_left.x == 125.0
    assert target.drawbox.bottom_left.y == 40.0
    assert target.drawbox.top_right.x == 165.0
    assert target.drawbox.top_right.y == 140.0

    # Undo
    cmd.undo()
    assert target.drawbox.bottom_left.x == 100.0
    assert target.drawbox.bottom_left.y == 50.0
    assert target.drawbox.top_right.x == 140.0
    assert target.drawbox.top_right.y == 150.0
