"""Unit tests for presentation.ui.models MenuAction."""

from pacframework.presentation.ui.models import MenuAction


def test_menu_action_properties() -> None:
    """Verifies MenuAction fields and callable triggers."""
    executed = False

    def on_click() -> None:
        nonlocal executed
        executed = True

    action = MenuAction(
        id="save_game",
        label="Save Game",
        callback=on_click,
        enabled_if=lambda: True,
    )

    assert action.id == "save_game"
    assert action.label == "Save Game"
    assert action.enabled_if is not None
    assert action.enabled_if() is True

    action.callback()
    assert executed is True
