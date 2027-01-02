"""Reversible commands for hotspot entity creation, deletion, and property updates."""

from typing import TYPE_CHECKING, Final, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext

_UNSET: Final[object] = object()


class UpdateHotspotPropertyCommand(BaseCommand):
    """Reversible command for updating hotspot properties (name, name_key, walk_to, actions, enabled, visible_if)."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        name: str | object | None = _UNSET,
        name_key: str | object | None = _UNSET,
        walk_to: PixelPoint | object | None = _UNSET,
        old_walk_to: PixelPoint | object | None = _UNSET,
        actions: dict[str, str] | object | None = _UNSET,
        enabled: bool | object = _UNSET,
        visible_if: str | object | None = _UNSET,
        text: str = "Update Hotspot Properties",
    ) -> None:
        """Initialize UpdateHotspotPropertyCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Target hotspot identifier.
            name: New display name, None to clear, or _UNSET to leave unchanged.
            name_key: New translation key, None to clear, or _UNSET to leave unchanged.
            walk_to: New walk_to PixelPoint, None to clear, or _UNSET to leave unchanged.
            old_walk_to: Optional explicit pre-preview walk_to origin for two-tier live preview.
            actions: New actions dictionary, or _UNSET to leave unchanged.
            enabled: New enabled boolean flag, or _UNSET to leave unchanged.
            visible_if: New Ink condition string, None to clear, or _UNSET to leave unchanged.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._hotspot_id: str = hotspot_id

        hs = context.get_hotspot(hotspot_id=hotspot_id)
        self._old_name: str | object | None = hs.name if (hs is not None and name is not _UNSET) else _UNSET
        self._old_name_key: str | object | None = hs.name_key if (hs is not None and name_key is not _UNSET) else _UNSET
        if walk_to is not _UNSET:
            if old_walk_to is not _UNSET:
                self._old_walk_to: PixelPoint | object | None = old_walk_to
            else:
                self._old_walk_to = hs.walk_to if hs is not None else None
        else:
            self._old_walk_to = _UNSET
        self._old_actions: dict[str, str] | object | None = (
            dict(hs.actions) if (hs is not None and actions is not _UNSET) else _UNSET
        )
        self._old_enabled: bool | object = hs.enabled if (hs is not None and enabled is not _UNSET) else _UNSET
        self._old_visible_if: str | object | None = (
            hs.visible_if if (hs is not None and visible_if is not _UNSET) else _UNSET
        )

        self._new_name: str | object | None = name
        self._new_name_key: str | object | None = name_key
        self._new_walk_to: PixelPoint | object | None = walk_to
        self._new_actions: dict[str, str] | object | None = dict(actions) if isinstance(actions, dict) else actions
        self._new_enabled: bool | object = enabled
        self._new_visible_if: str | object | None = visible_if

    @override
    def redo(self) -> None:
        """Apply modified properties to target hotspot."""
        self._apply_properties(
            name=self._new_name,
            name_key=self._new_name_key,
            walk_to=self._new_walk_to,
            actions=self._new_actions,
            enabled=self._new_enabled,
            visible_if=self._new_visible_if,
        )

    @override
    def undo(self) -> None:
        """Revert properties back to original values."""
        self._apply_properties(
            name=self._old_name,
            name_key=self._old_name_key,
            walk_to=self._old_walk_to,
            actions=self._old_actions,
            enabled=self._old_enabled,
            visible_if=self._old_visible_if,
        )

    def _apply_properties(
        self,
        *,
        name: str | object | None,
        name_key: str | object | None,
        walk_to: PixelPoint | object | None,
        actions: dict[str, str] | object | None,
        enabled: bool | object,
        visible_if: str | object | None,
    ) -> None:
        """Update hotspot attributes on scene model and emit notification signals."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, drawing = found
        if name is not _UNSET and (name is None or isinstance(name, str)):
            hs.name = name
        if name_key is not _UNSET and (name_key is None or isinstance(name_key, str)):
            hs.name_key = name_key
        if walk_to is not _UNSET and (walk_to is None or isinstance(walk_to, PixelPoint)):
            hs.walk_to = walk_to
        if actions is not _UNSET and isinstance(actions, dict):
            hs.actions = dict(actions)
        if enabled is not _UNSET and isinstance(enabled, bool):
            hs.enabled = enabled
        if visible_if is not _UNSET and (visible_if is None or isinstance(visible_if, str)):
            hs.visible_if = visible_if
        self._context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self._context.drawing_changed.emit(drawing.id)


class AddHotspotActionCommand(BaseCommand):
    """Reversible command for adding a verb action entry to a standalone or embedded hotspot."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        verb: str,
        action_value: str = "",
    ) -> None:
        """Initialize AddHotspotActionCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Target standalone or embedded hotspot identifier.
            verb: New verb key to insert into hotspot.actions.
            action_value: Initial action payload string.
        """
        super().__init__(context=context, text=f"Add Hotspot '{hotspot_id}' Action '{verb}'")
        self._hotspot_id: str = hotspot_id
        self._verb: str = verb
        self._action_value: str = action_value

    @override
    def redo(self) -> None:
        """Insert the verb action entry into the target hotspot."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, drawing = found
        if self._verb not in hs.actions:
            hs.actions[self._verb] = self._action_value
        self._context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self._context.drawing_changed.emit(drawing.id)

    @override
    def undo(self) -> None:
        """Remove the inserted verb action entry from the target hotspot."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, drawing = found
        hs.actions.pop(self._verb, None)
        self._context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self._context.drawing_changed.emit(drawing.id)


class RemoveHotspotActionCommand(BaseCommand):
    """Reversible command for removing a verb action entry from a standalone or embedded hotspot."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        hotspot_id: str,
        verb: str,
    ) -> None:
        """Initialize RemoveHotspotActionCommand.

        Args:
            context: Reference to DocumentContext.
            hotspot_id: Target standalone or embedded hotspot identifier.
            verb: Existing verb key to remove from hotspot.actions.
        """
        super().__init__(context=context, text=f"Remove Hotspot '{hotspot_id}' Action '{verb}'")
        self._hotspot_id: str = hotspot_id
        self._verb: str = verb
        hs = context.get_hotspot(hotspot_id=hotspot_id)
        self._had_key: bool = bool(hs is not None and verb in hs.actions)
        self._old_value: str | None = hs.actions.get(verb) if hs is not None else None

    @override
    def redo(self) -> None:
        """Remove the verb action entry from the target hotspot."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, drawing = found
        hs.actions.pop(self._verb, None)
        self._context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self._context.drawing_changed.emit(drawing.id)

    @override
    def undo(self) -> None:
        """Restore the removed verb action entry on the target hotspot."""
        from pacdesigner.state.scene_io import SceneIO

        found = SceneIO.find_hotspot_target(scene=self._context.scene, hotspot_id=self._hotspot_id)
        if not found:
            return
        hs, drawing = found
        if self._had_key and self._old_value is not None:
            hs.actions[self._verb] = self._old_value
        self._context.hotspot_changed.emit(self._hotspot_id)
        if drawing is not None and drawing.id is not None:
            self._context.drawing_changed.emit(drawing.id)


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
