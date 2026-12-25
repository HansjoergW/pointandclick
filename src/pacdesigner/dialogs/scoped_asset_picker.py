"""Scoped visual asset picker dialog for selecting project images and Object-Sheet items with preview."""

import logging
import shutil
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import ValidationError
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QImageReader, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.dialogs.thumbnail_cache import ThumbnailCache
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.project_resolver import ProjectResolver
from pacframework.core.json.loader import load_data_file
from pacframework.exceptions import EngineError
from pacframework.rendering.object_sheet import MANIFEST_EXTENSIONS, ObjectSheetManifestModel

logger = logging.getLogger(__name__)

_ROLE_ASSET_PATH = int(Qt.ItemDataRole.UserRole)
_ROLE_OBJECT_ID = int(Qt.ItemDataRole.UserRole) + 1
_ROLE_SEARCH_KEY = int(Qt.ItemDataRole.UserRole) + 2
_ROLE_SHEET_META = int(Qt.ItemDataRole.UserRole) + 3


@dataclass(frozen=True)
class AssetSelection:
    """Typed asset selection returned by ScopedAssetPicker."""

    asset_path: str
    object_id: str | None = None


class ScopedAssetPicker(QDialog):
    """Dialog browsing standalone image assets and Object-Sheet Manifests scoped to a project subfolder."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        scope_dir: str = "assets/backgrounds",
        current_asset: str | None = None,
        current_object_id: str | None = None,
        scene_bundle_dir: Path | None = None,
        inherit_context_bundle: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize ScopedAssetPicker.

        Args:
            context: DocumentContext providing project root resolution.
            scope_dir: Relative asset directory scope (e.g. 'assets/backgrounds', 'assets/objects').
            current_asset: Currently assigned asset path if any.
            current_object_id: Currently assigned Object Sheet object_id if any.
            scene_bundle_dir: Optional active Scene Bundle directory.
            inherit_context_bundle: When True and scene_bundle_dir is None, inherits context.scene_bundle_dir.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._context: DocumentContext = context
        if scene_bundle_dir is not None:
            self._scene_bundle_dir: Path | None = scene_bundle_dir.resolve()
        elif inherit_context_bundle:
            self._scene_bundle_dir = context.scene_bundle_dir
        else:
            self._scene_bundle_dir = None
        self._scope_dir: str = self._resolve_initial_scope_dir(requested_scope=scope_dir)
        self.setWindowTitle(f"Select Asset — {self._scope_dir}")
        self.resize(760, 520)

        self._selected_relative_path: str | None = current_asset
        self._selected_object_id: str | None = current_object_id
        self._cache = ThumbnailCache(max_size=96)

        self._layout = QVBoxLayout(self)
        self._init_ui()
        self._populate_folder_options()
        self._populate_assets()

    def _to_project_rel(self, *, path: Path) -> str:
        """Convert an absolute directory path to a project-root-relative POSIX string."""
        root = (self._context.project_root or Path.cwd()).resolve()
        resolved = path.resolve()
        if resolved == root:
            return "."
        if root in resolved.parents:
            return resolved.relative_to(root).as_posix()
        return resolved.as_posix()

    def _resolve_initial_scope_dir(self, *, requested_scope: str) -> str:
        """Resolve the default scope directory using Scene-Bundle-first rules with Shared Core fallbacks."""
        root = (self._context.project_root or Path.cwd()).resolve()
        norm = requested_scope.strip().rstrip("/")
        leaf = Path(norm).name
        bundle = self._scene_bundle_dir

        if leaf in ("backgrounds", "objects", "sprites"):
            if bundle is not None:
                local_dir = bundle / leaf
                if local_dir.is_dir():
                    return self._to_project_rel(path=local_dir)
            shared_dir = root / "assets" / "shared" / leaf
            if shared_dir.is_dir():
                return self._to_project_rel(path=shared_dir)
            if leaf == "backgrounds" and not (root / norm).is_dir() and (root / "assets" / "scenes").is_dir():
                return "assets/scenes"
        return norm

    def _init_scope_shortcuts(self) -> None:
        """Build one-click shortcut buttons toggling between active Scene Bundle and Shared Core scopes."""
        shortcut_layout = QHBoxLayout()
        shortcut_layout.addWidget(QLabel("Quick Scope:", self))
        bundle = self._scene_bundle_dir

        self._scene_bg_btn = QPushButton("Scene: Backgrounds", self)
        self._scene_obj_btn = QPushButton("Scene: Objects", self)
        self._scene_spr_btn = QPushButton("Scene: Sprites", self)
        self._shared_obj_btn = QPushButton("Shared: Objects", self)
        self._shared_spr_btn = QPushButton("Shared: Sprites", self)

        if bundle is not None:
            self._scene_bg_btn.clicked.connect(
                lambda: self.set_scope_dir(scope_dir=self._to_project_rel(path=bundle / "backgrounds"))
            )
            self._scene_obj_btn.clicked.connect(
                lambda: self.set_scope_dir(scope_dir=self._to_project_rel(path=bundle / "objects"))
            )
            self._scene_spr_btn.clicked.connect(
                lambda: self.set_scope_dir(scope_dir=self._to_project_rel(path=bundle / "sprites"))
            )
        else:
            self._scene_bg_btn.setEnabled(False)
            self._scene_obj_btn.setEnabled(False)
            self._scene_spr_btn.setEnabled(False)

        self._shared_obj_btn.clicked.connect(lambda: self.set_scope_dir(scope_dir="assets/shared/objects"))
        self._shared_spr_btn.clicked.connect(lambda: self.set_scope_dir(scope_dir="assets/shared/sprites"))

        for btn in (
            self._scene_bg_btn,
            self._scene_obj_btn,
            self._scene_spr_btn,
            self._shared_obj_btn,
            self._shared_spr_btn,
        ):
            shortcut_layout.addWidget(btn)
        shortcut_layout.addStretch()
        self._layout.addLayout(shortcut_layout)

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
        self._init_scope_shortcuts()

        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Search:", self))
        self._search_edit = QLineEdit(self)
        self._search_edit.setPlaceholderText("Filter by filename, object_id, or sheet_id...")
        self._search_edit.textChanged.connect(lambda txt: self._on_search_changed(text=txt))
        search_layout.addWidget(self._search_edit, stretch=1)
        self._layout.addLayout(search_layout)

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

    def _on_search_changed(self, *, text: str) -> None:
        """Filter asset list items by filename, object_id, or sheet_id."""
        needle = text.strip().lower()
        for row in range(self._asset_list.count()):
            item = self._asset_list.item(row)
            if item is None:
                continue
            search_key = str(item.data(_ROLE_SEARCH_KEY) or "").lower()
            item.setHidden(bool(needle) and needle not in search_key)

    def _get_target_dir(self) -> Path:
        """Resolve absolute filesystem path for the scoped directory."""
        root = self._context.project_root or Path.cwd()
        return root / self._scope_dir

    def _resolve_manifest_backing_image(self, *, manifest_path: Path, image_ref: str, root: Path) -> Path | None:
        """Resolve the backing image path for an Object-Sheet Manifest."""
        relative_candidate = manifest_path.parent / image_ref
        if relative_candidate.is_file():
            return relative_candidate
        root_candidate = root / image_ref
        if root_candidate.is_file():
            return root_candidate
        assets_candidate = root / "assets" / image_ref
        if assets_candidate.is_file():
            return assets_candidate
        return None

    def _scan_object_sheet_manifests(
        self, *, target_dir: Path, root: Path
    ) -> tuple[list[tuple[Path, str, ObjectSheetManifestModel, Path]], set[Path]]:
        """Scan scoped directory for valid Object-Sheet Manifests and collect backing images to suppress."""
        manifests: list[tuple[Path, str, ObjectSheetManifestModel, Path]] = []
        suppressed_images: set[Path] = set()

        for item_path in sorted(target_dir.rglob("*")):
            if not item_path.is_file() or item_path.suffix.lower() not in MANIFEST_EXTENSIONS:
                continue
            try:
                raw_data = load_data_file(path=item_path)
                manifest = ObjectSheetManifestModel.model_validate(raw_data)
            except (EngineError, ValidationError, ValueError, OSError, yaml.YAMLError) as exc:
                logger.warning("Skipping invalid Object-Sheet Manifest '%s': %s", item_path, exc)
                continue

            backing_image = self._resolve_manifest_backing_image(
                manifest_path=item_path,
                image_ref=manifest.image,
                root=root,
            )
            if backing_image is None:
                logger.warning(
                    "Skipping Object-Sheet Manifest '%s': backing image '%s' not found.",
                    item_path,
                    manifest.image,
                )
                continue

            suppressed_images.add(backing_image.resolve())
            rel_path = ProjectResolver.format_asset_path(
                target_path=item_path,
                project_root=root,
                scene_bundle_dir=self._scene_bundle_dir,
            )
            manifests.append((item_path, rel_path, manifest, backing_image))

        return manifests, suppressed_images

    def _add_object_sheet_tiles(
        self, *, manifests: list[tuple[Path, str, ObjectSheetManifestModel, Path]]
    ) -> QListWidgetItem | None:
        """Expand valid Object-Sheet Manifests into individual cropped object tiles."""
        matched_item: QListWidgetItem | None = None
        for _manifest_path, rel_path, manifest, backing_image in manifests:
            sheet_pixmap = QPixmap(str(backing_image))
            if sheet_pixmap.isNull():
                logger.warning("Skipping Object-Sheet Manifest '%s': failed to load backing image.", rel_path)
                continue

            for obj_id, region in sorted(manifest.objects.items()):
                if region.x + region.width > sheet_pixmap.width() or region.y + region.height > sheet_pixmap.height():
                    logger.warning(
                        "Skipping out-of-bounds object '%s' in Object-Sheet Manifest '%s'.",
                        obj_id,
                        rel_path,
                    )
                    continue

                cropped = sheet_pixmap.copy(region.x, region.y, region.width, region.height)
                thumb = cropped.scaled(
                    QSize(64, 64),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                label = f"{obj_id}  [{manifest.sheet_id}] ({region.width}x{region.height})"
                item = QListWidgetItem(label, self._asset_list)
                item.setIcon(QIcon(thumb))
                item.setToolTip(
                    f"Object: {obj_id}\nSheet: {manifest.sheet_id}\n"
                    f"Path: {rel_path}\nDimensions: {region.width} x {region.height} px"
                )
                item.setData(_ROLE_ASSET_PATH, rel_path)
                item.setData(_ROLE_OBJECT_ID, obj_id)
                item.setData(_ROLE_SEARCH_KEY, f"{obj_id} {manifest.sheet_id} {rel_path}".lower())
                item.setData(
                    _ROLE_SHEET_META,
                    (str(backing_image), region.x, region.y, region.width, region.height, manifest.sheet_id),
                )
                if self._selected_relative_path == rel_path and self._selected_object_id == obj_id:
                    matched_item = item

        return matched_item

    def _add_standalone_image_tiles(
        self, *, target_dir: Path, root: Path, suppressed_images: set[Path]
    ) -> QListWidgetItem | None:
        """Add standalone image files while suppressing Object-Sheet backing images."""
        extensions = {".png", ".jpg", ".jpeg", ".webp"}
        matched_item: QListWidgetItem | None = None

        for item_path in sorted(target_dir.rglob("*")):
            if not item_path.is_file() or item_path.suffix.lower() not in extensions:
                continue
            if item_path.resolve() in suppressed_images:
                continue

            rel_path = ProjectResolver.format_asset_path(
                target_path=item_path,
                project_root=root,
                scene_bundle_dir=self._scene_bundle_dir,
            )
            item = QListWidgetItem(item_path.name, self._asset_list)
            item.setIcon(self._cache.get_icon(file_path=item_path))
            item.setToolTip(rel_path)
            item.setData(_ROLE_ASSET_PATH, rel_path)
            item.setData(_ROLE_OBJECT_ID, None)
            item.setData(_ROLE_SEARCH_KEY, f"{item_path.name} {rel_path}".lower())
            if self._selected_relative_path == rel_path and self._selected_object_id is None:
                matched_item = item

        return matched_item

    def _select_initial_item(self, *, selected_item: QListWidgetItem | None) -> None:
        """Pre-select the matching initial item or fall back to the first item."""
        if selected_item is not None:
            self._asset_list.setCurrentItem(selected_item)
        elif self._asset_list.count() > 0:
            self._asset_list.setCurrentRow(0)

    def _populate_assets(self) -> None:
        """Populate list widget with expanded Object-Sheet tiles and standalone images."""
        self._asset_list.clear()
        target_dir = self._get_target_dir()
        root = self._context.project_root or Path.cwd()
        if not target_dir.exists():
            return

        manifests, suppressed_images = self._scan_object_sheet_manifests(target_dir=target_dir, root=root)
        sheet_match = self._add_object_sheet_tiles(manifests=manifests)
        standalone_match = self._add_standalone_image_tiles(
            target_dir=target_dir,
            root=root,
            suppressed_images=suppressed_images,
        )
        self._select_initial_item(selected_item=sheet_match or standalone_match)
        if self._search_edit.text():
            self._on_search_changed(text=self._search_edit.text())

    def _on_asset_selected(self, *, current: QListWidgetItem | None) -> None:
        """Handle selection change in asset list to update preview pane."""
        if not current:
            self._selected_relative_path = None
            self._selected_object_id = None
            self._preview_image.clear()
            self._info_label.setText("No asset selected")
            return

        rel_path = current.data(_ROLE_ASSET_PATH)
        obj_id = current.data(_ROLE_OBJECT_ID)
        self._selected_relative_path = str(rel_path)
        self._selected_object_id = str(obj_id) if obj_id is not None else None

        sheet_meta = current.data(_ROLE_SHEET_META)
        if self._selected_object_id is not None and isinstance(sheet_meta, tuple) and len(sheet_meta) == 6:
            backing_str, rx, ry, rw, rh, sheet_id = sheet_meta
            sheet_pixmap = QPixmap(str(backing_str))
            if not sheet_pixmap.isNull():
                cropped = sheet_pixmap.copy(int(rx), int(ry), int(rw), int(rh))
                scaled = cropped.scaled(
                    QSize(200, 200),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self._preview_image.setPixmap(scaled)
                self._info_label.setText(
                    f"<b>Object ID:</b> {self._selected_object_id}<br>"
                    f"<b>Sheet:</b> {sheet_id}<br>"
                    f"<b>Path:</b> {self._selected_relative_path}<br>"
                    f"<b>Dimensions:</b> {rw} x {rh} px"
                )
                return

        root = self._context.project_root or Path.cwd()
        resolved = ProjectResolver.resolve_asset_path(
            relative_path=self._selected_relative_path,
            project_root=root,
            file_path=(self._scene_bundle_dir / "scene.yaml") if self._scene_bundle_dir else self._context.file_path,
        )
        abs_path = resolved if resolved is not None else (root / self._selected_relative_path)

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
        self._selected_relative_path = ProjectResolver.format_asset_path(
            target_path=dest,
            project_root=root,
            scene_bundle_dir=self._scene_bundle_dir,
        )
        self._selected_object_id = None
        self._populate_assets()

    def get_selected_asset(self) -> str | None:
        """Return the relative project asset path of the selected item."""
        return self._selected_relative_path

    def get_selected_object_id(self) -> str | None:
        """Return the selected Object-Sheet object_id, or None for standalone images."""
        return self._selected_object_id

    def get_selected_asset_selection(self) -> AssetSelection | None:
        """Return the typed AssetSelection (asset_path, object_id) or None if nothing is selected."""
        asset_path = self.get_selected_asset()
        if asset_path is None:
            return None
        return AssetSelection(asset_path=asset_path, object_id=self.get_selected_object_id())
