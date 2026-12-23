"""Tree view displaying scene component hierarchy with dual-column visibility toggles and selection sync."""

from PySide6.QtCore import QItemSelection, QModelIndex, QPoint, Qt
from PySide6.QtGui import QContextMenuEvent, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QMenu,
    QTreeView,
    QWidget,
)

from pacdesigner.commands.drawing_commands import AddDrawingCommand, DeleteDrawingCommand
from pacdesigner.commands.hotspot_commands import AddHotspotCommand, RemoveHotspotCommand
from pacdesigner.commands.layer_commands import AddLayerCommand, DeleteLayerCommand
from pacdesigner.commands.static_audio_commands import (
    AddStaticAudioEmitterCommand,
    DeleteStaticAudioEmitterCommand,
)
from pacdesigner.hierarchy.add_drawing_dialog import AddDrawingDialog
from pacdesigner.hierarchy.scene_tree_model import SceneTreeModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.audio.models import AudioBus, AudioEmitterModel
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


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
        # Avoid selecting purely organizational category containers (keep inspectable nodes selectable)
        if item_id in SceneTreeModel.NON_CHECKABLE_CATEGORIES and item_id not in ("entrances", "environment"):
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
        self._populate_context_menu(menu=menu, item_id=item_id)

        if not menu.isEmpty():
            self._exec_menu(menu=menu, pos=event.globalPos())

    def _populate_context_menu(self, *, menu: QMenu, item_id: str | None) -> None:
        """Populate context menu actions for the given hierarchy item ID."""
        if item_id == "audio":
            add_emitter_act = menu.addAction("Add Audio Emitter")
            add_emitter_act.triggered.connect(self._create_static_audio_emitter)
            return
        if item_id and item_id.startswith("audio_emitter:"):
            emitter_id = item_id.removeprefix("audio_emitter:")
            del_emitter_act = menu.addAction(f"Delete Audio Emitter '{emitter_id}'")
            del_emitter_act.triggered.connect(lambda: self._delete_static_audio_emitter(emitter_id=emitter_id))
            return
        if item_id == "walkboxes" or (item_id and item_id.startswith("walkbox:")):
            self._populate_walkbox_menu(menu=menu, item_id=item_id)
            return
        if item_id == "drawings":
            add_act = menu.addAction("Add Drawing...")
            add_act.triggered.connect(self._prompt_add_drawing)
        elif item_id == "layers":
            add_layer_act = menu.addAction("Add Layer")
            add_layer_act.triggered.connect(self._add_layer)
        elif item_id and item_id.startswith("layer:"):
            layer_id = item_id.removeprefix("layer:")
            del_layer_act = menu.addAction(f"Delete Layer '{layer_id}'")
            del_layer_act.triggered.connect(lambda: self._delete_layer(layer_id=layer_id))
        elif item_id == "scenery_hotspots":
            add_hs_act = menu.addAction("Create Hotspot")
            add_hs_act.triggered.connect(self._create_scenery_hotspot)
        elif item_id and item_id.startswith("hotspot:"):
            hs_id = item_id.removeprefix("hotspot:")
            del_hs_act = menu.addAction(f"Delete Hotspot '{hs_id}'")
            del_hs_act.triggered.connect(lambda: self._delete_hotspot(hotspot_id=hs_id))
        elif item_id == "cutscenes":
            add_cs_act = menu.addAction("Create Cutscene...")
            add_cs_act.triggered.connect(self._prompt_create_cutscene)
        elif item_id and item_id.startswith("cutscene:"):
            cid = item_id.removeprefix("cutscene:")
            ren_act = menu.addAction(f"Rename Cutscene '{cid}'...")
            ren_act.triggered.connect(lambda: self._prompt_rename_cutscene(cutscene_id=cid))
            dup_act = menu.addAction(f"Duplicate Cutscene '{cid}'")
            dup_act.triggered.connect(lambda: self.duplicate_cutscene(cutscene_id=cid))
            del_cs_act = menu.addAction(f"Delete Cutscene '{cid}'")
            del_cs_act.triggered.connect(lambda: self.delete_cutscene(cutscene_id=cid))
        elif item_id and self._context.get_drawing(drawing_id=item_id):
            del_act = menu.addAction(f"Delete Drawing '{item_id}'")
            del_act.triggered.connect(lambda: self._delete_drawing(drawing_id=item_id))

    def _populate_walkbox_menu(self, *, menu: QMenu, item_id: str) -> None:
        """Populate context menu actions for the Walkboxes group or individual walkbox nodes."""
        if item_id == "walkboxes":
            add_wb_act = menu.addAction("Add Walkbox")
            add_wb_act.triggered.connect(self._create_walkbox)
            return
        wb_id = item_id.removeprefix("walkbox:")
        del_wb_act = menu.addAction(f"Delete Walkbox '{wb_id}'")
        del_wb_act.setEnabled(len(self._context.scene.player.walkboxes) > 1)
        del_wb_act.triggered.connect(lambda: self._delete_walkbox(walkbox_id=wb_id))

    def _exec_menu(self, *, menu: QMenu, pos: QPoint) -> None:
        """Display popup context menu at global coordinate."""
        menu.exec(pos)

    def _prompt_create_cutscene(self) -> None:
        """Prompt user for a unique cutscene identifier and create it."""
        from PySide6.QtWidgets import QInputDialog

        text, ok = QInputDialog.getText(self, "Create Cutscene", "Cutscene ID:")
        if ok and text.strip():
            self.create_cutscene(cutscene_id=text.strip())

    def _prompt_rename_cutscene(self, *, cutscene_id: str) -> None:
        """Prompt user for a new cutscene identifier and rename it atomically."""
        from PySide6.QtWidgets import QInputDialog

        text, ok = QInputDialog.getText(self, "Rename Cutscene", "New Cutscene ID:", text=cutscene_id)
        if ok and text.strip() and text.strip() != cutscene_id:
            self.rename_cutscene(old_id=cutscene_id, new_id=text.strip())

    def create_cutscene(self, *, cutscene_id: str) -> None:
        """Create a new cutscene via QUndoCommand and select it in the hierarchy.

        Args:
            cutscene_id: Unique cutscene identifier.
        """
        from pacdesigner.commands.cutscene_commands import CreateCutsceneCommand

        self._context.push_command(command=CreateCutsceneCommand(context=self._context, cutscene_id=cutscene_id))
        self._context.set_selection(item_id=f"cutscene:{cutscene_id}")

    def rename_cutscene(self, *, old_id: str, new_id: str) -> None:
        """Rename a cutscene via atomic QUndoCommand updating references.

        Args:
            old_id: Existing cutscene identifier.
            new_id: New unique cutscene identifier.
        """
        from pacdesigner.commands.cutscene_commands import RenameCutsceneCommand

        self._context.push_command(command=RenameCutsceneCommand(context=self._context, old_id=old_id, new_id=new_id))
        self._context.set_selection(item_id=f"cutscene:{new_id}")

    def duplicate_cutscene(self, *, cutscene_id: str) -> str:
        """Duplicate an existing cutscene under a unique generated suffix via QUndoCommand.

        Args:
            cutscene_id: Existing cutscene identifier to duplicate.

        Returns:
            Newly created unique cutscene identifier.
        """
        from pacdesigner.commands.cutscene_commands import DuplicateCutsceneCommand

        idx = 1
        while f"{cutscene_id}_copy_{idx}" in self._context.scene.cutscenes:
            idx += 1
        new_id = f"{cutscene_id}_copy_{idx}"
        self._context.push_command(
            command=DuplicateCutsceneCommand(context=self._context, source_id=cutscene_id, new_id=new_id)
        )
        self._context.set_selection(item_id=f"cutscene:{new_id}")
        return new_id

    def delete_cutscene(self, *, cutscene_id: str) -> None:
        """Delete a cutscene via QUndoCommand and clear selection if active.

        Args:
            cutscene_id: Cutscene identifier to delete.
        """
        from pacdesigner.commands.cutscene_commands import DeleteCutsceneCommand

        self._context.push_command(command=DeleteCutsceneCommand(context=self._context, cutscene_id=cutscene_id))
        if self._context.selected_item_id == f"cutscene:{cutscene_id}":
            self._context.set_selection(item_id=None)

    def _create_scenery_hotspot(self) -> None:
        """Create new scenery hotspot centered in viewport and select it."""
        width, height = self._context.target_dimensions
        cx = width / 2.0
        cy = height / 2.0
        half_w = 60.0
        half_h = 40.0

        existing_ids = {hs.id for hs in self._context.scene.hotspots}
        idx = 1
        new_id = f"hotspot_{idx}"
        while new_id in existing_ids:
            idx += 1
            new_id = f"hotspot_{idx}"

        polygon = PixelPolygon(
            vertices=[
                PixelPoint(x=round(cx - half_w), y=round(cy - half_h)),
                PixelPoint(x=round(cx + half_w), y=round(cy - half_h)),
                PixelPoint(x=round(cx + half_w), y=round(cy + half_h)),
                PixelPoint(x=round(cx - half_w), y=round(cy + half_h)),
            ]
        )
        walk_to = PixelPoint(x=round(cx), y=round(cy - half_h - 20.0))
        new_hotspot = HotspotModel(
            id=new_id,
            name=f"Hotspot {idx}",
            polygon=polygon,
            walk_to=walk_to,
            actions={},
        )
        cmd = AddHotspotCommand(context=self._context, hotspot=new_hotspot)
        self._context.push_command(command=cmd)
        self._context.set_selection(item_id=f"hotspot:{new_id}")

    def _delete_hotspot(self, *, hotspot_id: str) -> None:
        """Delete scenery hotspot via undo stack."""
        cmd = RemoveHotspotCommand(context=self._context, hotspot_id=hotspot_id)
        self._context.push_command(command=cmd)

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

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle Del key to delete selected parallax layer or static audio emitter."""
        if event.key() == Qt.Key.Key_Delete:
            selected_id = self._context.selected_item_id
            if selected_id and selected_id.startswith("layer:"):
                self._delete_layer(layer_id=selected_id.removeprefix("layer:"))
                event.accept()
                return
            if selected_id and selected_id.startswith("audio_emitter:"):
                self._delete_static_audio_emitter(emitter_id=selected_id.removeprefix("audio_emitter:"))
                event.accept()
                return
            if selected_id and selected_id.startswith("walkbox:"):
                if len(self._context.scene.player.walkboxes) > 1:
                    self._delete_walkbox(walkbox_id=selected_id.removeprefix("walkbox:"))
                event.accept()
                return
        super().keyPressEvent(event)

    def _create_static_audio_emitter(self) -> None:
        """Create a new static positional audio emitter at viewport center and select it."""
        width, height = self._context.target_dimensions
        center = PixelPoint(x=round(width / 2.0), y=round(height / 2.0))
        new_id = self._context.generate_unique_audio_emitter_id()
        emitter = AudioEmitterModel(
            id=new_id,
            file="",
            bus=AudioBus.AMBIENCE,
            position=center,
            min_distance=100,
            max_distance=600,
        )
        cmd = AddStaticAudioEmitterCommand(context=self._context, emitter=emitter)
        self._context.push_command(command=cmd)
        self._context.set_selection(item_id=f"audio_emitter:{new_id}")

    def _delete_static_audio_emitter(self, *, emitter_id: str) -> None:
        """Delete a static positional audio emitter via undo stack."""
        cmd = DeleteStaticAudioEmitterCommand(context=self._context, emitter_id=emitter_id)
        self._context.push_command(command=cmd)

    def _create_walkbox(self) -> None:
        """Create a new viewport-centered 4-vertex walkbox via undo stack and select it."""
        from pacdesigner.commands.walkbox_commands import AddWalkboxCommand
        from pacframework.core.scene.models import WalkboxModel

        width, height = self._context.target_dimensions
        cx = width / 2.0
        cy = height / 2.0
        half_w = 100.0
        half_h = 50.0
        new_id = self._context.generate_unique_walkbox_id()
        polygon = PixelPolygon(
            vertices=[
                PixelPoint(x=round(cx - half_w), y=round(cy - half_h)),
                PixelPoint(x=round(cx + half_w), y=round(cy - half_h)),
                PixelPoint(x=round(cx + half_w), y=round(cy + half_h)),
                PixelPoint(x=round(cx - half_w), y=round(cy + half_h)),
            ]
        )
        wb = WalkboxModel(id=new_id, polygon=polygon, enabled_if=None)
        self._context.push_command(command=AddWalkboxCommand(context=self._context, walkbox=wb))

    def _delete_walkbox(self, *, walkbox_id: str) -> None:
        """Delete a walkbox via undo stack when more than one walkbox exists."""
        from pacdesigner.commands.walkbox_commands import DeleteWalkboxCommand

        if len(self._context.scene.player.walkboxes) <= 1:
            return
        self._context.push_command(command=DeleteWalkboxCommand(context=self._context, walkbox_id=walkbox_id))

    def _add_layer(self) -> None:
        """Create and append a default parallax layer via undo stack."""
        from pacframework.core.scene.models import SceneryLayerModel

        existing_ids = {layer.id for layer in self._context.scene.scenery.layers}
        idx = len(existing_ids) + 1
        while f"layer_{idx}" in existing_ids:
            idx += 1
        new_layer = SceneryLayerModel(id=f"layer_{idx}", image="", z_index=-10)
        cmd = AddLayerCommand(context=self._context, layer=new_layer)
        self._context.push_command(command=cmd)

    def _delete_layer(self, *, layer_id: str) -> None:
        """Delete parallax layer via undo stack."""
        cmd = DeleteLayerCommand(context=self._context, layer_id=layer_id)
        self._context.push_command(command=cmd)
