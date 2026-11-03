"""Scoped spritesheet manifest picker dialog with animated preview."""

from pathlib import Path

from PySide6.QtCore import QDir, QRect, QSize, Qt
from PySide6.QtGui import QIcon, QImageReader, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.dialogs.animation_preview_widget import AnimationPreviewWidget
from pacdesigner.inspector.dialogs.spritesheet_manifest import (
    SpriteSheetManifestData,
    parse_spritesheet_manifest,
)
from pacdesigner.state.document_context import DocumentContext


class SpriteSheetPicker(QDialog):
    """Dialog browsing spritesheet YAML manifests scoped to assets/sprites/ with animated preview."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        current_asset: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize the spritesheet picker dialog."""
        super().__init__(parent=parent)
        self._context = context
        self._current_asset = current_asset
        self._selected_relative_path: str | None = None
        self._thumbnail_cache: dict[str, QIcon] = {}

        self.setWindowTitle("Select SpriteSheet Manifest")
        self.resize(720, 480)

        self._init_ui()
        self._populate_folder_options()
        self._populate_assets()

    def _init_ui(self) -> None:
        """Construct dialog layout with folder filter, list, animation preview, and buttons."""
        layout = QVBoxLayout(self)

        # Folder filter header
        folder_layout = QHBoxLayout()
        folder_label = QLabel("Folder:", self)
        self._folder_combo = QComboBox(self)
        self._folder_combo.currentIndexChanged.connect(lambda: self._on_dir_changed())
        folder_layout.addWidget(folder_label)
        folder_layout.addWidget(self._folder_combo, stretch=1)
        layout.addLayout(folder_layout)

        # Splitter: List on Left, Animation Preview on Right
        splitter = QSplitter(Qt.Orientation.Horizontal, self)

        # Left list widget
        self._list_widget = QListWidget(self)
        self._list_widget.setIconSize(QSize(40, 40))
        self._list_widget.currentItemChanged.connect(lambda current, _: self._on_asset_selected(current=current))
        self._list_widget.itemDoubleClicked.connect(self.accept)
        splitter.addWidget(self._list_widget)

        # Right preview widget
        self._preview_widget = AnimationPreviewWidget(parent=self)
        splitter.addWidget(self._preview_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter, stretch=1)

        # Dialog button box
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self._button_box.accepted.connect(self.accept)
        self._button_box.rejected.connect(self.reject)
        layout.addWidget(self._button_box)

    def _get_target_dir(self) -> Path:
        """Compute base assets/sprites directory within active project."""
        root = self._context.project_root or Path.cwd()
        return root / "assets" / "sprites"

    def _populate_folder_options(self) -> None:
        """Populate folder combo box with subdirectories under assets/sprites/."""
        self._folder_combo.blockSignals(True)
        self._folder_combo.clear()
        self._folder_combo.addItem("All Subfolders", userData="")

        target_dir = self._get_target_dir()
        if target_dir.is_dir():
            qdir = QDir(str(target_dir))
            for entry in qdir.entryList(QDir.Filter.Dirs | QDir.Filter.NoDotAndDotDot):
                self._folder_combo.addItem(entry, userData=entry)

        self._folder_combo.blockSignals(False)

    def _on_dir_changed(self) -> None:
        """Handle folder filter change."""
        self._populate_assets()

    def _create_thumbnail_icon(self, *, manifest: SpriteSheetManifestData) -> QIcon:
        """Extract first frame of primary clip as QIcon thumbnail with caching."""
        cache_key = str(manifest.image_abs_path)
        if cache_key in self._thumbnail_cache:
            return self._thumbnail_cache[cache_key]

        icon = QIcon()
        if manifest.image_abs_path.is_file() and manifest.primary_clip and manifest.primary_clip.frames:
            col, row = manifest.primary_clip.frames[0]
            fw = manifest.frame_width
            fh = manifest.frame_height
            crop_rect = QRect(col * fw, row * fh, fw, fh)

            reader = QImageReader(str(manifest.image_abs_path))
            reader.setAutoTransform(True)
            img = reader.read()
            if not img.isNull():
                full_pix = QPixmap.fromImage(img)
                cropped = full_pix.copy(crop_rect)
                if not cropped.isNull():
                    scaled = cropped.scaled(
                        QSize(40, 40),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.FastTransformation,
                    )
                    icon = QIcon(scaled)

        self._thumbnail_cache[cache_key] = icon
        return icon

    def _populate_assets(self) -> None:
        """Scan folder for .yaml manifest files and populate the list widget."""
        self._list_widget.clear()
        target_dir = self._get_target_dir()
        if not target_dir.is_dir():
            return

        selected_sub = self._folder_combo.currentData()
        scan_dir = target_dir / selected_sub if selected_sub else target_dir

        yaml_files = sorted(scan_dir.rglob("*.yaml") if not selected_sub else scan_dir.glob("*.yaml"))
        root = self._context.project_root or Path.cwd()

        matched_item: QListWidgetItem | None = None
        for path in yaml_files:
            try:
                rel_path = path.relative_to(root).as_posix()
            except ValueError:
                rel_path = str(path)

            manifest = parse_spritesheet_manifest(manifest_path=path)
            item = QListWidgetItem(path.name)
            item.setData(Qt.ItemDataRole.UserRole, rel_path)
            item.setData(Qt.ItemDataRole.UserRole + 1, manifest)

            if manifest is not None:
                item.setIcon(self._create_thumbnail_icon(manifest=manifest))

            self._list_widget.addItem(item)
            if self._current_asset and rel_path == self._current_asset:
                matched_item = item

        if matched_item:
            self._list_widget.setCurrentItem(matched_item)
        elif self._list_widget.count() > 0:
            self._list_widget.setCurrentRow(0)

    def _on_asset_selected(self, *, current: QListWidgetItem | None) -> None:
        """Handle selection change in asset list."""
        if not current:
            self._selected_relative_path = None
            self._preview_widget.load_manifest(manifest_data=None)
            return

        rel_path = current.data(Qt.ItemDataRole.UserRole)
        manifest: SpriteSheetManifestData | None = current.data(Qt.ItemDataRole.UserRole + 1)
        self._selected_relative_path = str(rel_path)
        self._preview_widget.load_manifest(manifest_data=manifest)

    def get_selected_asset(self) -> str | None:
        """Return the chosen relative spritesheet manifest path."""
        return self._selected_relative_path

    def reject(self) -> None:
        """Stop animation timer and reject dialog."""
        self._preview_widget.stop()
        super().reject()

    def accept(self) -> None:
        """Stop animation timer and accept dialog."""
        self._preview_widget.stop()
        super().accept()
