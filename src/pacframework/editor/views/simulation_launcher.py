"""Launcher helper to transition between SceneEditorView and SceneDebugView."""

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.editor.views.scene_editor_view import SceneEditorView


class DebugSimulationLauncher:
    """Handles runtime configuration assembly and activation of SceneDebugView."""

    @classmethod
    def launch(cls, *, editor_view: "SceneEditorView") -> None:
        """Launch the in-engine debug simulation mode with headless HUD.

        Args:
            editor_view: The calling SceneEditorView.
        """
        if editor_view.window is None:
            return

        from pacframework.builder.context_builder import GameContextBuilder
        from pacframework.builder.environment_builder import GameEnvironmentBuilder
        from pacframework.core.engine.asset_config import AssetConfig
        from pacframework.core.engine.game_config import PACGameConfig
        from pacframework.core.engine.gameplay_config import GameplayConfig
        from pacframework.core.engine.resolution import ResolutionConfig
        from pacframework.core.engine.window import WindowConfig
        from pacframework.core.inventory.inventory_manager import InventoryManager
        from pacframework.editor.views.scene_debug_view import SceneDebugView

        context = editor_view.context
        debug_config = editor_view.debug_config
        window = editor_view.window
        project_context = context.project_context

        # Assemble runtime config using project_context or active scene folder fallback
        if project_context.game_config is not None:
            config = project_context.game_config.model_copy(
                update={
                    "window": WindowConfig(
                        width=window.width, height=window.height, title=f"Simulation - {context.scene.id}"
                    ),
                    "gameplay": project_context.game_config.gameplay.model_copy(
                        update={
                            "starting_scene": context.scene.id,
                            "initial_items": list(debug_config.initial_items)
                            if debug_config.initial_items
                            else project_context.game_config.gameplay.initial_items,
                        }
                    ),
                }
            )
            items_path = config.assets.items_file
        else:
            file_dir = context.file_path.parent if context.file_path else Path.cwd()
            items_path = file_dir / "items.json"
            config = PACGameConfig(
                assets=AssetConfig(
                    assets_dir=file_dir,
                    scenes_dir=file_dir,
                    items_file=items_path if items_path.is_file() else file_dir,
                    player_spritesheet=file_dir / "player.png",
                ),
                window=WindowConfig(width=window.width, height=window.height, title="Simulation"),
                resolution=ResolutionConfig(virtual_width=window.width, virtual_height=window.height),
                gameplay=GameplayConfig(
                    starting_scene=context.scene.id,
                    initial_items=list(debug_config.initial_items),
                ),
            )

        custom_inventory = None
        if not items_path.is_file():
            custom_inventory = InventoryManager()

        game_context = GameContextBuilder.build_context(config=config, inventory=custom_inventory)
        gameplay_view = GameEnvironmentBuilder.build_default(config=config, context=game_context)
        gameplay_view.scene_manager.activate_scene_model(scene=context.scene)

        debug_view = SceneDebugView(
            context=gameplay_view.context,
            presentation=gameplay_view.presentation,
            parent_editor_view=editor_view,
            debug_config=debug_config,
        )
        window.show_view(new_view=debug_view)
        debug_view.setup(starting_scene=context.scene.id)
