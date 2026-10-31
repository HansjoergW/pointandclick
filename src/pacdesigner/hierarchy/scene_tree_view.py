"""Tree view displaying scene component hierarchy with dual-column visibility toggles and selection sync."""

from PySide6.QtCore import QItemSelection, QModelIndex, Qt
from PySide6.QtGui import QContextMenuEvent, QMouseEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QMenu,
    QTreeView,
    QWidget,
)

from pacdesigner.commands.drawing_commands import AddDrawingCommand, DeleteDrawingCommand
from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog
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

        # Configure columns: Label stretches, Game and Guide fixed minimal width
        header = self.header()
        if header is not None:
            header.setStretchLastSection(False)
            header.setSectionResizeMode(SceneTreeModel.COL_LABEL, QHeaderView.ResizeMode.Stretch)
            for col in (SceneTreeModel.COL_GAME, SceneTreeModel.COL_GUIDE):
                header.setSectionResizeMode(col, QHeaderView.ResizeMode.Fixed)
                header.resizeSection(col, 50)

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

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        """Handle right-click context menu on tree items."""
        pos = event.pos()
        index = self.indexAt(pos)
        if not index.isValid():
            return

        item_id: str | None = self._model.data(index, Qt.ItemDataRole.UserRole)
        menu = QMenu(self)

        if item_id == "drawings":
            add_act = menu.addAction("Add Drawing...")
            add_act.triggered.connect(self._prompt_add_drawing)
        elif item_id and self._context.get_drawing(drawing_id=item_id):
            del_act = menu.addAction(f"Delete Drawing '{item_id}'")
            del_act.triggered.connect(lambda: self._delete_drawing(drawing_id=item_id))

        if not menu.isEmpty():
            menu.exec(event.globalPos())

    def _prompt_add_drawing(self) -> None:
        """Open creation dialog for new drawing."""
        dlg = AddDrawingDialog(context=self._context, parent=self)
        if dlg.exec() == AddDrawingDialog.DialogCode.Accepted:
            created = dlg.get_created_drawing()
            if created:
                cmd = AddDrawingCommand(context=self._context, drawing=created)
                self._context.push_command(command=cmd)

    def _delete_drawing(self, *, drawing_id: str) -> None:
        """Delete drawing via undo stack."""
        cmd = DeleteDrawingCommand(context=self._context, drawing_id=drawing_id)
        self._context.push_command(command=cmd)
