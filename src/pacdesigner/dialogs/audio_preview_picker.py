"""Scoped audio picker dialog with play/stop pre-play preview auditioning."""

import shutil
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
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

from pacdesigner.state.document_context import DocumentContext


class AudioPreviewPicker(QDialog):
    """Dialog browsing audio files scoped to assets/audio with play/stop preview auditioning."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        scope_dir: str = "assets/audio",
        current_asset: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Initialize AudioPreviewPicker.

        Args:
            context: DocumentContext providing project root resolution.
            scope_dir: Relative audio directory scope.
            current_asset: Currently assigned asset path if any.
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setWindowTitle(f"Select Audio Track — {scope_dir}")
        self.resize(600, 380)

        self._context: DocumentContext = context
        self._scope_dir: str = scope_dir
        self._selected_relative_path: str | None = current_asset

        self._player = QMediaPlayer(self)
        self._audio_output = QAudioOutput(self)
        self._player.setAudioOutput(self._audio_output)
        self._audio_output.setVolume(0.8)

        self._layout = QVBoxLayout(self)
        self._init_ui()
        self._populate_audio_files()

    def _init_ui(self) -> None:
        """Initialize dialog layout and audition controls."""
        # Top: List of audio files
        self._audio_list = QListWidget(self)
        self._audio_list.currentItemChanged.connect(lambda current, _: self._on_audio_selected(current=current))
        self._layout.addWidget(self._audio_list)

        # Middle: Playback controls and info
        controls_layout = QHBoxLayout()
        self._play_button = QPushButton("▶ Play Audition", self)
        self._play_button.clicked.connect(self._toggle_playback)
        controls_layout.addWidget(self._play_button)

        self._import_button = QPushButton("Import External Audio...", self)
        self._import_button.clicked.connect(self._on_import_clicked)
        controls_layout.addWidget(self._import_button)

        self._info_label = QLabel("No track selected", self)
        controls_layout.addWidget(self._info_label, stretch=1)
        self._layout.addLayout(controls_layout)

        # Bottom: OK / Cancel
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        self._button_box.accepted.connect(self._on_accepted)
        self._button_box.rejected.connect(self._on_rejected)
        self._layout.addWidget(self._button_box)

    def _get_target_dir(self) -> Path:
        """Resolve absolute filesystem path for scoped directory."""
        root = self._context.project_root or Path.cwd()
        return root / self._scope_dir

    def _populate_audio_files(self) -> None:
        """Populate list widget with audio tracks."""
        self._audio_list.clear()
        target_dir = self._get_target_dir()
        root = self._context.project_root or Path.cwd()
        if not target_dir.exists():
            return

        extensions = {".wav", ".ogg", ".mp3", ".flac"}
        selected_item: QListWidgetItem | None = None

        for item_path in sorted(target_dir.rglob("*")):
            if item_path.is_file() and item_path.suffix.lower() in extensions:
                rel_path = item_path.relative_to(root).as_posix()
                item = QListWidgetItem(item_path.name, self._audio_list)
                item.setData(100, rel_path)  # Custom user role
                if self._selected_relative_path and rel_path == self._selected_relative_path:
                    selected_item = item

        if selected_item:
            self._audio_list.setCurrentItem(selected_item)
        elif self._audio_list.count() > 0:
            self._audio_list.setCurrentRow(0)

    def _on_audio_selected(self, *, current: QListWidgetItem | None) -> None:
        """Handle selection change."""
        self._stop_playback()
        if not current:
            self._selected_relative_path = None
            self._info_label.setText("No track selected")
            return

        rel_path = current.data(100)
        self._selected_relative_path = str(rel_path)
        self._info_label.setText(f"Track: <b>{self._selected_relative_path}</b>")

    def _toggle_playback(self) -> None:
        """Toggle playback of selected audio track."""
        if self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self._stop_playback()
            return

        if not self._selected_relative_path:
            return

        root = self._context.project_root or Path.cwd()
        abs_path = root / self._selected_relative_path
        if abs_path.is_file():
            self._player.setSource(QUrl.fromLocalFile(str(abs_path)))
            self._player.play()
            self._play_button.setText("⏹ Stop Audition")

    def _stop_playback(self) -> None:
        """Stop audio audition."""
        if self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self._player.stop()
        self._play_button.setText("▶ Play Audition")

    def _on_import_clicked(self) -> None:
        """Import external audio track."""
        self._stop_playback()
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select External Audio File to Import",
            "",
            "Audio (*.wav *.ogg *.mp3 *.flac)",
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
        self._populate_audio_files()

    def _on_accepted(self) -> None:
        """Stop playback and accept dialog."""
        self._stop_playback()
        self.accept()

    def _on_rejected(self) -> None:
        """Stop playback and reject dialog."""
        self._stop_playback()
        self.reject()

    def get_selected_asset(self) -> str | None:
        """Return selected relative project audio path."""
        return self._selected_relative_path
