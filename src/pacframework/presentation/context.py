"""Presentation layer context encapsulating UI and viewport dependencies."""

from dataclasses import dataclass

from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController
from pacframework.presentation.ui.manager import PriorityUIManager


@dataclass(frozen=True, kw_only=True)
class PresentationContext:
    """Encapsulates presentation-layer dependencies for view construction.

    Attributes:
        ui_manager: PriorityUIManager managing modal dialogs and UI bar sections.
        hud_controller: HUDVisibilityController managing edge-hover display of HUD bars.
        camera_controller: CameraController managing viewport coordinate transformations and camera follow.
    """

    ui_manager: PriorityUIManager
    hud_controller: HUDVisibilityController
    camera_controller: CameraController
