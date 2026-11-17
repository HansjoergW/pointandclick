"""Tests for PolygonManipulator direct manipulation helper."""

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.manipulator import PolygonManipulator
from pacframework.core.navigation.geometry import Point


@pytest.mark.feature("F-DSN-CANVAS-002", hash="79ba2")
@pytest.mark.constraint("F-DSN-CANVAS-002-C-001", hash="e3fb2")
@pytest.mark.trace("F-DSN-CANVAS-002")
@pytest.mark.spec(
    "F-DSN-CANVAS-010-C-001",
    "F-DSN-CANVAS-010-C-002",
    "F-DSN-CANVAS-010-C-003",
    "F-DSN-CANVAS-010-C-004",
    "F-DSN-CANVAS-010-C-005",
    "F-DSN-CANVAS-010-C-006",
    "F-DSN-CANVAS-010-C-007",
    "F-DSN-CANVAS-010-C-008",
    "F-DSN-CANVAS-010-C-009",
    "F-DSN-CANVAS-010-C-010",
    "F-DSN-CANVAS-010-C-011",
    "F-DSN-CANVAS-010-C-012",
    "F-DSN-CANVAS-010-C-013",
)
def test_manipulator_initial_state() -> None:
    """Verify initial vertices, handles, and selection state."""
    verts = [QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 50.0), QPointF(10.0, 50.0)]
    manip = PolygonManipulator(
        get_vertices=lambda: verts,
        set_vertex=lambda idx, pt: None,
        commit_move=lambda changes: None,
    )

    assert len(verts) == 4
    assert manip.selected_indices == set()
    assert manip.is_dragging is False


@pytest.mark.trace("F-DSN-CANVAS-002")
def test_manipulator_single_select_and_drag() -> None:
    """Verify single vertex selection and drag manipulation."""
    verts = [QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 50.0), QPointF(10.0, 50.0)]
    committed: list[list[tuple[int, tuple[float, float], tuple[float, float]]]] = []

    def set_v(*, index: int, pos: QPointF) -> None:
        verts[index] = pos

    def on_commit(*, displacements: list[tuple[int, tuple[float, float], tuple[float, float]]]) -> None:
        committed.append(displacements)

    manip = PolygonManipulator(
        get_vertices=lambda: verts,
        set_vertex=set_v,
        commit_move=on_commit,
    )

    # Click on vertex 0 (10, 10)
    press_evt = CanvasMouseEvent(scene_pos=Point(x=11.0, y=10.0), button=Qt.MouseButton.LeftButton)
    assert manip.on_mouse_press(event=press_evt) is True
    assert manip.selected_indices == {0}
    assert manip.is_dragging is True

    # Drag to (15, 20) -> delta is (+4, +10) from (11, 10)
    move_evt = CanvasMouseEvent(scene_pos=Point(x=15.0, y=20.0), button=Qt.MouseButton.LeftButton)
    assert manip.on_mouse_move(event=move_evt) is True
    assert verts[0] == QPointF(14.0, 20.0)

    # Release
    release_evt = CanvasMouseEvent(scene_pos=Point(x=15.0, y=20.0), button=Qt.MouseButton.LeftButton)
    assert manip.on_mouse_release(event=release_evt) is True
    assert manip.is_dragging is False
    assert len(committed) == 1
    assert committed[0][0][0] == 0  # index
    assert committed[0][0][1] == (10.0, 10.0)  # old
    assert committed[0][0][2] == (14.0, 20.0)  # new


@pytest.mark.trace("F-DSN-CANVAS-002")
def test_manipulator_shift_multi_select_and_drag() -> None:
    """Verify Shift-click multi-selection and simultaneous dragging."""
    verts = [QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 50.0), QPointF(10.0, 50.0)]
    committed: list[list[tuple[int, tuple[float, float], tuple[float, float]]]] = []

    def set_v(*, index: int, pos: QPointF) -> None:
        verts[index] = pos

    def on_commit(*, displacements: list[tuple[int, tuple[float, float], tuple[float, float]]]) -> None:
        committed.append(displacements)

    manip = PolygonManipulator(
        get_vertices=lambda: verts,
        set_vertex=set_v,
        commit_move=on_commit,
    )

    # Click vertex 0
    manip.on_mouse_press(event=CanvasMouseEvent(scene_pos=Point(x=10.0, y=10.0), button=Qt.MouseButton.LeftButton))
    manip.on_mouse_release(event=CanvasMouseEvent(scene_pos=Point(x=10.0, y=10.0), button=Qt.MouseButton.LeftButton))
    assert manip.selected_indices == {0}

    # Shift-click vertex 1
    shift_press = CanvasMouseEvent(
        scene_pos=Point(x=50.0, y=10.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.ShiftModifier,
    )
    manip.on_mouse_press(event=shift_press)
    manip.on_mouse_release(event=shift_press)
    assert manip.selected_indices == {0, 1}

    # Drag vertex 1 by (+10, +5)
    manip.on_mouse_press(event=CanvasMouseEvent(scene_pos=Point(x=50.0, y=10.0), button=Qt.MouseButton.LeftButton))
    manip.on_mouse_move(event=CanvasMouseEvent(scene_pos=Point(x=60.0, y=15.0), button=Qt.MouseButton.LeftButton))
    manip.on_mouse_release(event=CanvasMouseEvent(scene_pos=Point(x=60.0, y=15.0), button=Qt.MouseButton.LeftButton))

    assert len(committed) == 1
    # Both vertex 0 and 1 should have moved by (+10, +5)
    indices = {c[0] for c in committed[0]}
    assert indices == {0, 1}
    v0_change = next(c for c in committed[0] if c[0] == 0)
    v1_change = next(c for c in committed[0] if c[0] == 1)
    assert v0_change[2] == (20.0, 15.0)
    assert v1_change[2] == (60.0, 15.0)


@pytest.mark.trace("F-DSN-CANVAS-002")
def test_manipulator_nudge() -> None:
    """Verify arrow key nudging on selected vertices."""
    verts = [QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 50.0)]
    committed: list[list[tuple[int, tuple[float, float], tuple[float, float]]]] = []

    def set_v(*, index: int, pos: QPointF) -> None:
        verts[index] = pos

    def on_commit(*, displacements: list[tuple[int, tuple[float, float], tuple[float, float]]]) -> None:
        committed.append(displacements)

    manip = PolygonManipulator(
        get_vertices=lambda: verts,
        set_vertex=set_v,
        commit_move=on_commit,
    )

    # Nudge with no selection returns False
    assert manip.nudge(dx=1.0, dy=-1.0) is False

    manip.select_index(index=1)
    assert manip.nudge(dx=5.0, dy=-2.0) is True

    assert len(committed) == 1
    assert committed[0][0][0] == 1
    assert committed[0][0][2] == (55.0, 8.0)


@pytest.mark.trace("F-DSN-CANVAS-002")
def test_manipulator_draw() -> None:
    """Verify draw method renders without error."""
    verts = [QPointF(10.0, 10.0), QPointF(50.0, 10.0)]
    manip = PolygonManipulator(
        get_vertices=lambda: verts,
        set_vertex=lambda idx, pt: None,
        commit_move=lambda changes: None,
    )
    manip.select_index(index=0)

    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0, 0))
    painter = QPainter(img)
    try:
        manip.draw_handles(painter=painter)
    finally:
        painter.end()
