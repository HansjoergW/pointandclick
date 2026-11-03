"""Interactive animation preview widget for cycling sprite sheet animation frames."""

from typing import Any

from PySide6.QtCore import QRect, QSize, Qt, QTimer
from PySide6.QtGui import QHideEvent, QImageReader, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pacdesigner.inspector.dialogs.spritesheet_manifest import (
    AnimationClipData,
    SpriteSheetManifestData,
)


class AnimationPreviewWidget(QWidget):
    """Widget displaying an interactive animation preview with playback controls and metadata."""

    def __init__(self, *, parent: QWidget | None = None) -> None:
        """Initialize the animation preview widget."""
        super().__init__(parent=parent)
        self._manifest_data: SpriteSheetManifestData | None = None
        self._sheet_pixmap: QPixmap = QPixmap()
        self._current_clip: AnimationClipData | None = None
        self._current_frame_index: int = 0
        self._is_playing: bool = True

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timer_tick)

        self._init_ui()

    def _init_ui(self) -> None:
        """Build UI layout with clip selector, preview canvas, playback button, and metadata."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(8)

        # Clip selection row
        clip_row = QHBoxLayout()
        clip_label = QLabel("Animation:", self)
        self._clip_combo = QComboBox(self)
        self._clip_combo.currentIndexChanged.connect(lambda index: self._on_clip_selection_changed(index=index))
        clip_row.addWidget(clip_label)
        clip_row.addWidget(self._clip_combo, stretch=1)
        layout.addLayout(clip_row)

        # Preview display area
        self._preview_label = QLabel(self)
        self._preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_label.setMinimumSize(220, 220)
        self._preview_label.setStyleSheet("border: 1px solid #444; background: #222;")
        layout.addWidget(self._preview_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # Playback control row
        controls_row = QHBoxLayout()
        self._play_button = QPushButton("Pause", self)
        self._play_button.clicked.connect(self._toggle_playback)
        controls_row.addWidget(self._play_button)
        controls_row.addStretch()
        layout.addLayout(controls_row)

        # Metadata display label
        self._info_label = QLabel("No sprite selected", self)
        self._info_label.setWordWrap(True)
        layout.addWidget(self._info_label)

    def load_manifest(self, *, manifest_data: SpriteSheetManifestData | None) -> None:
        """Load spritesheet manifest data, prepare pixmaps, and start playback."""
        self._timer.stop()
        self._manifest_data = manifest_data
        self._current_clip = None
        self._current_frame_index = 0

        self._clip_combo.blockSignals(True)
        self._clip_combo.clear()

        if not manifest_data or not manifest_data.image_abs_path.is_file():
            self._sheet_pixmap = QPixmap()
            self._clip_combo.blockSignals(False)
            self._preview_label.clear()
            self._info_label.setText("No sprite manifest selected or image missing")
            self._play_button.setEnabled(False)
            return

        reader = QImageReader(str(manifest_data.image_abs_path))
        reader.setAutoTransform(True)
        img = reader.read()
        self._sheet_pixmap = QPixmap.fromImage(img) if not img.isNull() else QPixmap()

        for clip_name in manifest_data.animations:
            self._clip_combo.addItem(clip_name)

        self._clip_combo.blockSignals(False)
        self._play_button.setEnabled(True)

        if manifest_data.animations:
            default_clip = manifest_data.primary_animation_name
            if default_clip:
                idx = self._clip_combo.findText(default_clip)
                if idx >= 0:
                    self._clip_combo.setCurrentIndex(idx)
                self._select_clip(clip_name=default_clip)
        else:
            self._preview_label.clear()
            self._info_label.setText(
                f"<b>Sprite ID:</b> {manifest_data.sprite_id}<br>"
                f"<b>Frame Size:</b> {manifest_data.frame_width} x {manifest_data.frame_height} px<br>"
                "<i>(No animations defined in manifest)</i>"
            )

    def _select_clip(self, *, clip_name: str) -> None:
        """Select animation clip and initiate playback timer."""
        if not self._manifest_data:
            return

        self._current_clip = self._manifest_data.animations.get(clip_name)
        self._current_frame_index = 0

        if not self._current_clip or not self._current_clip.frames:
            self._timer.stop()
            self._preview_label.clear()
            self._update_info_label()
            return

        self._render_current_frame()
        self._update_info_label()

        if self._is_playing:
            self._start_timer()

    def _start_timer(self) -> None:
        """Calculate interval and start QTimer for current clip."""
        if not self._current_clip:
            return
        fps = self._current_clip.fps if self._current_clip.fps > 0 else 8.0
        interval_ms = max(20, int(1000.0 / fps))
        self._timer.start(interval_ms)

    def _on_timer_tick(self) -> None:
        """Step to next frame and update preview label."""
        if not self._current_clip or not self._current_clip.frames:
            self._timer.stop()
            return

        self._current_frame_index = (self._current_frame_index + 1) % len(self._current_clip.frames)
        self._render_current_frame()

    def _render_current_frame(self) -> None:
        """Crop and render current animation frame."""
        if not self._manifest_data or not self._current_clip or self._sheet_pixmap.isNull():
            self._preview_label.clear()
            return

        col, row = self._current_clip.frames[self._current_frame_index]
        fw = self._manifest_data.frame_width
        fh = self._manifest_data.frame_height
        crop_rect = QRect(col * fw, row * fh, fw, fh)

        cropped = self._sheet_pixmap.copy(crop_rect)
        if not cropped.isNull():
            # Scale smoothly to preview area maintaining aspect ratio
            scaled = cropped.scaled(
                QSize(180, 180),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation,
            )
            self._preview_label.setPixmap(scaled)
        else:
            self._preview_label.clear()

    def _update_info_label(self) -> None:
        """Update metadata text display."""
        if not self._manifest_data:
            self._info_label.setText("No sprite selected")
            return

        if self._current_clip:
            frames_cnt = len(self._current_clip.frames)
            clip_str = (
                f"<b>Clip:</b> {self._current_clip.name} ({frames_cnt} frames @ {self._current_clip.fps} FPS)<br>"
            )
        else:
            clip_str = "<b>Clip:</b> None<br>"

        self._info_label.setText(
            f"<b>Sprite ID:</b> {self._manifest_data.sprite_id}<br>"
            f"<b>Image:</b> {self._manifest_data.image_rel_path}<br>"
            f"<b>Frame Size:</b> {self._manifest_data.frame_width} x {self._manifest_data.frame_height} px<br>"
            f"{clip_str}"
        )

    def _toggle_playback(self) -> None:
        """Toggle animation timer on or off."""
        if self._is_playing:
            self._timer.stop()
            self._is_playing = False
            self._play_button.setText("Play")
        else:
            self._is_playing = True
            self._play_button.setText("Pause")
            self._start_timer()

    def _on_clip_selection_changed(self, *, index: int) -> None:
        """Handle clip dropdown change."""
        clip_name = self._clip_combo.itemText(index)
        if clip_name:
            self._select_clip(clip_name=clip_name)

    def stop(self) -> None:
        """Explicitly stop timer and cleanup."""
        self._timer.stop()

    def hideEvent(self, event: QHideEvent | Any, /) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Stop animation timer when widget is hidden."""
        self._timer.stop()
        super().hideEvent(event)
