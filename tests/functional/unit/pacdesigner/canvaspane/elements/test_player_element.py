"""Tests for PlayerCharacterElement."""

from pathlib import Path

import pytest
from PySide6.QtCore import QPointF
from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.protocols import CanvasElement
from pacframework.core.scene.drawings import PerspectiveScalingModel


@pytest.fixture
def sample_player_file(tmp_path: Path) -> Path:
    """Creates a temporary sample player sprite image."""
    img_path = tmp_path / "player.png"
    img = QImage(32, 64, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 255))
    img.save(str(img_path))
    return img_path


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_player_character_element_protocol() -> None:
    """Verifies PlayerCharacterElement satisfies CanvasElement protocol."""
    drawing = StaticDrawing()
    player = PlayerCharacterElement(
        drawing=drawing,
        spawn_point=QPointF(200.0, 150.0),
    )
    assert isinstance(player, CanvasElement)
    assert player.id == "player"
    assert player.ground_y == 150.0
    assert player.is_visible_in_game_pane is True
    assert player.is_visible_in_guide_pane is True
    assert player.is_editable is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_player_character_element_guide_pane(qapp: object) -> None:
    """Verifies PlayerCharacterElement ground anchor crosshair on GuidePane."""
    drawing = StaticDrawing()
    player = PlayerCharacterElement(
        drawing=drawing,
        spawn_point=QPointF(200.0, 150.0),
        visible=True,
    )
    img = QImage(300, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    player.draw_guide_pane(painter=painter)
    painter.end()

    # Also check when hidden
    player.set_visible_in_guide_pane(visible=False)
    assert player.is_visible_in_guide_pane is False


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_player_character_element_rendering(qapp: object, sample_player_file: Path) -> None:
    """Verifies PlayerCharacterElement rendering with perspective scaling (drop shadow omitted)."""
    drawing = StaticDrawing(
        image_path=sample_player_file,
        draw_shadow=True,
    )
    ps = PerspectiveScalingModel(
        y_near=100.0,
        scale_near=1.0,
        y_far=300.0,
        scale_far=0.5,
    )
    player = PlayerCharacterElement(
        drawing=drawing,
        spawn_point=QPointF(150.0, 200.0),
        base_scale=1.0,
        perspective_scaling=ps,
    )

    assert player.effective_scale == 0.75

    target_img = QImage(400, 400, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    player.draw_game_pane(painter=painter)
    painter.end()

    # Move spawn point
    player.set_spawn_point(spawn_point=QPointF(250.0, 300.0))
    assert player.ground_y == 300.0
    assert player.effective_scale == 0.5


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_player_character_element_layout_delegation(
    qapp: object, sample_player_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verifies PlayerCharacterElement delegates sprite layout to layout module and omits drop shadows."""
    called_layout: list[dict[str, float]] = []

    def mock_calculate_entity_sprite_rect(
        *,
        x: float,
        y: float,
        frame_width: float,
        frame_height: float,
        scale: float,
        ground_offset: float = 0.0,
        render_y_offset: float = 0.0,
    ) -> tuple[float, float, float, float]:
        called_layout.append(
            {
                "x": x,
                "y": y,
                "frame_width": frame_width,
                "frame_height": frame_height,
                "scale": scale,
                "ground_offset": ground_offset,
                "render_y_offset": render_y_offset,
            }
        )
        return x - (frame_width * scale / 2.0), y, frame_width * scale, frame_height * scale

    monkeypatch.setattr(
        "pacdesigner.canvaspane.elements.player_element.calculate_entity_sprite_rect",
        mock_calculate_entity_sprite_rect,
    )

    drawing = StaticDrawing(
        image_path=sample_player_file,
        draw_shadow=True,
        render_y_offset=8.0,
        ground_offset=-10.0,
    )
    player = PlayerCharacterElement(
        drawing=drawing,
        spawn_point=QPointF(200.0, 250.0),
        scene_ground_y=50.0,
        base_scale=1.2,
    )

    target_img = QImage(400, 400, QImage.Format.Format_ARGB32)
    painter = QPainter(target_img)
    player.draw_game_pane(painter=painter)
    painter.end()

    assert len(called_layout) == 1
    call = called_layout[0]
    assert call["x"] == 200.0
    assert call["y"] == 50.0
    assert call["frame_width"] == 32.0
    assert call["frame_height"] == 64.0
    assert call["scale"] == 1.2
    assert call["ground_offset"] == -10.0
    assert call["render_y_offset"] == 8.0
