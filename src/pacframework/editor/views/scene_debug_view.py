"""SceneDebugView providing an in-engine interactive simulation mode for the scene editor."""

import arcade
from arcade.types.rect import XYWH

from pacframework.core.context import GameContext
from pacframework.core.navigation.geometry import Point
from pacframework.editor.state.debug_config import DebugLaunchConfig
from pacframework.presentation.context import PresentationContext
from pacframework.presentation.views.gameplay_view import PACGameplayView


class SceneDebugView(PACGameplayView):
    """In-Engine simulation view running the edited scene with headless HUD."""

    def __init__(
        self,
        *,
        context: GameContext,
        presentation: PresentationContext,
        parent_editor_view: arcade.View,
        debug_config: DebugLaunchConfig | None = None,
    ) -> None:
        """Initialize SceneDebugView.

        Args:
            context: Pre-constructed GameContext.
            presentation: Pre-constructed PresentationContext.
            parent_editor_view: The SceneEditorView to return to upon pressing Escape.
            debug_config: Optional launch configuration (spawn, inventory, flags).
        """
        super().__init__(context=context, presentation=presentation)
        self._parent_editor_view = parent_editor_view
        self._debug_config = debug_config or DebugLaunchConfig()
        self._headless_hud = True

        # Disable standard HUD and menus in headless simulation mode
        if self.hud_controller.menu_ui is not None:
            self.hud_controller.menu_ui.enabled = False
        if self.hud_controller.inventory_ui is not None:
            self.hud_controller.inventory_ui.enabled = False

    @property
    def parent_editor_view(self) -> arcade.View:
        """The caller editor view."""
        return self._parent_editor_view

    @property
    def debug_config(self) -> DebugLaunchConfig:
        """Active debug launch configuration."""
        return self._debug_config

    def setup(self, *, starting_scene: str | None = None) -> None:
        """Setup simulation state, injecting debug configuration without changing scene.

        Args:
            starting_scene: Optional scene identifier to load.
        """
        super().setup(starting_scene=starting_scene)

        # Apply injected spawn point if specified
        if self._debug_config.spawn_point is not None and self.player is not None:
            sx, sy = self._debug_config.spawn_point
            self.player.set_position(position=Point(x=sx, y=sy))

        # Inject debug inventory items
        for item_id in self._debug_config.initial_items:
            if not self.inventory.has_item(item_id=item_id):
                self.inventory.add_item(item_id=item_id)

        # Inject story flags if ink runner is active
        if self.ink_runner and self.ink_runner.story:
            for flag_name, flag_val in self._debug_config.story_flags.items():
                self.ink_runner.set_variable(var_name=flag_name, value=flag_val)

    def on_draw(self) -> None:
        """Render the gameplay scene and the minimal editor debug banner."""
        super().on_draw()
        self._draw_debug_banner()

    def _draw_debug_banner(self) -> None:
        """Draw minimal semi-transparent top debug strip with exit instructions."""
        vp_w = float(self.window.width if self.window else 1280)
        vp_h = float(self.window.height if self.window else 720)
        banner_h = 28.0

        # Draw banner background at top of screen
        banner_rect = XYWH(x=vp_w / 2.0, y=vp_h - (banner_h / 2.0), width=vp_w, height=banner_h)
        arcade.draw_rect_filled(rect=banner_rect, color=(20, 25, 35, 230))
        arcade.draw_rect_outline(rect=banner_rect, color=(60, 90, 140, 200), border_width=1)

        player_pos_str = "N/A"
        if self.player is not None:
            player_pos_str = f"({int(self.player.x)}, {int(self.player.y)})"

        scene_id = self.scene_manager.current_scene.id if self.scene_manager.current_scene else "Unknown"
        text = (
            f"SIMULATION MODE | Scene: {scene_id} | Player: {player_pos_str} | Press [Esc] or [F5] to Return to Editor"
        )
        arcade.draw_text(
            text=text,
            x=15.0,
            y=vp_h - 20.0,
            color=(255, 215, 100, 255),
            font_size=11,
            bold=True,
        )

    def return_to_editor(self) -> None:
        """Exit simulation and return to the parent editor view."""
        if self.window is not None:
            self.window.default_camera.use()
            self.window.show_view(new_view=self._parent_editor_view)

    def on_key_press(self, symbol: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Intercept Escape and F5 to exit simulation mode, otherwise delegate.

        Args:
            symbol: Virtual key code.
            modifiers: Active modifier keys bitmask.
        """
        if symbol in (arcade.key.ESCAPE, arcade.key.F5):
            self.return_to_editor()
            return

        super().on_key_press(symbol=symbol, modifiers=modifiers)
