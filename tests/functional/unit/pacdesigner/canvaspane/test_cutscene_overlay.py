"""Unit tests for CutsceneOverlayRenderer and chained walk_to trajectory extraction."""

import pytest
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.cutscene_overlay import (
    CutsceneOverlayRenderer,
    extract_walk_trajectories,
)
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


@pytest.mark.feature("F-DSN-CUTSCENE-EDITOR-004", hash="c3477")
@pytest.mark.constraint("F-DSN-CUTSCENE-EDITOR-004-C-001", hash="2f839")
def test_extract_chained_walk_trajectories_and_render_overlay(qapp: object) -> None:
    """Verifies chained walk_to segments accumulate prior endpoints per entity and render cleanly."""
    scene = SceneIO.create_empty_scene(scene_id="overlay_room")
    scene.player.start_point = PixelPoint(x=50, y=50)
    scene.scenery.drawings.append(
        AnimatedSpriteDrawingModel(
            id="npc",
            type="animated_sprite",
            image="sprites/npc.png",
            movement={"type": "stationary", "position": {"x": 300, "y": 100}},
        )
    )
    steps: list[CutsceneStepModel] = [
        CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=150, y=80)),
        CutsceneStepParallel(
            action="parallel",
            steps=[
                CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=250, y=120)),
                CutsceneStepWalkTo(
                    action="walk_to",
                    entity_id="npc",
                    target="relative_entity",
                    target_entity_id="player",
                    offset=PixelPoint(x=20, y=0),
                ),
            ],
        ),
    ]

    segments = extract_walk_trajectories(scene=scene, steps=steps)
    assert len(segments) == 3
    assert segments[0].step_number == 1
    assert segments[0].start_game == PixelPoint(x=50, y=50)
    assert segments[0].end_game == PixelPoint(x=150, y=80)

    # Second player walk_to chains from first walk_to endpoint (150, 80)
    assert segments[1].step_number == 2
    assert segments[1].start_game == PixelPoint(x=150, y=80)
    assert segments[1].end_game == PixelPoint(x=250, y=120)

    # Relative walk_to resolves against player's accumulated endpoint (250, 120) + offset (20, 0)
    assert segments[2].step_number == 3
    assert segments[2].end_game == PixelPoint(x=270, y=120)

    img = QImage(400, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    CutsceneOverlayRenderer.draw_trajectories(
        painter=painter,
        segments=segments,
        scene_height=300.0,
        selected_step_path=(1, 0),
    )
    painter.end()
