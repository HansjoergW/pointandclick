"""Unit tests for PresentationContext."""

from unittest.mock import MagicMock

from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.context import PresentationContext
from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController
from pacframework.presentation.ui.manager import PriorityUIManager


def test_presentation_context_initialization() -> None:
    """Verify PresentationContext correctly holds and exposes its dependencies."""
    mock_ui_mgr = MagicMock(spec=PriorityUIManager)
    mock_hud_ctrl = MagicMock(spec=HUDVisibilityController)
    mock_camera_ctrl = MagicMock(spec=CameraController)

    ctx = PresentationContext(
        ui_manager=mock_ui_mgr,
        hud_controller=mock_hud_ctrl,
        camera_controller=mock_camera_ctrl,
    )

    assert ctx.ui_manager is mock_ui_mgr
    assert ctx.hud_controller is mock_hud_ctrl
    assert ctx.camera_controller is mock_camera_ctrl
