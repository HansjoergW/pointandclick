"""Live in-memory compositing and animation preview widget for the LPC Sprite Creator."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import QColorDialog, QComboBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from pacdesigner.sprite_creator.exporter import build_sprite_manifest

_FRAME_SIZE = 64


class LpcPreviewWidget(QWidget):
    """Renders an in-memory composited LPC character with live animation playback."""

    def __init__(self, *, parent: QWidget | None = None) -> None:
        """Initialize the preview canvas, animation selector, and playback controls."""
        super().__init__(parent=parent)
        self._composite: QPixmap | None = None
        self._animations: dict[str, dict[str, object]] = {}
        self._current_anim: str = "loop"
        self._frame_index: int = 0
        self._zoom: int = 2
        self._playing: bool = True

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance_frame)

        self._anim_combo = QComboBox(self)
        self._anim_combo.currentTextChanged.connect(lambda name: self._on_animation_changed(name=name))

        self._canvas_label = QLabel("No layers selected", self)
        self._canvas_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._canvas_label.setMinimumSize(256, 256)
        self._canvas_label.setStyleSheet("background-color: #11111b; border: 1px solid #313244;")

        self._play_btn = QPushButton("Pause", self)
        self._play_btn.clicked.connect(self.toggle_playback)

        self._zoom_combo = QComboBox(self)
        self._zoom_combo.addItems(["1x", "2x", "3x", "4x"])
        self._zoom_combo.setCurrentText("2x")
        self._zoom_combo.currentTextChanged.connect(lambda text: self._on_zoom_changed(text=text))

        self._bg_combo = QComboBox(self)
        self._bg_combo.addItems(["Dark", "Gray", "White", "Custom..."])
        self._bg_combo.currentTextChanged.connect(lambda text: self._on_bg_changed(text=text))

        self._build_layout()
        self.set_include_extended(include_extended=False)

    def _build_layout(self) -> None:
        """Assemble the preview widget layout."""
        root = QVBoxLayout(self)

        top_row = QHBoxLayout()
        top_row.addWidget(QLabel("Animation:", self))
        top_row.addWidget(self._anim_combo, stretch=1)
        root.addLayout(top_row)

        root.addWidget(self._canvas_label, stretch=1)

        controls = QHBoxLayout()
        controls.addWidget(self._play_btn)
        controls.addStretch(1)
        controls.addWidget(QLabel("BG:", self))
        controls.addWidget(self._bg_combo)
        controls.addWidget(QLabel("Zoom:", self))
        controls.addWidget(self._zoom_combo)
        root.addLayout(controls)

    def set_include_extended(self, *, include_extended: bool) -> None:
        """Refresh available animations in the dropdown, preserving 'loop' as default."""
        manifest = build_sprite_manifest(character_id="preview", include_extended=include_extended)
        self._animations = manifest["animations"]
        prev = self._current_anim if self._current_anim in self._animations else "loop"

        self._anim_combo.blockSignals(True)
        self._anim_combo.clear()
        self._anim_combo.addItems(list(self._animations.keys()))
        self._anim_combo.setCurrentText(prev)
        self._anim_combo.blockSignals(False)

        self._on_animation_changed(name=prev)

    def set_layers(self, *, layer_files: list[Path]) -> None:
        """Composite the given ordered PNG files in-memory and redraw the current frame."""
        if not layer_files:
            self._composite = None
            self._canvas_label.setPixmap(QPixmap())
            self._canvas_label.setText("No layers selected")
            return

        base: QPixmap | None = None
        for path in layer_files:
            if not path.is_file():
                continue
            layer_pix = QPixmap(str(path))
            if layer_pix.isNull():
                continue
            if base is None:
                base = QPixmap(layer_pix)
            else:
                painter = QPainter(base)
                painter.drawPixmap(0, 0, layer_pix)
                painter.end()

        self._composite = base
        self._render_current_frame()

    def toggle_playback(self) -> None:
        """Toggle animation playback between playing and paused."""
        self._playing = not self._playing
        self._play_btn.setText("Pause" if self._playing else "Play")
        if self._playing:
            self._restart_timer()
        else:
            self._timer.stop()

    def _on_animation_changed(self, *, name: str) -> None:
        """Switch active animation and restart the playback timer."""
        if not name or name not in self._animations:
            return
        self._current_anim = name
        self._frame_index = 0
        self._restart_timer()
        self._render_current_frame()

    def _on_zoom_changed(self, *, text: str) -> None:
        """Update zoom factor from dropdown text (e.g. '2x')."""
        factor = int(text.removesuffix("x"))
        self._zoom = max(1, factor)
        self._render_current_frame()

    def _on_bg_changed(self, *, text: str) -> None:
        """Update preview canvas background color."""
        presets = {"Dark": "#11111b", "Gray": "#7f7f7f", "White": "#ffffff"}
        if text in presets:
            self._canvas_label.setStyleSheet(f"background-color: {presets[text]}; border: 1px solid #313244;")
            return
        if text == "Custom...":
            color = QColorDialog.getColor(parent=self)
            if color.isValid():
                self._canvas_label.setStyleSheet(f"background-color: {color.name()}; border: 1px solid #313244;")

    def _restart_timer(self) -> None:
        """Start or update the frame timer based on the current animation FPS."""
        self._timer.stop()
        if not self._playing or self._current_anim not in self._animations:
            return
        fps_raw = self._animations[self._current_anim].get("fps", 2.0)
        fps = float(fps_raw) if isinstance(fps_raw, (int, float)) else 2.0
        interval_ms = max(16, int(1000.0 / max(fps, 0.1)))
        self._timer.start(interval_ms)

    def _advance_frame(self) -> None:
        """Advance to the next frame in the current animation."""
        anim = self._animations.get(self._current_anim)
        if anim is None:
            return
        frames = anim.get("frames", [])
        if not isinstance(frames, list) or not frames:
            return
        self._frame_index = (self._frame_index + 1) % len(frames)
        self._render_current_frame()

    def _render_current_frame(self) -> None:
        """Slice and display the current 64x64 frame scaled by the zoom factor."""
        if self._composite is None:
            return
        anim = self._animations.get(self._current_anim)
        if anim is None:
            return
        frames = anim.get("frames", [])
        if not isinstance(frames, list) or not frames:
            return
        col, row = frames[self._frame_index % len(frames)]
        x = int(col) * _FRAME_SIZE
        y = int(row) * _FRAME_SIZE
        if x + _FRAME_SIZE > self._composite.width() or y + _FRAME_SIZE > self._composite.height():
            return
        frame = self._composite.copy(x, y, _FRAME_SIZE, _FRAME_SIZE)
        scaled = frame.scaled(
            _FRAME_SIZE * self._zoom,
            _FRAME_SIZE * self._zoom,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )
        self._canvas_label.setText("")
        self._canvas_label.setPixmap(scaled)
