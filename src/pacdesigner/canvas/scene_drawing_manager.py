"""SceneDrawingManager coordinating lifecycle, conversion, and updates for drawable graphics items.

.. deprecated:: 0.2.0
    DEPRECATED: Legacy canvas architecture scheduled for decommissioning in favor of pacdesigner.canvaspane.
"""

from pathlib import Path

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtWidgets import QGraphicsScene

from pacdesigner.canvas.items.drawable_item import DrawableGraphicsItem
from pacdesigner.canvas.items.gizmos.movement.protocol import MovementGizmoProtocol
from pacdesigner.canvas.layer_constants import CanvasLayerZ
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


class SceneDrawingManager:
    """Manages scene drawing graphics items on the QGraphicsScene canvas."""

    def __init__(self, *, scene: QGraphicsScene, context: DocumentContext) -> None:
        """Initialize SceneDrawingManager.

        Args:
            scene: Target QGraphicsScene canvas.
            context: Document state manager.
        """
        self._scene: QGraphicsScene = scene
        self._context: DocumentContext = context
        self._items: dict[str, DrawableGraphicsItem] = {}
        self._gizmos: dict[str, MovementGizmoProtocol] = {}

    @property
    def items(self) -> dict[str, DrawableGraphicsItem]:
        """Return the dictionary of active DrawableGraphicsItems keyed by drawing_id."""
        return self._items

    @property
    def gizmos(self) -> dict[str, MovementGizmoProtocol]:
        """Return the dictionary of active movement gizmos keyed by drawing_id."""
        return self._gizmos

    def clear(self) -> None:
        """Remove and clean up all drawable items and gizmos from the scene."""
        for item in self._items.values():
            self._scene.removeItem(item)
        self._items.clear()

        for gizmo in self._gizmos.values():
            g_item = gizmo.as_graphics_item()
            if g_item.scene():
                self._scene.removeItem(g_item)
        self._gizmos.clear()

    def update_drawings(self, *, scene_height: float) -> None:
        """Recreate and synchronize all drawable items from current scene drawings.

        Args:
            scene_height: Active scene canvas height for inverted Y coordinate conversions.
        """
        self.clear()
        drawings = self._context.scene.scenery.drawings

        for drawing in drawings:
            drawing_id = drawing.id
            if not drawing_id:
                continue

            draw_type = "static_img_object"
            image_rel: str | None = None
            if isinstance(drawing, (StaticImageDrawingModel, AnimatedSpriteDrawingModel, MovingImageDrawingModel)):
                draw_type = drawing.draw_type
                image_rel = drawing.image

            rect, ground_pivot_pos, base_pos = self._calculate_coordinates(
                drawing=drawing,
                scene_height=scene_height,
            )

            # Resolve local image asset
            resolved_image: Path | None = (
                self._context.resolve_asset_path(relative_path=image_rel) if image_rel else None
            )

            # Calculate obstacle polygon if blocking movement
            obstacle_poly = self._calculate_obstacle_polygon(
                drawing=drawing,
                scene_height=scene_height,
            )

            item = DrawableGraphicsItem(
                drawing_id=drawing_id,
                draw_type=str(draw_type),
                rect=rect,
                ground_pivot_pos=ground_pivot_pos,
                base_pos=base_pos,
                image_path=resolved_image,
                blocks_movement=bool(drawing.blocks_movement),
                obstacle_polygon=obstacle_poly,
                on_selected=None,
                on_moved=lambda d_id, dx, dy: self._handle_drawing_moved(drawing_id=d_id, dx=dx, dy=dy),
                on_committed=lambda d_id, dx, dy: self._handle_drawing_committed(drawing_id=d_id, dx=dx, dy=dy),
            )
            # Stacking Plane: Object Plane sorted by anchor Y (Z=100..999)
            z_val = CanvasLayerZ.OBJECT_BASE + min(
                max(ground_pivot_pos.y(), 0.0), CanvasLayerZ.OBJECT_MAX - CanvasLayerZ.OBJECT_BASE
            )
            item.setZValue(z_val)
            item.setVisible(
                self._context.get_layer_visible(layer="drawings")
                and self._context.get_entity_visible(entity_id=drawing_id)
            )
            self._scene.addItem(item)
            self._items[drawing_id] = item

            # Create trajectory gizmo if entity has movement
            if (
                isinstance(drawing, (MovingImageDrawingModel, AnimatedSpriteDrawingModel))
                and drawing.movement is not None
            ):
                from pacdesigner.canvas.items.gizmos.movement.registry import default_movement_gizmo_registry

                gizmo = default_movement_gizmo_registry.create_gizmo(
                    drawing_id=drawing_id,
                    config=drawing.movement,
                    scene_height=scene_height,
                )
                gizmo_item = gizmo.as_graphics_item()
                gizmo_item.setZValue(CanvasLayerZ.PASSIVE_GUIDES)
                self._scene.addItem(gizmo_item)
                self._gizmos[drawing_id] = gizmo

    def set_visible(self, *, visible: bool) -> None:
        """Toggle visibility across all managed drawable items.

        Args:
            visible: Whether items should be visible on canvas.
        """
        for d_id, item in self._items.items():
            item.setVisible(visible and self._context.get_entity_visible(entity_id=d_id))

    def set_entity_visible(self, *, entity_id: str, visible: bool) -> None:
        """Toggle visibility for a specific drawing entity."""
        if entity_id in self._items:
            layer_vis = self._context.get_layer_visible(layer="drawings")
            self._items[entity_id].setVisible(layer_vis and visible)
        if entity_id in self._gizmos:
            self._gizmos[entity_id].as_graphics_item().setVisible(visible)

    def set_guide_lines_visible(self, *, visible: bool) -> None:
        """Toggle passive guide lines visibility for unselected gizmos."""
        selected_id = self._context.selected_item_id
        for d_id, gizmo in self._gizmos.items():
            if d_id == selected_id:
                # Active edit plane handles always preserved
                gizmo.as_graphics_item().setVisible(True)
                gizmo.as_graphics_item().setZValue(CanvasLayerZ.EDIT_PLANE)
            else:
                gizmo.as_graphics_item().setVisible(visible)
                gizmo.as_graphics_item().setZValue(CanvasLayerZ.PASSIVE_GUIDES)

    def sync_selection(self, *, item_id: str | None) -> None:
        """Synchronize selection state for all managed items without re-triggering selection loops.

        Args:
            item_id: Selected item ID or None.
        """
        for d_id, item in self._items.items():
            should_select = d_id == item_id
            if item.isSelected() != should_select:
                item.setSelected(should_select)

        guides_on = self._context.guide_lines_visible
        for d_id, gizmo in self._gizmos.items():
            is_selected = d_id == item_id
            gizmo.set_selected(selected=is_selected)
            g_item = gizmo.as_graphics_item()
            if is_selected:
                g_item.setZValue(CanvasLayerZ.EDIT_PLANE)
                g_item.setVisible(True)
            else:
                g_item.setZValue(CanvasLayerZ.PASSIVE_GUIDES)
                g_item.setVisible(guides_on)

    def _calculate_coordinates(
        self,
        *,
        drawing: DrawingBaseModel,
        scene_height: float,
    ) -> tuple[QRectF, QPointF, QPointF]:
        """Compute Qt bounding drawbox rect, ground pivot position, and visual base point.

        Args:
            drawing: Scenery drawing model.
            scene_height: Canvas height for inverted Y mapping.

        Returns:
            Tuple of (rect, ground_pivot_pos, base_pos).
        """
        drawbox = drawing.drawbox
        ground_offset = float(drawing.ground_offset)

        if drawbox is not None:
            min_x = min(drawbox.bottom_left.x, drawbox.top_right.x)
            max_x = max(drawbox.bottom_left.x, drawbox.top_right.x)
            min_y = min(drawbox.bottom_left.y, drawbox.top_right.y)
            max_y = max(drawbox.bottom_left.y, drawbox.top_right.y)

            # Inverted Y for Qt: top-left has y = scene_height - max_y
            qt_x = min_x
            qt_y = scene_height - max_y
            qt_w = max_x - min_x
            qt_h = max_y - min_y
            rect = QRectF(qt_x, qt_y, qt_w, qt_h)

            center_x = (min_x + max_x) / 2.0
            base_y_game = min_y
            base_pos = QPointF(center_x, scene_height - base_y_game)
            pivot_y_game = base_y_game + ground_offset
            ground_pivot_pos = QPointF(center_x, scene_height - pivot_y_game)
            return rect, ground_pivot_pos, base_pos

        # Fallback for entities without drawbox
        fallback_rect = QRectF(100.0, 100.0, 48.0, 48.0)
        center = fallback_rect.center()
        return fallback_rect, center, center

    def _calculate_obstacle_polygon(
        self,
        *,
        drawing: DrawingBaseModel,
        scene_height: float,
    ) -> list[tuple[float, float]] | None:
        """Compute obstacle polygon in Qt coordinates if blocks_movement is true.

        Args:
            drawing: Scenery drawing model.
            scene_height: Canvas height for inverted Y mapping.

        Returns:
            List of (x, y) coordinates in Qt scene space, or None.
        """
        if not drawing.blocks_movement:
            return None

        drawbox = drawing.drawbox
        depth_y = float(drawing.obstacle_depth_y)
        custom_w = drawing.obstacle_width
        width = float(custom_w) if custom_w is not None else None
        ground_offset = float(drawing.ground_offset)

        if drawbox is not None:
            ground_pivot_y = float(drawbox.bottom_left.y + ground_offset)
            poly = drawbox.to_obstacle_polygon(ground_pivot_y=ground_pivot_y, depth_y=depth_y, width=width)
            return [(v.x, scene_height - v.y) for v in poly.vertices]
        return None

    def _handle_drawing_moved(self, *, drawing_id: str, dx: float, dy: float) -> None:
        """Update drawing item on canvas interactively during drag."""
        item = self._items.get(drawing_id)
        if item is None:
            return
        new_rect = item.rect().translated(dx, dy)
        new_pivot = item.ground_pivot_gizmo.pivot_pos + QPointF(dx, dy)
        obstacle_poly: list[tuple[float, float]] | None = None
        if item._obstacle_gizmo is not None:
            poly = item._obstacle_gizmo.polygon()
            obstacle_poly = [(poly.at(i).x() + dx, poly.at(i).y() + dy) for i in range(poly.count())]

        item.update_geometry_and_gizmos(
            rect=new_rect,
            ground_pivot_pos=new_pivot,
            blocks_movement=item._blocks_movement,
            obstacle_polygon=obstacle_poly,
        )

        gizmo = self._gizmos.get(drawing_id)
        if gizmo is not None:
            gizmo.translate_trajectory(delta_x=dx, delta_y=-dy)

    def _handle_drawing_committed(self, *, drawing_id: str, dx: float, dy: float) -> None:
        """Commit final drawing position delta to DocumentContext via undo stack."""
        from pacdesigner.commands.drawing_commands import MoveDrawingCommand

        # Convert Qt delta (+dy down) to Game delta (-dy in game Y)
        cmd = MoveDrawingCommand(
            context=self._context,
            drawing_id=drawing_id,
            delta_x=dx,
            delta_y=-dy,
        )
        self._context.push_command(command=cmd)
