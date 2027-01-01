"""UI Framework package."""

from pacframework.presentation.ui.arcade_gui_element import ArcadeGUIElement
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.cursor_ui import DefaultCursorUI
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.hud_visibility_controller import HUDVisibilityController
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.manager import PriorityUIManager
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.models import MenuAction
from pacframework.presentation.ui.pause_dialog import PauseModalUI
from pacframework.presentation.ui.protocols import (
    CursorState,
    CursorUIProtocol,
    DialogUIProtocol,
    HoverContext,
    InventoryUIProtocol,
    MenuUIProtocol,
    UIElementProtocol,
)
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI, SaveLoadMode

__all__ = [
    "ArcadeGUIElement",
    "CursorState",
    "CursorUIProtocol",
    "DefaultCursorUI",
    "DefaultDialogUI",
    "DefaultInventoryUI",
    "DefaultMenuUI",
    "DialogUIProtocol",
    "HUDVisibilityController",
    "HoverContext",
    "InventoryUIProtocol",
    "MenuAction",
    "MenuUIProtocol",
    "PauseModalUI",
    "PriorityUIManager",
    "SaveLoadModalUI",
    "SaveLoadMode",
    "UIContainer",
    "UIElementProtocol",
]
