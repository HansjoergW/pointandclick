"""Core GameContext runtime container."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from pacframework.core.audio import AudioManager
    from pacframework.core.engine.game_config import PACGameConfig
    from pacframework.core.events.bus import EventBus
    from pacframework.core.i18n.localization_manager import LocalizationManager
    from pacframework.core.inventory import InventoryManager
    from pacframework.core.narrative.cutscene_runner import CutsceneRunner
    from pacframework.core.narrative.ink_runner import InkRunner
    from pacframework.core.registries.hotspot_action import HotspotActionRegistry
    from pacframework.core.registries.ink_event import InkEventRegistry
    from pacframework.core.registries.input import InputActionRegistry
    from pacframework.core.savegame import SaveGameManager
    from pacframework.core.scene.entities import PlayerCharacterEntity
    from pacframework.core.scene.scene_manager import SceneManager


@dataclass(kw_only=True)
class GameContext:
    """Strongly-typed runtime container holding references to all active engine subsystems."""

    config: PACGameConfig
    event_bus: EventBus
    scene_manager: SceneManager
    inventory: InventoryManager
    player: PlayerCharacterEntity
    audio: AudioManager
    save_manager: SaveGameManager
    ink_runner: InkRunner
    loc: LocalizationManager | None
    ink_event_registry: InkEventRegistry
    hotspot_action_registry: HotspotActionRegistry
    input_action_registry: InputActionRegistry
    cutscene_runner: CutsceneRunner | None = None

    def evaluate_condition_variable(self, *, var_name: str) -> bool:
        """Resolve condition variable against Ink story state or inventory fallback.

        Args:
            var_name: Name of the variable (e.g. 'has_ring', 'door_unlocked').

        Returns:
            Boolean state of the variable.
        """
        if self.ink_runner and self.ink_runner.story:
            try:
                return bool(self.ink_runner.get_variable(var_name=var_name))
            except Exception as exc:
                logger.debug("Could not resolve variable '%s' from Ink story: %s", var_name, exc)

        if var_name.startswith("has_") and self.inventory:
            item_id = var_name[4:]
            return self.inventory.has_item(item_id=item_id)

        return False
