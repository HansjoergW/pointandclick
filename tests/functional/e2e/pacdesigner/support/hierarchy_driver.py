"""Scene Hierarchy tree driver mixin."""

from typing import TYPE_CHECKING, Literal
from unittest.mock import patch

from PySide6.QtCore import QEvent, QItemSelectionModel, QModelIndex, QPoint, QPointF, Qt
from PySide6.QtGui import QContextMenuEvent, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QAbstractItemView, QApplication, QMenu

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
        """Toggle selective visibility checkbox in SceneTreeView for an item."""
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

    def select_tree_item(self, *, item_id: str) -> None:
        """Select a node in SceneTreeView via its Qt selection model."""
        tree = self._window.tree_view
        idx = tree._model.find_index_by_id(item_id=item_id, column=0)
        assert idx.isValid(), f"Tree node '{item_id}' not found."
        tree.expandAll()
        sel_model = tree.selectionModel()
        assert sel_model is not None, "SceneTreeView selectionModel is None."
        flags = QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Rows
        sel_model.setCurrentIndex(idx, flags)
        QApplication.processEvents()
        self._pace(f"Selected tree item '{item_id}' via Qt selection model")

    def add_walkbox_via_tree_context_menu(self) -> None:
        """Trigger the 'Add Walkbox' action from the Walkboxes group context menu."""
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self._window.tree_view)
        self._window.tree_view._populate_context_menu(menu=menu, item_id="walkboxes")
        add_action = next(act for act in menu.actions() if act.text() == "Add Walkbox")
        add_action.trigger()
        QApplication.processEvents()
        self._pace("Added Walkbox via Walkboxes context menu")

    def press_delete_on_tree(self) -> None:
        """Send a real Delete keystroke to the hierarchy tree view."""
        from PySide6.QtTest import QTest

        QTest.keyClick(self._window.tree_view, Qt.Key.Key_Delete)
        QApplication.processEvents()
        self._pace("Pressed Delete key on hierarchy tree")

    def click_empty_tree_space(self) -> None:
        """Simulate clicking empty space below tree rows in SceneTreeView."""
        tree = self._window.tree_view
        empty_pos = QPointF(float(tree.viewport().width() - 5), float(tree.viewport().height() - 5))
        event = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            empty_pos,
            tree.mapToGlobal(empty_pos.toPoint()).toPointF(),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        tree.mousePressEvent(event)
        self._pace("Clicked empty space in SceneTreeView")

    def get_tree_selection_mode(self) -> QAbstractItemView.SelectionMode:
        """Return SceneTreeView selectionMode."""
        return self._window.tree_view.selectionMode()

    def get_tree_child_labels(self, *, parent_item_id: str) -> list[str]:
        """Return display text labels of all direct children of parent_item_id."""
        model = self._window.tree_view._model
        parent_idx = model.find_index_by_id(item_id=parent_item_id, column=0)
        assert parent_idx.isValid(), f"Parent item '{parent_item_id}' not found."
        return [
            str(model.data(model.index(row, 0, parent_idx), Qt.ItemDataRole.DisplayRole))
            for row in range(model.rowCount(parent_idx))
        ]

    def get_tree_node_label(self, *, item_id: str) -> str:
        """Return display text of a tree node."""
        model = self._window.tree_view._model
        idx = model.find_index_by_id(item_id=item_id, column=0)
        assert idx.isValid(), f"Item '{item_id}' not found."
        return str(model.data(idx, Qt.ItemDataRole.DisplayRole))

    def has_tree_checkbox(self, *, item_id: str, column: Literal["game", "guide"]) -> bool:
        """Return True if the tree cell has ItemIsUserCheckable flag."""
        from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel

        model = self._window.tree_view._model
        col = SceneTreeModel.COL_GAME if column == "game" else SceneTreeModel.COL_GUIDE
        idx = model.find_index_by_id(item_id=item_id, column=col)
        assert idx.isValid(), f"Item '{item_id}' not found."
        return bool(model.flags(idx) & Qt.ItemFlag.ItemIsUserCheckable)

    def get_tree_checkbox_state(self, *, item_id: str, column: Literal["game", "guide"]) -> bool:
        """Return True if the tree checkbox is currently Checked."""
        from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel

        model = self._window.tree_view._model
        col = SceneTreeModel.COL_GAME if column == "game" else SceneTreeModel.COL_GUIDE
        idx = model.find_index_by_id(item_id=item_id, column=col)
        assert idx.isValid(), f"Item '{item_id}' not found."
        return model.data(idx, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked

    def get_tree_header_info(self) -> tuple[bool, int, int]:
        """Return (stretchLastSection, col_game_width, col_guide_width)."""
        from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel

        header = self._window.tree_view.header()
        return (
            header.stretchLastSection(),
            self._window.tree_view.columnWidth(SceneTreeModel.COL_GAME),
            self._window.tree_view.columnWidth(SceneTreeModel.COL_GUIDE),
        )

    def get_tree_item_foreground_is_dimmed(self, *, item_id: str) -> bool:
        """Return True if the tree node renders with a non-default dimmed ForegroundRole."""
        model = self._window.tree_view._model
        idx = model.find_index_by_id(item_id=item_id, column=0)
        assert idx.isValid(), f"Item '{item_id}' not found."
        return model.data(idx, Qt.ItemDataRole.ForegroundRole) is not None

    def _trigger_tree_context_menu_action(self, *, item_id: str, action_text_contains: str) -> None:
        """Open the real SceneTreeView QMenu for item_id and trigger the matching QAction."""
        tree = self._window.tree_view
        idx = tree._model.find_index_by_id(item_id=item_id, column=0)
        assert idx.isValid(), f"Item '{item_id}' not found in SceneTreeModel."
        tree.expandAll()
        rect = tree.visualRect(idx)
        triggered: list[str] = []

        def _invoke_matching_action(*, menu: object, pos: QPoint) -> None:
            del pos
            assert isinstance(menu, QMenu)
            for act in menu.actions():
                if action_text_contains in act.text():
                    triggered.append(act.text())
                    act.trigger()
                    return
            available = [act.text() for act in menu.actions()]
            raise AssertionError(
                f"Context menu action containing '{action_text_contains}' not found for '{item_id}'. "
                f"Available: {available}"
            )

        with (
            patch.object(tree, "indexAt", return_value=idx),
            patch.object(tree, "_exec_menu", side_effect=_invoke_matching_action),
        ):
            evt = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, rect.center(), tree.mapToGlobal(rect.center()))
            tree.contextMenuEvent(evt)
        assert triggered, f"Context menu did not open for item '{item_id}'."
        QApplication.processEvents()

    def create_hotspot_via_tree_context_menu(self) -> None:
        """Invoke the Scenery Hotspots context menu action to create a new hotspot."""
        self._trigger_tree_context_menu_action(item_id="scenery_hotspots", action_text_contains="Create Hotspot")
        self._pace("Created hotspot via SceneTreeView context menu")

    def add_drawing_via_tree_context_menu(
        self,
        *,
        drawing_id: str,
        image_path: str = "",
        drawing_type: Literal["static_img_object", "animated_sprite"] = "static_img_object",
        browse_select_contains: str | None = None,
    ) -> None:
        """Invoke AddDrawingDialog via tree context menu and drive its real widgets to accept."""
        from PySide6.QtWidgets import QListWidget, QPushButton

        from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
        from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog

        def _drive_dialog(dlg: AddDrawingDialog) -> int:
            dlg._id_edit.setText(drawing_id)
            type_idx = dlg._type_combo.findData(drawing_type)
            assert type_idx >= 0, f"Drawing type '{drawing_type}' not found in AddDrawingDialog."
            dlg._type_combo.setCurrentIndex(type_idx)
            if browse_select_contains is not None:
                needle = browse_select_contains

                def _drive_picker(picker: ScopedAssetPicker) -> int:
                    lst = picker.findChild(QListWidget)
                    assert lst is not None
                    for i in range(lst.count()):
                        if needle in lst.item(i).text():
                            lst.setCurrentRow(i)
                            break
                    picker.accept()
                    return int(ScopedAssetPicker.DialogCode.Accepted)

                browse_btn = next(btn for btn in dlg.findChildren(QPushButton) if "browse" in btn.text().lower())
                with patch.object(ScopedAssetPicker, "exec", new=_drive_picker):
                    browse_btn.click()
            else:
                dlg._asset_edit.setText(image_path)
            dlg._button_box.accepted.emit()
            return int(AddDrawingDialog.DialogCode.Accepted)

        with patch.object(AddDrawingDialog, "exec", new=_drive_dialog):
            self._trigger_tree_context_menu_action(item_id="drawings", action_text_contains="Add Drawing")
        self._pace(f"Added drawing '{drawing_id}' ({drawing_type}) via AddDrawingDialog")

    def delete_drawing_via_tree_context_menu(self, *, drawing_id: str) -> None:
        """Invoke Delete Drawing action from SceneTreeView."""
        self._trigger_tree_context_menu_action(
            item_id=drawing_id,
            action_text_contains=f"Delete Drawing '{drawing_id}'",
        )
        self._pace(f"Deleted drawing '{drawing_id}' via tree context menu")

    def add_layer_via_tree_context_menu(self) -> None:
        """Invoke Add Layer action from SceneTreeView."""
        self._trigger_tree_context_menu_action(item_id="layers", action_text_contains="Add Layer")
        self._pace("Added parallax layer via tree context menu")

    def delete_selected_layer_via_del_key(self) -> None:
        """Press Del key in SceneTreeView to delete the selected parallax layer."""
        event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
        self._window.tree_view.keyPressEvent(event)
        self._pace("Pressed Del key in SceneTreeView to delete selected layer")

    def add_static_audio_emitter_via_tree_context_menu(self) -> None:
        """Invoke Add Audio Emitter context menu action on Environment -> Audio."""
        self._trigger_tree_context_menu_action(item_id="audio", action_text_contains="Add Audio Emitter")
        self._pace("Added static audio emitter via Environment -> Audio context menu")

    def delete_static_audio_emitter_via_tree_context_menu(self, *, emitter_id: str) -> None:
        """Invoke Delete Audio Emitter context menu action on a static emitter node."""
        self._trigger_tree_context_menu_action(
            item_id=f"audio_emitter:{emitter_id}",
            action_text_contains=f"Delete Audio Emitter '{emitter_id}'",
        )
        self._pace(f"Deleted static audio emitter '{emitter_id}' via tree context menu")

    def delete_selected_tree_item_via_del_key(self) -> None:
        """Press Del key in SceneTreeView to delete the currently selected deletable item."""
        event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
        self._window.tree_view.keyPressEvent(event)
        self._pace("Pressed Del key in SceneTreeView")

    def get_tree_item_index_valid(self, *, item_id: str) -> bool:
        """Return True if item_id exists in SceneTreeModel."""
        idx: QModelIndex = self._window.tree_view._model.find_index_by_id(item_id=item_id, column=0)
        return idx.isValid()

    def get_tree_root_group_labels(self) -> list[str]:
        """Return display labels of the top-level taxonomy groups under the scene root node."""
        model = self._window.tree_view._model
        root_idx = model.index(0, 0)
        assert root_idx.isValid(), "Scene root node not found in SceneTreeModel."
        return [
            str(model.data(model.index(row, 0, root_idx), Qt.ItemDataRole.DisplayRole))
            for row in range(model.rowCount(root_idx))
        ]

    def get_tree_context_menu_actions(self, *, item_id: str) -> list[str]:
        """Open context menu logic for item_id (mocking popup exec) and return action labels."""
        tree = self._window.tree_view
        idx = tree._model.find_index_by_id(item_id=item_id, column=0)
        assert idx.isValid(), f"Item '{item_id}' not found."
        tree.expandAll()
        rect = tree.visualRect(idx)
        captured: list[str] = []

        def _capture_menu(*, menu: object, pos: QPoint) -> None:
            del pos
            from PySide6.QtWidgets import QMenu

            assert isinstance(menu, QMenu)
            captured.extend(act.text() for act in menu.actions())

        from PySide6.QtGui import QContextMenuEvent

        with (
            patch.object(tree, "indexAt", return_value=idx),
            patch.object(tree, "_exec_menu", side_effect=_capture_menu),
        ):
            evt = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, rect.center(), tree.mapToGlobal(rect.center()))
            tree.contextMenuEvent(evt)
        return captured
