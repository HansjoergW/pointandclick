"""Render pipeline orchestrating scene passes and GUI drawing for PACGameplayView."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class GameplayRenderPipeline:
    """Orchestrates multi-pass rendering (screen clearing, world pass, GUI pass)."""

    def __init__(self, *, view: PACGameplayView) -> None:
        """Initialize GameplayRenderPipeline.

        Args:
            view: The parent PACGameplayView instance.
        """
        self.view = view

    def render(self) -> None:
        """Execute full render pipeline: clear, world camera pass, and GUI camera pass."""
        view = self.view
        view.clear()

        # 1. Render World with World Camera
        world_camera = view.viewport_coordinator.world_camera
        if world_camera is not None:
            world_camera.use()
        view.scene_section.on_draw()

        # 2. Render GUI with GUI Camera via PriorityUIManager
        gui_camera = view.viewport_coordinator.gui_camera
        if gui_camera is not None:
            gui_camera.use()
        view.ui_manager.draw()
