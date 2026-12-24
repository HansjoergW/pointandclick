"""Unit tests for InspectorSpinBox and InspectorDoubleSpinBox manual editing behavior."""

from __future__ import annotations

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QValidator
from pytestqt.qtbot import QtBot

from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox


class TestInspectorSpinBox:
    """Verify integer spinbox keyboard tracking, validation, and commit behavior."""

    def test_defaults_disable_keyboard_tracking(self, qtbot: QtBot) -> None:
        """Keyboard tracking is disabled so typing does not fire valueChanged per keystroke."""
        spin = InspectorSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(-500, 500)
        spin.setValue(100)

        assert spin.keyboardTracking() is False

        changes: list[int] = []
        spin.valueChanged.connect(lambda val: changes.append(val))

        line_edit = spin.lineEdit()
        assert line_edit is not None
        line_edit.selectAll()
        qtbot.keyClicks(line_edit, "250")
        assert changes == []

        qtbot.keyClick(line_edit, Qt.Key.Key_Return)
        assert spin.value() == 250
        assert changes == [250]

    def test_backspace_clearing_and_negative_intermediate_states(self, qtbot: QtBot) -> None:
        """Empty string, lone '-', and out-of-range typing states are accepted as Intermediate."""
        spin = InspectorSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(-100, 100)
        spin.setValue(42)

        assert spin.validate("", 0)[0] == QValidator.State.Intermediate
        assert spin.validate("-", 1)[0] == QValidator.State.Intermediate
        assert spin.validate("500", 3)[0] == QValidator.State.Intermediate
        assert spin.validate("42", 2)[0] == QValidator.State.Acceptable
        assert spin.validate("abc", 3)[0] == QValidator.State.Invalid

        # Clearing restores previous committed value on fixup
        assert spin.fixup("") == "42"
        assert spin.fixup("-") == "42"
        # Out-of-range input clamps on fixup
        assert spin.fixup("500") == "100"
        assert spin.fixup("-999") == "-100"

    def test_non_negative_range_rejects_minus_sign(self, qtbot: QtBot) -> None:
        """Spinbox with minimum >= 0 rejects leading '-'."""
        spin = InspectorSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(0, 100)

        assert spin.validate("-", 1)[0] == QValidator.State.Invalid
        assert spin.validate("-5", 2)[0] == QValidator.State.Invalid


class TestInspectorDoubleSpinBox:
    """Verify float spinbox dual decimal separator, extra decimal insertion, and commit behavior."""

    def test_accepts_both_dot_and_comma_and_commits_on_enter(self, qtbot: QtBot) -> None:
        """Both '.' and ',' work as decimal separators and normalize on commit."""
        spin = InspectorDoubleSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(0.01, 100.0)
        spin.setDecimals(2)
        spin.setValue(1.0)

        assert spin.keyboardTracking() is False

        changes: list[float] = []
        spin.valueChanged.connect(lambda val: changes.append(val))

        line_edit = spin.lineEdit()
        assert line_edit is not None

        # Type with comma separator
        line_edit.selectAll()
        qtbot.keyClicks(line_edit, "2,75")
        assert changes == []
        qtbot.keyClick(line_edit, Qt.Key.Key_Return)
        assert spin.value() == pytest.approx(2.75)
        assert line_edit.text() == "2.75"

        # Type with dot separator
        line_edit.selectAll()
        qtbot.keyClicks(line_edit, "3.25")
        qtbot.keyClick(line_edit, Qt.Key.Key_Return)
        assert spin.value() == pytest.approx(3.25)
        assert line_edit.text() == "3.25"

    def test_allows_inserting_digits_when_decimals_already_full(self, qtbot: QtBot) -> None:
        """Inserting digits into '1.00' is permitted as Intermediate and rounds on commit."""
        spin = InspectorDoubleSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(0.0, 100.0)
        spin.setDecimals(2)
        spin.setValue(1.0)

        assert spin.validate("1.500", 3)[0] == QValidator.State.Intermediate
        assert spin.validate("1,500", 3)[0] == QValidator.State.Intermediate
        assert spin.valueFromText("1.506") == pytest.approx(1.51)
        assert spin.fixup("1,506") == "1.51"

        line_edit = spin.lineEdit()
        assert line_edit is not None
        line_edit.setCursorPosition(2)  # Right after "1."
        qtbot.keyClick(line_edit, Qt.Key.Key_5)
        assert line_edit.text() == "1.500"
        qtbot.keyClick(line_edit, Qt.Key.Key_Return)
        assert spin.value() == pytest.approx(1.5)
        assert line_edit.text() == "1.50"

    def test_clearing_trailing_dot_and_invalid_inputs(self, qtbot: QtBot) -> None:
        """Backspace/Delete clearing and trailing separators are Intermediate; double dots are Invalid."""
        spin = InspectorDoubleSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(-10.0, 10.0)
        spin.setDecimals(2)
        spin.setValue(1.25)

        assert spin.validate("", 0)[0] == QValidator.State.Intermediate
        assert spin.validate("-", 1)[0] == QValidator.State.Intermediate
        assert spin.validate(".", 1)[0] == QValidator.State.Intermediate
        assert spin.validate(",", 1)[0] == QValidator.State.Intermediate
        assert spin.validate("1.", 2)[0] == QValidator.State.Intermediate
        assert spin.validate("1,", 2)[0] == QValidator.State.Intermediate
        assert spin.validate("1..2", 4)[0] == QValidator.State.Invalid
        assert spin.validate("1,2.3", 5)[0] == QValidator.State.Invalid
        assert spin.validate("abc", 3)[0] == QValidator.State.Invalid

        assert spin.fixup("") == "1.25"
        assert spin.fixup("99.9") == "10.00"
        assert spin.fixup("-99.9") == "-10.00"

    def test_spinner_step_up_updates_immediately(self, qtbot: QtBot) -> None:
        """Spinner stepping (buttons / arrows) still emits valueChanged immediately."""
        spin = InspectorDoubleSpinBox()
        qtbot.addWidget(spin)
        spin.setRange(0.0, 10.0)
        spin.setSingleStep(0.5)
        spin.setValue(1.0)

        changes: list[float] = []
        spin.valueChanged.connect(lambda val: changes.append(val))

        spin.stepUp()
        assert spin.value() == pytest.approx(1.5)
        assert changes == [pytest.approx(1.5)]
