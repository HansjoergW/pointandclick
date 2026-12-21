"""Parallax scenery layer canvas element for GamePane rendering."""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter, QPixmap

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point
from pacframework.rendering.layout import project_bottom_left_to_top_left


class ParallaxLayerElement:
    """Renders a scenery parallax layer with scroll factors, offsets, and tiling."""

    def __init__(
        self,
        *,
        element_id: str,
        pixmap: QPixmap,
        z_index: int = -10,
        scroll_factor_x: float = 1.0,
        scroll_factor_y: float = 1.0,
        offset_x: float = 0.0,
        offset_y: float = 0.0,
        repeat_x: bool = False,
        repeat_y: bool = False,
        world_width: float = 1280.0,
        world_height: float = 720.0,
        visible: bool = True,
    ) -> None:
        """Initializes ParallaxLayerElement with layer transform and tiling properties."""
        self._id = element_id
        self._pixmap = pixmap
        self._z_index = z_index
        self._scroll_factor_x = scroll_factor_x
        self._scroll_factor_y = scroll_factor_y
        self._offset_x = offset_x
        self._offset_y = offset_y
        self._repeat_x = repeat_x
        self._repeat_y = repeat_y
        self._world_width = max(1.0, float(world_width))
        self._world_height = max(1.0, float(world_height))
        self._visible = visible
        self._camera_x: float = 0.0
        self._camera_y: float = 0.0

    @property
    def id(self) -> str:
        """Unique entity identifier."""
        return self._id

    @property
    def z_index(self) -> int:
        """Layer depth order (negative = behind playfield, positive = in front)."""
        return self._z_index

    @property
    def ground_y(self) -> float:
        """Default ground_y for protocol compatibility."""
        return 0.0

    @property
    def is_visible_in_game_pane(self) -> bool:
        """Whether this layer is visible in GamePane."""
        return self._visible

    def set_visible_in_game_pane(self, *, visible: bool) -> None:
        """Sets visibility in GamePane."""
        self._visible = visible

    @property
    def is_visible_in_guide_pane(self) -> bool:
        """Parallax layers do not render in GuidePane."""
        return False

    def set_visible_in_guide_pane(self, *, visible: bool) -> None:
        """No-op for GuidePane visibility."""

    @property
    def is_editable(self) -> bool:
        """Parallax layers are not directly editable on EditorPane."""
        return False

    def set_camera_offset(self, *, offset: Point) -> None:
        """Updates the virtual camera offset used for parallax shift calculation."""
        self._camera_x = float(offset.x)
        self._camera_y = float(offset.y)

    def compute_world_origin(self) -> tuple[float, float]:
        """Computes the effective world-space origin (x, y) for the current camera offset."""
        world_x = self._camera_x * (1.0 - self._scroll_factor_x) + self._offset_x
        world_y = self._camera_y * (1.0 - self._scroll_factor_y) + self._offset_y
        return (world_x, world_y)

    def draw_game_pane(self, *, painter: QPainter) -> None:
        """Renders the parallax layer pixmap scaled proportionally to world_height with optional tiling."""
        if not self._visible or self._pixmap.isNull():
            return

        pix_w = float(self._pixmap.width())
        pix_h = float(self._pixmap.height())
        if pix_w <= 0 or pix_h <= 0:
            return

        scaled_w, scaled_h = self._compute_scaled_size(
            pix_w=pix_w,
            pix_h=pix_h,
            world_height=self._world_height,
        )

        origin_x, origin_y = self.compute_world_origin()
        x_positions = self._tile_positions(
            start=origin_x, step=scaled_w, limit=self._world_width, repeat=self._repeat_x
        )
        y_positions = self._tile_positions(
            start=origin_y, step=scaled_h, limit=self._world_height, repeat=self._repeat_y
        )

        for y_pos in y_positions:
            for x_pos in x_positions:
                canvas_x, canvas_y, canvas_w, canvas_h = project_bottom_left_to_top_left(
                    x=x_pos,
                    y=y_pos,
                    width=scaled_w,
                    height=scaled_h,
                    scene_height=self._world_height,
                )
                painter.drawPixmap(
                    QRectF(canvas_x, canvas_y, canvas_w, canvas_h),
                    self._pixmap,
                    QRectF(self._pixmap.rect()),
                )

    @staticmethod
    def _compute_scaled_size(*, pix_w: float, pix_h: float, world_height: float) -> tuple[float, float]:
        """Computes proportionally scaled (width, height) matching world_height."""
        if pix_h <= 0 or world_height <= 0:
            return (pix_w, pix_h)
        scale = world_height / pix_h
        return (pix_w * scale, world_height)

    @staticmethod
    def _tile_positions(*, start: float, step: float, limit: float, repeat: bool) -> list[float]:
        """Generates tile origin coordinates across [0, limit) when repeat is True."""
        if not repeat:
            return [start]
        positions: list[float] = []
        pos = start
        while pos > 0.0:
            pos -= step
        while pos < limit:
            positions.append(pos)
            pos += step
        return positions

    def draw_guide_pane(self, *, painter: QPainter) -> None:
        """No-op because parallax layers do not render reference guides on GuidePane."""

    def draw_edit_pane(self, *, painter: QPainter) -> None:
        """No-op because parallax layers do not render interactive handles on EditorPane."""

    def on_edit_mouse_press(self, *, event: CanvasMouseEvent) -> bool:
        """Ignores mouse press events because parallax layers are not directly editable."""
        return False

    def on_edit_mouse_move(self, *, event: CanvasMouseEvent) -> bool:
        """Ignores mouse move events because parallax layers are not directly editable."""
        return False

    def on_edit_mouse_release(self, *, event: CanvasMouseEvent) -> bool:
        """Ignores mouse release events because parallax layers are not directly editable."""
        return False

    def nudge(self, *, dx: float, dy: float) -> bool:
        """Parallax layers are not nudged directly on canvas."""
        return False
