"""Dialog allowing authors to configure preview launch parameters and simulation state."""

from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.state.document_context import DocumentContext


class RunConfigurationDialog(QDialog):
    """Modal dialog to inspect and edit preview launch parameters."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        initial_config: PreviewConfigModel | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize dialog.

        Args:
            context: DocumentContext holding active scene and project root.
            initial_config: Optional pre-existing configuration to restore.
            parent: Optional Qt parent widget.
        """
        super().__init__(parent)
        self._context = context
        self._initial_config = initial_config
        self.setWindowTitle("Run Preview Configuration")
        self.resize(550, 600)

        main_layout = QVBoxLayout(self)
        self._setup_location_section(layout=main_layout)
        self._setup_inventory_section(layout=main_layout)
        self._setup_narrative_section(layout=main_layout)
        self._setup_options_section(layout=main_layout)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)

    def _setup_location_section(self, *, layout: QVBoxLayout) -> None:
        location_group = QGroupBox("Player Spawn Point", self)
        loc_form = QFormLayout(location_group)

        self._entrance_combo = QComboBox(self)
        self._entrance_combo.addItem("(Default / Start Position)", None)
        entrances = self._context.scene.player.entrances or {}
        for ent_id, entrance in entrances.items():
            pos = entrance.position
            self._entrance_combo.addItem(f"Entrance: {ent_id} [{pos.x}, {pos.y}]", ent_id)

        if self._initial_config and self._initial_config.entrance_id:
            idx = self._entrance_combo.findData(self._initial_config.entrance_id)
            if idx >= 0:
                self._entrance_combo.setCurrentIndex(idx)

        self._facing_combo = QComboBox(self)
        self._facing_combo.addItems(["down", "up", "left", "right"])
        if self._initial_config:
            facing_idx = self._facing_combo.findText(self._initial_config.player_facing)
            if facing_idx >= 0:
                self._facing_combo.setCurrentIndex(facing_idx)

        loc_form.addRow("Entrance:", self._entrance_combo)
        loc_form.addRow("Facing:", self._facing_combo)
        layout.addWidget(location_group)

    def _setup_inventory_section(self, *, layout: QVBoxLayout) -> None:
        inventory_group = QGroupBox("Initial Inventory", self)
        inv_layout = QVBoxLayout(inventory_group)
        self._item_list = QListWidget(self)
        self._populate_items()
        inv_layout.addWidget(self._item_list)
        layout.addWidget(inventory_group)

    def _setup_narrative_section(self, *, layout: QVBoxLayout) -> None:
        vars_group = QGroupBox("Narrative State Flags (Ink)", self)
        vars_layout = QVBoxLayout(vars_group)
        self._vars_table = QTableWidget(0, 2, self)
        self._vars_table.setHorizontalHeaderLabels(["Variable Name", "Value"])
        header = self._vars_table.horizontalHeader()
        if header is not None:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        vars_layout.addWidget(self._vars_table)

        btn_row = QHBoxLayout()
        add_btn = QPushButton("Add Variable", self)
        add_btn.clicked.connect(self._add_variable_row)
        remove_btn = QPushButton("Remove Selected", self)
        remove_btn.clicked.connect(self._remove_variable_row)
        btn_row.addWidget(add_btn)
        btn_row.addWidget(remove_btn)
        vars_layout.addLayout(btn_row)
        self._populate_variables()
        layout.addWidget(vars_group)

    def _setup_options_section(self, *, layout: QVBoxLayout) -> None:
        options_group = QGroupBox("Preview Options", self)
        opt_layout = QVBoxLayout(options_group)
        self._isolate_check = QCheckBox("Isolate Scene (suppress room exits)", self)
        default_isolate = self._initial_config.isolate_scene if self._initial_config else True
        self._isolate_check.setChecked(default_isolate)
        self._disable_menu_check = QCheckBox("Disable in-game menu chrome", self)
        default_disable_menu = self._initial_config.disable_menu if self._initial_config else True
        self._disable_menu_check.setChecked(default_disable_menu)
        opt_layout.addWidget(self._isolate_check)
        opt_layout.addWidget(self._disable_menu_check)
        layout.addWidget(options_group)

    def _populate_items(self) -> None:
        """Scan project item database and fill item checklist."""
        from pacdesigner.preview.variable_extractor import discover_item_catalog

        catalog = discover_item_catalog(project_root=self._context.project_root)
        initial_inv = set(self._initial_config.inventory) if self._initial_config else set()
        for item_id, name in catalog.items():
            widget_item = QListWidgetItem(f"{name} ({item_id})", self._item_list)
            widget_item.setFlags(widget_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            state = Qt.CheckState.Checked if item_id in initial_inv else Qt.CheckState.Unchecked
            widget_item.setCheckState(state)
            widget_item.setData(Qt.ItemDataRole.UserRole, item_id)

    def _populate_variables(self) -> None:
        """Scan story files and scene hotspot actions to auto-populate variable table."""
        from pacdesigner.preview.variable_extractor import extract_story_variables

        story_file: Path | None = None
        if self._context.project_root:
            candidates = [
                self._context.project_root / "assets" / "story" / "main_story.json",
                self._context.project_root / "assets" / "story" / "main_story.ink",
                self._context.project_root / "demo_game" / "assets" / "story" / "main_story.json",
            ]
            for c in candidates:
                if c.exists():
                    story_file = c
                    break

        detected_vars = extract_story_variables(story_file=story_file, scene_model=self._context.scene)
        # Overlay variables from initial_config if available
        if self._initial_config and self._initial_config.narrative_variables:
            detected_vars.update(self._initial_config.narrative_variables)

        for var_name, default_val in detected_vars.items():
            row = self._vars_table.rowCount()
            self._vars_table.insertRow(row)
            self._vars_table.setItem(row, 0, QTableWidgetItem(var_name))
            val_text = "true" if default_val is True else ("false" if default_val is False else str(default_val))
            self._vars_table.setItem(row, 1, QTableWidgetItem(val_text))

    def _add_variable_row(self) -> None:
        row = self._vars_table.rowCount()
        self._vars_table.insertRow(row)
        self._vars_table.setItem(row, 0, QTableWidgetItem("variable_name"))
        self._vars_table.setItem(row, 1, QTableWidgetItem("true"))

    def _remove_variable_row(self) -> None:
        row = self._vars_table.currentRow()
        if row >= 0:
            self._vars_table.removeRow(row)

    def get_preview_config(self) -> PreviewConfigModel:
        """Extract configured parameters into a PreviewConfigModel."""
        selected_entrance = self._entrance_combo.currentData()
        facing = self._facing_combo.currentText()

        # Resolve spawn position from entrance or scene player start_point
        spawn_pos: tuple[float, float] | None = None
        entrances = self._context.scene.player.entrances or {}
        if selected_entrance and str(selected_entrance) in entrances:
            ent = entrances[str(selected_entrance)]
            spawn_pos = (float(ent.position.x), float(ent.position.y))
        elif self._context.scene.player.start_point is not None:
            sp = self._context.scene.player.start_point
            spawn_pos = (float(sp.x), float(sp.y))

        # Collect inventory
        selected_items: list[str] = []
        for i in range(self._item_list.count()):
            item = self._item_list.item(i)
            if item is not None and item.checkState() == Qt.CheckState.Checked:
                item_id = item.data(Qt.ItemDataRole.UserRole)
                if item_id:
                    selected_items.append(str(item_id))

        # Collect narrative variables
        variables: dict[str, Any] = {}
        for r in range(self._vars_table.rowCount()):
            k_item = self._vars_table.item(r, 0)
            v_item = self._vars_table.item(r, 1)
            if k_item and v_item and k_item.text().strip():
                raw_v = v_item.text().strip()
                val: Any = raw_v
                if raw_v.lower() == "true":
                    val = True
                elif raw_v.lower() == "false":
                    val = False
                elif raw_v.isdigit():
                    val = int(raw_v)
                variables[k_item.text().strip()] = val

        return PreviewConfigModel(
            scene_id=self._context.scene.id,
            scene_file_path=str(self._context.file_path.resolve()) if self._context.file_path else None,
            entrance_id=str(selected_entrance) if selected_entrance else None,
            spawn_position=spawn_pos,
            player_facing=facing,
            inventory=selected_items,
            narrative_variables=variables,
            isolate_scene=self._isolate_check.isChecked(),
            disable_menu=self._disable_menu_check.isChecked(),
        )
