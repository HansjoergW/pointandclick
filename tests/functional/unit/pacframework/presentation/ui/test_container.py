"""Unit tests for UIContainer encapsulation."""

from unittest.mock import MagicMock

from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.protocols import (
    CursorUIProtocol,
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)


def test_ui_container_holding() -> None:
    """Verifies that UIContainer correctly bundles inventory, dialog, menu, and cursor protocols."""
    inv = MagicMock(spec=InventoryUIProtocol)
    dlg = MagicMock(spec=DialogUIProtocol)
    menu = MagicMock(spec=MenuUIProtocol)
    cursor = MagicMock(spec=CursorUIProtocol)

    container = UIContainer(inventory_ui=inv, dialog_ui=dlg, menu_ui=menu, cursor_ui=cursor)

    assert container.inventory_ui is inv
    assert container.dialog_ui is dlg
    assert container.menu_ui is menu
    assert container.cursor_ui is cursor
