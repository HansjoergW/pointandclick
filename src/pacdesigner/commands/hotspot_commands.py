"""Reversible commands for hotspot entity creation, deletion, and property updates."""

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UpdateHotspotPropertyCommand(BaseCommand):
    """Reversible command for updating hotspot properties (name, walk_to, actions)."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        name: str | None = None,
        walk_to: PixelPoint | None = None,
        actions: dict[str, str] | None = None,
        text: str = "Update Hotspot Properties",
    ) -> None:
        """Initialize UpdateHotspotPropertyCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Target hotspot identifier.
            name: New name (or None to leave unchanged).
            walk_to: New walk_to PixelPoint (or None to leave unchanged).
            actions: New actions dictionary (or None to leave unchanged).
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._hotspot_id: str = hotspot_id

        # Capture old values
        hs = context.get_hotspot(hotspot_id=hotspot_id)
        self._old_name: str | None = hs.name if hs else None
        self._old_walk_to: PixelPoint | None = hs.walk_to if hs else None
        self._old_actions: dict[str, str] | None = dict(hs.actions) if hs and hs.actions is not None else None

        self._new_name: str | None = name
        self._new_walk_to: PixelPoint | None = walk_to
        self._new_actions: dict[str, str] | None = dict(actions) if actions is not None else None

    @override
    def redo(self) -> None:
        """Apply modified properties to target hotspot."""
        self._apply_properties(name=self._new_name, walk_to=self._new_walk_to, actions=self._new_actions)

    @override
    def undo(self) -> None:
        """Revert properties back to original values."""
        self._apply_properties(name=self._old_name, walk_to=self._old_walk_to, actions=self._old_actions)

    def _apply_properties(
        self,
        *,
        name: str | None,
        walk_to: PixelPoint | None,
        actions: dict[str, str] | None,
    ) -> None:
        """Update hotspot attributes on scene model and emit notification signal."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, _ = found
        if name is not None:
            hs.name = name
        if walk_to is not None:
            hs.walk_to = walk_to
        if actions is not None:
            hs.actions = actions
        self._context.hotspot_changed.emit(self._hotspot_id)


class AddHotspotCommand(BaseCommand):
    """Reversible command for adding a new hotspot to the scene."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot: HotspotModel,
        text: str = "Add Hotspot",
    ) -> None:
        """Initialize AddHotspotCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot: HotspotModel instance to add.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._hotspot: HotspotModel = hotspot

    @override
    def redo(self) -> None:
        """Add hotspot to scene and notify."""
        if self._hotspot not in self._context.scene.hotspots:
            self._context.scene.hotspots.append(self._hotspot)
        self._context._set_dirty(is_dirty=True)
        self._context.hotspot_changed.emit(self._hotspot.id)
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Remove hotspot from scene and notify."""
        self._context.scene.hotspots = [hs for hs in self._context.scene.hotspots if hs.id != self._hotspot.id]
        if self._context.selected_item_id in (self._hotspot.id, f"hotspot:{self._hotspot.id}"):
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.hotspot_changed.emit(self._hotspot.id)
        self._context.scene_structure_changed.emit()


class RemoveHotspotCommand(BaseCommand):
    """Reversible command for removing a hotspot from the scene."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        text: str = "Remove Hotspot",
    ) -> None:
        """Initialize RemoveHotspotCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Identifier of hotspot to remove.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._hotspot_id: str = hotspot_id
        target = context.get_hotspot(hotspot_id=hotspot_id)
        self._saved_hotspot: HotspotModel | None = target.model_copy(deep=True) if target else None

    @override
    def redo(self) -> None:
        """Remove hotspot from scene."""
        if not self._saved_hotspot:
            return
        self._context.scene.hotspots = [hs for hs in self._context.scene.hotspots if hs.id != self._hotspot_id]
        if self._context.selected_item_id in (self._hotspot_id, f"hotspot:{self._hotspot_id}"):
            self._context.set_selection(item_id=None)
        self._context._set_dirty(is_dirty=True)
        self._context.hotspot_changed.emit(self._hotspot_id)
        self._context.scene_structure_changed.emit()

    @override
    def undo(self) -> None:
        """Restore deleted hotspot to scene."""
        if not self._saved_hotspot:
            return
        if not any(hs.id == self._saved_hotspot.id for hs in self._context.scene.hotspots):
            self._context.scene.hotspots.append(self._saved_hotspot)
        self._context._set_dirty(is_dirty=True)
        self._context.hotspot_changed.emit(self._saved_hotspot.id)
        self._context.scene_structure_changed.emit()


class MoveHotspotGeometryCommand(BaseCommand):
    """Reversible command translating hotspot vertices and optional walk_to pin simultaneously."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        vertex_displacements: list[tuple[int, tuple[int, int], tuple[int, int]]],
        walk_to_displacement: tuple[tuple[int, int], tuple[int, int]] | None = None,
        text: str = "Move Hotspot Geometry",
    ) -> None:
        """Initialize MoveHotspotGeometryCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Identifier of target hotspot.
            vertex_displacements: List of (index, old_coord, new_coord) for polygon vertices.
            walk_to_displacement: Optional ((old_x, old_y), (new_x, new_y)) for walk_to position.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._hotspot_id: str = hotspot_id
        self._vertex_displacements: list[tuple[int, tuple[int, int], tuple[int, int]]] = [
            (idx, (round(old[0]), round(old[1])), (round(new[0]), round(new[1])))
            for idx, old, new in vertex_displacements
        ]
        self._walk_to_displacement: tuple[tuple[int, int], tuple[int, int]] | None = (
            (
                (round(walk_to_displacement[0][0]), round(walk_to_displacement[0][1])),
                (round(walk_to_displacement[1][0]), round(walk_to_displacement[1][1])),
            )
            if walk_to_displacement is not None
            else None
        )

    @override
    def redo(self) -> None:
        """Apply new coordinates to vertices and walk-to point."""
        self._apply(use_new=True)

    @override
    def undo(self) -> None:
        """Revert back to old coordinates on vertices and walk-to point."""
        self._apply(use_new=False)

    def _apply(self, *, use_new: bool) -> None:
        """Apply coordinates to target hotspot."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, _ = found

        if isinstance(hs, HotspotModel) and hs.polygon and hs.polygon.vertices and self._vertex_displacements:
            verts = list(hs.polygon.vertices)
            for idx, old_coord, new_coord in self._vertex_displacements:
                coord = new_coord if use_new else old_coord
                if 0 <= idx < len(verts):
                    verts[idx] = PixelPoint(x=coord[0], y=coord[1])
            hs.polygon = PixelPolygon(vertices=verts)

        if self._walk_to_displacement is not None:
            old_wt, new_wt = self._walk_to_displacement
            wt_coord = new_wt if use_new else old_wt
            hs.walk_to = PixelPoint(x=wt_coord[0], y=wt_coord[1])

        self._context._set_dirty(is_dirty=True)
        self._context.hotspot_changed.emit(self._hotspot_id)


class UpdateDrawingEmbeddedHotspotCommand(BaseCommand):
    """Reversible command updating embedded hotspot fields (name, walk_to) on a drawing."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        drawing_id: str,
        new_name: str | None = None,
        old_name: str | None = None,
        new_walk_to: PixelPoint | None = None,
        old_walk_to: PixelPoint | None = None,
        has_old_walk_to: bool = False,
        update_name: bool = False,
        update_walk_to: bool = False,
        text: str = "Update Embedded Hotspot",
    ) -> None:
        """Initialize UpdateDrawingEmbeddedHotspotCommand.

        Args:
            context: Reference to DocumentContext.
            drawing_id: Identifier of the owning drawing.
            new_name: New display name when update_name is True.
            old_name: Optional pre-preview name; captured from live model if omitted.
            new_walk_to: New walk_to PixelPoint when update_walk_to is True.
            old_walk_to: Optional pre-preview walk_to PixelPoint; captured from live model if omitted.
            has_old_walk_to: When True, use old_walk_to verbatim even when None.
            update_name: Whether to update hotspot.name.
            update_walk_to: Whether to update hotspot.walk_to.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        self._drawing_id: str = drawing_id
        self._update_name: bool = update_name
        self._update_walk_to: bool = update_walk_to
        self._new_name: str | None = new_name
        self._new_walk_to: PixelPoint | None = new_walk_to.model_copy(deep=True) if new_walk_to is not None else None

        drawing = self._context.get_drawing(drawing_id=drawing_id)
        hs = drawing.hotspot if drawing is not None else None
        self._old_name: str | None = old_name if old_name is not None else (hs.name if hs is not None else None)
        if has_old_walk_to or old_walk_to is not None:
            self._old_walk_to: PixelPoint | None = (
                old_walk_to.model_copy(deep=True) if old_walk_to is not None else None
            )
        elif hs is not None and hs.walk_to is not None:
            self._old_walk_to = hs.walk_to.model_copy(deep=True)
        else:
            self._old_walk_to = None

    def _apply(self, *, name: str | None, walk_to: PixelPoint | None) -> None:
        """Apply embedded hotspot updates to the target drawing and emit context signals."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None or drawing.hotspot is None:
            return
        if self._update_name and name is not None:
            drawing.hotspot.name = name
        if self._update_walk_to:
            drawing.hotspot.walk_to = walk_to.model_copy(deep=True) if walk_to is not None else None
        self._context._set_dirty(is_dirty=True)
        self._context.drawing_changed.emit(self._drawing_id)
        if drawing.hotspot.id is not None:
            self._context.hotspot_changed.emit(drawing.hotspot.id)

    @override
    def redo(self) -> None:
        """Apply the new embedded hotspot values."""
        self._apply(name=self._new_name, walk_to=self._new_walk_to)

    @override
    def undo(self) -> None:
        """Restore the previous embedded hotspot values."""
        self._apply(name=self._old_name, walk_to=self._old_walk_to)
