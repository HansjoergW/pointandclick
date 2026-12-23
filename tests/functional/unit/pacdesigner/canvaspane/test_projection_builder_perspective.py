"""Unit tests for global scene perspective scaling projection in SceneProjectionBuilder."""

import pytest

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.perspective_horizon_element import PerspectiveHorizonElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.registries import reset_canvas_projector_registries
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.commands.scene_property_commands import (
    UpdateScenePerspectiveScalingCommand,
    UpdateWorldBoundsCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


@pytest.fixture(autouse=True)
def _ensure_canvas_projectors_registered() -> None:
    """Guarantee isolated canvas projector registries under pytest-xdist workers (LL-IMP-026)."""
    reset_canvas_projector_registries()


@pytest.mark.constraint("F-DSN-CANVAS-008-C-015", hash="73548")
@pytest.mark.constraint("F-DSN-CANVAS-009-C-016", hash="71585")
def test_projection_builder_global_perspective_horizon_and_live_entity_parity(qapp: object) -> None:
    """Global scene perspective scaling projects horizon lines on GuidePane and scales entities on GamePane."""
    _ = qapp
    context = DocumentContext()
    custom_ps = PerspectiveScalingModel(y_near=50, scale_near=0.8, y_far=200, scale_far=0.3)

    context.scene.scenery.drawings.extend(
        [
            AnimatedSpriteDrawingModel(
                id="npc_inherit",
                image="assets/sprites/npc.yaml",
                scale=1.2,
                movement=StationaryMovementConfig(position=PixelPoint(x=200, y=200)),
            ),
            MovingImageDrawingModel(
                id="bird_override",
                image="assets/objects/bird.png",
                scale=1.0,
                perspective_scaling=custom_ps,
                movement=StationaryMovementConfig(position=PixelPoint(x=300, y=200)),
            ),
            MovingImageDrawingModel(
                id="smoke_disabled",
                image="assets/objects/smoke.png",
                scale=0.9,
                is_inheriting_perspective=False,
                movement=StationaryMovementConfig(position=PixelPoint(x=400, y=200)),
            ),
        ]
    )

    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    # Initially no scene global perspective scaling -> no horizon element
    assert scene_model.get_element(entity_id="scene_perspective_horizon") is None
    player_elem = scene_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)
    assert player_elem._perspective_scaling is None

    # Enable global scene perspective scaling -> projects horizon & updates inheriting entities live
    scene_ps = PerspectiveScalingModel(y_near=100, scale_near=1.5, y_far=400, scale_far=0.6)
    context.push_command(command=UpdateScenePerspectiveScalingCommand(context=context, perspective_scaling=scene_ps))

    horizon = scene_model.get_element(entity_id="scene_perspective_horizon")
    assert isinstance(horizon, PerspectiveHorizonElement)
    assert horizon.y_near == 100
    assert horizon.y_far == 400

    player_elem = scene_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)
    assert player_elem._perspective_scaling == scene_ps

    npc_elem = scene_model.get_element(entity_id="npc_inherit")
    assert isinstance(npc_elem, DrawableElement)
    assert npc_elem._perspective_scaling == scene_ps

    bird_elem = scene_model.get_element(entity_id="bird_override")
    assert isinstance(bird_elem, DrawableElement)
    assert bird_elem._perspective_scaling == custom_ps
    # At y=200 (y_far), custom_ps scale is 0.3 -> width=32*0.3=9.6 (~10), height=32*0.3=9.6 (~10)
    assert bird_elem._drawbox_rect is not None
    assert bird_elem._drawbox_rect.width() == pytest.approx(10.0, abs=1.0)
    assert bird_elem._drawbox_rect.height() == pytest.approx(10.0, abs=1.0)

    smoke_elem = scene_model.get_element(entity_id="smoke_disabled")
    assert isinstance(smoke_elem, DrawableElement)
    assert smoke_elem._perspective_scaling is None
    # Disabled -> uses base_scale=0.9 -> width=32*0.9=28.8 (~29), height=32*0.9=28.8 (~29)
    assert smoke_elem._drawbox_rect is not None
    assert smoke_elem._drawbox_rect.width() == pytest.approx(29.0, abs=1.0)
    assert smoke_elem._drawbox_rect.height() == pytest.approx(29.0, abs=1.0)

    # Updating world_bounds updates horizon scene width
    context.push_command(command=UpdateWorldBoundsCommand(context=context, width=2560, height=720))
    horizon = scene_model.get_element(entity_id="scene_perspective_horizon")
    assert isinstance(horizon, PerspectiveHorizonElement)
    assert horizon._scene_width == pytest.approx(2560.0)

    # Clearing scene global perspective scaling removes horizon element
    context.push_command(command=UpdateScenePerspectiveScalingCommand(context=context, perspective_scaling=None))
    assert scene_model.get_element(entity_id="scene_perspective_horizon") is None
