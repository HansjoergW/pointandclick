"""4-column PySide6 dialog for assembling and exporting LPC character spritesheets."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.sprite_creator.asset_catalog import LpcAssetCatalog
from pacdesigner.sprite_creator.exporter import ExportResult, export_sprite, load_definition
from pacdesigner.sprite_creator.layer_model import BODY_TYPES, LPC_Z_ORDER_LAYERS, LpcLayerModel, MainLayerSpec
from pacdesigner.sprite_creator.preview_widget import LpcPreviewWidget

_NOT_SELECTED_LABEL = "<Not Selected>"


class LpcSpriteCreatorDialog(QDialog):
    """4-column LPC Sprite Creator dialog with Z-order stack, asset browser, and live preview."""

    sprite_exported = Signal(Path)

    def __init__(
        self,
        *,
        assets_dir: Path,
        default_dir: Path | None = None,
        definition_path: Path | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize the LPC Sprite Creator dialog."""
        super().__init__(parent=parent)
        self.setWindowTitle("LPC Sprite Creator")
        self.resize(1240, 700)

        self._assets_dir = assets_dir
        self._default_dir = default_dir or Path.cwd()
        self._catalog = LpcAssetCatalog(assets_dir=assets_dir)
        self._catalog.scan()
        self._model = LpcLayerModel()

        self._current_main: MainLayerSpec = LPC_Z_ORDER_LAYERS[4]  # body
        self._current_sub: str = self._current_main.sub_layers[0]

        self._char_id_edit = QLineEdit("player", self)
        self._anim_mode_combo = QComboBox(self)
        self._anim_mode_combo.addItems(["Standard Only (21 rows)", "Extended (All Animations)"])
        self._body_type_combo = QComboBox(self)
        self._body_type_combo.addItems(list(BODY_TYPES))

        self._main_list = QListWidget(self)
        self._sub_list = QListWidget(self)
        self._search_edit = QLineEdit(self)
        self._search_edit.setPlaceholderText("Filter assets...")
        self._asset_list = QListWidget(self)
        self._preview = LpcPreviewWidget(parent=self)

        self._build_ui()
        self._connect_signals()
        self._refresh_main_layers()

        if definition_path is not None and definition_path.is_file():
            self.load_from_file(path=definition_path)

    def _build_ui(self) -> None:
        """Assemble the top toolbar and 4-column splitter layout."""
        root = QVBoxLayout(self)
        root.addLayout(self._build_toolbar())

        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        splitter.addWidget(self._wrap_panel(title="1. Main Layers (Z-Order)", widget=self._main_list))
        splitter.addWidget(self._wrap_panel(title="2. Sub-Layers", widget=self._sub_list))
        splitter.addWidget(self._build_asset_panel())
        splitter.addWidget(self._wrap_panel(title="4. Live Preview", widget=self._preview))
        splitter.setSizes([220, 260, 380, 360])
        root.addWidget(splitter, stretch=1)

    def _build_toolbar(self) -> QHBoxLayout:
        """Create the top toolbar with Character ID, Anim Mode, Body Type, Load, and Export."""
        bar = QHBoxLayout()
        bar.addWidget(QLabel("Character ID:", self))
        bar.addWidget(self._char_id_edit)
        bar.addWidget(QLabel("Anim Mode:", self))
        bar.addWidget(self._anim_mode_combo)
        bar.addWidget(QLabel("Body:", self))
        bar.addWidget(self._body_type_combo)
        bar.addStretch(1)

        load_btn = QPushButton("Load Definition...", self)
        load_btn.clicked.connect(self._on_load_clicked)
        bar.addWidget(load_btn)

        export_btn = QPushButton("Export Sprite", self)
        export_btn.clicked.connect(self._on_export_clicked)
        bar.addWidget(export_btn)
        return bar

    def _build_asset_panel(self) -> QWidget:
        """Create Column 3 with the search filter and asset list."""
        panel = QWidget(self)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel("3. Assets", panel))
        layout.addWidget(self._search_edit)
        layout.addWidget(self._asset_list, stretch=1)
        return panel

    def _wrap_panel(self, *, title: str, widget: QWidget) -> QWidget:
        """Wrap a column widget with a header label."""
        panel = QWidget(self)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel(title, panel))
        layout.addWidget(widget, stretch=1)
        return panel

    def _connect_signals(self) -> None:
        """Connect UI signals to model and preview updates."""
        self._main_list.currentRowChanged.connect(lambda row: self._on_main_row_changed(row=row))
        self._sub_list.currentRowChanged.connect(lambda row: self._on_sub_row_changed(row=row))
        self._asset_list.currentItemChanged.connect(lambda cur, prev: self._on_asset_selected(current=cur))
        self._search_edit.textChanged.connect(lambda _text: self._refresh_assets())
        self._body_type_combo.currentTextChanged.connect(lambda _text: self._refresh_assets())
        self._anim_mode_combo.currentIndexChanged.connect(lambda idx: self._on_anim_mode_changed(index=idx))

    def _refresh_main_layers(self) -> None:
        """Populate Column 1 with all 23 Z-ordered main layers and active counts."""
        current_row = max(0, self._main_list.currentRow())
        self._main_list.blockSignals(True)
        self._main_list.clear()
        for spec in LPC_Z_ORDER_LAYERS:
            count = self._model.active_count(main_key=spec.key)
            text = f"{spec.label} ({count})" if count > 0 else spec.label
            self._main_list.addItem(text)
        self._main_list.setCurrentRow(min(current_row, len(LPC_Z_ORDER_LAYERS) - 1))
        self._main_list.blockSignals(False)
        self._on_main_row_changed(row=self._main_list.currentRow())

    def _on_main_row_changed(self, *, row: int) -> None:
        """Update Column 2 when a main layer is selected."""
        if row < 0 or row >= len(LPC_Z_ORDER_LAYERS):
            return
        self._current_main = LPC_Z_ORDER_LAYERS[row]
        self._sub_list.blockSignals(True)
        self._sub_list.clear()
        for sub in self._current_main.sub_layers:
            label = sub if sub else "(default)"
            sel = self._model.get_selection(main_key=self._current_main.key, sub_layer=sub)
            display = f"{label}: {sel.split('::')[-1]}" if sel else f"{label}: {_NOT_SELECTED_LABEL}"
            self._sub_list.addItem(display)
        self._sub_list.setCurrentRow(0)
        self._sub_list.blockSignals(False)
        self._on_sub_row_changed(row=0)

    def _on_sub_row_changed(self, *, row: int) -> None:
        """Update Column 3 when a sub-layer is selected."""
        if row < 0 or row >= len(self._current_main.sub_layers):
            return
        self._current_sub = self._current_main.sub_layers[row]
        self._refresh_assets()

    def _refresh_assets(self) -> None:
        """Populate Column 3 with <Not Selected> followed by filtered assets."""
        self._asset_list.blockSignals(True)
        self._asset_list.clear()
        self._asset_list.addItem(QListWidgetItem(_NOT_SELECTED_LABEL))

        entries = self._catalog.list_assets(
            main_folder=self._current_main.folder,
            sub_layer=self._current_sub,
            body_type=self._body_type_combo.currentText(),
            search_text=self._search_edit.text(),
            extended_only=(self._anim_mode_combo.currentIndex() == 1),
        )
        current_sel = self._model.get_selection(main_key=self._current_main.key, sub_layer=self._current_sub)
        selected_row = 0
        for idx, entry in enumerate(entries, start=1):
            self._asset_list.addItem(QListWidgetItem(entry.layer_path))
            if entry.layer_path == current_sel:
                selected_row = idx

        self._asset_list.setCurrentRow(selected_row)
        self._asset_list.blockSignals(False)

    def _on_asset_selected(self, *, current: QListWidgetItem | None) -> None:
        """Update the layer model and live preview when an asset is chosen."""
        if current is None:
            return
        text = current.text()
        value = None if text == _NOT_SELECTED_LABEL else text
        self._model.set_selection(main_key=self._current_main.key, sub_layer=self._current_sub, layer_path=value)

        main_row = self._main_list.currentRow()
        if 0 <= main_row < len(LPC_Z_ORDER_LAYERS):
            spec = LPC_Z_ORDER_LAYERS[main_row]
            count = self._model.active_count(main_key=spec.key)
            main_item = self._main_list.item(main_row)
            if main_item is not None:
                main_item.setText(f"{spec.label} ({count})" if count > 0 else spec.label)

        sub_row = self._sub_list.currentRow()
        sub_item = self._sub_list.item(sub_row)
        if sub_item is not None:
            label = self._current_sub if self._current_sub else "(default)"
            sub_item.setText(f"{label}: {value.split('::')[-1]}" if value else f"{label}: {_NOT_SELECTED_LABEL}")

        self._update_preview()

    def _on_anim_mode_changed(self, *, index: int) -> None:
        """Toggle extended animations in the preview widget and refresh filtered assets."""
        self._preview.set_include_extended(include_extended=(index == 1))
        self._refresh_assets()

    def _update_preview(self) -> None:
        """Resolve ordered layer PNG paths and update the live preview."""
        paths = [
            Path(self._assets_dir, *layer.split("::")).with_suffix(".png") for layer in self._model.ordered_layers()
        ]
        self._preview.set_layers(layer_files=paths)

    def _on_load_clicked(self) -> None:
        """Open a file dialog to load an existing *_definition.yaml."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load LPC Definition",
            str(self._default_dir),
            "YAML Files (*_definition.yaml *.yaml)",
        )
        if file_path:
            self.load_from_file(path=Path(file_path))

    def load_from_file(self, *, path: Path) -> None:
        """Restore character ID and layer selections from a *_definition.yaml file."""
        char_id, layers = load_definition(path=path)
        self._char_id_edit.setText(char_id)
        self._model.clear()
        for layer_path in layers:
            parts = layer_path.split("::")
            folder = parts[0]
            sub = parts[1] if len(parts) > 2 else ""
            for spec in LPC_Z_ORDER_LAYERS:
                if spec.folder == folder and sub in spec.sub_layers:
                    self._model.set_selection(main_key=spec.key, sub_layer=sub, layer_path=layer_path)
                    break
        self._refresh_main_layers()
        self._update_preview()

    def _format_export_summary(self, *, result: ExportResult) -> str:
        """Build the completion dialog message listing exported artifacts and credit warnings."""
        lines = [
            "Exported:",
            f"- {result.sheet_path}",
            f"- {result.definition_path}",
            f"- {result.manifest_path}",
        ]
        if result.credits_csv_path is not None:
            lines.append(f"- {result.credits_csv_path}")
        if result.credits_txt_path is not None:
            lines.append(f"- {result.credits_txt_path}")
        if result.credits_skipped_reason is not None:
            lines.append(f"\nWarning: {result.credits_skipped_reason}")
        elif result.unmatched_credit_layers:
            unmatched = ", ".join(result.unmatched_credit_layers)
            lines.append(f"\nWarning: Unmatched layers in CREDITS.csv: {unmatched}")
        return "\n".join(lines)

    def _on_export_clicked(self) -> None:
        """Open a directory chooser and export the spritesheet, YAML manifests, and credits."""
        target_dir = QFileDialog.getExistingDirectory(
            self,
            "Select Export Directory",
            str(self._default_dir),
        )
        if not target_dir:
            return
        char_id = self._char_id_edit.text().strip() or "character"
        include_extended = self._anim_mode_combo.currentIndex() == 1
        result = export_sprite(
            character_id=char_id,
            assets_dir=self._assets_dir,
            output_dir=Path(target_dir),
            layers=self._model.ordered_layers(),
            include_extended=include_extended,
        )
        self.sprite_exported.emit(result.manifest_path)
        QMessageBox.information(
            self,
            "Export Complete",
            self._format_export_summary(result=result),
        )
