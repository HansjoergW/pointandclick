"""Dialog for creating and adding a new scenery drawing to the scene."""

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.dialogs.scoped_asset_picker import ScopedAssetPicker
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.exceptions import EngineError
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.object_sheet import resolve_object_sheet_region


class AddDrawingDialog(QDialog):
    """Dialog prompting for ID, Drawing Type, and initial asset selection."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize AddDrawingDialog.

        Args:
            context: DocumentContext reference.
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setWindowTitle("Add New Scenery Drawing")
        self.resize(480, 220)

        self._context: DocumentContext = context
        self._created_drawing: DrawingBaseModel | None = None
        self._selected_object_id: str | None = None

        self._layout = QVBoxLayout(self)
        self._form = QFormLayout()
        self._layout.addLayout(self._form)

        # ID Input
        self._id_edit = QLineEdit(self)
        self._id_edit.setPlaceholderText("e.g. lantern_street, old_man")
        self._form.addRow("Drawing ID:", self._id_edit)

        # Type Combo
        self._type_combo = QComboBox(self)
        self._type_combo.addItem("Static Image (static_img_object)", "static_img_object")
        self._type_combo.addItem("Animated Sprite (animated_sprite)", "animated_sprite")
        self._form.addRow("Type:", self._type_combo)

        # Asset selection
        self._asset_edit = QLineEdit(self)
        self._asset_edit.setReadOnly(True)
        browse_btn = QPushButton("Browse Asset...", self)
        browse_btn.clicked.connect(self._on_browse_asset)

        asset_layout = QHBoxLayout()
        asset_layout.addWidget(self._asset_edit)
        asset_layout.addWidget(browse_btn)
        self._form.addRow("Initial Asset:", asset_layout)

        self._object_id_edit = QLineEdit(self)
        self._object_id_edit.setReadOnly(True)
        self._object_id_edit.setPlaceholderText("(Standalone image)")
        self._form.addRow("Object ID:", self._object_id_edit)

        # Buttons
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self._button_box.accepted.connect(self._on_accepted)
        self._button_box.rejected.connect(self.reject)
        self._layout.addWidget(self._button_box)

    def _on_browse_asset(self) -> None:
        """Open scoped asset picker or spritesheet picker dialog."""
        drawing_type = self._type_combo.currentData()
        current = self._asset_edit.text() if self._asset_edit.text() else None
        if drawing_type == "animated_sprite":
            from pacdesigner.dialogs.spritesheet_picker import SpriteSheetPicker

            sprite_dlg = SpriteSheetPicker(context=self._context, current_asset=current, parent=self)
            if sprite_dlg.exec() == sprite_dlg.DialogCode.Accepted:
                selected = sprite_dlg.get_selected_asset()
                if selected:
                    self._asset_edit.setText(selected)
                    self._selected_object_id = None
                    self._object_id_edit.setText("")
            return

        scope = "assets/objects" if drawing_type in ("static_img_object", "moving_img_object") else "assets/sprites"
        dlg = ScopedAssetPicker(
            context=self._context,
            scope_dir=scope,
            current_asset=current,
            current_object_id=self._selected_object_id,
            scene_bundle_dir=self._context.scene_bundle_dir,
            parent=self,
        )
        if dlg.exec() == dlg.DialogCode.Accepted:
            selection = dlg.get_selected_asset_selection()
            if selection is not None:
                self._asset_edit.setText(selection.asset_path)
                self._selected_object_id = selection.object_id
                self._object_id_edit.setText(selection.object_id or "")

    def _on_accepted(self) -> None:
        """Validate inputs and instantiate drawing model."""
        d_id = self._id_edit.text().strip()
        if not d_id:
            QMessageBox.warning(self, "Validation Error", "Please provide a valid drawing ID.")
            return

        # Check uniqueness
        if self._context.get_drawing(drawing_id=d_id):
            QMessageBox.warning(self, "Duplicate ID", f"A drawing with ID '{d_id}' already exists.")
            return

        asset_path = self._asset_edit.text().strip() or "objects/placeholder.png"
        d_type = self._type_combo.currentData()

        if d_type == "static_img_object":
            box_w, box_h = 100, 100
            if self._selected_object_id is not None:
                manifest_abs = self._context.resolve_asset_path(relative_path=asset_path)
                assets_path = (
                    (self._context.project_root / "assets") if self._context.project_root is not None else None
                )
                if manifest_abs is not None:
                    try:
                        _, region = resolve_object_sheet_region(
                            manifest_path=manifest_abs,
                            object_id=self._selected_object_id,
                            assets_path=assets_path,
                        )
                        box_w, box_h = region.width, region.height
                    except EngineError:
                        pass
            self._created_drawing = StaticImageDrawingModel(
                id=d_id,
                image=asset_path,
                object_id=self._selected_object_id,
                drawbox=PixelBoundingBox(
                    bottom_left=PixelPoint(x=100, y=100),
                    top_right=PixelPoint(x=100 + box_w, y=100 + box_h),
                ),
            )
        else:
            self._created_drawing = AnimatedSpriteDrawingModel(
                id=d_id,
                image=asset_path,
                movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
            )

        self.accept()

    def get_created_drawing(self) -> DrawingBaseModel | None:
        """Return the instantiated drawing model."""
        return self._created_drawing
