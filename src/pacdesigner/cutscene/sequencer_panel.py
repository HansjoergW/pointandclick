"""Dockable Cutscene Sequencer widget for editing nested parallel/sequential ActionLists."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QStackedWidget,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.commands.cutscene_commands import UpdateCutsceneStepsCommand
from pacdesigner.cutscene.sequencer_model import (
    STEP_CATEGORIES,
    CutsceneSequencerModel,
    SequencerNode,
    create_default_step,
)
from pacdesigner.state.cutscene_mutator import CutsceneMutator, StepPath
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepParallel,
    CutsceneStepSequential,
)

_PATH_ROLE = int(Qt.ItemDataRole.UserRole) + 1


class CutsceneSequencerPanel(QWidget):
    """Dockable panel displaying an interactive nested ActionList tree and transport controls."""

    step_selected = Signal(object, object)  # payload: (cutscene_id: str | None, step_path: tuple[int, ...] | None)
    play_requested = Signal(str)
    pause_requested = Signal()
    stop_requested = Signal()
    step_forward_requested = Signal()
    reset_requested = Signal()

    def __init__(self, *, context: DocumentContext, parent: QWidget | None = None) -> None:
        """Initialize CutsceneSequencerPanel.

        Args:
            context: Active DocumentContext managing the scene and undo stack.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        self._current_cutscene_id: str | None = None
        self._active_preview_paths: set[StepPath] = set()
        self._item_by_path: dict[StepPath, QTreeWidgetItem] = {}

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(4, 4, 4, 4)

        self._stack = QStackedWidget(self)
        root_layout.addWidget(self._stack)

        self._empty_label = QLabel("Select a cutscene in the Hierarchy to edit its choreography.", self)
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setWordWrap(True)
        self._stack.addWidget(self._empty_label)

        self._editor_container = QWidget(self)
        editor_layout = QVBoxLayout(self._editor_container)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        self._build_toolbar(parent_layout=editor_layout)

        self._tree = QTreeWidget(self._editor_container)
        self._tree.setHeaderLabels(["Step", "Status"])
        self._tree.setColumnWidth(0, 320)
        self._tree.currentItemChanged.connect(self._on_tree_selection_changed)
        editor_layout.addWidget(self._tree)
        self._stack.addWidget(self._editor_container)

        self._context.selection_changed.connect(lambda item_id: self._on_context_selection_changed(item_id=item_id))
        self._context.cutscene_changed.connect(lambda cid: self._on_cutscene_changed(cutscene_id=cid))
        self._context.cutscene_step_selected.connect(
            lambda cid, path: self._on_context_step_selected(cutscene_id=cid, step_path=path)
        )
        self._context.scene_loaded.connect(self._on_scene_loaded)
        self._stack.setCurrentWidget(self._empty_label)

    def _build_toolbar(self, *, parent_layout: QVBoxLayout) -> None:
        """Construct step editing and playback transport toolbars."""
        bar = QHBoxLayout()
        self._header_label = QLabel("<b>Cutscene</b>", self._editor_container)
        bar.addWidget(self._header_label)

        self._add_btn = QToolButton(self._editor_container)
        self._add_btn.setText("+ Add Step")
        self._add_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self._add_btn.setMenu(self._build_add_menu())
        bar.addWidget(self._add_btn)

        self._move_up_btn = QPushButton("Up", self._editor_container)
        self._move_up_btn.clicked.connect(lambda: self.move_selected_step(delta=-1))
        bar.addWidget(self._move_up_btn)

        self._move_down_btn = QPushButton("Down", self._editor_container)
        self._move_down_btn.clicked.connect(lambda: self.move_selected_step(delta=1))
        bar.addWidget(self._move_down_btn)

        self._indent_btn = QPushButton("Into Block", self._editor_container)
        self._indent_btn.clicked.connect(self.indent_selected_step)
        bar.addWidget(self._indent_btn)

        self._outdent_btn = QPushButton("Out of Block", self._editor_container)
        self._outdent_btn.clicked.connect(self.outdent_selected_step)
        bar.addWidget(self._outdent_btn)

        self._dup_btn = QPushButton("Duplicate", self._editor_container)
        self._dup_btn.clicked.connect(self.duplicate_selected_step)
        bar.addWidget(self._dup_btn)

        self._del_btn = QPushButton("Delete", self._editor_container)
        self._del_btn.clicked.connect(self.delete_selected_step)
        bar.addWidget(self._del_btn)

        bar.addStretch()

        self._play_btn = QPushButton("Play", self._editor_container)
        self._play_btn.clicked.connect(self._emit_play)
        bar.addWidget(self._play_btn)

        self._pause_btn = QPushButton("Pause", self._editor_container)
        self._pause_btn.clicked.connect(self.pause_requested.emit)
        bar.addWidget(self._pause_btn)

        self._stop_btn = QPushButton("Stop", self._editor_container)
        self._stop_btn.clicked.connect(self.stop_requested.emit)
        bar.addWidget(self._stop_btn)

        self._step_btn = QPushButton("Step", self._editor_container)
        self._step_btn.clicked.connect(self.step_forward_requested.emit)
        bar.addWidget(self._step_btn)

        self._reset_btn = QPushButton("Reset", self._editor_container)
        self._reset_btn.clicked.connect(self.reset_requested.emit)
        bar.addWidget(self._reset_btn)

        parent_layout.addLayout(bar)

    def _build_add_menu(self) -> QMenu:
        """Build categorized action picker menu for step insertion."""
        menu = QMenu(self._add_btn)
        for category, items in STEP_CATEGORIES.items():
            submenu = menu.addMenu(category)
            for action_key, display_name in items:
                act = submenu.addAction(display_name)
                act.triggered.connect(lambda _checked=False, key=action_key: self.insert_step_by_action(action=key))
        return menu

    @property
    def current_cutscene_id(self) -> str | None:
        """Return currently active cutscene identifier in the sequencer."""
        return self._current_cutscene_id

    def set_cutscene(self, *, cutscene_id: str | None) -> None:
        """Load a cutscene into the sequencer or show the empty state when None.

        Args:
            cutscene_id: Target cutscene identifier in SceneModel.cutscenes or None.
        """
        if cutscene_id is None or cutscene_id not in self._context.scene.cutscenes:
            self._current_cutscene_id = None
            self._tree.clear()
            self._stack.setCurrentWidget(self._empty_label)
            return

        self._current_cutscene_id = cutscene_id
        self._header_label.setText(f"<b>Cutscene: {cutscene_id}</b>")
        self._stack.setCurrentWidget(self._editor_container)
        self.refresh()

    def refresh(self) -> None:
        """Rebuild the sequencer tree from SceneModel.cutscenes while preserving selection."""
        cid = self._current_cutscene_id
        if cid is None or cid not in self._context.scene.cutscenes:
            self._tree.clear()
            self._stack.setCurrentWidget(self._empty_label)
            return

        selected_path = self.selected_step_path()
        self._tree.blockSignals(True)
        self._tree.clear()
        self._item_by_path.clear()
        nodes = CutsceneSequencerModel.build_nodes(
            scene=self._context.scene,
            steps=self._context.scene.cutscenes[cid],
        )
        self._populate_tree_items(parent_item=None, nodes=nodes)
        self._tree.expandAll()
        if selected_path is not None:
            self._select_item_by_path(path=selected_path)
        self._tree.blockSignals(False)

    def _populate_tree_items(
        self,
        *,
        parent_item: QTreeWidgetItem | None,
        nodes: list[SequencerNode],
    ) -> None:
        """Recursively populate QTreeWidgetItem rows from SequencerNode hierarchy."""
        for node in nodes:
            badge = ""
            tooltip = ""
            if node.issues:
                has_error = any(i.severity == "error" for i in node.issues)
                badge = "ERROR" if has_error else "WARN"
                tooltip = "\n".join(i.message for i in node.issues)

            item = QTreeWidgetItem([node.label, badge])
            item.setData(0, _PATH_ROLE, node.path)
            self._item_by_path[node.path] = item
            if tooltip:
                item.setToolTip(0, tooltip)
                item.setToolTip(1, tooltip)
            if node.path in self._active_preview_paths:
                highlight = QBrush(QColor(60, 110, 180, 90))
                item.setBackground(0, highlight)
                item.setBackground(1, highlight)

            if parent_item is None:
                self._tree.addTopLevelItem(item)
            else:
                parent_item.addChild(item)
            if node.children:
                self._populate_tree_items(parent_item=item, nodes=node.children)

    def selected_step_path(self) -> StepPath | None:
        """Return StepPath of the currently selected tree item, if any."""
        item = self._tree.currentItem()
        if item is None:
            return None
        raw = item.data(0, _PATH_ROLE)
        if isinstance(raw, tuple):
            return raw
        return None

    def select_step(self, *, path: StepPath | None) -> None:
        """Programmatically select a step path in the sequencer tree.

        Args:
            path: Target StepPath to select or None to clear selection.
        """
        if path is None:
            self._tree.clearSelection()
            return
        self._select_item_by_path(path=path)

    def _select_item_by_path(self, *, path: StepPath) -> None:
        """Locate and select the QTreeWidgetItem matching path."""
        match = self._item_by_path.get(path)
        if match is not None:
            self._tree.setCurrentItem(match)

    def set_active_preview_paths(self, *, paths: set[StepPath]) -> None:
        """Highlight active step paths during in-editor choreography preview.

        Args:
            paths: Set of StepPaths currently executing.
        """
        self._active_preview_paths = set(paths)
        self.refresh()

    def insert_step_by_action(self, *, action: str) -> None:
        """Insert a new default step inside the selected composite or after the selected step.

        Args:
            action: Canonical cutscene step action identifier.
        """
        cid = self._current_cutscene_id
        if cid is None or cid not in self._context.scene.cutscenes:
            return
        steps = self._context.scene.cutscenes[cid]
        sel_path = self.selected_step_path()
        parent_path: StepPath = ()
        insert_idx = len(steps)

        if sel_path is not None:
            selected_step = CutsceneMutator.get_step(steps=steps, path=sel_path)
            if isinstance(selected_step, (CutsceneStepParallel, CutsceneStepSequential)):
                parent_path = sel_path
                insert_idx = len(selected_step.steps)
            else:
                parent_path = sel_path[:-1]
                insert_idx = sel_path[-1] + 1

        new_step = create_default_step(action=action)
        updated = CutsceneMutator.insert_step(
            steps=steps,
            parent_path=parent_path,
            index=insert_idx,
            step=new_step,
        )
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=cid,
            new_steps=updated,
            text=f"Add Cutscene Step '{action}'",
        )
        self._context.push_command(command=cmd)

    def move_selected_step(self, *, delta: int) -> None:
        """Reorder the selected step up (delta=-1) or down (delta=+1) within its container.

        Args:
            delta: Relative index offset (-1 or +1).
        """
        cid = self._current_cutscene_id
        sel_path = self.selected_step_path()
        if cid is None or sel_path is None or cid not in self._context.scene.cutscenes:
            return
        parent_path = sel_path[:-1]
        target_index = sel_path[-1] + (delta if delta < 0 else delta + 1)
        updated = CutsceneMutator.move_step(
            steps=self._context.scene.cutscenes[cid],
            source_path=sel_path,
            target_parent_path=parent_path,
            target_index=max(0, target_index),
        )
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=cid,
            new_steps=updated,
            text="Reorder Cutscene Step",
        )
        self._context.push_command(command=cmd)

    def indent_selected_step(self) -> None:
        """Move the selected step inside the immediately preceding composite block."""
        cid = self._current_cutscene_id
        sel_path = self.selected_step_path()
        if cid is None or sel_path is None or sel_path[-1] == 0 or cid not in self._context.scene.cutscenes:
            return
        steps = self._context.scene.cutscenes[cid]
        prev_path = (*sel_path[:-1], sel_path[-1] - 1)
        prev_step = CutsceneMutator.get_step(steps=steps, path=prev_path)
        if not isinstance(prev_step, (CutsceneStepParallel, CutsceneStepSequential)):
            return
        updated = CutsceneMutator.move_step(
            steps=steps,
            source_path=sel_path,
            target_parent_path=prev_path,
            target_index=len(prev_step.steps),
        )
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=cid,
            new_steps=updated,
            text="Move Step Into Composite Block",
        )
        self._context.push_command(command=cmd)

    def outdent_selected_step(self) -> None:
        """Move a nested step out of its composite block into the parent container."""
        cid = self._current_cutscene_id
        sel_path = self.selected_step_path()
        if cid is None or sel_path is None or len(sel_path) < 2 or cid not in self._context.scene.cutscenes:
            return
        parent_block_path = sel_path[:-1]
        grandparent_path = parent_block_path[:-1]
        target_index = parent_block_path[-1] + 1
        updated = CutsceneMutator.move_step(
            steps=self._context.scene.cutscenes[cid],
            source_path=sel_path,
            target_parent_path=grandparent_path,
            target_index=target_index,
        )
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=cid,
            new_steps=updated,
            text="Move Step Out of Composite Block",
        )
        self._context.push_command(command=cmd)

    def duplicate_selected_step(self) -> None:
        """Duplicate the currently selected cutscene step via QUndoCommand."""
        cid = self._current_cutscene_id
        sel_path = self.selected_step_path()
        if cid is None or sel_path is None or cid not in self._context.scene.cutscenes:
            return
        updated = CutsceneMutator.duplicate_step(steps=self._context.scene.cutscenes[cid], path=sel_path)
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=cid,
            new_steps=updated,
            text="Duplicate Cutscene Step",
        )
        self._context.push_command(command=cmd)

    def delete_selected_step(self) -> None:
        """Delete the currently selected cutscene step via QUndoCommand."""
        cid = self._current_cutscene_id
        sel_path = self.selected_step_path()
        if cid is None or sel_path is None or cid not in self._context.scene.cutscenes:
            return
        updated = CutsceneMutator.remove_step(steps=self._context.scene.cutscenes[cid], path=sel_path)
        cmd = UpdateCutsceneStepsCommand(
            context=self._context,
            cutscene_id=cid,
            new_steps=updated,
            text="Delete Cutscene Step",
        )
        self._context.push_command(command=cmd)

    def _emit_play(self) -> None:
        """Emit play_requested for the active cutscene."""
        if self._current_cutscene_id is not None:
            self.play_requested.emit(self._current_cutscene_id)

    def _on_tree_selection_changed(self, current: QTreeWidgetItem | None, _previous: QTreeWidgetItem | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Emit step_selected and update DocumentContext when sequencer selection changes."""
        path = current.data(0, _PATH_ROLE) if current is not None else None
        step_path = path if isinstance(path, tuple) else None
        self._context.set_cutscene_step_selection(cutscene_id=self._current_cutscene_id, step_path=step_path)
        self.step_selected.emit(self._current_cutscene_id, step_path)

    def _on_context_selection_changed(self, *, item_id: object) -> None:
        """Switch active cutscene when a cutscene:<id> item is selected in Hierarchy."""
        if isinstance(item_id, str) and item_id.startswith("cutscene:"):
            self.set_cutscene(cutscene_id=item_id.removeprefix("cutscene:"))

    def _on_cutscene_changed(self, *, cutscene_id: str) -> None:
        """Refresh sequencer tree when the displayed cutscene changes."""
        if self._current_cutscene_id == cutscene_id:
            self.refresh()

    def _on_context_step_selected(self, *, cutscene_id: object, step_path: object) -> None:
        """Synchronize tree selection when a step is picked from canvas handles."""
        if not isinstance(cutscene_id, str) or cutscene_id != self._current_cutscene_id:
            return
        target_path = step_path if isinstance(step_path, tuple) else None
        if self.selected_step_path() == target_path:
            return
        self._tree.blockSignals(True)
        self.select_step(path=target_path)
        self._tree.blockSignals(False)

    def _on_scene_loaded(self) -> None:
        """Reset sequencer to empty state when a new scene is loaded."""
        self.set_cutscene(cutscene_id=None)
