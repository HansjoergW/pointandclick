"""Unit tests for UIContainer encapsulation."""

from unittest.mock import MagicMock

from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.protocols import (
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)


def test_ui_container_holding() -> None:
    """Verifies that UIContainer correctly bundles inventory, dialog, and menu protocols."""
    inv = MagicMock(spec=InventoryUIProtocol)
    dlg = MagicMock(spec=DialogUIProtocol)
    menu = MagicMock(spec=MenuUIProtocol)

    container = UIContainer(inventory_ui=inv, dialog_ui=dlg, menu_ui=menu)

    assert container.inventory_ui is inv
    assert container.dialog_ui is dlg
    assert container.menu_ui is menu
