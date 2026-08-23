"""UI Framework package."""

from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI, DialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI, InventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI, MenuUI
from pacframework.presentation.ui.models import MenuAction
from pacframework.presentation.ui.protocols import (
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)

__all__ = [
    "DefaultDialogUI",
    "DefaultInventoryUI",
    "DefaultMenuUI",
    "DialogUI",
    "DialogUIProtocol",
    "InventoryUI",
    "InventoryUIProtocol",
    "MenuAction",
    "MenuUI",
    "MenuUIProtocol",
    "UIContainer",
]
