"""Tree view displaying scene component hierarchy with dual-column visibility toggles and selection sync."""

from PySide6.QtCore import QItemSelection, QModelIndex, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QAbstractItemView, QHeaderView, QTreeView, QWidget

from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.state.document_context import DocumentContext


class SceneTreeView(QTreeView):
    """Tree view displaying scene component hierarchy with selection sync and visibility toggles."""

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
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setHeaderHidden(False)
        self.expandAll()

        # Configure columns: Label stretches, Game and Guide fixed/compact
        header = self.header()
        if header is not None:
            header.setSectionResizeMode(SceneTreeModel.COL_LABEL, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(SceneTreeModel.COL_GAME, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(SceneTreeModel.COL_GUIDE, QHeaderView.ResizeMode.ResizeToContents)

        # Connect model reset to keep tree expanded
        self._model.modelReset.connect(self.expandAll)

        # Context selection subscription
        self._context.selection_changed.connect(lambda item_id: self._sync_view_selection(item_id=item_id))
        self._sync_view_selection(item_id=self._context.selected_item_id)

    def _sync_view_selection(self, *, item_id: str | None) -> None:
        """Update tree view selection from document context."""
        if self._is_syncing:
            return
        self._is_syncing = True
        try:
            if item_id is None:
                self.clearSelection()
                self.setCurrentIndex(QModelIndex())
            else:
                idx = self._model.find_index_by_id(item_id=item_id)
                if idx.isValid():
                    self.setCurrentIndex(idx)
        finally:
            self._is_syncing = False

    def selectionChanged(
        self,
        selected: QItemSelection,
        deselected: QItemSelection,
    ) -> None:
        """Propagate tree selection change to DocumentContext."""
        super().selectionChanged(selected, deselected)
        if self._is_syncing:
            return

        indexes = selected.indexes()
        if not indexes:
            return

        idx = indexes[0]
        item_id: str | None = self._model.data(idx, Qt.ItemDataRole.UserRole)
        # Avoid selecting top-level category containers
        if item_id in SceneTreeModel.NON_CHECKABLE_CATEGORIES:
            return

        self._is_syncing = True
        try:
            self._context.set_selection(item_id=item_id)
        finally:
            self._is_syncing = False

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Clear selection when clicking on empty viewport area."""
        pos = event.position().toPoint()
        index = self.indexAt(pos)
        if not index.isValid():
            self._context.set_selection(item_id=None)
            self.clearSelection()
            self.setCurrentIndex(QModelIndex())
        super().mousePressEvent(event)
