"""Viewport and resolution scaling utilities for the PAC Framework."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ViewportRect:
    """Represents a calculated letterbox/pillarbox viewport rectangle in physical window coordinates."""

    x: int
    y: int
    width: int
    height: int
    scale: float


class ViewportManager:
    """Pure mathematical and coordinate transformation helper for virtual resolution letterboxing."""

    @staticmethod
    def compute_letterbox_viewport(
        window_width: int,
        window_height: int,
        virtual_width: int = 1280,
        virtual_height: int = 720,
    ) -> ViewportRect:
        """Compute the letterbox/pillarbox viewport rectangle preserving the virtual aspect ratio.

        Args:
            window_width: Physical window width in pixels.
            window_height: Physical window height in pixels.
            virtual_width: Virtual base design width (default: 1280).
            virtual_height: Virtual base design height (default: 720).

        Returns:
            ViewportRect containing integer pixel bounds (x, y, width, height) and float uniform scale.
        """
        if window_width <= 0 or window_height <= 0 or virtual_width <= 0 or virtual_height <= 0:
            return ViewportRect(x=0, y=0, width=max(0, window_width), height=max(0, window_height), scale=1.0)

        scale_x = window_width / virtual_width
        scale_y = window_height / virtual_height
        scale = min(scale_x, scale_y)

        view_w = round(virtual_width * scale)
        view_h = round(virtual_height * scale)

        # Center within the window
        offset_x = (window_width - view_w) // 2
        offset_y = (window_height - view_h) // 2

        return ViewportRect(
            x=offset_x,
            y=offset_y,
            width=view_w,
            height=view_h,
            scale=scale,
        )

    @staticmethod
    def screen_to_virtual(
        screen_x: float,
        screen_y: float,
        viewport: ViewportRect,
        virtual_width: int = 1280,
        virtual_height: int = 720,
        clamp: bool = True,
    ) -> tuple[float, float]:
        """Transform physical screen/window pixel coordinates to virtual design coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.
            viewport: ViewportRect computed for the current window size.
            virtual_width: Virtual design width.
            virtual_height: Virtual design height.
            clamp: If True, clamp coordinates within [0, virtual_width] and [0, virtual_height].

        Returns:
            Tuple of (virtual_x, virtual_y).
        """
        if viewport.scale <= 0.0:
            return (0.0, 0.0)

        # Unproject relative to viewport offset and scale
        virt_x = (screen_x - viewport.x) / viewport.scale
        virt_y = (screen_y - viewport.y) / viewport.scale

        if clamp:
            virt_x = max(0.0, min(float(virtual_width), virt_x))
            virt_y = max(0.0, min(float(virtual_height), virt_y))

        return (virt_x, virt_y)

    @staticmethod
    def virtual_to_screen(
        virtual_x: float,
        virtual_y: float,
        viewport: ViewportRect,
    ) -> tuple[float, float]:
        """Transform virtual design coordinates to physical screen pixel coordinates.

        Args:
            virtual_x: Coordinate X in virtual design space.
            virtual_y: Coordinate Y in virtual design space.
            viewport: ViewportRect computed for the current window size.

        Returns:
            Tuple of (screen_x, screen_y).
        """
        screen_x = viewport.x + (virtual_x * viewport.scale)
        screen_y = viewport.y + (virtual_y * viewport.scale)
        return (screen_x, screen_y)
