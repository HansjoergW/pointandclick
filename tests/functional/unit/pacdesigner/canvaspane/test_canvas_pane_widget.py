"""Unit tests for CanvasPaneWidget viewport and interaction."""

import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent, QWheelEvent
from PySide6.QtWidgets import QApplication

from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
from pacdesigner.canvaspane.panes.game_pane import GamePane
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-CANVAS-001", hash="8ad2f")
@pytest.mark.constraint("F-DSN-CANVAS-001-C-001", hash="90ac5")
@pytest.mark.feature("F-DSN-CANVAS-008", hash="97298")
@pytest.mark.spec("F-DSN-CANVAS-015-C-003", "F-DSN-CANVAS-016-C-004", "F-DSN-CANVAS-016-C-005")
def test_canvas_pane_widget_zoom_and_pan(qapp: object) -> None:
    """Verify CanvasPaneWidget handles zoom and middle-drag panning cleanly."""
    ctx = DocumentContext()
    scene_model = CanvasSceneModel()
    _ = SceneProjectionBuilder(context=ctx, scene_model=scene_model)
    game_pane = GamePane(model=scene_model, active=True)
    pane_manager = CanvasPaneManager(panes=[game_pane])

    widget = CanvasPaneWidget(pane_manager=pane_manager, context=ctx)
    widget.resize(800, 600)
    assert widget.pane_manager is pane_manager
    assert widget.current_zoom == 1.0

    # Test zoom to fit
    widget.zoom_to_fit()
    assert widget.current_zoom > 0.0

    # Test wheel zoom in
    wheel_in = QWheelEvent(
        QPoint(100, 100),
        QPoint(100, 100),
        QPoint(0, 0),
        QPoint(0, 120),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    widget.wheelEvent(wheel_in)
    zoom_after_in = widget.current_zoom

    # Test wheel zoom out
    wheel_out = QWheelEvent(
        QPoint(100, 100),
        QPoint(100, 100),
        QPoint(0, 0),
        QPoint(0, -120),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    widget.wheelEvent(wheel_out)
    assert widget.current_zoom < zoom_after_in

    # Test mouse panning
    press_mid = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(100, 100),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mousePressEvent(press_mid)
    assert widget._is_panning is True

    pan_start = QPointF(widget._pan_offset)
    move_mid = QMouseEvent(
        QMouseEvent.Type.MouseMove,
        QPoint(120, 110),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mouseMoveEvent(move_mid)
    assert widget._pan_offset == pan_start + QPoint(20, 10)

    release_mid = QMouseEvent(
        QMouseEvent.Type.MouseButtonRelease,
        QPoint(120, 110),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mouseReleaseEvent(release_mid)
    assert widget._is_panning is False

    # Test left mouse click (dispatch to pane manager)
    press_left = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(50, 50),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mousePressEvent(press_left)

    move_left = QMouseEvent(
        QMouseEvent.Type.MouseMove,
        QPoint(55, 55),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mouseMoveEvent(move_left)

    release_left = QMouseEvent(
        QMouseEvent.Type.MouseButtonRelease,
        QPoint(55, 55),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mouseReleaseEvent(release_left)

    # Context signals trigger update
    ctx.selection_changed.emit("player")
    ctx.entity_visibility_changed.emit("player", True)
    ctx.layer_visibility_changed.emit("foreground", True)
    ctx.item_visibility_changed.emit("player", "guide", True)
    ctx.scene_loaded.emit()

    # Trigger repaint event
    widget.repaint()
    QApplication.processEvents()


def test_canvas_pane_widget_updates_on_scene_signals(qapp: object) -> None:
    """Verify CanvasPaneWidget repaints when scene geometry signals are emitted."""
    ctx = DocumentContext()
    scene_model = CanvasSceneModel()
    game_pane = GamePane(model=scene_model, active=True)
    pane_manager = CanvasPaneManager(panes=[game_pane])

    widget = CanvasPaneWidget(pane_manager=pane_manager, context=ctx)

    update_calls = 0
    orig_update = widget.update

    def mock_update() -> None:
        nonlocal update_calls
        update_calls += 1
        orig_update()

    widget.update = mock_update  # type: ignore[method-assign]

    # Emitting walkbox_changed should trigger canvas update
    ctx.walkbox_changed.emit()
    assert update_calls == 1

    # Emitting hotspot_changed should trigger canvas update
    ctx.hotspot_changed.emit("hs_test")
    assert update_calls == 2

    # Emitting drawing_changed should trigger canvas update
    ctx.drawing_changed.emit("draw_test")
    assert update_calls == 3

    # Click on empty area with active selection retains selection in context (F-DSN-CANVAS-015)
    ctx.set_selection(item_id="item_1")
    assert ctx.selected_item_id == "item_1"
    press_outside = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(10, 10),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mousePressEvent(press_outside)
    assert ctx.selected_item_id == "item_1"

    # Test keyPressEvent arrow nudging
    from PySide6.QtGui import QKeyEvent

    left_key = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Left, Qt.KeyboardModifier.NoModifier)
    widget.keyPressEvent(left_key)
    shift_right_key = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Right, Qt.KeyboardModifier.ShiftModifier)
    widget.keyPressEvent(shift_right_key)
    up_key = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Up, Qt.KeyboardModifier.NoModifier)
    widget.keyPressEvent(up_key)
    down_key = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Down, Qt.KeyboardModifier.NoModifier)
    widget.keyPressEvent(down_key)
    other_key = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_A, Qt.KeyboardModifier.NoModifier)
    widget.keyPressEvent(other_key)

    # Test middle button release to end pan
    widget._is_panning = True
    release_mid = QMouseEvent(
        QMouseEvent.Type.MouseButtonRelease,
        QPoint(10, 10),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    widget.mouseReleaseEvent(release_mid)
    assert widget._is_panning is False


def test_pin_game_pane_compensates_pan_offset_on_scroll(qapp: object) -> None:
    """When pin_game_pane is True (default), scrolling compensates pan_offset to keep GamePane stationary."""
    from unittest.mock import MagicMock

    from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
    from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.navigation.geometry import Point

    ctx = DocumentContext()
    mgr = MagicMock(spec=CanvasPaneManager)
    mgr.get_pane.return_value = None
    widget = CanvasPaneWidget(pane_manager=mgr, context=ctx)
    assert widget.pin_game_pane is True

    widget.set_viewport_state(zoom=0.5, pan_offset=QPointF(100.0, 50.0))
    widget._h_scrollbar.setRange(0, 500)
    widget._v_scrollbar.setRange(0, 300)
    widget._h_scrollbar.setValue(200)
    widget._v_scrollbar.setValue(100)

    assert widget.pan_offset == QPointF(0.0, 0.0)
    mgr.set_camera_offset.assert_called_with(offset=Point(x=200.0, y=100.0))


def test_unpinned_game_pane_preserves_pan_offset_on_scroll(qapp: object) -> None:
    """When pin_game_pane is False, scrolling leaves pan_offset unchanged."""
    from unittest.mock import MagicMock

    from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
    from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.navigation.geometry import Point

    ctx = DocumentContext()
    mgr = MagicMock(spec=CanvasPaneManager)
    mgr.get_pane.return_value = None
    widget = CanvasPaneWidget(pane_manager=mgr, context=ctx)
    widget.set_pin_game_pane(pinned=False)
    assert widget.pin_game_pane is False

    widget.set_viewport_state(zoom=0.5, pan_offset=QPointF(100.0, 50.0))
    widget._h_scrollbar.setRange(0, 500)
    widget._v_scrollbar.setRange(0, 300)
    widget._h_scrollbar.setValue(200)
    widget._v_scrollbar.setValue(100)

    assert widget.pan_offset == QPointF(100.0, 50.0)
    mgr.set_camera_offset.assert_called_with(offset=Point(x=200.0, y=100.0))


def test_set_viewport_state_restores_camera_offset_without_double_shifting_pan(qapp: object) -> None:
    """Restoring viewport state with camera_offset syncs scrollbars and GamePane without double-shifting pan_offset."""
    from unittest.mock import MagicMock

    from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
    from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.navigation.geometry import Point

    ctx = DocumentContext()
    mgr = MagicMock(spec=CanvasPaneManager)
    mgr.get_pane.return_value = None
    widget = CanvasPaneWidget(pane_manager=mgr, context=ctx)
    widget._h_scrollbar.setRange(0, 860)
    widget._v_scrollbar.setRange(0, 0)

    target_pan = QPointF(-1580.84, 254.9)
    widget.set_viewport_state(zoom=1.92, pan_offset=target_pan, camera_offset=Point(x=800.0, y=0.0))

    assert widget.pan_offset == target_pan
    assert widget.camera_offset == Point(x=800.0, y=0.0)
    assert widget._h_scrollbar.value() == 800
    mgr.set_camera_offset.assert_called_with(offset=Point(x=800.0, y=0.0))


def test_scene_loaded_resets_parallax_scrollbars_without_shifting_pan(qapp: object) -> None:
    """Loading a new scene resets parallax scrollbars and camera_offset to (0, 0)."""
    from unittest.mock import MagicMock

    from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
    from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.navigation.geometry import Point

    ctx = DocumentContext()
    mgr = MagicMock(spec=CanvasPaneManager)
    mgr.get_pane.return_value = None
    widget = CanvasPaneWidget(pane_manager=mgr, context=ctx)
    widget.resize(800, 600)
    widget._h_scrollbar.setRange(0, 860)
    widget._h_scrollbar.setValue(600)
    assert widget.camera_offset == Point(x=600.0, y=0.0)

    ctx.scene_loaded.emit()

    assert widget.camera_offset == Point(x=0.0, y=0.0)
    assert widget._h_scrollbar.value() == 0
    mgr.set_camera_offset.assert_called_with(offset=Point(x=0.0, y=0.0))


def test_is_game_pane_in_view_detects_clipped_out_wide_scene(qapp: object) -> None:
    """Verify is_game_pane_in_view detects when GamePane [0..640] is outside visible canvas X=[823..1080]."""
    from pacdesigner.canvaspane.canvas_pane_widget import CanvasPaneWidget
    from pacdesigner.canvaspane.pane_manager import CanvasPaneManager
    from pacdesigner.canvaspane.panes.game_pane import GamePane
    from pacdesigner.canvaspane.scene_model import CanvasSceneModel
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.navigation.geometry import Dimension, Point

    ctx = DocumentContext()
    model = CanvasSceneModel()
    game_pane = GamePane(model=model)
    game_pane.set_viewport_size(size=Dimension(width=640, height=360))
    mgr = CanvasPaneManager(panes=[game_pane])
    widget = CanvasPaneWidget(pane_manager=mgr, context=ctx)
    widget.resize(493, 724)
    widget._h_scrollbar.setRange(0, 860)

    # Exact room_wild_west failure state: pan shows world X~823..1080 while GamePane clips [0..640]
    widget.set_viewport_state(zoom=1.92, pan_offset=QPointF(-1580.84, 254.9), camera_offset=Point(x=0.0, y=0.0))
    assert widget.is_game_pane_in_view() is False

    # Restored with matching camera_offset=800 -> GamePane clips [800..1440], intersecting [823..1080]
    widget.set_viewport_state(zoom=1.92, pan_offset=QPointF(-1580.84, 254.9), camera_offset=Point(x=800.0, y=0.0))
    assert widget.is_game_pane_in_view() is True
