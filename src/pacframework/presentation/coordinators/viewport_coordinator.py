"""Coordinator managing viewports, cameras, and coordinate unprojection."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import arcade

from pacframework.presentation.viewport import ViewportManager, ViewportRect

if TYPE_CHECKING:
    from pacframework.core.engine.game_config import PACGameConfig
    from pacframework.presentation.camera_controller import CameraController

logger = logging.getLogger(__name__)


class GameplayViewportCoordinator:
    """Manages virtual resolution viewports, Arcade cameras, and coordinate transformations."""

    def __init__(
        self,
        *,
        window: arcade.Window | None,
        config: PACGameConfig,
        camera_controller: CameraController,
        virtual_width: int,
        virtual_height: int,
    ) -> None:
        """Initialize GameplayViewportCoordinator.

        Args:
            window: Active window or None if headless.
            config: Engine game configuration.
            camera_controller: Scene camera controller.
            virtual_width: Design resolution width.
            virtual_height: Design resolution height.
        """
        self.window = window
        self.config = config
        self.camera_controller = camera_controller
        self.virtual_width = virtual_width
        self.virtual_height = virtual_height
        self.viewport_rect: ViewportRect = ViewportManager.compute_letterbox_viewport(
            window_width=config.window_width,
            window_height=config.window_height,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
        )
        self.world_camera: arcade.camera.Camera2D | None = None
        self.gui_camera: arcade.camera.Camera2D | None = None
        self.setup_cameras()

    def setup_cameras(self) -> None:
        """Initialize or recalculate world_camera and gui_camera based on current window size."""
        try:
            if self.window is not None:
                win_w = self.window.width
                win_h = self.window.height
                self.viewport_rect = ViewportManager.compute_letterbox_viewport(
                    window_width=win_w,
                    window_height=win_h,
                    virtual_width=self.virtual_width,
                    virtual_height=self.virtual_height,
                )
                left = self.viewport_rect.x
                right = self.viewport_rect.x + self.viewport_rect.width
                bottom = self.viewport_rect.y
                top = self.viewport_rect.y + self.viewport_rect.height
                vp_lrbt = arcade.types.LRBT(left, right, bottom, top)

                self.world_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self.virtual_width / 2.0, self.virtual_height / 2.0),
                    zoom=self.viewport_rect.scale,
                )
                self.gui_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self.virtual_width / 2.0, self.virtual_height / 2.0),
                    zoom=self.viewport_rect.scale,
                )
        except Exception:
            self.world_camera = None
            self.gui_camera = None

    def update_cameras(self, *, delta_time: float) -> None:
        """Update camera controller and sync world camera position/zoom.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        self.camera_controller.update(dt=delta_time)
        cam_pos = self.camera_controller.get_position()
        if self.world_camera is not None:
            self.world_camera.position = (cam_pos.x, cam_pos.y)
            self.world_camera.zoom = self.viewport_rect.scale * self.camera_controller.get_zoom()

    def screen_to_world(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual world space coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.

        Returns:
            Tuple of (world_x, world_y) in virtual world coordinates.
        """
        virt_x, virt_y = ViewportManager.screen_to_virtual(
            screen_pos=(screen_x, screen_y),
            viewport=self.viewport_rect,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            clamp=True,
        )
        cam_pos = self.camera_controller.get_position()
        zoom = max(0.1, self.camera_controller.get_zoom())
        world_x = cam_pos.x + (virt_x - (self.virtual_width / 2.0)) / zoom
        world_y = cam_pos.y + (virt_y - (self.virtual_height / 2.0)) / zoom
        return (world_x, world_y)

    def screen_to_gui(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual GUI space coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.

        Returns:
            Tuple of (gui_x, gui_y) in virtual GUI coordinates.
        """
        return ViewportManager.screen_to_virtual(
            screen_pos=(screen_x, screen_y),
            viewport=self.viewport_rect,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            clamp=True,
        )
