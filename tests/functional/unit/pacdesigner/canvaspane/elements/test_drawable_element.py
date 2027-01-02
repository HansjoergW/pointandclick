"""Tests for DrawableElement."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.elements.drawable_element import (
    DrawableElement,
    calculate_perspective_scale,
)
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import CanvasElement
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.drawings import PerspectiveScalingModel


class StubMovementGizmo:
    """Stub movement gizmo tracking draw calls."""

    def __init__(self) -> None:
        self.guide_draws = 0
        self.handle_draws = 0

    def draw_guide(self, *, painter: QPainter) -> None:
        self.guide_draws += 1

    def draw_edit_handles(self, *, painter: QPainter) -> None:
        self.handle_draws += 1

    def on_mouse_press(self, *, event: object) -> bool:
        return True

    def on_mouse_move(self, *, event: object) -> bool:
        return False

    def on_mouse_release(self, *, event: object) -> bool:
        return False

    def set_zoom(self, *, zoom: float) -> None:
        """No-op zoom update."""
        del zoom

    def nudge(self, *, dx: float, dy: float) -> bool:
        return False


@pytest.fixture
def sample_sprite_file(tmp_path: Path) -> Path:
    """Creates a temporary sample sprite image."""
    img_path = tmp_path / "sprite.png"
    img = QImage(30, 40, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 0, 0))
    img.save(str(img_path))
    return img_path


@pytest.mark.trace("F-DSN-CANVAS-008")
@pytest.mark.spec("F-DSN-CANVAS-009-C-007")
def test_perspective_scale_calculation() -> None:
    """Verifies runtime-matched perspective scaling formula."""
    ps = PerspectiveScalingModel(
        y_near=100,
        scale_near=1.0,
        y_far=300,
        scale_far=0.5,
    )
    # y = 100 -> scale 1.0
    assert calculate_perspective_scale(ground_y=100.0, base_scale=1.0, perspective=ps) == 1.0
    # y = 300 -> scale 0.5
    assert calculate_perspective_scale(ground_y=300.0, base_scale=1.0, perspective=ps) == 0.5
    # y = 200 -> midpoint scale 0.75
    assert calculate_perspective_scale(ground_y=200.0, base_scale=1.0, perspective=ps) == 0.75
    # Base scale multiplier 2.0 (when perspective is defined, framework uses perspective scale)
    assert calculate_perspective_scale(ground_y=100.0, base_scale=2.0, perspective=ps) == 1.0


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_drawable_element_properties_and_rendering(qapp: object, sample_sprite_file: Path) -> None:
    """Verifies DrawableElement integration with Drawing, drop shadow, and gizmo."""
    drawing = StaticDrawing(
        image_path=sample_sprite_file,
        draw_shadow=True,
        elevation=10.0,
    )
    gizmo = StubMovementGizmo()
    element = DrawableElement(
        element_id="tree_1",
        drawing=drawing,
        movement=gizmo,
        ground_y=150.0,
        z_index=5,
        pivot=QPointF(100.0, 150.0),
        base_scale=1.0,
    )

    assert isinstance(element, CanvasElement)
    assert element.id == "tree_1"
    assert element.ground_y == 150.0
    assert element.z_index == 5
    assert element.is_visible_in_guide_pane is True
    assert element.is_editable is True

    # Render game pane
    target_img = QImage(300, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    element.draw_game_pane(painter=painter)

    # Render guide and edit pane
    element.draw_guide_pane(painter=painter)
    assert gizmo.guide_draws == 1

    element.draw_edit_pane(painter=painter)
    assert gizmo.handle_draws == 1
    painter.end()


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_drawable_element_explicit_size_rendering(qapp: object, sample_sprite_file: Path) -> None:
    """Verifies DrawableElement draws with explicit integer base_width and base_height."""
    drawing = StaticDrawing(image_path=sample_sprite_file, width=100, height=120)
    element = DrawableElement(
        element_id="scenery_1",
        drawing=drawing,
        ground_y=180.0,
        pivot=QPointF(100.0, 180.0),
        scene_ground_y=120.0,
        base_width=100,
        base_height=120,
    )
    assert element.base_width == 100
    assert element.base_height == 120
    rect = element.get_bounding_rect()
    assert rect is not None
    assert rect.width() == pytest.approx(100.0)
    assert rect.height() == pytest.approx(120.0)

    target_img = QImage(300, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    element.draw_game_pane(painter=painter)
    painter.end()


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_drawable_element_layout_delegation(
    qapp: object, sample_sprite_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verifies DrawableElement delegates sprite layout to layout module and omits drop shadows."""
    called_layout: list[dict[str, float]] = []

    def mock_calculate_entity_sprite_rect(
        *,
        x: float,
        y: float,
        frame_width: float,
        frame_height: float,
        scale: float = 1.0,
        scale_x: float | None = None,
        scale_y: float | None = None,
        anchor_offset_y: float = 0.0,
        elevation: float = 0.0,
        render_y_offset: float = 0.0,
    ) -> tuple[float, float, float, float]:
        eff_sx = scale_x if scale_x is not None else scale
        eff_sy = scale_y if scale_y is not None else scale
        called_layout.append(
            {
                "x": x,
                "y": y,
                "frame_width": frame_width,
                "frame_height": frame_height,
                "scale": eff_sx,
                "scale_y": eff_sy,
                "anchor_offset_y": anchor_offset_y,
                "elevation": elevation,
                "render_y_offset": render_y_offset,
            }
        )
        return x - (frame_width * eff_sx / 2.0), y, frame_width * eff_sx, frame_height * eff_sy

    monkeypatch.setattr(
        "pacdesigner.canvaspane.elements.drawable_element.calculate_entity_sprite_rect",
        mock_calculate_entity_sprite_rect,
    )

    drawing = StaticDrawing(
        image_path=sample_sprite_file,
        draw_shadow=True,
        elevation=12.0,
        anchor_offset_y=5.0,
    )
    element = DrawableElement(
        element_id="npc_1",
        drawing=drawing,
        ground_y=160.0,
        pivot=QPointF(120.0, 160.0),
        scene_ground_y=40.0,
        base_scale=1.5,
    )

    target_img = QImage(300, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    element.draw_game_pane(painter=painter)
    painter.end()

    assert len(called_layout) == 1
    call = called_layout[0]
    assert call["x"] == 120.0
    assert call["y"] == 40.0
    assert call["frame_width"] == 30.0
    assert call["frame_height"] == 40.0
    assert call["scale"] == 1.5
    assert call["anchor_offset_y"] == 5.0
    assert call["elevation"] == 12.0


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_drawable_element_guide_pane_features(qapp: object, sample_sprite_file: Path) -> None:
    """Verifies GuidePane anchor crosshair, obstacle footprint hatching, and animated frame."""
    drawing = StaticDrawing(image_path=sample_sprite_file)
    gizmo = StubMovementGizmo()
    elem = DrawableElement(
        element_id="crate_obstacle",
        drawing=drawing,
        movement=gizmo,
        base_width=50,
        base_height=50,
        blocks_movement=True,
        is_animated=True,
        visible=True,
    )

    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    elem.draw_guide_pane(painter=painter)
    painter.end()

    assert elem.blocks_movement is True
    assert elem.is_animated is True
    assert gizmo.guide_draws == 1

    # Check hidden state
    elem.set_visible_in_guide_pane(visible=False)
    assert elem.is_visible_in_guide_pane is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_drawable_element_guide_pane_canonical_obstacle_polygon(qapp: object, sample_sprite_file: Path) -> None:
    """Verifies that an explicitly provided canonical obstacle polygon is rendered."""
    from PySide6.QtGui import QPolygonF

    drawing = StaticDrawing(image_path=sample_sprite_file)
    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 20.0), QPointF(10.0, 20.0)])
    elem = DrawableElement(
        element_id="lantern_obstacle",
        drawing=drawing,
        blocks_movement=True,
        obstacle_polygon=poly,
        visible=True,
    )

    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    try:
        elem.draw_guide_pane(painter=painter)
    finally:
        painter.end()


@pytest.mark.feature("F-DSN-CANVAS-005", hash="4d569")
@pytest.mark.constraint("F-DSN-CANVAS-005-C-001", hash="793b8")
def test_drawable_element_manipulation() -> None:
    """Exercise stationary ground anchor dragging and nudging."""
    ctx = MagicMock()
    mock_drawing = MagicMock()
    elem = DrawableElement(
        element_id="tree_1",
        drawing=mock_drawing,
        pivot=QPointF(200.0, 400.0),
        scene_height=600.0,
        context=ctx,
    )

    # Select anchor
    press_anchor = CanvasMouseEvent(scene_pos=Point(x=200.0, y=400.0), button=Qt.MouseButton.LeftButton)
    assert elem.on_edit_mouse_press(event=press_anchor) is True
    assert elem.nudge(dx=4.0, dy=4.0) is True

    move_anchor = CanvasMouseEvent(scene_pos=Point(x=205.0, y=405.0), button=Qt.MouseButton.LeftButton)
    elem.on_edit_mouse_move(event=move_anchor)
    elem.on_edit_mouse_release(event=move_anchor)


@pytest.mark.constraint("F-DSN-CANVAS-009-C-015", hash="7fdfc")
def test_drawable_element_audio_emitter_guide_rings(qapp: object, sample_sprite_file: Path) -> None:
    """Verify GuidePane renders concentric min_distance and max_distance rings when audio guide is visible."""
    from unittest.mock import MagicMock

    from pacframework.core.audio.models import AudioBus, AudioEmitterModel

    drawing = StaticDrawing(image_path=sample_sprite_file)
    emitter = AudioEmitterModel(
        id="fountain_audio",
        file="assets/audio/ambience/water.wav",
        bus=AudioBus.AMBIENCE,
        target_entity_id="fountain",
        min_distance=80,
        max_distance=320,
    )
    elem = DrawableElement(
        element_id="fountain",
        drawing=drawing,
        pivot=QPointF(200.0, 300.0),
        audio_emitter=emitter,
        audio_guide_visible=True,
        visible=True,
    )
    assert elem.audio_emitter == emitter
    assert elem.is_audio_guide_visible is True

    mock_painter = MagicMock()
    elem.draw_guide_pane(painter=mock_painter)
    assert mock_painter.drawEllipse.call_count == 2
    mock_painter.drawEllipse.assert_any_call(QPointF(200.0, 300.0), 80.0, 80.0)
    mock_painter.drawEllipse.assert_any_call(QPointF(200.0, 300.0), 320.0, 320.0)
    mock_painter.setBrush.assert_any_call(Qt.BrushStyle.NoBrush)
    pen_styles = [call.args[0].style() for call in mock_painter.setPen.call_args_list]
    assert Qt.PenStyle.SolidLine in pen_styles
    assert Qt.PenStyle.DashLine in pen_styles

    # Toggling audio guide visibility hides rings independently without hiding parent anchor guide
    elem.set_audio_guide_visible(visible=False)
    assert elem.is_audio_guide_visible is False
    mock_painter.reset_mock()
    elem.draw_guide_pane(painter=mock_painter)
    mock_painter.drawEllipse.assert_not_called()
    assert mock_painter.drawLine.call_count == 2  # anchor crosshair preserved
