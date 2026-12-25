"""Lightweight modal dialog for initializing a brand-new Scene Bundle in pacdesigner."""

from __future__ import annotations

import re
from collections.abc import Sequence
from collections.abc import Set as AbstractSet

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.json.loader import ZONE_NAME_PATTERN

SCENE_ID_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9_-]+$")


class NewSceneDialog(QDialog):
    """Modal dialog prompting for a unique Scene ID, optional Zone, and optional background image."""

    def __init__(
        self,
        *,
        existing_scene_ids: AbstractSet[str],
        existing_file_stems: AbstractSet[str],
        context: DocumentContext,
        existing_zones: Sequence[str] = (),
        parent: QWidget | None = None,
    ) -> None:
        """Initialize NewSceneDialog.

        Args:
            existing_scene_ids: Set of scene IDs already used in the active project across all Zones.
            existing_file_stems: Set of scene bundle names already present in the project.
            context: Active DocumentContext providing project root resolution.
            existing_zones: Optional sequence of existing Zone directory names under `assets/scenes/`.
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self._existing_scene_ids: frozenset[str] = frozenset(existing_scene_ids)
        self._existing_file_stems: frozenset[str] = frozenset(existing_file_stems)
        self._existing_zones: tuple[str, ...] = tuple(sorted({z.strip() for z in existing_zones if z.strip()}))
        self._context: DocumentContext = context
        self._background_image: str | None = None

        self.setWindowTitle("New Scene")
        self.setMinimumWidth(420)
        self._build_ui()
        self._validate_inputs()

    def _build_ui(self) -> None:
        """Construct dialog layout, Scene ID input, optional Zone combobox, background picker, and buttons."""
        root_layout = QVBoxLayout(self)
        form = QFormLayout()

        self._scene_id_edit = QLineEdit(self)
        self._scene_id_edit.setPlaceholderText("e.g. room_tavern")
        self._scene_id_edit.textChanged.connect(lambda _: self._validate_inputs())
        form.addRow("Scene ID:", self._scene_id_edit)

        self._zone_combo = QComboBox(self)
        self._zone_combo.setEditable(True)
        self._zone_combo.addItem("")
        for zone_name in self._existing_zones:
            self._zone_combo.addItem(zone_name)
        zone_line_edit = self._zone_combo.lineEdit()
        if zone_line_edit is not None:
            zone_line_edit.setPlaceholderText("(Optional, e.g. town)")
        self._zone_combo.currentTextChanged.connect(lambda _: self._validate_inputs())
        form.addRow("Zone:", self._zone_combo)

        self._validation_label = QLabel("", self)
        self._validation_label.setStyleSheet("color: #c62828; font-size: 11px;")
        form.addRow("", self._validation_label)

        bg_row = QWidget(self)
        bg_layout = QHBoxLayout(bg_row)
        bg_layout.setContentsMargins(0, 0, 0, 0)
        self._bg_edit = QLineEdit(bg_row)
        self._bg_edit.setReadOnly(True)
        self._bg_edit.setPlaceholderText("(Optional)")
        self._browse_bg_btn = QPushButton("Browse...", bg_row)
        self._browse_bg_btn.clicked.connect(self._on_browse_background)
        self._clear_bg_btn = QPushButton("Clear", bg_row)
        self._clear_bg_btn.setEnabled(False)
        self._clear_bg_btn.clicked.connect(self._on_clear_background)
        bg_layout.addWidget(self._bg_edit, 1)
        bg_layout.addWidget(self._browse_bg_btn)
        bg_layout.addWidget(self._clear_bg_btn)
        form.addRow("Background:", bg_row)

        root_layout.addLayout(form)

        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self._button_box.accepted.connect(self.accept)
        self._button_box.rejected.connect(self.reject)
        root_layout.addWidget(self._button_box)

    def _validate_inputs(self) -> None:
        """Validate Scene ID and optional Zone format/uniqueness, toggling the OK button."""
        candidate = self._scene_id_edit.text().strip()
        zone_candidate = self._zone_combo.currentText().strip()
        ok_btn = self._button_box.button(QDialogButtonBox.StandardButton.Ok)
        error = ""
        if not candidate:
            error = "Scene ID is required."
        elif not SCENE_ID_PATTERN.match(candidate):
            error = "Use only letters, digits, underscores, or hyphens (A-Z, a-z, 0-9, _, -)."
        elif candidate in self._existing_scene_ids or candidate in self._existing_file_stems:
            error = f"A scene named '{candidate}' already exists in this project."
        elif zone_candidate and not ZONE_NAME_PATTERN.match(zone_candidate):
            error = "Zone must use only letters, digits, underscores, or hyphens (A-Z, a-z, 0-9, _, -)."

        self._validation_label.setText(error)
        self._validation_label.setVisible(bool(error))
        if ok_btn is not None:
            ok_btn.setEnabled(not error)

    def _on_browse_background(self) -> None:
        """Open ScopedAssetPicker scoped to project scenes directory."""
        picker = ScopedAssetPicker(
            context=self._context,
            scope_dir="assets/scenes",
            current_asset=self._background_image,
            inherit_context_bundle=False,
            parent=self,
        )
        if picker.exec() == QDialog.DialogCode.Accepted:
            selected = picker.get_selected_asset()
            if selected:
                self._background_image = selected
                self._bg_edit.setText(self._background_image)
                self._clear_bg_btn.setEnabled(True)

    def _on_clear_background(self) -> None:
        """Clear the optional background selection."""
        self._background_image = None
        self._bg_edit.clear()
        self._clear_bg_btn.setEnabled(False)

    @property
    def scene_id(self) -> str:
        """Return the trimmed Scene ID entered by the user."""
        return self._scene_id_edit.text().strip()

    @property
    def zone(self) -> str | None:
        """Return the trimmed optional Zone name, or None when left blank."""
        raw = self._zone_combo.currentText().strip()
        return raw if raw else None

    @property
    def background_image(self) -> str | None:
        """Return the optional selected background image relative path."""
        return self._background_image
