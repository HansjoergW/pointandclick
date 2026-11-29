"""Game-Developer-perspective Driver facade for pacframework SDK E2E tests."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

import arcade
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    build_synthetic_game_config,
    create_synthetic_game_sandbox,
)

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events.bus import EventBus
from pacframework.presentation.commands import ChangeSceneCommand
from pacframework.presentation.views.gameplay_view import PACGameplayView

TEvent = TypeVar("TEvent")


class BootstrapAppDriver:
    """Game Developer SDK facade for testing declarative bootstrap and EventBus hooks."""

    def __init__(self, *, tmp_path: Path, slowmo_ms: int = 0) -> None:
        """Initialize an isolated SDK sandbox in ``tmp_path``.

        Args:
            tmp_path: Pytest temporary directory for sandboxed game assets.
            slowmo_ms: Optional pacing delay in milliseconds between announced steps.
        """
        self._tmp_path = tmp_path
        self._slowmo_ms = slowmo_ms
        self._assets_dir: Path | None = None
        self._config: PACGameConfig | None = None
        self._event_bus: EventBus | None = None
        self._window: arcade.Window | None = None
        self._view: PACGameplayView | None = None

    def close(self) -> None:
        """Close any Arcade window created during bootstrap."""
        if self._window is not None:
            self._window.close()
            self._window = None

    def step(self, description: str) -> None:
        """Announce an E2E scenario step and apply optional slowmo pacing."""
        if self._slowmo_ms > 0:
            print(f"  [FW-SDK-E2E] {description}", flush=True)
            time.sleep(self._slowmo_ms / 1000.0)

    def scaffold_game_config(
        self,
        *,
        starting_scene: str = "scene_primary",
        initial_items: list[str] | None = None,
    ) -> PACGameConfig:
        """Create an isolated synthetic game directory and PACGameConfig.

        Args:
            starting_scene: Initial scene ID.
            initial_items: Optional starting inventory item IDs.

        Returns:
            Configured PACGameConfig instance.
        """
        self._assets_dir = create_synthetic_game_sandbox(tmp_path=self._tmp_path)
        self._config = build_synthetic_game_config(
            assets_dir=self._assets_dir,
            starting_scene=starting_scene,
            initial_items=initial_items,
        )
        return self._config

    def create_event_bus(self) -> EventBus:
        """Create and store a custom EventBus to inject into GameContextBuilder."""
        self._event_bus = EventBus()
        return self._event_bus

    def subscribe_event(
        self,
        *,
        event_type: type[TEvent],
        handler: Callable[[TEvent], None],
    ) -> Callable[[], None]:
        """Subscribe a custom game handler on the active EventBus."""
        if self._event_bus is None:
            self._event_bus = EventBus()
        return self._event_bus.subscribe(event_type=event_type, handler=handler)

    def boot_runtime(self) -> None:
        """Assemble GameContext + PACGameplayView via builders and boot starting scene."""
        assert self._config is not None, "Call scaffold_game_config() before boot_runtime()"
        self._window = arcade.Window(
            width=self._config.window.width,
            height=self._config.window.height,
            title="PACFramework SDK E2E",
            visible=False,
        )
        headless_audio = AudioManager(driver=HeadlessAudioDriver())
        context = GameContextBuilder.build_context(
            config=self._config,
            event_bus=self._event_bus,
            audio=headless_audio,
        )
        self._view = GameEnvironmentBuilder.build_default(config=self._config, context=context)
        self._window.show_view(new_view=self._view)
        self._view.setup(starting_scene=self._config.gameplay.starting_scene)

    def transition_to_scene(self, *, scene_id: str) -> None:
        """Trigger a scene change through CommandDispatcher and ChangeSceneCommand."""
        assert self._view is not None, "Call boot_runtime() before transition_to_scene()"
        self._view.command_dispatcher.dispatch(command=ChangeSceneCommand(target_scene=scene_id))

    @property
    def current_scene_id(self) -> str:
        """Return the active scene ID after boot."""
        assert self._view is not None, "Runtime not booted"
        scene = self._view.scene_manager.current_scene
        assert scene is not None, "No active scene loaded"
        return scene.id

    @property
    def inventory_items(self) -> list[str]:
        """Return item IDs currently in the booted GameContext inventory."""
        assert self._view is not None, "Runtime not booted"
        return list(self._view.context.inventory.items)
