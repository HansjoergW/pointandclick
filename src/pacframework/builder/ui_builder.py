"""UI Builder assembling game interface components, modal dialogs, and HUD container."""

from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.core.events import (
    DialogType,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    PauseStateChangedEvent,
    SaveGameRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.cursor_ui import DefaultCursorUI
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.manager import PriorityUIManager
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.pause_dialog import PauseModalUI
from pacframework.presentation.ui.protocols import (
    CursorUIProtocol,
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI


class GameUIBuilder:
    """Builder utility assembling and registering UI components for PACGameplayView."""

    @classmethod
    def build_ui(
        cls,
        *,
        config: PACGameConfig,
        context: GameContext,
        ui_manager: PriorityUIManager,
        ui: UIContainer | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        menu_ui: MenuUIProtocol | None = None,
        cursor_ui: CursorUIProtocol | None = None,
    ) -> tuple[SaveLoadModalUI, PauseModalUI, UIContainer]:
        """Assemble modal dialogs and UI container elements, registering them with the UI manager.

        Args:
            config: Complete game configuration profile.
            context: Populated GameContext containing engine subsystems.
            ui_manager: Target PriorityUIManager where modal and bar elements are registered.
            ui: Optional pre-assembled UIContainer holding presentation bars.
            dialog_ui: Optional custom DialogUIProtocol instance.
            inventory_ui: Optional custom InventoryUIProtocol instance.
            menu_ui: Optional custom MenuUIProtocol instance.
            cursor_ui: Optional custom CursorUIProtocol instance.

        Returns:
            Tuple of (save_load_dialog, pause_dialog, ui_container).
        """

        def _handle_dialog_close() -> None:
            if ui_manager.has_active_modal():
                ui_manager.pop_modal()

        save_load_dialog = SaveLoadModalUI(
            save_manager=context.save_manager,
            screen_width=config.virtual_width,
            screen_height=config.virtual_height,
            loc=context.loc,
            on_save_slot=lambda slot_id: context.event_bus.publish(event=SaveGameRequestedEvent(slot_id=slot_id)),
            on_load_slot=lambda slot_id: context.event_bus.publish(event=LoadGameRequestedEvent(slot_id=slot_id)),
            on_close=_handle_dialog_close,
        )

        def _handle_pause_close() -> None:
            context.event_bus.publish(event=PauseStateChangedEvent(is_paused=False))
            _handle_dialog_close()

        pause_dialog = PauseModalUI(
            screen_width=config.virtual_width,
            screen_height=config.virtual_height,
            loc=context.loc,
            on_close=_handle_pause_close,
        )

        allow_menu = config.gameplay.allow_menu

        resolved_cursor_ui: CursorUIProtocol | None
        if ui is not None:
            resolved_dialog_ui = ui.dialog_ui
            resolved_inventory_ui = ui.inventory_ui
            resolved_menu_ui = ui.menu_ui if allow_menu else None
            resolved_cursor_ui = ui.cursor_ui if ui.cursor_ui is not None else cursor_ui
        else:
            resolved_dialog_ui = dialog_ui or DefaultDialogUI(
                box_height=90, margin=10, screen_width=config.virtual_width, loc=context.loc
            )
            resolved_inventory_ui = inventory_ui or DefaultInventoryUI(
                inventory=context.inventory,
                bar_height=45,
                slot_width=110,
                screen_size=(config.virtual_width, config.virtual_height),
                loc=context.loc,
                event_bus=context.event_bus,
            )
            resolved_menu_ui = (
                menu_ui
                or DefaultMenuUI(
                    bar_height=35,
                    screen_width=config.virtual_width,
                    screen_height=config.virtual_height,
                    loc=context.loc,
                    on_save=lambda: context.event_bus.publish(
                        event=OpenDialogRequestedEvent(dialog_type=DialogType.SAVE)
                    ),
                    on_load=lambda: context.event_bus.publish(
                        event=OpenDialogRequestedEvent(dialog_type=DialogType.LOAD)
                    ),
                    on_pause=lambda: context.event_bus.publish(event=TogglePauseRequestedEvent()),
                    on_action_sound=lambda: (
                        context.audio.play_ui(file_path=config.resolve_asset_path(path_str=config.audio.ui_click_sound))
                        if context.audio and config.audio.ui_click_sound
                        else None
                    ),
                )
                if allow_menu
                else None
            )
            resolved_cursor_ui = cursor_ui or DefaultCursorUI(
                config=config.cursor,
                assets_dir=config.assets_dir,
                screen_size=(config.virtual_width, config.virtual_height),
                interaction_mode=config.gameplay.interaction_mode,
            )

        ui_manager.register_element(element=resolved_inventory_ui)
        if resolved_menu_ui is not None:
            ui_manager.register_element(element=resolved_menu_ui)
        ui_manager.register_element(element=resolved_dialog_ui)
        ui_manager.register_element(element=save_load_dialog)
        if allow_menu:
            ui_manager.register_element(element=pause_dialog)
        if resolved_cursor_ui is not None:
            ui_manager.register_element(element=resolved_cursor_ui)

        ui_container = UIContainer(
            inventory_ui=resolved_inventory_ui,
            dialog_ui=resolved_dialog_ui,
            menu_ui=resolved_menu_ui,
            cursor_ui=resolved_cursor_ui,
        )
        return save_load_dialog, pause_dialog, ui_container
