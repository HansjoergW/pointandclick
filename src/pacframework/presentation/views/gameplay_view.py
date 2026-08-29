"""PACGameplayView — Core gameplay orchestration view in the PAC Framework."""

import contextlib
import logging

import arcade

from pacframework.core.engine import PACGameConfig
from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.inventory import InventoryManager
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.narrative.ink_runner import InkRunner
from pacframework.core.navigation.geometry import Updatable
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.ui.container import UIContainer
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.ui.protocols import (
    DialogUIProtocol,
    InventoryUIProtocol,
    MenuUIProtocol,
)
from pacframework.presentation.ui.scene_section import SceneSection
from pacframework.presentation.viewport import ViewportManager
from pacframework.rendering.animation.lpc import LPCSpriteSheet

logger = logging.getLogger(__name__)


class PACGameplayView(arcade.View):
    """Generic, configurable Arcade View orchestrating Point & Click adventure gameplay."""

    def __init__(
        self,
        config: PACGameConfig,
        scene_manager: SceneManager | None = None,
        inventory: InventoryManager | None = None,
        player: PlayerCharacterEntity | None = None,
        ink_runner: InkRunner | None = None,
        cutscene_runner: CutsceneRunner | None = None,
        loc: LocalizationManager | None = None,
        ui: UIContainer | None = None,
        dialog_ui: DialogUIProtocol | None = None,
        inventory_ui: InventoryUIProtocol | None = None,
        menu_ui: MenuUIProtocol | None = None,
    ) -> None:
        """Initialize the PACGameplayView with configuration and injected or defaulted subsystems.

        Args:
            config: PACGameConfig holding paths, resolutions, and defaults.
            scene_manager: Optional SceneManager instance.
            inventory: Optional Inventory instance.
            player: Optional PlayerCharacterEntity instance.
            ink_runner: Optional InkRunner instance.
            cutscene_runner: Optional CutsceneRunner instance.
            loc: Optional LocalizationManager instance.
            ui: Optional UIContainer bundling UI subsystems.
            dialog_ui: Optional DialogUIProtocol instance.
            inventory_ui: Optional InventoryUIProtocol instance.
            menu_ui: Optional MenuUIProtocol instance.
        """
        try:
            super().__init__()
        except RuntimeError:
            self.window = None  # type: ignore[assignment]
        self.config: PACGameConfig = config

        # Initialize or assign LocalizationManager
        if loc is not None:
            self.loc: LocalizationManager | None = loc
        elif config.i18n_dir is not None:
            self.loc = LocalizationManager(config.i18n_dir, default_language=config.default_language)
        else:
            self.loc = None

        self.ink_runner: InkRunner = ink_runner or InkRunner()
        self.scene_manager: SceneManager = scene_manager or SceneManager(
            config.scenes_dir, config.assets_dir, condition_evaluator=self.evaluate_condition_variable
        )
        if self.scene_manager.condition_evaluator is None:
            self.scene_manager.condition_evaluator = self.evaluate_condition_variable

        self.inventory: InventoryManager = inventory or InventoryManager(config.items_file, loc=self.loc)
        if self.inventory.loc is None and self.loc is not None:
            self.inventory.loc = self.loc

        if player is not None:
            self.player = player
        else:
            animator = LPCSpriteSheet(config.player_spritesheet)
            start_x, start_y = config.player_start_position
            self.player = PlayerCharacterEntity(x=start_x, y=start_y, animator=animator)

        # Resolve UI subsystems
        if ui is not None:
            self.dialog_ui = ui.dialog_ui
            self.inventory_ui = ui.inventory_ui
            self.menu_ui = ui.menu_ui
        else:
            self.dialog_ui = dialog_ui or DefaultDialogUI(
                box_height=90, margin=10, screen_width=config.screen_width, loc=self.loc
            )
            self.inventory_ui = inventory_ui or DefaultInventoryUI(
                self.inventory, 45, 110, config.screen_width, config.screen_height, loc=self.loc
            )
            self.menu_ui = menu_ui or DefaultMenuUI(
                bar_height=35, screen_width=config.screen_width, screen_height=config.screen_height, loc=self.loc
            )

        # Create SceneSection with configured virtual resolution
        self.virtual_width: int = config.virtual_width
        self.virtual_height: int = config.virtual_height
        self.viewport_rect = ViewportManager.compute_letterbox_viewport(
            window_width=config.window_width,
            window_height=config.window_height,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
        )

        # Initialize CameraController
        self.camera_controller: CameraController = CameraController(
            viewport_width=self.virtual_width,
            viewport_height=self.virtual_height,
            world_width=self.virtual_width,
            world_height=self.virtual_height,
            lerp_speed=5.0,
            deadzone_width=160.0,
            deadzone_height=80.0,
            pixel_snap=True,
        )
        self.camera_controller.set_target(self.player)

        # Setup Cameras (with graceful fallback for headless testing)
        self.world_camera: arcade.camera.Camera2D | None = None
        self.gui_camera: arcade.camera.Camera2D | None = None
        self._setup_cameras()

        # Create SceneSection with configured resolution and camera controller
        self.scene_section: SceneSection = SceneSection(
            self.scene_manager,
            self.player,
            self.virtual_width,
            self.virtual_height,
            camera_controller=self.camera_controller,
        )
        self.scene_section.on_hotspot_action = self.handle_hotspot_action
        self.scene_section.get_selected_item = self.inventory_ui.get_selected_item

        # Initialize CutsceneRunner
        self.cutscene_runner: CutsceneRunner = cutscene_runner or CutsceneRunner(
            entity_resolver=self.scene_manager,
            camera_resolver=self.camera_controller,
            dialog_trigger_fn=self.trigger_dialog_or_knot,
            is_dialog_active_fn=lambda: getattr(self.dialog_ui, "active", getattr(self.dialog_ui, "is_active", False)),
        )

        # Register sections with Arcade SectionManager if window context is present (headless safety)
        try:
            self.section_manager: arcade.SectionManager = arcade.SectionManager(self)
            self.section_manager.add_section(self.scene_section)
            if isinstance(self.inventory_ui, arcade.Section):
                self.section_manager.add_section(self.inventory_ui)
            if isinstance(self.menu_ui, arcade.Section):
                self.section_manager.add_section(self.menu_ui)
            if isinstance(self.dialog_ui, arcade.Section):
                self.section_manager.add_section(self.dialog_ui)
        except RuntimeError:
            pass

    def _setup_cameras(self) -> None:
        """Initialize or update world_camera and gui_camera viewports."""
        try:
            if self.window is not None:
                win_w, win_h = self.window.width, self.window.height
                self.viewport_rect = ViewportManager.compute_letterbox_viewport(
                    window_width=win_w,
                    window_height=win_h,
                    virtual_width=self.virtual_width,
                    virtual_height=self.virtual_height,
                )
                left = self.viewport_rect.x
                right = self.viewport_rect.x + self.viewport_rect.width
                bottom = self.viewport_rect.y
                top = self.viewport_rect.y + self.viewport_rect.height
                vp_lrbt = arcade.types.LRBT(left, right, bottom, top)

                self.world_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self.virtual_width / 2.0, self.virtual_height / 2.0),
                    zoom=self.viewport_rect.scale,
                )
                self.gui_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self.virtual_width / 2.0, self.virtual_height / 2.0),
                    zoom=self.viewport_rect.scale,
                )
        except Exception:
            self.world_camera = None
            self.gui_camera = None

    def evaluate_condition_variable(self, var_name: str) -> bool:
        """Resolve condition variable against Ink story state or inventory fallback.

        Args:
            var_name: Name of the variable (e.g. 'has_ring', 'door_unlocked').

        Returns:
            Boolean state of the variable.
        """
        if self.ink_runner and self.ink_runner.story:
            with contextlib.suppress(Exception):
                return bool(self.ink_runner.get_variable(var_name))

        if var_name.startswith("has_") and hasattr(self, "inventory"):
            item_id = var_name[4:]
            return self.inventory.has_item(item_id)

        return False

    def trigger_dialog_or_knot(self, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger dialogue box or Ink knot evaluation.

        Args:
            dialog_payload: Text or 'ink:<knot_name>' identifier.
            speaker_name: Optional name of the speaker.
        """
        resolved_speaker = self.loc.t(speaker_name, speaker_name) if self.loc and speaker_name else speaker_name
        if dialog_payload.startswith("ink:"):
            knot_name = dialog_payload[4:]
            try:
                text_output, events = self.ink_runner.evaluate_knot(knot_name)
                if text_output and text_output.strip():
                    raw_text = text_output.strip()
                    resolved_text = self.loc.t(raw_text, raw_text) if self.loc else raw_text
                    self.dialog_ui.show_dialog(resolved_text, speaker=resolved_speaker)

                for event_name, event_arg in events:
                    logger.info("Processing Ink event: %s(%s)", event_name, event_arg)
                    if event_name == "ADD_ITEM":
                        self.inventory.add_item(event_arg)
                        with contextlib.suppress(Exception):
                            self.ink_runner.set_variable(f"has_{event_arg}", True)
                    elif event_name == "CHANGE_SCENE":
                        self.change_scene(event_arg)
                    elif event_name == "CAMERA_ZOOM":
                        # Format: CAMERA_ZOOM(zoom[, duration[, target_id]])
                        parts = [p.strip() for p in event_arg.split(",")]
                        zoom_val = float(parts[0]) if parts and parts[0] else 1.5
                        dur_val = float(parts[1]) if len(parts) > 1 and parts[1] else 1.0
                        if len(parts) > 2 and parts[2]:
                            ent = self.scene_manager.get_entity(parts[2])
                            if ent:
                                self.camera_controller.set_target(ent)
                        self.camera_controller.zoom_to(zoom_val, duration=dur_val)
                    elif event_name == "CAMERA_RESET":
                        # Format: CAMERA_RESET([duration])
                        dur_val = float(event_arg.strip()) if event_arg and event_arg.strip() else 0.8
                        self.camera_controller.reset_zoom(duration=dur_val)
            except Exception as e:
                logger.error("Failed to evaluate knot '%s': %s", knot_name, e)
        else:
            resolved_text = self.loc.t(dialog_payload, dialog_payload) if self.loc else dialog_payload
            self.dialog_ui.show_dialog(resolved_text, speaker=resolved_speaker)

    def change_scene(self, target_scene: str) -> None:
        """Switch active scene and set player spawn position based on exit/entrance point.

        Args:
            target_scene: Target scene ID to load.
        """
        previous_scene = self.scene_manager.current_scene.id if self.scene_manager.current_scene else None

        scene = self.scene_manager.load_scene(target_scene)
        self.player.perspective_scaling = scene.player.perspective_scaling
        self.scene_manager.register_entity("player", self.player)
        self.scene_section._update_scene_assets()

        # Set player spawn position dynamically based on entrances mapping
        spawned = False
        if previous_scene and scene.player.entrances and previous_scene in scene.player.entrances:
            entrance = scene.player.entrances[previous_scene]
            self.player.set_position(float(entrance.position.x), float(entrance.position.y))
            if entrance.direction:
                self.player.current_direction = entrance.direction
            spawned = True

        if not spawned:
            if scene.player.start_point:
                self.player.set_position(float(scene.player.start_point.x), float(scene.player.start_point.y))
            else:
                default_x, default_y = self.config.player_start_position
                self.player.set_position(default_x, default_y)

        # Configure CameraController world bounds and snap to spawn
        if hasattr(self, "camera_controller") and self.camera_controller:
            if scene.scenery.world_bounds:
                world_w = float(scene.scenery.world_bounds.width)
                world_h = float(scene.scenery.world_bounds.height)
            else:
                world_w = float(self.virtual_width)
                world_h = float(self.virtual_height)

            self.camera_controller.set_bounds(world_w, world_h)
            self.camera_controller.snap_to(self.player.x, self.player.y)
            cam_x, cam_y = self.camera_controller.get_position()
            if self.world_camera is not None:
                self.world_camera.position = (cam_x, cam_y)

        # Check for initial cutscene
        if scene and scene.initial_cutscene and scene.initial_cutscene in scene.cutscenes:
            self.cutscene_runner.start_cutscene(scene.initial_cutscene, scene.cutscenes[scene.initial_cutscene])

        logger.info(
            "Changed scene from '%s' to '%s'. Player at: %s",
            previous_scene,
            target_scene,
            self.player.position,
        )

    def setup(self, starting_scene: str | None = None) -> None:
        """Initialize starting scene state, initial inventory items, and load Ink story.

        Args:
            starting_scene: Optional scene ID to load (defaults to config.starting_scene).
        """
        scene_to_load = starting_scene or self.config.starting_scene
        self.change_scene(scene_to_load)

        # Populate initial inventory items from configuration
        for item_id in self.config.initial_items:
            self.inventory.add_item(item_id)

        # Load main Ink story from config if specified and not already loaded
        if self.config.ink_story_file and self.config.ink_story_file.exists() and not self.ink_runner.story:
            try:
                self.ink_runner.load_story(self.config.ink_story_file)
            except Exception as e:
                logger.warning("Could not load Ink story: %s", e)

    def handle_hotspot_action(self, hotspot: HotspotModel, selected_item: str | None = None) -> None:
        """Process and execute actions triggered by clicking a scene hotspot.

        Args:
            hotspot: HotspotModel payload.
            selected_item: Currently selected item ID, or None.
        """
        actions: dict[str, str] = hotspot.actions
        speaker_name: str | None = hotspot.name
        action_payload: str | None = None

        if selected_item:
            use_key = f"use_item_{selected_item}"
            if use_key in actions:
                action_payload = str(actions[use_key])
            else:
                # Unmatched item usage: trigger configured fallback payload
                self.inventory_ui.clear_selection()
                self.trigger_dialog_or_knot(self.config.fallback_use_item_payload, speaker_name)
                return

            self.inventory_ui.clear_selection()

        else:
            # Determine default action priority when no item is selected
            for key in ("talk", "use", "look", "walk"):
                if key in actions:
                    action_payload = str(actions[key])
                    break

            if not action_payload and actions:
                action_payload = str(next(iter(actions.values())))

        if not action_payload:
            return

        logger.info("Executing hotspot action payload: %s", action_payload)

        if action_payload.startswith("cutscene:"):
            cutscene_id = action_payload[9:]
            scene = self.scene_manager.current_scene
            if scene and cutscene_id in scene.cutscenes:
                self.cutscene_runner.start_cutscene(cutscene_id, scene.cutscenes[cutscene_id])
            else:
                logger.warning("Cutscene '%s' referenced by hotspot not found.", cutscene_id)

        elif action_payload.startswith("ink:"):
            self.trigger_dialog_or_knot(action_payload, speaker_name)

        elif action_payload.startswith("change_scene:"):
            target_scene = action_payload[13:]
            self.change_scene(target_scene)
        else:
            self.dialog_ui.show_dialog(action_payload, speaker=speaker_name)

    def on_update(self, delta_time: float) -> None:
        """Update game state, player movement, scenery animations and cutscenes.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        self.player.update(delta_time)
        if hasattr(self, "cutscene_runner"):
            self.cutscene_runner.update(delta_time)

        if hasattr(self, "camera_controller") and self.camera_controller:
            self.camera_controller.update(delta_time)
            cam_x, cam_y = self.camera_controller.get_position()
            if self.world_camera is not None:
                self.world_camera.position = (cam_x, cam_y)
                self.world_camera.zoom = self.viewport_rect.scale * self.camera_controller.get_zoom()

        if hasattr(self, "scene_section") and self.scene_section:
            for _model, renderer in self.scene_section._scenery_renderers:
                if isinstance(renderer, Updatable):
                    renderer.update(delta_time)

    def screen_to_world(self, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual world space coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.

        Returns:
            Tuple of (world_x, world_y) in virtual world coordinates.
        """
        virt_x, virt_y = ViewportManager.screen_to_virtual(
            screen_x,
            screen_y,
            self.viewport_rect,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            clamp=True,
        )
        if hasattr(self, "camera_controller") and self.camera_controller:
            cam_x, cam_y = self.camera_controller.get_position()
            zoom = max(0.1, self.camera_controller.get_zoom())
            # World coordinate unprojection accounting for zoom centered on camera
            world_x = cam_x + (virt_x - (self.virtual_width / 2.0)) / zoom
            world_y = cam_y + (virt_y - (self.virtual_height / 2.0)) / zoom
            return (world_x, world_y)
        return (virt_x, virt_y)

    def screen_to_gui(self, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical screen/window pixel coordinates to virtual GUI space coordinates.

        Args:
            screen_x: Physical mouse/pointer X coordinate in window space.
            screen_y: Physical mouse/pointer Y coordinate in window space.

        Returns:
            Tuple of (gui_x, gui_y) in virtual design resolution coordinates.
        """
        return ViewportManager.screen_to_virtual(
            screen_x,
            screen_y,
            self.viewport_rect,
            virtual_width=self.virtual_width,
            virtual_height=self.virtual_height,
            clamp=True,
        )

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Toggle top menu bar and bottom inventory bar visibility based on unprojected mouse coordinates.

        Args:
            x: Physical mouse X coordinate.
            y: Physical mouse Y coordinate.
            dx: Mouse movement delta X.
            dy: Mouse movement delta Y.
        """
        virt_x, virt_y = self.screen_to_gui(x, y)

        menu_height = getattr(self.menu_ui, "bar_height", 35)
        top_trigger_y = self.virtual_height - (menu_height // 2)
        top_hide_y = self.virtual_height - menu_height - 5

        inv_height = getattr(self.inventory_ui, "bar_height", 45)
        bot_trigger_y = inv_height // 3
        bot_hide_y = inv_height

        if virt_y >= top_trigger_y:
            self.menu_ui.enabled = True
        elif virt_y < top_hide_y:
            self.menu_ui.enabled = False

        if not self.dialog_ui.active:
            if virt_y <= bot_trigger_y:
                self.inventory_ui.enabled = True
            elif virt_y > bot_hide_y:
                self.inventory_ui.enabled = False
        else:
            self.inventory_ui.enabled = False

        if self.inventory_ui.enabled:
            self.inventory_ui.on_mouse_motion(virt_x, virt_y, dx, dy)

    def on_draw(self) -> None:
        """Render the scene and UI overlays using dedicated world and GUI cameras."""
        self.clear()

        # 1. Render World with World Camera
        if self.world_camera is not None:
            self.world_camera.use()
        self.scene_section.on_draw()

        # 2. Render GUI with GUI Camera
        if self.gui_camera is not None:
            self.gui_camera.use()
        if self.inventory_ui.enabled:
            self.inventory_ui.on_draw()
        if self.menu_ui.enabled:
            self.menu_ui.on_draw()
        if self.dialog_ui.active:
            self.dialog_ui.on_draw()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Delegate unprojected mouse clicks to active section (modal dialogue, menu, inventory, or scene).

        Args:
            x: Physical click X coordinate.
            y: Physical click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        virt_x, virt_y = self.screen_to_world(x, y)

        if hasattr(self, "cutscene_runner") and self.cutscene_runner.is_active():
            if self.dialog_ui.active:
                self.dialog_ui.on_mouse_press(virt_x, virt_y, button, modifiers)
            return

        menu_bar_height = getattr(self.menu_ui, "bar_height", 35)
        inv_bar_height = getattr(self.inventory_ui, "bar_height", 45)

        if self.dialog_ui.active:
            self.dialog_ui.on_mouse_press(virt_x, virt_y, button, modifiers)
        elif self.menu_ui.enabled and virt_y >= (self.virtual_height - menu_bar_height):
            self.menu_ui.on_mouse_press(virt_x, virt_y, button, modifiers)
        elif self.inventory_ui.enabled and virt_y <= inv_bar_height:
            self.inventory_ui.on_mouse_press(virt_x, virt_y, button, modifiers)
        else:
            self.scene_section.on_mouse_press(virt_x, virt_y, button, modifiers)

    def on_mouse_release(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Delegate unprojected mouse release events.

        Args:
            x: Physical click X coordinate.
            y: Physical click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        virt_x, virt_y = self.screen_to_world(x, y)
        if hasattr(self.scene_section, "on_mouse_release"):
            self.scene_section.on_mouse_release(round(virt_x), round(virt_y), button, modifiers)

    def on_resize(self, width: int, height: int) -> None:
        """Handle window resize events by recomputing letterbox viewports and camera properties.

        Args:
            width: New physical window width in pixels.
            width: New physical window height in pixels.
        """
        self._setup_cameras()

    def toggle_fullscreen(self) -> None:
        """Toggle fullscreen mode on the active game window."""
        if self.window is not None:
            self.set_fullscreen(not self.window.fullscreen)

    def set_fullscreen(self, fullscreen: bool) -> None:
        """Explicitly enable or disable fullscreen mode.

        Args:
            fullscreen: True to enable fullscreen, False for windowed.
        """
        if self.window is not None:
            self.window.set_fullscreen(fullscreen)
            self._setup_cameras()

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Global key handling and section event delegation.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol == arcade.key.F11:
            self.toggle_fullscreen()
        elif symbol == arcade.key.ESCAPE and self.window:
            self.window.close()
        elif self.dialog_ui.active:
            self.dialog_ui.on_key_press(symbol, modifiers)
        else:
            self.scene_section.on_key_press(symbol, modifiers)
