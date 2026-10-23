"""Central canvas scene model managing registered canvas elements and tree selection."""

from PySide6.QtCore import QObject, Signal

from pacdesigner.canvaspane.protocols import CanvasElement


class CanvasSceneModel(QObject):
    """Container holding CanvasElement instances, depth ordering, and tree selection state.

    Signals:
        element_added: Emitted when a new CanvasElement is added (id).
        element_removed: Emitted when a CanvasElement is removed (id).
        selection_changed: Emitted when active selection ID changes (id or None).
        model_reset: Emitted when the entire scene content is cleared or reloaded.
    """

    element_added = Signal(str)
    element_removed = Signal(str)
    selection_changed = Signal(object)
    model_reset = Signal()

    def __init__(self, *, parent: QObject | None = None) -> None:
        """Initializes an empty CanvasSceneModel."""
        super().__init__(parent)
        self._elements: list[CanvasElement] = []
        self._elements_by_id: dict[str, CanvasElement] = {}
        self._selected_id: str | None = None

    @property
    def elements(self) -> list[CanvasElement]:
        """Returns the registered canvas elements in depth order."""
        return list(self._elements)

    @property
    def selected_id(self) -> str | None:
        """Returns the currently selected entity identifier."""
        return self._selected_id

    @property
    def selected_element(self) -> CanvasElement | None:
        """Returns the CanvasElement corresponding to the active selection, or None."""
        if self._selected_id is None:
            return None
        return self._elements_by_id.get(self._selected_id)

    def add_element(self, *, element: CanvasElement) -> None:
        """Registers a new CanvasElement into the model.

        Args:
            element: The CanvasElement to register.
        """
        if element.id in self._elements_by_id:
            self.remove_element(entity_id=element.id)
        self._elements.append(element)
        self._elements_by_id[element.id] = element
        self.element_added.emit(element.id)

    def remove_element(self, *, entity_id: str) -> None:
        """Removes an element from the model by its identifier.

        Args:
            entity_id: Identifier of the element to remove.
        """
        element = self._elements_by_id.pop(entity_id, None)
        if element is not None:
            if element in self._elements:
                self._elements.remove(element)
            if self._selected_id == entity_id:
                self.set_selection(entity_id=None)
            self.element_removed.emit(entity_id)

    def get_element(self, *, entity_id: str) -> CanvasElement | None:
        """Looks up a CanvasElement by identifier.

        Args:
            entity_id: Identifier of the element.

        Returns:
            The CanvasElement if found, else None.
        """
        return self._elements_by_id.get(entity_id)

    def set_selection(self, *, entity_id: str | None) -> None:
        """Updates the active selection identifier.

        Args:
            entity_id: Identifier of the selected entity, or None to clear.
        """
        if self._selected_id == entity_id:
            return
        self._selected_id = entity_id
        self.selection_changed.emit(entity_id)

    def clear(self) -> None:
        """Clears all elements and resets selection state."""
        self._elements.clear()
        self._elements_by_id.clear()
        self._selected_id = None
        self.model_reset.emit()
