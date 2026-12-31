"""Unit tests for OverrideCheckBoxRow and OverrideSpinBoxRow inspector widgets."""

from typing import Any

from pytestqt.qtbot import QtBot

from pacdesigner.inspector.sprite_visual_override_widgets import (
    OverrideCheckBoxRow,
    OverrideSpinBoxRow,
)


def test_override_checkbox_row_inherit_override_and_reset(qtbot: QtBot) -> None:
    """OverrideCheckBoxRow displays inherited/override hints, hides reset when inherited, and emits signals."""
    row = OverrideCheckBoxRow(label="Render drop shadow")
    qtbot.addWidget(row)
    row.show()

    toggled: list[bool] = []
    resets: list[bool] = []
    row.override_toggled.connect(toggled.append)
    row.reset_requested.connect(lambda: resets.append(True))

    # Inherited state (override_value=None, inherited_value=True)
    row.sync_state(override_value=None, inherited_value=True, supports_inherit=True)
    assert row.checkbox.isChecked() is True
    assert row.status_label.text() == "(Inherited)"
    assert not row.status_label.isHidden()
    assert row.reset_button.isHidden()
    assert row.reset_button.isEnabled() is False
    assert toggled == []

    # User toggles off -> emits override_toggled(False)
    row.checkbox.setChecked(False)
    assert toggled == [False]

    # Overridden state (override_value=False)
    row.sync_state(override_value=False, inherited_value=True, supports_inherit=True)
    assert row.checkbox.isChecked() is False
    assert row.status_label.text() == "(Override)"
    assert not row.reset_button.isHidden()
    assert row.reset_button.isEnabled() is True

    # Clicking reset emits reset_requested
    row.reset_button.click()
    assert resets == [True]

    # Non-inheriting mode hides hint and reset button
    row.sync_state(override_value=True, inherited_value=False, supports_inherit=False)
    assert row.checkbox.isChecked() is True
    assert row.status_label.isHidden()
    assert row.reset_button.isHidden()


def test_override_spinbox_row_two_tier_preview_commit_and_noop_focus(qtbot: QtBot) -> None:
    """OverrideSpinBoxRow skips no-op focus-out, captures None baseline on preview, and supports reset."""
    row = OverrideSpinBoxRow(minimum=-999, maximum=999, step=1, tooltip="Offset")
    qtbot.addWidget(row)
    row.show()

    previews: list[int] = []
    commits: list[tuple[int, Any]] = []
    resets: list[bool] = []
    row.preview_changed.connect(previews.append)
    row.override_committed.connect(lambda val, old: commits.append((val, old)))
    row.reset_requested.connect(lambda: resets.append(True))

    # Inherited state (override=None, inherited=10)
    row.sync_state(override_value=None, inherited_value=10, supports_inherit=True)
    assert row.spinbox.value() == 10
    assert row.status_label.text() == "(Inherited)"
    assert row.reset_button.isHidden()

    # Focus-out without editing must NOT create a phantom override
    row.spinbox.editingFinished.emit()
    assert previews == []
    assert commits == []

    # Two-tier spinner adjustment: valueChanged (preview) then editingFinished (commit with None baseline)
    row.spinbox.setValue(14)
    row.spinbox.setValue(16)
    assert previews == [14, 16]
    assert commits == []

    row.spinbox.editingFinished.emit()
    assert commits == [(16, None)]

    # Sync overridden state -> shows (Override) and active reset button
    row.sync_state(override_value=16, inherited_value=10, supports_inherit=True)
    assert row.status_label.text() == "(Override)"
    assert not row.reset_button.isHidden()
    assert row.reset_button.isEnabled() is True

    row.reset_button.click()
    assert resets == [True]
