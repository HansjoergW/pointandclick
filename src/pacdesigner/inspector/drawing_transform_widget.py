"""Unified transform widget (Position, Width/Height px, synced Scale X/Y, Lock Aspect, Reset 1:1)."""

from __future__ import annotations

from pathlib import Path

import shiboken6
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)

from pacdesigner.commands.drawing_visual_commands import (
    UpdateDrawingPositionCommand,
    UpdateDrawingSizeCommand,
)
from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.json.loader import load_data_file
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.exceptions import EngineError
from pacframework.rendering.animation.models import SpriteManifestModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel
from pacframework.rendering.object_sheet import resolve_object_sheet_region


class DrawingTransformWidget(QGroupBox):
    """Unified bottom-center position and integer-pixel sizing controls for all scene drawables."""

    def __init__(
        self,
        *,
        drawing_id: str,
        context: DocumentContext,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize DrawingTransformWidget.

        Args:
            drawing_id: Target drawing identifier.
            context: DocumentContext reference.
            parent: Optional parent widget.
        """
        super().__init__("Transform & Size", parent)
        self._drawing_id: str = drawing_id
        self._context: DocumentContext = context
        self._is_previewing: bool = False
        self._native_width: int = 64
        self._native_height: int = 64
        self._aspect_initialized: bool = False

        self._preview_pos_origin: PixelPoint | None = None
        self._has_size_preview_origin: bool = False
        self._preview_size_origin: tuple[int | None, int | None] = (None, None)

        form = QFormLayout(self)
        self._init_position_row(form=form)
        self._init_size_and_scale_rows(form=form)
        self._init_action_row(form=form)

    def _init_position_row(self, *, form: QFormLayout) -> None:
        """Initialize bottom-center ground anchor Position X/Y spinboxes."""
        self._pos_label = QLabel("Position (X, Y):", self)
        self._pos_row_widget = QWidget(self)
        pos_layout = QHBoxLayout(self._pos_row_widget)
        pos_layout.setContentsMargins(0, 0, 0, 0)
        self._pos_x_spin = InspectorSpinBox(parent=self._pos_row_widget)
        self._pos_x_spin.setRange(-9999, 9999)
        self._pos_x_spin.valueChanged.connect(lambda _v: self._on_position_preview())
        self._pos_x_spin.editingFinished.connect(self._on_position_committed)
        self._pos_y_spin = InspectorSpinBox(parent=self._pos_row_widget)
        self._pos_y_spin.setRange(-9999, 9999)
        self._pos_y_spin.valueChanged.connect(lambda _v: self._on_position_preview())
        self._pos_y_spin.editingFinished.connect(self._on_position_committed)
        pos_layout.addWidget(self._pos_x_spin)
        pos_layout.addWidget(self._pos_y_spin)
        form.addRow(self._pos_label, self._pos_row_widget)

    def _init_size_and_scale_rows(self, *, form: QFormLayout) -> None:
        """Initialize exact integer Width/Height (px) and synced Scale X/Y spinboxes."""
        self._width_spin = InspectorSpinBox(parent=self)
        self._width_spin.setRange(1, 9999)
        self._width_spin.valueChanged.connect(lambda val: self._on_width_preview(width=int(val)))
        self._width_spin.editingFinished.connect(self._on_size_committed)
        self._height_spin = InspectorSpinBox(parent=self)
        self._height_spin.setRange(1, 9999)
        self._height_spin.valueChanged.connect(lambda val: self._on_height_preview(height=int(val)))
        self._height_spin.editingFinished.connect(self._on_size_committed)
        size_row = QHBoxLayout()
        size_row.addWidget(self._width_spin)
        size_row.addWidget(self._height_spin)
        form.addRow("Size W / H (px):", size_row)

        self._scale_x_spin = InspectorDoubleSpinBox(parent=self)
        self._scale_x_spin.setRange(0.01, 100.0)
        self._scale_x_spin.setDecimals(3)
        self._scale_x_spin.setSingleStep(0.1)
        self._scale_x_spin.valueChanged.connect(lambda val: self._on_scale_x_preview(scale_x=float(val)))
        self._scale_x_spin.editingFinished.connect(self._on_size_committed)
        self._scale_y_spin = InspectorDoubleSpinBox(parent=self)
        self._scale_y_spin.setRange(0.01, 100.0)
        self._scale_y_spin.setDecimals(3)
        self._scale_y_spin.setSingleStep(0.1)
        self._scale_y_spin.valueChanged.connect(lambda val: self._on_scale_y_preview(scale_y=float(val)))
        self._scale_y_spin.editingFinished.connect(self._on_size_committed)
        scale_row = QHBoxLayout()
        scale_row.addWidget(self._scale_x_spin)
        scale_row.addWidget(self._scale_y_spin)
        form.addRow("Scale X / Y:", scale_row)

    def _init_action_row(self, *, form: QFormLayout) -> None:
        """Initialize Lock Aspect Ratio checkbox and Reset 1:1 Native button."""
        actions_row = QHBoxLayout()
        self._aspect_lock_chk = QCheckBox("Lock Aspect Ratio", self)
        self._aspect_lock_chk.setChecked(True)
        self._reset_native_btn = QPushButton("Reset 1:1 Native", self)
        self._reset_native_btn.clicked.connect(self._on_reset_native)
        actions_row.addWidget(self._aspect_lock_chk)
        actions_row.addWidget(self._reset_native_btn)
        form.addRow("", actions_row)

    @property
    def native_size(self) -> tuple[int, int]:
        """Resolved native asset/frame (width, height) in pixels."""
        return (self._native_width, self._native_height)

    def _resolve_native_dimensions(
        self,
        *,
        image_text: str,
        object_id: str | None,
        is_animated: bool,
    ) -> tuple[int, int]:
        """Resolve native pixel/frame dimensions for the active drawing asset."""
        if not image_text or image_text == "(None)":
            return (64, 64)

        root = self._context.project_root or Path.cwd()
        abs_p = self._context.resolve_asset_path(relative_path=image_text) or (root / image_text)

        if is_animated or abs_p.suffix.lower() in (".yaml", ".yml", ".json"):
            if object_id is not None:
                try:
                    _, region = resolve_object_sheet_region(
                        manifest_path=abs_p if abs_p.is_file() else Path(image_text),
                        object_id=object_id,
                        assets_path=root / "assets",
                    )
                    return (max(1, int(region.width)), max(1, int(region.height)))
                except EngineError:
                    return (64, 64)
            if abs_p.is_file():
                try:
                    raw = load_data_file(path=abs_p)
                    manifest = SpriteManifestModel.model_validate(raw)
                    return (max(1, int(manifest.frame_size.width)), max(1, int(manifest.frame_size.height)))
                except Exception:
                    pass

        reader = QImageReader(str(abs_p))
        sz = reader.size()
        if sz.isValid() and sz.width() > 0 and sz.height() > 0:
            return (int(sz.width()), int(sz.height()))
        return (64, 64)

    def refresh(
        self,
        *,
        image_text: str,
        is_static: bool,
        position: PixelPoint | None,
        base_width: int | None,
        base_height: int | None,
        object_id: str | None = None,
    ) -> None:
        """Synchronize transform widgets from the drawing model."""
        if not shiboken6.isValid(self) or self._is_previewing:
            return

        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        is_animated = isinstance(drawing, AnimatedSpriteDrawingModel)
        self._native_width, self._native_height = self._resolve_native_dimensions(
            image_text=image_text,
            object_id=object_id,
            is_animated=is_animated,
        )

        self._pos_label.setVisible(is_static)
        self._pos_row_widget.setVisible(is_static)
        if is_static and position is not None:
            self._set_spin_silent(spin=self._pos_x_spin, value=int(position.x))
            self._set_spin_silent(spin=self._pos_y_spin, value=int(position.y))

        eff_w = int(base_width) if base_width is not None else self._native_width
        eff_h = int(base_height) if base_height is not None else self._native_height
        self._sync_size_and_scale_spins(width=eff_w, height=eff_h)
        self._reset_native_btn.setEnabled(base_width is not None or base_height is not None)

        if not self._aspect_initialized:
            native_ratio = self._native_width / self._native_height
            cur_ratio = eff_w / max(1, eff_h)
            matches_native = abs(cur_ratio - native_ratio) <= 0.02
            self._aspect_lock_chk.setChecked(matches_native)
            self._aspect_initialized = True

    @staticmethod
    def _set_spin_silent(*, spin: InspectorSpinBox, value: int) -> None:
        spin.blockSignals(True)
        spin.setValue(value)
        spin.blockSignals(False)

    @staticmethod
    def _set_dspin_silent(*, spin: InspectorDoubleSpinBox, value: float) -> None:
        spin.blockSignals(True)
        spin.setValue(value)
        spin.blockSignals(False)

    def _sync_size_and_scale_spins(self, *, width: int, height: int) -> None:
        """Update Width/Height and synced Scale X/Y spinboxes without emitting signals."""
        self._set_spin_silent(spin=self._width_spin, value=max(1, width))
        self._set_spin_silent(spin=self._height_spin, value=max(1, height))
        self._set_dspin_silent(spin=self._scale_x_spin, value=width / self._native_width)
        self._set_dspin_silent(spin=self._scale_y_spin, value=height / self._native_height)

    def _on_position_preview(self) -> None:
        """Preview static drawing position live without pushing to undo stack."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, StaticImageDrawingModel):
            return
        if self._preview_pos_origin is None:
            self._preview_pos_origin = drawing.position.model_copy(deep=True)
        self._is_previewing = True
        try:
            drawing.position = PixelPoint(x=self._pos_x_spin.value(), y=self._pos_y_spin.value())
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_position_committed(self) -> None:
        """Commit static drawing position via atomic UpdateDrawingPositionCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if not isinstance(drawing, StaticImageDrawingModel):
            self._preview_pos_origin = None
            return
        origin = (
            self._preview_pos_origin if self._preview_pos_origin is not None else drawing.position.model_copy(deep=True)
        )
        self._preview_pos_origin = None
        new_pos = PixelPoint(x=self._pos_x_spin.value(), y=self._pos_y_spin.value())
        if new_pos == origin:
            return
        cmd = UpdateDrawingPositionCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            new_position=new_pos,
            old_position=origin,
        )
        self._context.push_command(command=cmd)

    def _apply_size_preview(self, *, width: int, height: int) -> None:
        """Apply live in-place integer size preview without pushing to undo stack."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        if not self._has_size_preview_origin:
            self._preview_size_origin = (drawing.width, drawing.height)
            self._has_size_preview_origin = True
        self._is_previewing = True
        try:
            drawing.width = max(1, width)
            drawing.height = max(1, height)
            self._context.drawing_changed.emit(self._drawing_id)
        finally:
            self._is_previewing = False

    def _on_width_preview(self, *, width: int) -> None:
        """Update height (if locked) and scale spinboxes on width change, then preview live."""
        new_w = max(1, width)
        if self._aspect_lock_chk.isChecked():
            new_h = max(1, round(new_w * (self._native_height / self._native_width)))
        else:
            new_h = max(1, self._height_spin.value())
        self._sync_size_and_scale_spins(width=new_w, height=new_h)
        self._apply_size_preview(width=new_w, height=new_h)

    def _on_height_preview(self, *, height: int) -> None:
        """Update width (if locked) and scale spinboxes on height change, then preview live."""
        new_h = max(1, height)
        if self._aspect_lock_chk.isChecked():
            new_w = max(1, round(new_h * (self._native_width / self._native_height)))
        else:
            new_w = max(1, self._width_spin.value())
        self._sync_size_and_scale_spins(width=new_w, height=new_h)
        self._apply_size_preview(width=new_w, height=new_h)

    def _on_scale_x_preview(self, *, scale_x: float) -> None:
        """Compute integer width (and locked height) from Scale X and preview live."""
        new_w = max(1, round(self._native_width * scale_x))
        if self._aspect_lock_chk.isChecked():
            new_h = max(1, round(self._native_height * scale_x))
        else:
            new_h = max(1, self._height_spin.value())
        self._sync_size_and_scale_spins(width=new_w, height=new_h)
        self._apply_size_preview(width=new_w, height=new_h)

    def _on_scale_y_preview(self, *, scale_y: float) -> None:
        """Compute integer height (and locked width) from Scale Y and preview live."""
        new_h = max(1, round(self._native_height * scale_y))
        if self._aspect_lock_chk.isChecked():
            new_w = max(1, round(self._native_width * scale_y))
        else:
            new_w = max(1, self._width_spin.value())
        self._sync_size_and_scale_spins(width=new_w, height=new_h)
        self._apply_size_preview(width=new_w, height=new_h)

    def _on_size_committed(self) -> None:
        """Commit integer width/height via atomic UpdateDrawingSizeCommand."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            self._has_size_preview_origin = False
            return
        if self._has_size_preview_origin:
            old_w, old_h = self._preview_size_origin
        else:
            old_w, old_h = drawing.width, drawing.height
        self._has_size_preview_origin = False
        new_w = self._width_spin.value()
        new_h = self._height_spin.value()
        if (new_w, new_h) == (old_w, old_h):
            return
        cmd = UpdateDrawingSizeCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            new_width=new_w,
            new_height=new_h,
            old_width=old_w,
            old_height=old_h,
            use_explicit_old=True,
        )
        self._context.push_command(command=cmd)

    def _on_reset_native(self) -> None:
        """Reset drawing width and height to None (1:1 native asset/frame size) via atomic command."""
        drawing = self._context.get_drawing(drawing_id=self._drawing_id)
        if drawing is None:
            return
        if drawing.width is None and drawing.height is None:
            return
        cmd = UpdateDrawingSizeCommand(
            context=self._context,
            drawing_id=self._drawing_id,
            new_width=None,
            new_height=None,
            old_width=drawing.width,
            old_height=drawing.height,
            use_explicit_old=True,
            text="Reset Drawing Size to 1:1 Native",
        )
        self._context.push_command(command=cmd)
