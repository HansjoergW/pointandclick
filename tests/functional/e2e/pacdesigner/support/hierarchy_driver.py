"""Scene Hierarchy tree driver mixin."""

from typing import TYPE_CHECKING, Literal

from PySide6.QtCore import Qt

if TYPE_CHECKING:
    from pacdesigner.app.main_window import MainWindow


class HierarchyDriverMixin:
    """Driver actions for SceneTreeView navigation, visibility toggles, and entity lifecycle."""

    _window: "MainWindow"

    def _pace(self, message: str | None = None) -> None: ...

    def toggle_hierarchy_visibility(
        self,
        *,
        item_id: str,
        column: Literal["game", "guide"] | int,
        checked: bool,
    ) -> None:
        """Toggle selective visibility checkbox in SceneTreeView for an item.

        Args:
            item_id: Scene item identifier.
            column: Column ('game', 'guide', or integer column index).
            checked: Desired checked state.
        """
        from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel

        col_idx = (
            SceneTreeModel.COL_GAME
            if column == "game"
            else SceneTreeModel.COL_GUIDE
            if column == "guide"
            else int(column)
        )
        model = self._window._tree_view._model
        idx = model.find_index_by_id(item_id=item_id, column=col_idx)
        assert idx.isValid(), f"Tree node with item_id='{item_id}' not found in SceneTreeModel."

        target_state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        model.setData(idx, target_state, Qt.ItemDataRole.CheckStateRole)
        self._pace(f"Toggled hierarchy item '{item_id}' column '{column}' to {checked}")
