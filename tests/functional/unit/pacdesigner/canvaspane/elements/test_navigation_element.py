"""Unit tests for NavigationPointElement."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.trace("F-DSN-CANVAS-009")
@pytest.mark.spec("F-DSN-CANVAS-009-C-011", "F-DSN-CANVAS-014-C-004", "F-DSN-CANVAS-014-C-005")
def test_navigation_element_properties() -> None:
    """Verifies NavigationPointElement properties, spawn distinction, and direction."""
    pos = QPointF(50.0, 80.0)
    spawn_elem = NavigationPointElement(
        element_id="player_spawn",
        position=pos,
        name="Player Start",
        is_spawn=True,
    )

    assert spawn_elem.id == "player_spawn"
    assert spawn_elem.position == pos
    assert spawn_elem.is_spawn is True
    assert spawn_elem.direction == "down"
    assert spawn_elem.is_visible_in_game_pane is False
    assert spawn_elem.is_visible_in_guide_pane is True
    assert spawn_elem.is_editable is True
    assert spawn_elem.ground_y == 80.0
    assert spawn_elem.z_index == 30

    spawn_elem.set_visible_in_guide_pane(visible=False)
    assert spawn_elem.is_visible_in_guide_pane is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_navigation_element_draw_guide_pane() -> None:
    """Verifies draw_guide_pane renders spawn pins and directional entrance arrows."""
    spawn_elem = NavigationPointElement(
        element_id="spawn",
        position=QPointF(20.0, 20.0),
        is_spawn=True,
    )
    entrance_up = NavigationPointElement(
        element_id="ent_up",
        position=QPointF(40.0, 40.0),
        direction="up",
        is_spawn=False,
    )
    entrance_left = NavigationPointElement(
        element_id="ent_left",
        position=QPointF(60.0, 60.0),
        direction="left",
        is_spawn=False,
    )

    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)

    # GamePane draw no-op
    spawn_elem.draw_game_pane(painter=painter)

    # GuidePane draw
    spawn_elem.draw_guide_pane(painter=painter)
    entrance_up.draw_guide_pane(painter=painter)
    entrance_left.draw_guide_pane(painter=painter)
    painter.end()


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_navigation_element_mouse_events_interaction() -> None:
    """Verifies mouse event handling and drag on navigation element."""
    elem = NavigationPointElement(element_id="pin_1", position=QPointF(10.0, 10.0))
    event = CanvasMouseEvent(
        scene_pos=Point(x=10.0, y=10.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )
    assert elem.on_edit_mouse_press(event=event) is True
    assert elem._selected is True

    # Miss click deselects
    miss_evt = CanvasMouseEvent(
        scene_pos=Point(x=100.0, y=100.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )
    assert elem.on_edit_mouse_press(event=miss_evt) is True
    assert elem._selected is False


def test_navigation_element_manipulation() -> None:
    """Exercise entrance pin selection, drag, and nudging."""
    ctx = MagicMock()
    ctx.scene.height = 600.0
    ctx.scene.player.entrances = {
        "door_a": EntranceModel(position=PixelPoint(x=50, y=50), direction="left", initial_action=None)
    }
    elem = NavigationPointElement(
        element_id="door_a",
        position=QPointF(50.0, 550.0),
        scene_height=600.0,
        context=ctx,
    )

    # Select entrance pin
    press_evt = CanvasMouseEvent(scene_pos=Point(x=50.0, y=550.0), button=Qt.MouseButton.LeftButton)
    assert elem.on_edit_mouse_press(event=press_evt) is True
    assert elem.nudge(dx=1.0, dy=1.0) is True

    move_evt = CanvasMouseEvent(scene_pos=Point(x=55.0, y=545.0), button=Qt.MouseButton.LeftButton)
    elem.on_edit_mouse_move(event=move_evt)
    elem.on_edit_mouse_release(event=move_evt)
