"""Unit tests for StaticAudioEmitterElement rendering, drag, zoom invariance, and nudging."""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication

from pacdesigner.canvaspane.elements.static_audio_emitter_element import StaticAudioEmitterElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import CanvasElement, ZoomAwareElement
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import SceneAudioConfig


def _make_context_and_element(*, scene_height: float = 720.0) -> tuple[DocumentContext, StaticAudioEmitterElement]:
    ctx = DocumentContext()
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain",
                file="",
                bus=AudioBus.AMBIENCE,
                position=PixelPoint(x=300, y=200),
                min_distance=80,
                max_distance=400,
            )
        ]
    )
    elem = StaticAudioEmitterElement(
        emitter_id="fountain",
        position=QPointF(300.0, scene_height - 200.0),
        min_distance=80.0,
        max_distance=400.0,
        visible=True,
        context=ctx,
        scene_height=scene_height,
    )
    return ctx, elem


class TestStaticAudioEmitterElement:
    """Verify StaticAudioEmitterElement protocol compliance, rendering, drag, and nudge."""

    def test_protocols_and_pane_visibility(self, qapp: QApplication) -> None:
        _, elem = _make_context_and_element()
        assert isinstance(elem, CanvasElement)
        assert isinstance(elem, ZoomAwareElement)
        assert elem.id == "audio_emitter:fountain"
        assert elem.emitter_id == "fountain"
        assert elem.is_visible_in_game_pane is False
        elem.set_visible_in_game_pane(visible=True)
        assert elem.is_visible_in_game_pane is False
        assert elem.is_visible_in_guide_pane is True
        elem.set_visible_in_guide_pane(visible=False)
        assert elem.is_visible_in_guide_pane is False
        assert elem.is_editable is True
        assert elem.ground_y == 0.0
        assert elem.z_index == 0
        assert elem.get_bounding_rect().width() == 800.0

    def test_draw_guide_and_edit_panes_at_zoom(self, qapp: QApplication) -> None:
        _, elem = _make_context_and_element()
        elem.set_zoom(zoom=2.0)
        assert elem.zoom == 2.0

        img = QImage(800, 800, QImage.Format.Format_ARGB32)
        painter = QPainter(img)
        try:
            elem.draw_game_pane(painter=painter)
            elem.draw_guide_pane(painter=painter)
            elem.set_visible_in_guide_pane(visible=False)
            elem.draw_guide_pane(painter=painter)
            # EditorPane still renders even when GuidePane is disabled
            elem.draw_edit_pane(painter=painter)
        finally:
            painter.end()

    def test_drag_translates_position_with_atomic_undo_command(self, qapp: QApplication) -> None:
        ctx, elem = _make_context_and_element(scene_height=720.0)
        start_pos = elem.position  # (300, 520)

        # Miss outside hit radius returns False
        miss = CanvasMouseEvent(
            scene_pos=Point(x=10.0, y=10.0),
            button=Qt.MouseButton.LeftButton,
        )
        assert elem.on_edit_mouse_press(event=miss) is False

        # Press on handle, move (+40, -30) in canvas coords -> (+40, +30) in game coords
        press = CanvasMouseEvent(
            scene_pos=Point(x=start_pos.x(), y=start_pos.y()),
            button=Qt.MouseButton.LeftButton,
        )
        assert elem.on_edit_mouse_press(event=press) is True

        move = CanvasMouseEvent(
            scene_pos=Point(x=start_pos.x() + 40.0, y=start_pos.y() - 30.0),
            button=Qt.MouseButton.NoButton,
        )
        assert elem.on_edit_mouse_move(event=move) is True
        assert ctx.undo_stack.count() == 0  # not yet committed during drag

        release = CanvasMouseEvent(
            scene_pos=Point(x=start_pos.x() + 40.0, y=start_pos.y() - 30.0),
            button=Qt.MouseButton.LeftButton,
        )
        assert elem.on_edit_mouse_release(event=release) is True
        assert ctx.undo_stack.count() == 1

        em = ctx.get_static_audio_emitter(emitter_id="fountain")
        assert em is not None
        assert em.position == PixelPoint(x=340, y=230)

        ctx.undo_stack.undo()
        em_undone = ctx.get_static_audio_emitter(emitter_id="fountain")
        assert em_undone is not None
        assert em_undone.position == PixelPoint(x=300, y=200)

    def test_nudge_commits_atomic_position_update(self, qapp: QApplication) -> None:
        ctx, elem = _make_context_and_element(scene_height=720.0)
        assert elem.nudge(dx=5.0, dy=-5.0) is True
        assert ctx.undo_stack.count() == 1
        em = ctx.get_static_audio_emitter(emitter_id="fountain")
        assert em is not None
        assert em.position == PixelPoint(x=305, y=205)

        ctx.undo_stack.undo()
        em_undone = ctx.get_static_audio_emitter(emitter_id="fountain")
        assert em_undone is not None
        assert em_undone.position == PixelPoint(x=300, y=200)
