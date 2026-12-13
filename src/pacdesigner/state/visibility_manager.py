"""State manager for active scene layer and entity visibility."""

from typing import Literal

from PySide6.QtCore import QObject, Signal


class VisibilityManager(QObject):
    """Manages layer, entity, and dual-pane item visibility state."""

    layer_visibility_changed = Signal(str, bool)
    pane_visibility_changed = Signal(str, bool)  # payload: (pane_name, visible)
    entity_visibility_changed = Signal(str, bool)
    item_visibility_changed = Signal(str, str, bool)  # payload: (entity_id, pane, visible)

    def __init__(self, *, parent: QObject | None = None) -> None:
        """Initialize default layer and entity visibility configurations."""
        super().__init__(parent)
        self._layer_visibility: dict[str, bool] = {
            "background": True,
            "foreground": False,
            "walkbox": True,
            "hotspots": True,
            "drawings": True,
        }
        self._entity_visibility: dict[str, bool] = {}
        self._hidden_game_items: set[str] = set()
        self._hidden_guide_items: set[str] = set()
        self._pane_visibility: dict[str, bool] = {
            "game": True,
            "guide": True,
            "edit": True,
        }

    def reset_for_scene(self) -> None:
        """Reset layer and entity overrides when a new scene is loaded."""
        self._layer_visibility["foreground"] = False
        self._entity_visibility.clear()
        self._hidden_game_items.clear()
        self._hidden_guide_items.clear()

    @property
    def game_pane_visible(self) -> bool:
        """Return True if GamePane is visible."""
        return self._pane_visibility.get("game", True)

    def set_game_pane_visible(self, *, visible: bool) -> None:
        """Set GamePane visibility state."""
        self.set_pane_visible(pane="game", visible=visible)

    @property
    def guide_pane_visible(self) -> bool:
        """Return True if GuidePane is visible."""
        return self._pane_visibility.get("guide", True)

    def set_guide_pane_visible(self, *, visible: bool) -> None:
        """Set GuidePane visibility state."""
        self.set_pane_visible(pane="guide", visible=visible)

    @property
    def edit_pane_visible(self) -> bool:
        """Return True if EditPane is visible."""
        return self._pane_visibility.get("edit", True)

    def set_edit_pane_visible(self, *, visible: bool) -> None:
        """Set EditPane visibility state."""
        self.set_pane_visible(pane="edit", visible=visible)

    def get_pane_visible(self, *, pane: Literal["game", "guide", "edit"]) -> bool:
        """Get visibility state for a specific master pane."""
        return self._pane_visibility.get(pane.lower(), True)

    def set_pane_visible(self, *, pane: Literal["game", "guide", "edit"], visible: bool) -> None:
        """Set visibility state of a master pane and emit pane_visibility_changed."""
        canonical_pane = pane.lower()
        if self._pane_visibility.get(canonical_pane) == visible:
            return
        self._pane_visibility[canonical_pane] = visible
        self.pane_visibility_changed.emit(canonical_pane, visible)

    def get_layer_visible(self, *, layer: str) -> bool:
        """Get visibility state of a scene layer."""
        return self._layer_visibility.get(layer.lower(), True)

    def set_layer_visible(self, *, layer: str, visible: bool) -> None:
        """Set visibility state of a scene layer."""
        canonical_layer = layer.lower()
        if self._layer_visibility.get(canonical_layer) == visible:
            return
        self._layer_visibility[canonical_layer] = visible
        self.layer_visibility_changed.emit(canonical_layer, visible)

    def get_entity_visible(self, *, entity_id: str) -> bool:
        """Get visibility state of an individual scene entity."""
        return self._entity_visibility.get(entity_id, True)

    def set_entity_visible(self, *, entity_id: str, visible: bool) -> None:
        """Set visibility state of an individual scene entity."""
        if self._entity_visibility.get(entity_id, True) == visible:
            return
        self._entity_visibility[entity_id] = visible
        self.entity_visibility_changed.emit(entity_id, visible)

    def get_item_visible(self, *, entity_id: str, pane: Literal["game", "guide"]) -> bool:
        """Get visibility state of an item for a specific canvas pane."""
        if pane == "game":
            return entity_id not in self._hidden_game_items
        return entity_id not in self._hidden_guide_items

    def set_item_visibility(self, *, entity_id: str, pane: Literal["game", "guide"], visible: bool) -> None:
        """Set visibility state of an item for a specific canvas pane."""
        hidden_set = self._hidden_game_items if pane == "game" else self._hidden_guide_items
        is_currently_hidden = entity_id in hidden_set
        target_hidden = not visible

        if is_currently_hidden == target_hidden:
            return

        if target_hidden:
            hidden_set.add(entity_id)
        else:
            hidden_set.discard(entity_id)

        self.item_visibility_changed.emit(entity_id, pane, visible)

    def rename_item(self, *, old_entity_id: str, new_entity_id: str) -> None:
        """Migrate visibility state keys atomically when an entity or emitter is renamed.

        Args:
            old_entity_id: Previous compound or entity identifier.
            new_entity_id: New compound or entity identifier.
        """
        if old_entity_id == new_entity_id:
            return
        if old_entity_id in self._hidden_game_items:
            self._hidden_game_items.discard(old_entity_id)
            self._hidden_game_items.add(new_entity_id)
        if old_entity_id in self._hidden_guide_items:
            self._hidden_guide_items.discard(old_entity_id)
            self._hidden_guide_items.add(new_entity_id)
        if old_entity_id in self._entity_visibility:
            self._entity_visibility[new_entity_id] = self._entity_visibility.pop(old_entity_id)
