---
id: ARC-MODULE-DEPENDENCIES-GRAPH
title: Module Dependencies Graph
type: architecture
status: draft
description: Complete automatically generated module dependency graph across pacframework source code.
tags: [architecture, module, dependencies, graph, mermaid]
---

# Module Dependency Graph (pacframework)

```mermaid
graph TD
    subgraph BUILDER [builder]
        pacframework_builder_environment_builder["builder.environment_builder"]
    end
    subgraph CLI [cli]
        pacframework_cli___main__["cli.__main__"]
        pacframework_cli_commands_info["cli.commands.info"]
        pacframework_cli_commands_schema["cli.commands.schema"]
        pacframework_cli_main["cli.main"]
    end
    subgraph CORE [core]
        pacframework_core_assets_models["core.assets.models"]
        pacframework_core_audio_audio_manager["core.audio.audio_manager"]
        pacframework_core_audio_driver["core.audio.driver"]
        pacframework_core_audio_emitter["core.audio.emitter"]
        pacframework_core_audio_emitter_manager["core.audio.emitter_manager"]
        pacframework_core_audio_fade_controller["core.audio.fade_controller"]
        pacframework_core_audio_models["core.audio.models"]
        pacframework_core_context["core.context"]
        pacframework_core_engine_asset_config["core.engine.asset_config"]
        pacframework_core_engine_audio_config["core.engine.audio_config"]
        pacframework_core_engine_controls_config["core.engine.controls_config"]
        pacframework_core_engine_game_config["core.engine.game_config"]
        pacframework_core_engine_gameplay_config["core.engine.gameplay_config"]
        pacframework_core_engine_i18n_config["core.engine.i18n_config"]
        pacframework_core_engine_resolution["core.engine.resolution"]
        pacframework_core_engine_window["core.engine.window"]
        pacframework_core_events_bus["core.events.bus"]
        pacframework_core_events_camera["core.events.camera"]
        pacframework_core_events_interaction["core.events.interaction"]
        pacframework_core_events_inventory["core.events.inventory"]
        pacframework_core_events_narrative["core.events.narrative"]
        pacframework_core_events_scene["core.events.scene"]
        pacframework_core_events_system["core.events.system"]
        pacframework_core_i18n_localization_manager["core.i18n.localization_manager"]
        pacframework_core_i18n_models["core.i18n.models"]
        pacframework_core_interactions_models["core.interactions.models"]
        pacframework_core_inventory_inventory_manager["core.inventory.inventory_manager"]
        pacframework_core_inventory_models["core.inventory.models"]
        pacframework_core_json_loader["core.json.loader"]
        pacframework_core_json_registry_deserializer["core.json.registry_deserializer"]
        pacframework_core_narrative_cutscene_runner["core.narrative.cutscene_runner"]
        pacframework_core_narrative_cutscenes_models["core.narrative.cutscenes.models"]
        pacframework_core_narrative_ink_runner["core.narrative.ink_runner"]
        pacframework_core_navigation_astar["core.navigation.astar"]
        pacframework_core_navigation_controllers_base["core.navigation.controllers.base"]
        pacframework_core_navigation_controllers_destination["core.navigation.controllers.destination"]
        pacframework_core_navigation_controllers_ellipse["core.navigation.controllers.ellipse"]
        pacframework_core_navigation_controllers_patrol["core.navigation.controllers.patrol"]
        pacframework_core_navigation_controllers_stationary["core.navigation.controllers.stationary"]
        pacframework_core_navigation_direction["core.navigation.direction"]
        pacframework_core_navigation_geometry["core.navigation.geometry"]
        pacframework_core_navigation_pathfinding["core.navigation.pathfinding"]
        pacframework_core_navigation_visibility_graph["core.navigation.visibility_graph"]
        pacframework_core_registries_cutscene["core.registries.cutscene"]
        pacframework_core_registries_cutscene_handlers["core.registries.cutscene_handlers"]
        pacframework_core_registries_drawable["core.registries.drawable"]
        pacframework_core_registries_hotspot_action["core.registries.hotspot_action"]
        pacframework_core_registries_ink_event["core.registries.ink_event"]
        pacframework_core_registries_input["core.registries.input"]
        pacframework_core_registries_key_mapping["core.registries.key_mapping"]
        pacframework_core_registries_movement["core.registries.movement"]
        pacframework_core_registries_registry["core.registries.registry"]
        pacframework_core_savegame_models["core.savegame.models"]
        pacframework_core_savegame_save_manager["core.savegame.save_manager"]
        pacframework_core_scene_drawings["core.scene.drawings"]
        pacframework_core_scene_entities["core.scene.entities"]
        pacframework_core_scene_models["core.scene.models"]
        pacframework_core_scene_scene_manager["core.scene.scene_manager"]
    end
    subgraph EXCEPTIONS [exceptions]
        pacframework_exceptions["exceptions"]
    end
    subgraph PRESENTATION [presentation]
        pacframework_presentation_camera_controller["presentation.camera_controller"]
        pacframework_presentation_commands_base["presentation.commands.base"]
        pacframework_presentation_commands_dispatcher["presentation.commands.dispatcher"]
        pacframework_presentation_commands_gameplay_control_commands["presentation.commands.gameplay_control_commands"]
        pacframework_presentation_commands_save_load_commands["presentation.commands.save_load_commands"]
        pacframework_presentation_commands_scene_commands["presentation.commands.scene_commands"]
        pacframework_presentation_context["presentation.context"]
        pacframework_presentation_coordinators_audio_coordinator["presentation.coordinators.audio_coordinator"]
        pacframework_presentation_coordinators_interaction_coordinator["presentation.coordinators.interaction_coordinator"]
        pacframework_presentation_coordinators_narrative_coordinator["presentation.coordinators.narrative_coordinator"]
        pacframework_presentation_coordinators_render_pipeline["presentation.coordinators.render_pipeline"]
        pacframework_presentation_coordinators_save_load_coordinator["presentation.coordinators.save_load_coordinator"]
        pacframework_presentation_coordinators_scene_coordinator["presentation.coordinators.scene_coordinator"]
        pacframework_presentation_coordinators_viewport_coordinator["presentation.coordinators.viewport_coordinator"]
        pacframework_presentation_coordinators_window_coordinator["presentation.coordinators.window_coordinator"]
        pacframework_presentation_ui_arcade_gui_element["presentation.ui.arcade_gui_element"]
        pacframework_presentation_ui_container["presentation.ui.container"]
        pacframework_presentation_ui_dialog_ui["presentation.ui.dialog_ui"]
        pacframework_presentation_ui_hud_visibility_controller["presentation.ui.hud_visibility_controller"]
        pacframework_presentation_ui_inventory_layout["presentation.ui.inventory_layout"]
        pacframework_presentation_ui_inventory_ui["presentation.ui.inventory_ui"]
        pacframework_presentation_ui_manager["presentation.ui.manager"]
        pacframework_presentation_ui_menu_ui["presentation.ui.menu_ui"]
        pacframework_presentation_ui_models["presentation.ui.models"]
        pacframework_presentation_ui_pause_dialog["presentation.ui.pause_dialog"]
        pacframework_presentation_ui_protocols["presentation.ui.protocols"]
        pacframework_presentation_ui_save_load_dialog["presentation.ui.save_load_dialog"]
        pacframework_presentation_ui_save_slot_card["presentation.ui.save_slot_card"]
        pacframework_presentation_ui_scene_debug_renderer["presentation.ui.scene_debug_renderer"]
        pacframework_presentation_ui_scene_section["presentation.ui.scene_section"]
        pacframework_presentation_viewport["presentation.viewport"]
        pacframework_presentation_views_gameplay_view["presentation.views.gameplay_view"]
    end
    subgraph RENDERING [rendering]
        pacframework_rendering_animation_lpc["rendering.animation.lpc"]
        pacframework_rendering_animation_manifest["rendering.animation.manifest"]
        pacframework_rendering_animation_models["rendering.animation.models"]
        pacframework_rendering_animation_provider["rendering.animation.provider"]
        pacframework_rendering_drawables_animated_sprite["rendering.drawables.animated_sprite"]
        pacframework_rendering_drawables_base["rendering.drawables.base"]
        pacframework_rendering_drawables_moving_image["rendering.drawables.moving_image"]
        pacframework_rendering_drawables_player["rendering.drawables.player"]
        pacframework_rendering_drawables_static_image["rendering.drawables.static_image"]
        pacframework_rendering_entity_sprite_renderer["rendering.entity_sprite_renderer"]
        pacframework_rendering_static_image_renderer["rendering.static_image_renderer"]
    end
    subgraph TESTING [testing]
        pacframework_testing_validators["testing.validators"]
    end
    pacframework_builder_environment_builder --> pacframework_core_audio
    pacframework_builder_environment_builder --> pacframework_core_context
    pacframework_builder_environment_builder --> pacframework_core_engine
    pacframework_builder_environment_builder --> pacframework_core_events
    pacframework_builder_environment_builder --> pacframework_core_events_bus
    pacframework_builder_environment_builder --> pacframework_core_i18n_localization_manager
    pacframework_builder_environment_builder --> pacframework_core_inventory
    pacframework_builder_environment_builder --> pacframework_core_narrative_cutscene_runner
    pacframework_builder_environment_builder --> pacframework_core_narrative_ink_runner
    pacframework_builder_environment_builder --> pacframework_core_navigation_geometry
    pacframework_builder_environment_builder --> pacframework_core_registries_hotspot_action
    pacframework_builder_environment_builder --> pacframework_core_registries_ink_event
    pacframework_builder_environment_builder --> pacframework_core_registries_input
    pacframework_builder_environment_builder --> pacframework_core_savegame
    pacframework_builder_environment_builder --> pacframework_core_scene_entities
    pacframework_builder_environment_builder --> pacframework_core_scene_scene_manager
    pacframework_builder_environment_builder --> pacframework_presentation_camera_controller
    pacframework_builder_environment_builder --> pacframework_presentation_context
    pacframework_builder_environment_builder --> pacframework_presentation_ui_container
    pacframework_builder_environment_builder --> pacframework_presentation_ui_dialog_ui
    pacframework_builder_environment_builder --> pacframework_presentation_ui_hud_visibility_controller
    pacframework_builder_environment_builder --> pacframework_presentation_ui_inventory_ui
    pacframework_builder_environment_builder --> pacframework_presentation_ui_manager
    pacframework_builder_environment_builder --> pacframework_presentation_ui_menu_ui
    pacframework_builder_environment_builder --> pacframework_presentation_ui_pause_dialog
    pacframework_builder_environment_builder --> pacframework_presentation_ui_protocols
    pacframework_builder_environment_builder --> pacframework_presentation_ui_save_load_dialog
    pacframework_builder_environment_builder --> pacframework_presentation_views_gameplay_view
    pacframework_builder_environment_builder --> pacframework_rendering_animation_lpc
    pacframework_cli___main__ --> pacframework_cli_main
    pacframework_cli_commands_schema --> pacframework_core_assets_models
    pacframework_cli_commands_schema --> pacframework_core_engine_game_config
    pacframework_cli_commands_schema --> pacframework_core_i18n_models
    pacframework_cli_commands_schema --> pacframework_core_inventory_models
    pacframework_cli_commands_schema --> pacframework_core_scene_models
    pacframework_cli_commands_schema --> pacframework_rendering_animation_models
    pacframework_cli_main --> pacframework_cli_commands_info
    pacframework_cli_main --> pacframework_cli_commands_schema
    pacframework_core_audio_audio_manager --> pacframework_core_audio_driver
    pacframework_core_audio_audio_manager --> pacframework_core_audio_emitter
    pacframework_core_audio_audio_manager --> pacframework_core_audio_emitter_manager
    pacframework_core_audio_audio_manager --> pacframework_core_audio_fade_controller
    pacframework_core_audio_audio_manager --> pacframework_core_audio_models
    pacframework_core_audio_audio_manager --> pacframework_core_navigation_geometry
    pacframework_core_audio_emitter --> pacframework_core_audio_driver
    pacframework_core_audio_emitter --> pacframework_core_audio_models
    pacframework_core_audio_emitter --> pacframework_core_navigation_geometry
    pacframework_core_audio_emitter_manager --> pacframework_core_audio_driver
    pacframework_core_audio_emitter_manager --> pacframework_core_audio_emitter
    pacframework_core_audio_emitter_manager --> pacframework_core_audio_models
    pacframework_core_audio_emitter_manager --> pacframework_core_navigation_geometry
    pacframework_core_audio_fade_controller --> pacframework_core_audio_driver
    pacframework_core_audio_fade_controller --> pacframework_core_audio_models
    pacframework_core_audio_models --> pacframework_core_navigation_geometry
    pacframework_core_context --> pacframework_core_audio
    pacframework_core_context --> pacframework_core_engine_game_config
    pacframework_core_context --> pacframework_core_events_bus
    pacframework_core_context --> pacframework_core_i18n_localization_manager
    pacframework_core_context --> pacframework_core_inventory
    pacframework_core_context --> pacframework_core_narrative_cutscene_runner
    pacframework_core_context --> pacframework_core_narrative_ink_runner
    pacframework_core_context --> pacframework_core_registries_hotspot_action
    pacframework_core_context --> pacframework_core_registries_ink_event
    pacframework_core_context --> pacframework_core_registries_input
    pacframework_core_context --> pacframework_core_savegame
    pacframework_core_context --> pacframework_core_scene_entities
    pacframework_core_context --> pacframework_core_scene_scene_manager
    pacframework_core_engine_game_config --> pacframework_core_engine_asset_config
    pacframework_core_engine_game_config --> pacframework_core_engine_audio_config
    pacframework_core_engine_game_config --> pacframework_core_engine_controls_config
    pacframework_core_engine_game_config --> pacframework_core_engine_gameplay_config
    pacframework_core_engine_game_config --> pacframework_core_engine_i18n_config
    pacframework_core_engine_game_config --> pacframework_core_engine_resolution
    pacframework_core_engine_game_config --> pacframework_core_engine_window
    pacframework_core_engine_game_config --> pacframework_core_json_loader
    pacframework_core_events_scene --> pacframework_core_navigation_geometry
    pacframework_core_i18n_localization_manager --> pacframework_core_i18n_models
    pacframework_core_i18n_localization_manager --> pacframework_core_json_loader
    pacframework_core_interactions_models --> pacframework_core_navigation_geometry
    pacframework_core_inventory_inventory_manager --> pacframework_core_i18n_localization_manager
    pacframework_core_inventory_inventory_manager --> pacframework_core_inventory_models
    pacframework_core_inventory_inventory_manager --> pacframework_core_json_loader
    pacframework_core_json_loader --> pacframework_core_scene_models
    pacframework_core_json_loader --> pacframework_exceptions
    pacframework_core_json_registry_deserializer --> pacframework_core_registries_registry
    pacframework_core_narrative_cutscene_runner --> pacframework_core_narrative_cutscenes_models
    pacframework_core_narrative_cutscene_runner --> pacframework_core_navigation_geometry
    pacframework_core_narrative_cutscene_runner --> pacframework_core_registries_cutscene
    pacframework_core_narrative_cutscenes_models --> pacframework_core_navigation_geometry
    pacframework_core_narrative_ink_runner --> pacframework_exceptions
    pacframework_core_navigation_controllers_base --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_base --> pacframework_core_scene_entities
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_pathfinding
    pacframework_core_navigation_controllers_destination --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_destination --> pacframework_core_scene_entities
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_scene_entities
    pacframework_core_navigation_controllers_patrol --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_patrol --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_patrol --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_patrol --> pacframework_core_scene_entities
    pacframework_core_navigation_controllers_stationary --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_stationary --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_stationary --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_stationary --> pacframework_core_scene_entities
    pacframework_core_navigation_geometry --> pacframework_core_navigation_direction
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_astar
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_geometry
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_visibility_graph
    pacframework_core_navigation_visibility_graph --> pacframework_core_navigation_geometry
    pacframework_core_registries_cutscene --> pacframework_core_narrative_cutscenes_models
    pacframework_core_registries_cutscene --> pacframework_core_navigation_geometry
    pacframework_core_registries_cutscene --> pacframework_core_registries_cutscene_handlers
    pacframework_core_registries_cutscene --> pacframework_core_scene_entities
    pacframework_core_registries_cutscene_handlers --> pacframework_core_narrative_cutscenes_models
    pacframework_core_registries_cutscene_handlers --> pacframework_core_navigation_controllers_base
    pacframework_core_registries_cutscene_handlers --> pacframework_core_navigation_controllers_destination
    pacframework_core_registries_cutscene_handlers --> pacframework_core_navigation_geometry
    pacframework_core_registries_cutscene_handlers --> pacframework_core_registries_cutscene
    pacframework_core_registries_cutscene_handlers --> pacframework_core_scene_entities
    pacframework_core_registries_drawable --> pacframework_core_navigation_geometry
    pacframework_core_registries_drawable --> pacframework_core_registries_registry
    pacframework_core_registries_hotspot_action --> pacframework_core_audio
    pacframework_core_registries_hotspot_action --> pacframework_core_engine_game_config
    pacframework_core_registries_hotspot_action --> pacframework_core_events
    pacframework_core_registries_hotspot_action --> pacframework_core_events_bus
    pacframework_core_registries_hotspot_action --> pacframework_core_narrative_cutscene_runner
    pacframework_core_registries_hotspot_action --> pacframework_core_scene_scene_manager
    pacframework_core_registries_ink_event --> pacframework_core_audio
    pacframework_core_registries_ink_event --> pacframework_core_engine_game_config
    pacframework_core_registries_ink_event --> pacframework_core_events
    pacframework_core_registries_ink_event --> pacframework_core_events_bus
    pacframework_core_registries_ink_event --> pacframework_core_inventory
    pacframework_core_registries_ink_event --> pacframework_core_narrative_ink_runner
    pacframework_core_registries_ink_event --> pacframework_core_scene_entities
    pacframework_core_registries_ink_event --> pacframework_core_scene_scene_manager
    pacframework_core_registries_input --> pacframework_core_audio
    pacframework_core_registries_input --> pacframework_core_engine_game_config
    pacframework_core_registries_input --> pacframework_core_events
    pacframework_core_registries_input --> pacframework_core_events_bus
    pacframework_core_registries_input --> pacframework_core_inventory
    pacframework_core_registries_input --> pacframework_core_registries_key_mapping
    pacframework_core_registries_input --> pacframework_core_scene_scene_manager
    pacframework_core_registries_movement --> pacframework_core_navigation_controllers_base
    pacframework_core_registries_movement --> pacframework_core_registries_registry
    pacframework_core_savegame_save_manager --> pacframework_core_json_loader
    pacframework_core_savegame_save_manager --> pacframework_core_savegame_models
    pacframework_core_savegame_save_manager --> pacframework_exceptions
    pacframework_core_scene_drawings --> pacframework_core_navigation_geometry
    pacframework_core_scene_entities --> pacframework_core_navigation_controllers_base
    pacframework_core_scene_entities --> pacframework_core_navigation_controllers_destination
    pacframework_core_scene_entities --> pacframework_core_navigation_geometry
    pacframework_core_scene_entities --> pacframework_core_registries_movement
    pacframework_core_scene_models --> pacframework_core_audio_models
    pacframework_core_scene_models --> pacframework_core_interactions_models
    pacframework_core_scene_models --> pacframework_core_json_registry_deserializer
    pacframework_core_scene_models --> pacframework_core_narrative_cutscenes_models
    pacframework_core_scene_models --> pacframework_core_navigation_geometry
    pacframework_core_scene_models --> pacframework_core_registries_drawable
    pacframework_core_scene_models --> pacframework_core_scene_drawings
    pacframework_core_scene_scene_manager --> pacframework_core_interactions_models
    pacframework_core_scene_scene_manager --> pacframework_core_json_loader
    pacframework_core_scene_scene_manager --> pacframework_core_navigation_geometry
    pacframework_core_scene_scene_manager --> pacframework_core_scene_entities
    pacframework_core_scene_scene_manager --> pacframework_core_scene_models
    pacframework_presentation_camera_controller --> pacframework_core_navigation_geometry
    pacframework_presentation_commands_base --> pacframework_core_events_bus
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_audio_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_interaction_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_narrative_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_save_load_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_scene_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_commands_dispatcher --> pacframework_presentation_commands_base
    pacframework_presentation_commands_gameplay_control_commands --> pacframework_core_events
    pacframework_presentation_commands_gameplay_control_commands --> pacframework_presentation_commands_base
    pacframework_presentation_commands_save_load_commands --> pacframework_core_events
    pacframework_presentation_commands_save_load_commands --> pacframework_presentation_commands_base
    pacframework_presentation_commands_scene_commands --> pacframework_core_events
    pacframework_presentation_commands_scene_commands --> pacframework_core_navigation_geometry
    pacframework_presentation_commands_scene_commands --> pacframework_presentation_commands_base
    pacframework_presentation_context --> pacframework_presentation_camera_controller
    pacframework_presentation_context --> pacframework_presentation_ui_hud_visibility_controller
    pacframework_presentation_context --> pacframework_presentation_ui_manager
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_audio_models
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_events
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_navigation_geometry
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_scene_models
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_interaction_coordinator --> pacframework_core_events
    pacframework_presentation_coordinators_interaction_coordinator --> pacframework_core_scene_models
    pacframework_presentation_coordinators_interaction_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_core_events
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_core_registries_ink_event
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_presentation_ui_protocols
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_render_pipeline --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_events
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_navigation_geometry
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_savegame_models
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_presentation_ui_save_load_dialog
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_events
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_navigation_geometry
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_viewport_coordinator --> pacframework_presentation_viewport
    pacframework_presentation_coordinators_viewport_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_coordinators_window_coordinator --> pacframework_core_events
    pacframework_presentation_coordinators_window_coordinator --> pacframework_presentation_ui_pause_dialog
    pacframework_presentation_coordinators_window_coordinator --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_ui_arcade_gui_element --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_container --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_dialog_ui --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_dialog_ui --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_dialog_ui --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_hud_visibility_controller --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_inventory_layout --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_inventory_ui --> pacframework_core_events
    pacframework_presentation_ui_inventory_ui --> pacframework_core_events_bus
    pacframework_presentation_ui_inventory_ui --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_inventory_ui --> pacframework_core_inventory_inventory_manager
    pacframework_presentation_ui_inventory_ui --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_inventory_ui --> pacframework_presentation_ui_inventory_layout
    pacframework_presentation_ui_inventory_ui --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_manager --> pacframework_exceptions
    pacframework_presentation_ui_manager --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_menu_ui --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_menu_ui --> pacframework_presentation_ui_models
    pacframework_presentation_ui_menu_ui --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_pause_dialog --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_pause_dialog --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_protocols --> pacframework_presentation_ui_models
    pacframework_presentation_ui_save_load_dialog --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_save_load_dialog --> pacframework_core_savegame_models
    pacframework_presentation_ui_save_load_dialog --> pacframework_core_savegame_save_manager
    pacframework_presentation_ui_save_load_dialog --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_save_load_dialog --> pacframework_presentation_ui_save_slot_card
    pacframework_presentation_ui_save_slot_card --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_save_slot_card --> pacframework_core_savegame_models
    pacframework_presentation_ui_scene_debug_renderer --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_scene_debug_renderer --> pacframework_core_scene_scene_manager
    pacframework_presentation_ui_scene_section --> pacframework_core_events
    pacframework_presentation_ui_scene_section --> pacframework_core_events_bus
    pacframework_presentation_ui_scene_section --> pacframework_core_interactions_models
    pacframework_presentation_ui_scene_section --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_scene_section --> pacframework_core_registries_drawable
    pacframework_presentation_ui_scene_section --> pacframework_core_scene_entities
    pacframework_presentation_ui_scene_section --> pacframework_core_scene_models
    pacframework_presentation_ui_scene_section --> pacframework_core_scene_scene_manager
    pacframework_presentation_ui_scene_section --> pacframework_presentation_camera_controller
    pacframework_presentation_ui_scene_section --> pacframework_presentation_ui_scene_debug_renderer
    pacframework_presentation_ui_scene_section --> pacframework_rendering_drawables_base
    pacframework_presentation_ui_scene_section --> pacframework_rendering_drawables_player
    pacframework_presentation_views_gameplay_view --> pacframework_core_context
    pacframework_presentation_views_gameplay_view --> pacframework_core_engine
    pacframework_presentation_views_gameplay_view --> pacframework_core_events
    pacframework_presentation_views_gameplay_view --> pacframework_core_navigation_geometry
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_commands_base
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_commands_dispatcher
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_context
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_audio_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_interaction_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_narrative_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_render_pipeline
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_save_load_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_scene_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_viewport_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_window_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_ui_protocols
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_ui_save_load_dialog
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_ui_scene_section
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_viewport
    pacframework_rendering_animation_lpc --> pacframework_core_navigation_geometry
    pacframework_rendering_animation_lpc --> pacframework_exceptions
    pacframework_rendering_animation_lpc --> pacframework_rendering_animation_provider
    pacframework_rendering_animation_manifest --> pacframework_core_json_loader
    pacframework_rendering_animation_manifest --> pacframework_core_navigation_geometry
    pacframework_rendering_animation_manifest --> pacframework_exceptions
    pacframework_rendering_animation_manifest --> pacframework_rendering_animation_models
    pacframework_rendering_animation_manifest --> pacframework_rendering_animation_provider
    pacframework_rendering_animation_provider --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_controllers_destination
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_controllers_ellipse
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_controllers_patrol
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_controllers_stationary
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_registries_drawable
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_registries_movement
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_scene_drawings
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_scene_entities
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_scene_scene_manager
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_animation_lpc
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_animation_manifest
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_entity_sprite_renderer
    pacframework_rendering_drawables_base --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_controllers_destination
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_controllers_ellipse
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_controllers_patrol
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_controllers_stationary
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_moving_image --> pacframework_core_registries_drawable
    pacframework_rendering_drawables_moving_image --> pacframework_core_registries_movement
    pacframework_rendering_drawables_moving_image --> pacframework_core_scene_drawings
    pacframework_rendering_drawables_moving_image --> pacframework_core_scene_entities
    pacframework_rendering_drawables_moving_image --> pacframework_core_scene_scene_manager
    pacframework_rendering_drawables_moving_image --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_moving_image --> pacframework_rendering_static_image_renderer
    pacframework_rendering_drawables_player --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_player --> pacframework_core_scene_entities
    pacframework_rendering_drawables_player --> pacframework_rendering_entity_sprite_renderer
    pacframework_rendering_drawables_static_image --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_static_image --> pacframework_core_registries_drawable
    pacframework_rendering_drawables_static_image --> pacframework_core_scene_drawings
    pacframework_rendering_drawables_static_image --> pacframework_core_scene_entities
    pacframework_rendering_drawables_static_image --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_static_image --> pacframework_rendering_static_image_renderer
    pacframework_rendering_entity_sprite_renderer --> pacframework_core_navigation_geometry
    pacframework_rendering_entity_sprite_renderer --> pacframework_core_scene_entities
    pacframework_rendering_entity_sprite_renderer --> pacframework_rendering_animation
    pacframework_rendering_static_image_renderer --> pacframework_core_navigation_geometry
    pacframework_testing_validators --> pacframework_core_assets_models
    pacframework_testing_validators --> pacframework_core_json_loader
```
