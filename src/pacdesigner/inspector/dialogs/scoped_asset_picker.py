"""Scoped visual asset picker dialog for selecting project images with preview."""

import shutil
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QImageReader, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.dialogs.thumbnail_cache import ThumbnailCache
from pacdesigner.state.document_context import DocumentContext


class ScopedAssetPicker(QDialog):
    """Dialog browsing image assets scoped to a subfolder within the active project."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        scope_dir: str = "assets/backgrounds",
        current_asset: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize ScopedAssetPicker.

        Args:
            context: DocumentContext providing project root resolution.
            scope_dir: Relative asset directory scope (e.g. 'assets/backgrounds', 'assets/sprites').
            current_asset: Currently assigned asset path if any.
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setWindowTitle(f"Select Asset — {scope_dir}")
        self.resize(720, 480)

        self._context: DocumentContext = context
        self._scope_dir: str = scope_dir
        self._selected_relative_path: str | None = current_asset
        self._cache = ThumbnailCache(max_size=96)

        self._layout = QVBoxLayout(self)
        self._init_ui()
        self._populate_folder_options()
        self._populate_assets()

    @property
    def current_scope_dir(self) -> str:
        """Return the current relative scope directory."""
        return self._scope_dir

    def set_scope_dir(self, *, scope_dir: str) -> None:
        """Set the active scope directory and reload assets."""
        self._scope_dir = scope_dir
        self.setWindowTitle(f"Select Asset — {self._scope_dir}")
        self._populate_assets()
        idx = self._dir_combo.findText(scope_dir)
        if idx >= 0:
            self._dir_combo.blockSignals(True)
            self._dir_combo.setCurrentIndex(idx)
            self._dir_combo.blockSignals(False)

    def _init_ui(self) -> None:
        """Initialize UI layout and controls."""
        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("Folder:", self))
        self._dir_combo = QComboBox(self)
        self._dir_combo.currentTextChanged.connect(lambda txt: self._on_dir_changed(text=txt))
        top_layout.addWidget(self._dir_combo, stretch=1)
        self._layout.addLayout(top_layout)

        content_layout = QHBoxLayout()
        self._layout.addLayout(content_layout)

        # Left: Asset list
        left_layout = QVBoxLayout()
        self._asset_list = QListWidget(self)
        self._asset_list.setIconSize(QSize(64, 64))
        self._asset_list.currentItemChanged.connect(lambda current, _: self._on_asset_selected(current=current))
        left_layout.addWidget(self._asset_list)

        self._import_button = QPushButton("Import External Asset...", self)
        self._import_button.clicked.connect(self._on_import_clicked)
        left_layout.addWidget(self._import_button)

        content_layout.addLayout(left_layout, stretch=2)

        # Right: Detail preview pane
        preview_layout = QVBoxLayout()
        self._preview_image = QLabel(self)
        self._preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_image.setMinimumSize(220, 220)
        self._preview_image.setStyleSheet("border: 1px solid #444; background: #1e1e1e;")
        preview_layout.addWidget(self._preview_image)

        self._info_label = QLabel("No asset selected", self)
        self._info_label.setWordWrap(True)
        preview_layout.addWidget(self._info_label)
        preview_layout.addStretch()

        content_layout.addLayout(preview_layout, stretch=1)

        # Bottom: OK / Cancel
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self._button_box.accepted.connect(self.accept)
        self._button_box.rejected.connect(self.reject)
        self._layout.addWidget(self._button_box)

    def _populate_folder_options(self) -> None:
        """Scan project assets folder to populate directory switcher."""
        root = self._context.project_root or Path.cwd()
        assets_base = root / "assets"
        folders: set[str] = {"assets", self._scope_dir}

        if assets_base.exists() and assets_base.is_dir():
            for p in assets_base.rglob("*"):
                if p.is_dir():
                    folders.add(p.relative_to(root).as_posix())

        self._dir_combo.blockSignals(True)
        self._dir_combo.clear()
        for f in sorted(folders):
            self._dir_combo.addItem(f)
        idx = self._dir_combo.findText(self._scope_dir)
        if idx >= 0:
            self._dir_combo.setCurrentIndex(idx)
        self._dir_combo.blockSignals(False)

    def _on_dir_changed(self, *, text: str) -> None:
        """Handle folder selection change."""
        if text and text != self._scope_dir:
            self.set_scope_dir(scope_dir=text)

    def _get_target_dir(self) -> Path:
        """Resolve absolute filesystem path for the scoped directory."""
        root = self._context.project_root or Path.cwd()
        return root / self._scope_dir

    def _populate_assets(self) -> None:
        """Populate list widget with files from scoped folder."""
        self._asset_list.clear()
        target_dir = self._get_target_dir()
        root = self._context.project_root or Path.cwd()
        if not target_dir.exists():
            return

        extensions = {".png", ".jpg", ".jpeg", ".webp"}
        selected_item: QListWidgetItem | None = None

        for item_path in sorted(target_dir.rglob("*")):
            if item_path.is_file() and item_path.suffix.lower() in extensions:
                rel_path = item_path.relative_to(root).as_posix()
                item = QListWidgetItem(item_path.name, self._asset_list)
                item.setIcon(self._cache.get_icon(file_path=item_path))
                item.setData(Qt.ItemDataRole.UserRole, rel_path)
                if self._selected_relative_path and rel_path == self._selected_relative_path:
                    selected_item = item

        if selected_item:
            self._asset_list.setCurrentItem(selected_item)
        elif self._asset_list.count() > 0:
            self._asset_list.setCurrentRow(0)

    def _on_asset_selected(self, *, current: QListWidgetItem | None) -> None:
        """Handle selection change in asset list to update preview pane."""
        if not current:
            self._selected_relative_path = None
            self._preview_image.clear()
            self._info_label.setText("No asset selected")
            return

        rel_path = current.data(Qt.ItemDataRole.UserRole)
        self._selected_relative_path = str(rel_path)
        root = self._context.project_root or Path.cwd()
        abs_path = root / self._selected_relative_path

        reader = QImageReader(str(abs_path))
        size = reader.size()
        pixmap = QPixmap(str(abs_path))
        if not pixmap.isNull():
            scaled = pixmap.scaled(
                QSize(200, 200),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._preview_image.setPixmap(scaled)
            fmt = reader.format().toUpper().toStdString()
            self._info_label.setText(
                f"<b>Path:</b> {self._selected_relative_path}<br>"
                f"<b>Dimensions:</b> {size.width()} x {size.height()} px<br>"
                f"<b>Format:</b> {fmt}"
            )
        else:
            self._preview_image.clear()
            self._info_label.setText(f"Failed to load image: {self._selected_relative_path}")

    def _on_import_clicked(self) -> None:
        """Import an external image file by copying it into the scoped project assets folder."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select External Image to Import",
            "",
            "Images (*.png *.jpg *.jpeg *.webp)",
        )
        if not file_path:
            return

        src = Path(file_path)
        target_dir = self._get_target_dir()
        target_dir.mkdir(parents=True, exist_ok=True)
        dest = target_dir / src.name

        if dest.exists():
            answer = QMessageBox.question(
                self,
                "File Exists",
                f"The file '{src.name}' already exists in target directory. Overwrite?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

        shutil.copy2(src, dest)
        root = self._context.project_root or Path.cwd()
        self._selected_relative_path = dest.relative_to(root).as_posix()
        self._populate_assets()

    def get_selected_asset(self) -> str | None:
        """Return the relative project asset path of the selected item."""
        return self._selected_relative_path
