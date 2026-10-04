"""Interactive scene editor view hosting viewport canvas, gizmos, and UI docks."""

from pathlib import Path

import arcade

from pacframework.core.navigation.geometry import Dimension
from pacframework.editor.canvas.gizmos.hotspot_gizmo import HotspotGizmo
from pacframework.editor.canvas.gizmos.walkbox_gizmo import WalkboxGizmo
from pacframework.editor.canvas.overlays.grid_overlay import GridOverlay
from pacframework.editor.canvas.overlays.hotkey_overlay import HotkeyOverlay
from pacframework.editor.canvas.overlays.layer_filters import LayerVisibility
from pacframework.editor.canvas.overlays.status_bar_overlay import StatusBarOverlay
from pacframework.editor.canvas.scenery_renderer import SceneryLayerRenderer
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.debug_config import DebugLaunchConfig
from pacframework.editor.state.editor_context import EditorContext, ElementType, SelectionTarget
from pacframework.editor.state.yaml_serializer import YAMLSerializer
from pacframework.editor.ui.dialogs.scene_picker_dialog import ScenePickerDialog
from pacframework.editor.ui.shell.editor_ui_shell import EditorUIShell
from pacframework.editor.views.editor_input_handler import EditorInputHandler


class SceneEditorView(arcade.View):
    """Arcade View for interactive editing of scenes, walkboxes, and hotspots."""

    def __init__(self, *, context: EditorContext, window: arcade.Window | None = None) -> None:
        """Initialize SceneEditorView with an active EditorContext."""
        try:
            super().__init__(window)
        except RuntimeError:
            self.window = window
        self._context = context
        self._camera = EditorCamera(viewport_width=1280.0, viewport_height=720.0)
        self._grid = GridOverlay()
        self._layers = LayerVisibility()
        self._hotkey_overlay = HotkeyOverlay()
        self._status_bar = StatusBarOverlay()
        self._debug_config = DebugLaunchConfig()
        self._walkbox_gizmo = WalkboxGizmo()
        self._hotspot_gizmo = HotspotGizmo()
        self._scenery_renderer = SceneryLayerRenderer(context=self._context)

        # UI Shell Coordinator
        self._ui_shell = EditorUIShell(
            context=self._context,
            layers=self._layers,
            window=self.window,
            on_save=self._action_save,
            on_undo=self._action_undo,
            on_redo=self._action_redo,
            on_debug=self.launch_debug_simulation,
            on_open_scene=self.open_scene_switcher,
        )

        self._scene_picker_dialog = ScenePickerDialog(
            on_scene_selected=self.switch_to_scene,
            visible=False,
            window=self.window,
        )

        # Input Dispatcher
        self._input_handler = EditorInputHandler(view=self)

        # Interaction tracking
        self._is_panning = False
        self._last_mouse_x: float = 0.0
        self._last_mouse_y: float = 0.0
        self._dragged_vertex_idx: int | None = None
        self._dragged_element_type: ElementType = ElementType.NONE
        self._current_mouse_x: float = 0.0
        self._current_mouse_y: float = 0.0

    @property
    def context(self) -> EditorContext:
        return self._context

    @property
    def camera(self) -> EditorCamera:
        return self._camera

    @property
    def grid(self) -> GridOverlay:
        return self._grid

    @property
    def layers(self) -> LayerVisibility:
        return self._layers

    @property
    def hotkey_overlay(self) -> HotkeyOverlay:
        return self._hotkey_overlay

    @property
    def debug_config(self) -> DebugLaunchConfig:
        return self._debug_config

    @property
    def scenery_renderer(self) -> SceneryLayerRenderer:
        return self._scenery_renderer

    @property
    def ui_shell(self) -> EditorUIShell:
        return self._ui_shell

    def on_show_view(self) -> None:
        """Update viewport dimensions, enable UI manager, and restore default camera."""
        if self.window is not None:
            self.window.default_camera.use()
            self._camera.set_viewport_size(
                size=Dimension(width=float(self.window.width), height=float(self.window.height))
            )
        self._ui_shell.enable()

    def on_hide_view(self) -> None:
        """Disable UI manager when view is hidden."""
        self._ui_shell.disable()

    def on_draw(self) -> None:
        """Render all scene layers, canvas scissor box, gizmos, and UI docks."""
        if self.window is not None:
            self.window.default_camera.use()
        self.clear()

        # Calculate scissor viewport bounds
        vp = self._ui_shell.get_viewport_bounds(
            screen_width=self._camera.viewport_width,
            screen_height=self._camera.viewport_height,
        )

        # Enable OpenGL scissor test for central canvas
        if isinstance(self.window, arcade.Window):
            self.window.ctx.scissor = (int(vp.left), int(vp.bottom), int(vp.width), int(vp.height))

        if self._layers.show_background:
            self._scenery_renderer.draw_background(camera=self._camera)
        if self._layers.show_grid:
            self._grid.draw(camera=self._camera)
        if self._layers.show_walkbox:
            self._walkbox_gizmo.draw(camera=self._camera, context=self._context)
        if self._layers.show_hotspots:
            self._hotspot_gizmo.draw(camera=self._camera, context=self._context)
        if self._layers.show_foreground:
            self._scenery_renderer.draw_foreground(camera=self._camera)

        # Disable scissor for UI docks
        if isinstance(self.window, arcade.Window):
            self.window.ctx.scissor = None

        # Render UI Docks via UIManager
        self._ui_shell.draw()

        self._status_bar.draw(
            camera=self._camera,
            context=self._context,
            layers=self._layers,
            mouse_x=self._current_mouse_x,
            mouse_y=self._current_mouse_y,
        )
        if self._hotkey_overlay.is_visible:
            self._hotkey_overlay.draw(
                screen_width=self._camera.viewport_width,
                screen_height=self._camera.viewport_height,
            )
        if self._scene_picker_dialog.is_visible:
            self._scene_picker_dialog.draw(
                screen_width=self._camera.viewport_width,
                screen_height=self._camera.viewport_height,
            )

    def on_resize(self, width: int, height: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle window resizing."""
        self._camera.set_viewport_size(size=Dimension(width=float(width), height=float(height)))
        self._scene_picker_dialog.on_resize(width=width, height=height)

    def _hit_test_gizmos(self, *, world_x: float, world_y: float) -> SelectionTarget | None:
        """Hit test gizmos in priority order."""
        hit = None
        if self._layers.show_walkbox:
            hit = self._walkbox_gizmo.hit_test(
                world_x=world_x,
                world_y=world_y,
                camera=self._camera,
                context=self._context,
            )
        if hit is None and self._layers.show_hotspots:
            hit = self._hotspot_gizmo.hit_test(
                world_x=world_x,
                world_y=world_y,
                camera=self._camera,
                context=self._context,
            )
        return hit

    def on_mouse_press(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, button: int, modifiers: int
    ) -> None:
        """Handle mouse clicks for selection and dragging."""
        self._input_handler.handle_mouse_press(x=float(x), y=float(y), button=button, modifiers=modifiers)

    def on_mouse_release(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, button: int, modifiers: int
    ) -> None:
        """Release pan and drag operations."""
        self._input_handler.handle_mouse_release(x=float(x), y=float(y), button=button, modifiers=modifiers)

    def on_mouse_motion(self, x: int, y: int, dx: int, dy: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle mouse movement for panning, hover tracking, and vertex dragging."""
        self._input_handler.handle_mouse_motion(x=float(x), y=float(y), dx=float(dx), dy=float(dy))

    def on_mouse_scroll(self, x: int, y: int, scroll_x: int, scroll_y: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle mouse wheel zoom centered at cursor."""
        self._input_handler.handle_mouse_scroll(
            x=float(x), y=float(y), scroll_x=float(scroll_x), scroll_y=float(scroll_y)
        )

    def on_key_press(self, symbol: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle keyboard shortcuts."""
        self._input_handler.handle_key_press(symbol=symbol, modifiers=modifiers)

    def _handle_layer_keys(self, *, symbol: int) -> bool:
        """Handle numeric and mnemonic layer toggle keys."""
        toggled = False
        if symbol in (arcade.key.KEY_1, arcade.key.W):
            self._layers.show_walkbox = not self._layers.show_walkbox
            toggled = True
        elif symbol in (arcade.key.KEY_2, arcade.key.H):
            self._layers.show_hotspots = not self._layers.show_hotspots
            toggled = True
        elif symbol in (arcade.key.KEY_3, arcade.key.B):
            self._layers.show_background = not self._layers.show_background
            toggled = True
        elif symbol == arcade.key.F:
            self._layers.show_foreground = not self._layers.show_foreground
            toggled = True
        elif symbol == arcade.key.G:
            self._layers.show_grid = not self._layers.show_grid
            toggled = True
        if toggled:
            self._ui_shell.toolbar.refresh_layer_toggles()
        return toggled

    def _handle_history_and_save_keys(self, *, symbol: int, modifiers: int) -> bool:
        """Handle save, undo, and redo command shortcuts."""
        if not (modifiers & arcade.key.MOD_CTRL):
            return False
        if symbol == arcade.key.S:
            self._action_save()
            return True
        if symbol == arcade.key.Z:
            self._action_undo()
            return True
        if symbol == arcade.key.Y:
            self._action_redo()
            return True
        return False

    def _action_save(self) -> None:
        """Execute save on EditorContext."""
        if self._context.file_path is not None:
            self._context.save()

    def _action_undo(self) -> None:
        """Execute undo on EditorContext."""
        self._context.undo()
        self._ui_shell.rebuild_tree_for_scene()

    def _action_redo(self) -> None:
        """Execute redo on EditorContext."""
        self._context.redo()
        self._ui_shell.rebuild_tree_for_scene()

    def on_text(self, text: str) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle character text input when dialogs are active."""
        if self._scene_picker_dialog.is_visible:
            self._scene_picker_dialog.on_text(text=text)

    def open_scene_switcher(self) -> None:
        """Open the modal ScenePickerDialog to switch scenes."""
        scenes = self._context.project_context.discover_scenes()
        self._scene_picker_dialog.show(scenes=scenes)

    def switch_to_scene(self, scene_path: Path) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Load and display a new scene in this editor view.

        Args:
            scene_path: File system path to the target scene YAML file.
        """
        target = Path(scene_path).resolve()
        new_scene = YAMLSerializer.load_scene(path=target)
        self._context.load_new_scene(scene=new_scene, file_path=target)
        self._scenery_renderer = SceneryLayerRenderer(context=self._context)
        self._camera.reset_view()
        self._ui_shell.rebuild_tree_for_scene()
        if self.window is not None:
            self.window.set_caption(f"PAC Scene Editor - {self._context.scene.id}")

    def launch_debug_simulation(self) -> None:
        """Launch the in-engine debug simulation mode with headless HUD."""
        from pacframework.editor.views.simulation_launcher import DebugSimulationLauncher

        DebugSimulationLauncher.launch(editor_view=self)
