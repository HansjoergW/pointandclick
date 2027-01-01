"""Unit tests for presentation UI protocols, models, and UIContainer."""

import pytest

from pacframework.core.inventory import InventoryManager
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.cursor_ui import DefaultCursorUI
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.models import MenuAction
from pacframework.presentation.ui.protocols import (
    CursorUIProtocol,
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)


def test_ui_protocol_conformance() -> None:
    """Verify that default UI classes implement their corresponding protocols."""
    inventory = InventoryManager()
    inv_ui = DefaultInventoryUI(inventory=inventory)
    menu_ui = DefaultMenuUI()
    dialog_ui = DefaultDialogUI()
    cursor_ui = DefaultCursorUI()

    assert isinstance(inv_ui, InventoryUIProtocol)
    assert isinstance(menu_ui, MenuUIProtocol)
    assert isinstance(dialog_ui, DialogUIProtocol)
    assert isinstance(cursor_ui, CursorUIProtocol)

    assert inv_ui.pauses_gameplay is False
    assert menu_ui.pauses_gameplay is False
    assert dialog_ui.is_modal is True
    assert dialog_ui.pauses_gameplay is False


def test_menu_action_customization() -> None:
    """Verify custom MenuAction list and execution in DefaultMenuUI."""
    executed = False

    def on_custom() -> None:
        nonlocal executed
        executed = True

    action = MenuAction(id="restart", label="Restart Game", callback=on_custom)
    menu = DefaultMenuUI(actions=[action], bar_height=40, screen_width=640, screen_height=360)

    assert len(menu.actions) == 1
    assert menu.actions[0].id == "restart"
    assert menu.actions[0].label == "Restart Game"

    menu.actions[0].callback()
    assert executed is True


@pytest.mark.constraint("F-FW-UI-HUD-005-C-002", hash="9a9ad")
def test_ui_container_injection() -> None:
    """Verify bundling subsystems in UIContainer."""
    inv_ui = DefaultInventoryUI(inventory=InventoryManager())
    menu_ui = DefaultMenuUI()
    dialog_ui = DefaultDialogUI()

    container = UIContainer(inventory_ui=inv_ui, dialog_ui=dialog_ui, menu_ui=menu_ui)
    assert container.inventory_ui is inv_ui
    assert container.dialog_ui is dialog_ui
    assert container.menu_ui is menu_ui
