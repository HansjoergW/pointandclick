"""Unit tests for DrawableResizeHandles (5-handle NW, N, NE, W, E interactive resize controller)."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.elements.drawable_resize_handles import HANDLE_IDS, DrawableResizeHandles
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point


def _make_event(
    *,
    x: float,
    y: float,
    button: Qt.MouseButton = Qt.MouseButton.LeftButton,
    modifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier,
) -> CanvasMouseEvent:
    return CanvasMouseEvent(
        scene_pos=Point(x=x, y=y),
        button=button,
        modifiers=modifiers,
    )


def test_handle_positions_and_cursors_omit_bottom_handles() -> None:
    """Verify exactly 5 handles (NW, N, NE, W, E) are positioned on top and side edges."""
    rect = QRectF(100.0, 50.0, 80.0, 60.0)
    positions = DrawableResizeHandles.get_handle_positions(rect=rect)
    assert tuple(positions.keys()) == HANDLE_IDS
    assert len(positions) == 5
    assert positions["nw"] == QPointF(100.0, 50.0)
    assert positions["n"] == QPointF(140.0, 50.0)
    assert positions["ne"] == QPointF(180.0, 50.0)
    assert positions["w"] == QPointF(100.0, 80.0)
    assert positions["e"] == QPointF(180.0, 80.0)

    assert DrawableResizeHandles.get_cursor_for_handle(handle_id="nw") == Qt.CursorShape.SizeFDiagCursor
    assert DrawableResizeHandles.get_cursor_for_handle(handle_id="ne") == Qt.CursorShape.SizeBDiagCursor
    assert DrawableResizeHandles.get_cursor_for_handle(handle_id="n") == Qt.CursorShape.SizeVerCursor
    assert DrawableResizeHandles.get_cursor_for_handle(handle_id="w") == Qt.CursorShape.SizeHorCursor
    assert DrawableResizeHandles.get_cursor_for_handle(handle_id="e") == Qt.CursorShape.SizeHorCursor


def test_edge_handle_drag_is_symmetric_and_commits_once() -> None:
    """Verify E/W drags adjust width symmetrically (2x dx), N adjusts height upward, and commits once on release."""
    previews: list[tuple[int, int]] = []
    commits: list[tuple[int | None, int | None, int, int]] = []

    def _on_preview(*, new_width: int, new_height: int) -> None:
        previews.append((new_width, new_height))

    def _on_commit(
        *,
        old_width: int | None,
        old_height: int | None,
        new_width: int,
        new_height: int,
    ) -> None:
        commits.append((old_width, old_height, new_width, new_height))

    handles = DrawableResizeHandles(on_preview=_on_preview, on_commit=_on_commit)
    rect = QRectF(100.0, 50.0, 80.0, 60.0)

    # Drag E handle right by +15px -> width expands symmetrically by +30px (80 -> 110), height stays 60
    assert handles.on_mouse_press(
        event=_make_event(x=180.0, y=80.0),
        rect=rect,
        model_width=None,
        model_height=None,
        native_width=80.0,
        native_height=60.0,
        perspective_factor=1.0,
    )
    assert handles.active_handle == "e"
    assert handles.on_mouse_move(event=_make_event(x=195.0, y=80.0))
    assert previews[-1] == (110, 60)

    assert handles.on_mouse_release(event=_make_event(x=195.0, y=80.0))
    assert not handles.is_dragging
    assert commits == [(None, None, 110, 60)]

    # Drag N handle upward by -20px (in Qt top-left coords) -> height expands upward (60 -> 80)
    assert handles.on_mouse_press(
        event=_make_event(x=140.0, y=50.0),
        rect=rect,
        model_width=80,
        model_height=60,
        native_width=80.0,
        native_height=60.0,
        perspective_factor=1.0,
    )
    assert handles.active_handle == "n"
    assert handles.on_mouse_move(event=_make_event(x=140.0, y=30.0))
    assert previews[-1] == (80, 80)
    assert handles.on_mouse_release(event=_make_event(x=140.0, y=30.0))
    assert commits[-1] == (80, 60, 80, 80)


def test_corner_drag_preserves_aspect_ratio_and_perspective_division() -> None:
    """Verify NE corner preserves aspect ratio when locked and divides visual delta by perspective_factor."""

    def _noop_preview(*, new_width: int, new_height: int) -> None:
        _ = (new_width, new_height)

    def _noop_commit(
        *,
        old_width: int | None,
        old_height: int | None,
        new_width: int,
        new_height: int,
    ) -> None:
        _ = (old_width, old_height, new_width, new_height)

    handles = DrawableResizeHandles(on_preview=_noop_preview, on_commit=_noop_commit)

    # Start 100x50 with perspective_factor=0.5: dragging E right by +25px -> visual_dw=+50 -> base_dw=+100 -> 200x100
    w, h = handles.compute_resized_dimensions(
        handle_id="ne",
        dx=25.0,
        dy=0.0,
        start_base_width=100.0,
        start_base_height=50.0,
        perspective_factor=0.5,
        lock_aspect_ratio=True,
    )
    assert (w, h) == (200, 100)

    # Unlocked corner adjusts independently and clamps >= 1
    w2, h2 = handles.compute_resized_dimensions(
        handle_id="nw",
        dx=500.0,
        dy=500.0,
        start_base_width=40.0,
        start_base_height=40.0,
        perspective_factor=1.0,
        lock_aspect_ratio=False,
    )
    assert (w2, h2) == (1, 1)


def test_zoom_invariant_hit_test_and_paint(qapp: object) -> None:
    """Verify hit testing scales with zoom and draw executes cleanly on a QPainter."""

    def _noop_preview(*, new_width: int, new_height: int) -> None:
        _ = (new_width, new_height)

    def _noop_commit(
        *,
        old_width: int | None,
        old_height: int | None,
        new_width: int,
        new_height: int,
    ) -> None:
        _ = (old_width, old_height, new_width, new_height)

    handles = DrawableResizeHandles(on_preview=_noop_preview, on_commit=_noop_commit)
    handles.set_zoom(zoom=2.0)
    rect = QRectF(100.0, 50.0, 80.0, 60.0)

    # At zoom=2.0, hit radius is 4.0 scene px
    assert handles.hit_test(scene_pos=QPointF(103.0, 50.0), rect=rect) == "nw"
    assert handles.hit_test(scene_pos=QPointF(106.0, 50.0), rect=rect) is None

    img = QImage(300, 200, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    handles.draw(painter=painter, rect=rect)
    painter.end()
