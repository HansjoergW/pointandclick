"""Game-Developer-perspective Driver facade for pacframework SDK E2E tests."""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeVar

import arcade
import yaml
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    build_synthetic_game_config,
    create_synthetic_game_sandbox,
)

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.engine.game_config import MainMenuConfig, PACGameConfig
from pacframework.core.events.bus import EventBus
from pacframework.core.registries.hotspot_action import HotspotActionHandler, hotspot_action_registry
from pacframework.presentation.commands import ChangeSceneCommand
from pacframework.presentation.ui.arcade_gui_element import ArcadeGUIElement
from pacframework.presentation.ui.protocols import UIElementProtocol
from pacframework.presentation.views import MainMenuViewFactory, MainMenuViewProtocol, PACMainMenuView
from pacframework.presentation.views.gameplay_view import PACGameplayView

TEvent = TypeVar("TEvent")


class RecordingCustomGUIElement(ArcadeGUIElement):
    """Custom ArcadeGUIElement recording update, draw, and mouse press lifecycle calls."""

    def __init__(
        self,
        *,
        priority: int = 250,
        name: str = "custom",
        consume_clicks: bool = True,
        order_log: list[str] | None = None,
    ) -> None:
        super().__init__(priority=priority, is_visible=True, is_modal=False)
        self.name = name
        self.consume_clicks = consume_clicks
        self.order_log = order_log
        self.update_calls: int = 0
        self.draw_calls: int = 0
        self.mouse_press_calls: int = 0

    def update(self, *, delta_time: float) -> None:
        """Record update ticks and delegate to ArcadeGUIElement."""
        self.update_calls += 1
        super().update(delta_time=delta_time)

    def on_draw(self) -> None:
        """Record draw order and delegate to ArcadeGUIElement."""
        self.draw_calls += 1
        if self.order_log is not None:
            self.order_log.append(f"draw:{self.name}")
        super().on_draw()

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Record mouse press and optionally consume the click at high priority."""
        self.mouse_press_calls += 1
        if self.order_log is not None:
            self.order_log.append(f"press:{self.name}")
        super().on_mouse_press(x=x, y=y, button=button, modifiers=modifiers)
        return self.consume_clicks


class RecordingCustomMainMenuView(arcade.View):
    """Custom startup main menu Arcade view for testing GameEnvironmentBuilder.with_main_menu_view."""

    def __init__(self, *, context: Any, on_play: Any, on_load_slot: Any, on_quit: Any) -> None:
        """Initialize the custom startup menu view."""
        super().__init__()
        self.context = context
        self.on_play = on_play
        self.on_load_slot = on_load_slot
        self.on_quit = on_quit

    def setup(self) -> None:
        """No-op setup hook conforming to MainMenuViewProtocol."""


class RecordingCustomCursorUI:
    """Custom CursorUIProtocol implementation recording state and pointer updates."""

    def __init__(self) -> None:
        """Initialize recording cursor overlay."""
        self.states: list[str] = []
        self.pointer_positions: list[tuple[float, float]] = []
        self.is_in_window: bool = False

    @property
    def priority(self) -> int:
        """Top visual draw priority."""
        return 1000

    @property
    def is_visible(self) -> bool:
        """Visible while pointer is inside window."""
        return self.is_in_window

    @property
    def is_modal(self) -> bool:
        """Cursor is never modal."""
        return False

    @property
    def pauses_gameplay(self) -> bool:
        """Cursor never pauses gameplay."""
        return False

    def update(self, *, delta_time: float) -> None:
        """No-op frame update."""
        del delta_time

    def on_draw(self) -> None:
        """No-op draw."""

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Never consume mouse press."""
        del x, y, button, modifiers
        return False

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Never consume mouse release."""
        del x, y, button, modifiers
        return False

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Never consume mouse motion."""
        del x, y, dx, dy
        return False

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Never consume key press."""
        del symbol, modifiers
        return False

    def set_cursor_state(self, *, state: Any, hover: Any = None) -> None:
        """Record cursor state updates."""
        del hover
        self.states.append(str(state))

    def set_pointer_position(self, *, position: Any) -> None:
        """Record pointer position updates."""
        self.pointer_positions.append((float(position.x), float(position.y)))

    def set_pointer_in_window(self, *, in_window: bool) -> None:
        """Record window enter/leave transitions."""
        self.is_in_window = in_window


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
        self._registered_hotspot_prefixes: list[tuple[str, HotspotActionHandler | None]] = []

    def close(self) -> None:
        """Close any Arcade window created during bootstrap and restore modified registries."""
        for prefix, previous_handler in reversed(self._registered_hotspot_prefixes):
            if previous_handler is None:
                hotspot_action_registry._handlers.pop(prefix, None)  # pyright: ignore[reportPrivateUsage]
            else:
                hotspot_action_registry._handlers[prefix] = previous_handler  # pyright: ignore[reportPrivateUsage]
        self._registered_hotspot_prefixes.clear()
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

    def scaffold_i18n_languages(self) -> None:
        """Write minimal English and German i18n catalogs into the synthetic sandbox."""
        assert self._assets_dir is not None, "Call scaffold_game_config() before scaffold_i18n_languages()"
        assert self._config is not None, "Call scaffold_game_config() before scaffold_i18n_languages()"
        i18n_dir = self._assets_dir / "shared" / "i18n"
        (i18n_dir / "en").mkdir(parents=True, exist_ok=True)
        (i18n_dir / "de").mkdir(parents=True, exist_ok=True)
        (i18n_dir / "i18n_manifest.yaml").write_text(
            "default_language: en\n"
            "languages:\n"
            "  - code: en\n"
            "    name: English\n"
            "    english_name: English\n"
            "  - code: de\n"
            "    name: Deutsch\n"
            "    english_name: German\n",
            encoding="utf-8",
        )
        (i18n_dir / "en" / "ui.yaml").write_text(
            "ui.menu.play: Play\nui.menu.load: Load\nui.menu.quit: Quit\nui.menu.language: 'Language: English'\n",
            encoding="utf-8",
        )
        (i18n_dir / "de" / "ui.yaml").write_text(
            "ui.menu.play: Spielen\nui.menu.load: Laden\nui.menu.quit: Beenden\nui.menu.language: 'Sprache: Deutsch'\n",
            encoding="utf-8",
        )
        self._config = self._config.model_copy(
            update={"i18n": self._config.i18n.model_copy(update={"i18n_dir": i18n_dir})}
        )

    def create_event_bus(self) -> EventBus:
        """Create and store a custom EventBus to inject into GameContextBuilder."""
        self._event_bus = EventBus()
        return self._event_bus

    def subscribe_event(
        self,
        *,
        event_type: type[TEvent],
        handler: Callable[[TEvent], None],
        priority: int = 0,
    ) -> Callable[[], None]:
        """Subscribe a custom game handler on the active EventBus with optional priority."""
        if self._event_bus is None:
            self._event_bus = EventBus()
        return self._event_bus.subscribe(event_type=event_type, handler=handler, priority=priority)

    def boot_runtime(self, *, use_fluent_builder: bool = False) -> None:
        """Assemble GameContext + PACGameplayView via builders and boot starting scene."""
        assert self._config is not None, "Call scaffold_game_config() before boot_runtime()"
        if self._window is None:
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
        if use_fluent_builder:
            self._view = GameEnvironmentBuilder(config=self._config).build(context=context)
        else:
            self._view = GameEnvironmentBuilder.build_default(config=self._config, context=context)
        self._window.show_view(new_view=self._view)
        self._view.setup(starting_scene=self._config.gameplay.starting_scene)

    def boot_start_view(
        self,
        *,
        main_menu: MainMenuConfig | None = None,
        main_menu_factory: MainMenuViewFactory | None = None,
    ) -> arcade.View:
        """Boot the startup view via GameEnvironmentBuilder.build_start_view()."""
        assert self._config is not None, "Call scaffold_game_config() before boot_start_view()"
        if main_menu is not None:
            self._config = self._config.model_copy(update={"main_menu": main_menu})
        if self._window is None:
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
        builder = GameEnvironmentBuilder.create(config=self._config)
        if main_menu_factory is not None:
            builder = builder.with_main_menu_view(main_menu_factory=main_menu_factory)
        start_view = builder.build_start_view(context=context)
        self._window.show_view(new_view=start_view)
        if isinstance(start_view, (PACGameplayView, MainMenuViewProtocol)):
            start_view.setup()
        if isinstance(start_view, PACGameplayView):
            self._view = start_view
        return start_view

    def boot_runtime_with_custom_cursor(self, *, cursor_ui: Any) -> PACGameplayView:
        """Boot PACGameplayView substituting a custom CursorUIProtocol via GameEnvironmentBuilder."""
        assert self._config is not None, "Call scaffold_game_config() first"
        if self._window is None:
            self._window = arcade.Window(
                width=self._config.window.width,
                height=self._config.window.height,
                title=self._config.window.title,
                visible=False,
            )
        headless_audio = AudioManager(driver=HeadlessAudioDriver())
        context = GameContextBuilder.build_context(config=self._config, audio=headless_audio)
        view = (
            GameEnvironmentBuilder.create(config=self._config)
            .with_cursor_ui(cursor_ui=cursor_ui)
            .build(context=context)
        )
        self._window.show_view(new_view=view)
        view.setup()
        self._view = view
        return view

    def move_mouse_screen(self, *, x: float, y: float) -> None:
        """Dispatch a screen-space mouse motion event to the active gameplay view."""
        assert self._view is not None, "Runtime not booted"
        self._view.on_mouse_motion(x, y, 1.0, 1.0)

    @property
    def active_view(self) -> arcade.View | None:
        """Return the currently active Arcade view on the headless window."""
        return self._window.current_view if self._window is not None else None

    @property
    def main_menu_view(self) -> PACMainMenuView:
        """Return the active PACMainMenuView, asserting it is currently displayed."""
        current = self.active_view
        assert isinstance(current, PACMainMenuView), f"Expected PACMainMenuView, got {type(current).__name__}"
        return current

    def click_main_menu_button(self, *, action_id: str) -> None:
        """Click a named button on the active PACMainMenuView."""
        menu_view = self.main_menu_view
        bx, by = menu_view.get_button_center(action_id=action_id)
        menu_view.on_mouse_press(int(bx), int(by), arcade.MOUSE_BUTTON_LEFT, 0)
        if isinstance(self.active_view, PACGameplayView):
            self._view = self.active_view

    def press_main_menu_key(self, *, key_name: str) -> None:
        """Dispatch a named key press (e.g. 'ESCAPE', 'DOWN', 'ENTER') to the active PACMainMenuView."""
        symbol = getattr(arcade.key, key_name.upper())
        self.main_menu_view.on_key_press(symbol, 0)
        if isinstance(self.active_view, PACGameplayView):
            self._view = self.active_view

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

    def write_config_file(
        self,
        *,
        filename: str = "game_config.yaml",
        fmt: str = "yaml",
        assets_dir: Path | None = None,
        starting_scene: str = "scene_primary",
        overrides: dict[str, Any] | None = None,
        raw_content: str | None = None,
    ) -> Path:
        """Write a declarative PACGameConfig YAML or JSON file into the tmp_path sandbox.

        Args:
            filename: Target config filename under ``tmp_path``.
            fmt: Serialization format (``"yaml"`` or ``"json"``).
            assets_dir: Optional pre-created sandbox assets path; creates one if omitted.
            starting_scene: Starting scene ID to write into ``gameplay.starting_scene``.
            overrides: Optional top-level dictionary overrides merged into the config payload.
            raw_content: Optional raw text to write verbatim (for malformed config boundary tests).

        Returns:
            Path to the written configuration file.
        """
        config_path = self._tmp_path / filename
        if raw_content is not None:
            config_path.write_text(raw_content, encoding="utf-8", newline="\n")
            return config_path

        if assets_dir is None:
            if self._assets_dir is None:
                self._assets_dir = create_synthetic_game_sandbox(tmp_path=self._tmp_path)
            assets_dir = self._assets_dir

        payload: dict[str, Any] = {
            "assets": {
                "assets_dir": str(assets_dir),
            },
            "window": {"width": 640, "height": 360},
            "resolution": {"virtual_width": 640, "virtual_height": 360},
            "gameplay": {"starting_scene": starting_scene},
        }
        if overrides:
            for key, value in overrides.items():
                if isinstance(value, dict) and isinstance(payload.get(key), dict):
                    payload[key].update(value)
                else:
                    payload[key] = value

        if fmt.lower() == "json":
            config_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
        else:
            config_path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8", newline="\n")
        return config_path

    def load_config_from_file(self, *, path: Path | str, base_dir: Path | None = None) -> PACGameConfig:
        """Load PACGameConfig from a YAML or JSON file and store it on the driver.

        Args:
            path: Path to the configuration file.
            base_dir: Optional base directory for relative path resolution.

        Returns:
            The loaded PACGameConfig instance.
        """
        self._config = PACGameConfig.from_file(path=path, base_dir=base_dir)
        return self._config

    def register_custom_component(
        self,
        *,
        registry: str,
        prefix: str,
        handler: HotspotActionHandler,
    ) -> None:
        """Register a custom extension handler in a framework registry with automatic teardown cleanup.

        Args:
            registry: Target registry name (currently ``"hotspot_action"``).
            prefix: Action prefix string (e.g. ``"custom:"``).
            handler: Callable handler to register.
        """
        if registry != "hotspot_action":
            msg = f"Unsupported component registry '{registry}' in BootstrapAppDriver"
            raise ValueError(msg)
        norm_prefix = prefix.strip()
        previous = hotspot_action_registry.get(prefix=norm_prefix)
        self._registered_hotspot_prefixes.append((norm_prefix, previous))
        hotspot_action_registry.register(prefix=norm_prefix, handler=handler)

    def dispatch_hotspot_action(self, *, action_payload: str, speaker_name: str | None = None) -> bool:
        """Dispatch a hotspot action payload through InteractionCoordinator on the booted view.

        Args:
            action_payload: Raw hotspot action payload string (e.g. ``"custom:ping"``).
            speaker_name: Optional speaker name override.

        Returns:
            True if a matching handler was registered for the payload prefix.
        """
        assert self._view is not None, "Call boot_runtime() before dispatch_hotspot_action()"
        prefix = f"{action_payload.split(':', 1)[0]}:" if ":" in action_payload else action_payload
        has_handler = self._view.context.hotspot_action_registry.get(prefix=prefix) is not None
        self._view.interaction_coordinator.execute_hotspot_action(
            action_payload=action_payload,
            speaker_name=speaker_name,
        )
        return has_handler

    def register_custom_ui(self, *, element: UIElementProtocol | None = None, priority: int = 250) -> UIElementProtocol:
        """Register a custom UIElementProtocol / ArcadeGUIElement on the booted PriorityUIManager.

        Args:
            element: Optional custom UI element; defaults to a new ArcadeGUIElement.
            priority: Priority tier if creating a default ArcadeGUIElement.

        Returns:
            The registered UI element instance.
        """
        assert self._view is not None, "Call boot_runtime() before register_custom_ui()"
        target = element if element is not None else ArcadeGUIElement(priority=priority, is_visible=True)
        self._view.ui_manager.register_element(element=target)
        return target

    def advance_frames(self, *, count: int = 1, dt: float = 1.0 / 60.0) -> None:
        """Step the booted PACGameplayView simulation forward."""
        assert self._view is not None, "Call boot_runtime() before advance_frames()"
        for _ in range(count):
            self._view.on_update(delta_time=dt)

    @property
    def is_player_moving(self) -> bool:
        """Return True while the player character in the booted view is traversing a path."""
        assert self._view is not None, "Call boot_runtime() before checking is_player_moving"
        return bool(self._view.player.is_moving)

    def render_frame(self) -> None:
        """Execute a full headless draw cycle on the booted PACGameplayView."""
        assert self._view is not None, "Call boot_runtime() before render_frame()"
        self._view.on_draw()

    def click_screen(self, *, x: float, y: float) -> None:
        """Send a physical screen-space mouse press/release to the booted PACGameplayView."""
        assert self._view is not None, "Call boot_runtime() before click_screen()"
        self._view.on_mouse_press(x, y, arcade.MOUSE_BUTTON_LEFT, 0)
        self._view.on_mouse_release(x, y, arcade.MOUSE_BUTTON_LEFT, 0)
