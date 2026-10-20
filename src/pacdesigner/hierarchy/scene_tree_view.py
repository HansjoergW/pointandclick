"""SceneTreeView presenting scene hierarchy and synchronizing selection with DocumentContext."""

from typing import override

from PySide6.QtCore import QItemSelection, QModelIndex, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QAbstractItemView, QTreeView, QWidget

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.state.document_context import DocumentContext


class SceneTreeView(QTreeView):
    """Tree view displaying scene component hierarchy with selection sync."""

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize SceneTreeView.

        Args:
            context: Document state manager.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._is_syncing: bool = True
        self._context: DocumentContext = context
        self._model: SceneTreeModel = SceneTreeModel(context=context)
        self.setModel(self._model)
        self._is_syncing = False

        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setHeaderHidden(True)
        self.expandAll()

        self._is_syncing: bool = False

        # Connect model reset to keep tree expanded
        self._model.modelReset.connect(self.expandAll)

        # Context selection subscription
        self._context.selection_changed.connect(lambda item_id: self._sync_view_selection(item_id=item_id))
        self._sync_view_selection(item_id=self._context.selected_item_id)

    def _sync_view_selection(self, *, item_id: str | None) -> None:
        """Update tree selection from external context change."""
        self._is_syncing = True
        try:
            idx = self._model.find_index_by_id(item_id=item_id)
            if idx.isValid():
                self.setCurrentIndex(idx)
            else:
                self.clearSelection()
                self.setCurrentIndex(QModelIndex())
        finally:
            self._is_syncing = False

    @override
    def selectionChanged(self, selected: QItemSelection, deselected: QItemSelection) -> None:
        """Handle tree selection change and update context."""
        super().selectionChanged(selected, deselected)
        if self._is_syncing:
            return

        indexes: list[QModelIndex] = self.selectedIndexes()
        if not indexes:
            self._context.set_selection(item_id=None)
            return

        item_id = self._model.data(indexes[0], role=Qt.ItemDataRole.UserRole)
        if isinstance(item_id, str):
            self._context.set_selection(item_id=item_id)
        else:
            self._context.set_selection(item_id=None)

    @override
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Handle mouse press and clear selection when clicking on empty viewport space."""
        pos = event.position().toPoint()
        idx = self.indexAt(pos)
        if not idx.isValid():
            self.clearSelection()
            self.setCurrentIndex(QModelIndex())
            self._context.set_selection(item_id=None)
        super().mousePressEvent(event)
