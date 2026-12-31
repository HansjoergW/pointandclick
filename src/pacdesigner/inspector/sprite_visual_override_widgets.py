"""Reusable inherit/override row widgets for Sprite-Sheet Manifest visual properties."""

import shiboken6
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QToolButton,
    QWidget,
)

from pacdesigner.inspector.numeric_spinbox import InspectorSpinBox

_HINT_INHERITED_STYLE = "color: #6b7280; font-style: italic;"
_HINT_OVERRIDE_STYLE = "color: #2563eb; font-weight: 600;"


class OverrideCheckBoxRow(QWidget):
    """Checkbox row displaying inherited/overridden state with a Reset-to-Inherit button."""

    override_toggled = Signal(bool)
    reset_requested = Signal()

    def __init__(self, *, label: str, parent: QWidget | None = None) -> None:
        """Initialize OverrideCheckBoxRow.

        Args:
            label: Checkbox display text.
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self._override_value: bool | None = None
        self._supports_inherit: bool = True

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.checkbox = QCheckBox(label, self)
        self.checkbox.toggled.connect(lambda checked: self._on_checkbox_toggled(checked=checked))
        layout.addWidget(self.checkbox)

        self.status_label = QLabel("", self)
        layout.addWidget(self.status_label)

        self.reset_button = QToolButton(self)
        self.reset_button.setText("↺")
        self.reset_button.setToolTip("Reset to inherited Sprite-Sheet Manifest default")
        self.reset_button.clicked.connect(self.reset_requested.emit)
        layout.addWidget(self.reset_button)

        layout.addStretch()

    def _on_checkbox_toggled(self, *, checked: bool) -> None:
        """Emit override_toggled when the user toggles the checkbox."""
        self.override_toggled.emit(bool(checked))

    def sync_state(
        self,
        *,
        override_value: bool | None,
        inherited_value: bool,
        supports_inherit: bool = True,
    ) -> None:
        """Synchronize checkbox, status hint, and reset button without emitting signals.

        Args:
            override_value: Scene-level override value, or ``None`` when inheriting.
            inherited_value: Effective default value from the Sprite-Sheet Manifest or engine fallback.
            supports_inherit: Whether this target supports manifest inheritance indicators.
        """
        if not shiboken6.isValid(self):
            return
        self._override_value = override_value
        self._supports_inherit = supports_inherit
        effective = override_value if override_value is not None else inherited_value
        is_overridden = supports_inherit and override_value is not None

        self.checkbox.blockSignals(True)
        self.checkbox.setChecked(effective)
        self.checkbox.blockSignals(False)

        self.status_label.setVisible(supports_inherit)
        if supports_inherit:
            self.status_label.setText("(Override)" if is_overridden else "(Inherited)")
            self.status_label.setStyleSheet(_HINT_OVERRIDE_STYLE if is_overridden else _HINT_INHERITED_STYLE)
        self.reset_button.setVisible(is_overridden)
        self.reset_button.setEnabled(is_overridden)


class OverrideSpinBoxRow(QWidget):
    """Integer spinbox row displaying inherited/overridden state with two-tier dispatch and Reset button."""

    preview_changed = Signal(int)
    override_committed = Signal(int, object)
    reset_requested = Signal()

    def __init__(
        self,
        *,
        minimum: int = -9999,
        maximum: int = 9999,
        step: int = 1,
        tooltip: str = "",
        parent: QWidget | None = None,
    ) -> None:
        """Initialize OverrideSpinBoxRow.

        Args:
            minimum: Minimum integer value for the spinbox.
            maximum: Maximum integer value for the spinbox.
            step: Single-step increment for spinner arrows.
            tooltip: Optional tooltip applied to the spinbox.
            parent: Optional parent Qt widget.
        """
        super().__init__(parent)
        self._override_value: int | None = None
        self._inherited_value: int = 0
        self._supports_inherit: bool = True
        self._has_preview_baseline: bool = False
        self._preview_baseline: int | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.spinbox = InspectorSpinBox(parent=self)
        self.spinbox.setRange(minimum, maximum)
        self.spinbox.setSingleStep(step)
        if tooltip:
            self.spinbox.setToolTip(tooltip)
        self.spinbox.valueChanged.connect(lambda val: self._on_value_changed(value=val))
        self.spinbox.editingFinished.connect(self._on_editing_finished)
        layout.addWidget(self.spinbox)

        self.status_label = QLabel("", self)
        layout.addWidget(self.status_label)

        self.reset_button = QToolButton(self)
        self.reset_button.setText("↺")
        self.reset_button.setToolTip("Reset to inherited Sprite-Sheet Manifest default")
        self.reset_button.clicked.connect(self.reset_requested.emit)
        layout.addWidget(self.reset_button)

        layout.addStretch()

    def _on_value_changed(self, *, value: int) -> None:
        """Capture baseline once per edit gesture and emit live preview_changed."""
        if not self._has_preview_baseline:
            self._preview_baseline = self._override_value
            self._has_preview_baseline = True
        self.preview_changed.emit(int(value))

    def _on_editing_finished(self) -> None:
        """Commit value change with captured baseline, skipping no-op focus-out events."""
        current_val = int(self.spinbox.value())
        if self._has_preview_baseline:
            old_val = self._preview_baseline
            self._has_preview_baseline = False
            self._preview_baseline = None
            if old_val == current_val:
                return
            self.override_committed.emit(current_val, old_val)
            return

        effective = self._override_value if self._override_value is not None else self._inherited_value
        if current_val == effective:
            return
        self.override_committed.emit(current_val, self._override_value)

    def sync_state(
        self,
        *,
        override_value: int | None,
        inherited_value: int,
        supports_inherit: bool = True,
    ) -> None:
        """Synchronize spinbox, status hint, and reset button without emitting signals.

        Args:
            override_value: Scene-level override value, or ``None`` when inheriting.
            inherited_value: Effective default value from the Sprite-Sheet Manifest or engine fallback.
            supports_inherit: Whether this target supports manifest inheritance indicators.
        """
        if not shiboken6.isValid(self):
            return
        self._override_value = override_value
        self._inherited_value = inherited_value
        self._supports_inherit = supports_inherit
        self._has_preview_baseline = False
        self._preview_baseline = None

        effective = override_value if override_value is not None else inherited_value
        is_overridden = supports_inherit and override_value is not None

        self.spinbox.blockSignals(True)
        self.spinbox.setValue(effective)
        self.spinbox.blockSignals(False)

        self.status_label.setVisible(supports_inherit)
        if supports_inherit:
            self.status_label.setText("(Override)" if is_overridden else "(Inherited)")
            self.status_label.setStyleSheet(_HINT_OVERRIDE_STYLE if is_overridden else _HINT_INHERITED_STYLE)
        self.reset_button.setVisible(is_overridden)
        self.reset_button.setEnabled(is_overridden)


__all__ = [
    "OverrideCheckBoxRow",
    "OverrideSpinBoxRow",
]
