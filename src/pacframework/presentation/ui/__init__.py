"""UI Framework package."""

from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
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
    "DialogUIProtocol",
    "InventoryUIProtocol",
    "MenuAction",
    "MenuUIProtocol",
    "UIContainer",
]
