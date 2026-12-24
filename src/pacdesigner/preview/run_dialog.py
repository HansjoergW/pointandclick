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
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox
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
        self._catalog: dict[str, str] = {}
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
        self._entrance_combo.addItem("(Custom Coordinates)", "__custom__")

        self._custom_x_spin = InspectorSpinBox(parent=self)
        self._custom_x_spin.setRange(0, 10000)
        self._custom_y_spin = InspectorSpinBox(parent=self)
        self._custom_y_spin.setRange(0, 10000)
        if self._context.scene.player.start_point is not None:
            self._custom_x_spin.setValue(int(self._context.scene.player.start_point.x))
            self._custom_y_spin.setValue(int(self._context.scene.player.start_point.y))

        if self._initial_config and self._initial_config.entrance_id:
            idx = self._entrance_combo.findData(self._initial_config.entrance_id)
            if idx >= 0:
                self._entrance_combo.setCurrentIndex(idx)
        elif self._initial_config and self._initial_config.spawn_position is not None:
            idx = self._entrance_combo.findData("__custom__")
            if idx >= 0:
                self._entrance_combo.setCurrentIndex(idx)
            self._custom_x_spin.setValue(int(self._initial_config.spawn_position[0]))
            self._custom_y_spin.setValue(int(self._initial_config.spawn_position[1]))

        self._entrance_combo.currentIndexChanged.connect(lambda _idx: self._sync_custom_coords_enabled())
        self._sync_custom_coords_enabled()

        coords_row = QHBoxLayout()
        coords_row.addWidget(QLabel("X:", self))
        coords_row.addWidget(self._custom_x_spin)
        coords_row.addWidget(QLabel("Y:", self))
        coords_row.addWidget(self._custom_y_spin)

        self._facing_combo = QComboBox(self)
        self._facing_combo.addItems(["down", "up", "left", "right"])
        if self._initial_config:
            facing_idx = self._facing_combo.findText(self._initial_config.player_facing)
            if facing_idx >= 0:
                self._facing_combo.setCurrentIndex(facing_idx)

        loc_form.addRow("Entrance:", self._entrance_combo)
        loc_form.addRow("Custom Coords:", coords_row)
        loc_form.addRow("Facing:", self._facing_combo)
        layout.addWidget(location_group)

    def _sync_custom_coords_enabled(self) -> None:
        """Enable custom X/Y coordinate spinboxes only when Custom Coordinates is selected."""
        is_custom = self._entrance_combo.currentData() == "__custom__"
        self._custom_x_spin.setEnabled(is_custom)
        self._custom_y_spin.setEnabled(is_custom)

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

        cutscene_row = QHBoxLayout()
        cutscene_row.addWidget(QLabel("Trigger Cutscene:", options_group))
        self._cutscene_combo = QComboBox(options_group)
        self._cutscene_combo.addItem("(Scene Default)", None)
        for cid in sorted(self._context.scene.cutscenes.keys()):
            self._cutscene_combo.addItem(cid, cid)
        if self._initial_config and self._initial_config.initial_cutscene_override:
            idx = self._cutscene_combo.findData(self._initial_config.initial_cutscene_override)
            if idx >= 0:
                self._cutscene_combo.setCurrentIndex(idx)
        cutscene_row.addWidget(self._cutscene_combo)
        opt_layout.addLayout(cutscene_row)

        layout.addWidget(options_group)

    def _get_story_file(self) -> Path | None:
        """Find the main story file in project."""
        if not self._context.project_root:
            return None
        candidates = [
            self._context.project_root / "assets" / "story" / "main_story.json",
            self._context.project_root / "assets" / "story" / "main_story.ink",
            self._context.project_root / "demo_game" / "assets" / "story" / "main_story.json",
            self._context.project_root / "demo_game" / "assets" / "story" / "main_story.ink",
        ]
        return next((c for c in candidates if c.exists()), None)

    def _populate_items(self) -> None:
        """Scan project item database and fill item checklist."""
        from pacdesigner.preview.variable_extractor import discover_item_catalog, extract_story_variables
        from pacframework.core.inventory.naming import item_id_to_var_name

        self._catalog = discover_item_catalog(project_root=self._context.project_root)
        story_file = self._get_story_file()
        story_vars = extract_story_variables(story_file=story_file, scene_model=self._context.scene)

        for item_id, name in self._catalog.items():
            widget_item = QListWidgetItem(f"{name} ({item_id})", self._item_list)
            widget_item.setFlags(widget_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)

            # Determine initial checked state: from initial_config or story variable default
            if self._initial_config and self._initial_config.inventory:
                is_checked = item_id in self._initial_config.inventory
            else:
                var_name = item_id_to_var_name(item_id=item_id)
                is_checked = bool(story_vars.get(var_name, False))

            state = Qt.CheckState.Checked if is_checked else Qt.CheckState.Unchecked
            widget_item.setCheckState(state)
            widget_item.setData(Qt.ItemDataRole.UserRole, item_id)

    def _populate_variables(self) -> None:
        """Scan story files and scene hotspot actions to auto-populate variable table."""
        from pacdesigner.preview.variable_extractor import extract_story_variables
        from pacframework.core.inventory.naming import item_id_to_var_name

        story_file = self._get_story_file()
        detected_vars = extract_story_variables(story_file=story_file, scene_model=self._context.scene)
        if self._initial_config and self._initial_config.narrative_variables:
            detected_vars.update(self._initial_config.narrative_variables)

        # Exclude variables that canonically belong to inventory items (DR-006)
        item_var_names = {item_id_to_var_name(item_id=i_id) for i_id in self._catalog}

        for var_name, default_val in detected_vars.items():
            if var_name in item_var_names:
                continue

            row = self._vars_table.rowCount()
            self._vars_table.insertRow(row)
            self._vars_table.setItem(row, 0, QTableWidgetItem(var_name))

            if isinstance(default_val, bool):
                cb = QCheckBox()
                cb.setChecked(default_val)
                self._vars_table.setCellWidget(row, 1, cb)
            else:
                self._vars_table.setItem(row, 1, QTableWidgetItem(str(default_val)))

    def _add_variable_row(self) -> None:
        row = self._vars_table.rowCount()
        self._vars_table.insertRow(row)
        self._vars_table.setItem(row, 0, QTableWidgetItem("variable_name"))
        cb = QCheckBox()
        cb.setChecked(True)
        self._vars_table.setCellWidget(row, 1, cb)

    def _remove_variable_row(self) -> None:
        row = self._vars_table.currentRow()
        if row >= 0:
            self._vars_table.removeRow(row)

    def _collect_inventory_and_item_variables(self) -> tuple[list[str], dict[str, Any]]:
        """Collect selected inventory item IDs and their corresponding narrative variable flags."""
        from pacframework.core.inventory.naming import item_id_to_var_name

        selected_items: list[str] = []
        variables: dict[str, Any] = {}

        for i in range(self._item_list.count()):
            item = self._item_list.item(i)
            if item is None:
                continue
            item_id = str(item.data(Qt.ItemDataRole.UserRole))
            if not item_id:
                continue
            is_checked = item.checkState() == Qt.CheckState.Checked
            if is_checked:
                selected_items.append(item_id)
            var_name = item_id_to_var_name(item_id=item_id)
            variables[var_name] = is_checked

        return selected_items, variables

    def _collect_table_variables(self) -> dict[str, Any]:
        """Collect custom narrative variables edited in the table widget."""
        variables: dict[str, Any] = {}
        for r in range(self._vars_table.rowCount()):
            k_item = self._vars_table.item(r, 0)
            if not k_item or not k_item.text().strip():
                continue
            k_name = k_item.text().strip()

            cell_widget = self._vars_table.cellWidget(r, 1)
            if isinstance(cell_widget, QCheckBox):
                variables[k_name] = cell_widget.isChecked()
            else:
                v_item = self._vars_table.item(r, 1)
                if v_item:
                    raw_v = v_item.text().strip()
                    val: Any = raw_v
                    if raw_v.lower() == "true":
                        val = True
                    elif raw_v.lower() == "false":
                        val = False
                    elif raw_v.isdigit():
                        val = int(raw_v)
                    variables[k_name] = val
        return variables

    def _resolve_spawn_position(self, *, selected_entrance: Any) -> tuple[float, float] | None:
        """Resolve spawn position from custom coordinates, selected entrance, or scene start_point."""
        if selected_entrance == "__custom__":
            return (float(self._custom_x_spin.value()), float(self._custom_y_spin.value()))
        entrances = self._context.scene.player.entrances or {}
        if selected_entrance and str(selected_entrance) in entrances:
            ent = entrances[str(selected_entrance)]
            return (float(ent.position.x), float(ent.position.y))
        if self._context.scene.player.start_point is not None:
            sp = self._context.scene.player.start_point
            return (float(sp.x), float(sp.y))
        return None

    def get_preview_config(self) -> PreviewConfigModel:
        """Extract configured parameters into a PreviewConfigModel."""
        selected_entrance = self._entrance_combo.currentData()
        facing = self._facing_combo.currentText()
        spawn_pos = self._resolve_spawn_position(selected_entrance=selected_entrance)

        selected_items, item_vars = self._collect_inventory_and_item_variables()
        table_vars = self._collect_table_variables()
        narrative_variables = {**item_vars, **table_vars}

        selected_cutscene = self._cutscene_combo.currentData()
        resolved_entrance = None if selected_entrance in (None, "__custom__") else str(selected_entrance)
        return PreviewConfigModel(
            scene_id=self._context.scene.id,
            scene_file_path=str(self._context.file_path.resolve()) if self._context.file_path else None,
            entrance_id=resolved_entrance,
            spawn_position=spawn_pos,
            player_facing=facing,
            inventory=selected_items,
            narrative_variables=narrative_variables,
            isolate_scene=self._isolate_check.isChecked(),
            disable_menu=self._disable_menu_check.isChecked(),
            initial_cutscene_override=str(selected_cutscene) if selected_cutscene else None,
        )
