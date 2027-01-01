"""UI Container for grouping presentation layer UI subsystems."""

from dataclasses import dataclass

from pacframework.presentation.ui.protocols import (
    CursorUIProtocol,
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)


@dataclass
class UIContainer:
    """Encapsulates active presentation UI components for a gameplay view."""

    inventory_ui: InventoryUIProtocol
    dialog_ui: DialogUIProtocol
    menu_ui: MenuUIProtocol | None = None
    cursor_ui: CursorUIProtocol | None = None
