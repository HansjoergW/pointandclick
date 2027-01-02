---
id: ARC-MODULE-DEPENDENCIES-GRAPH
title: Module Dependencies Graph
type: architecture
status: draft
description: Complete automatically generated module dependency graph across pacframework and pacdesigner source code.
tags: [architecture, module, dependencies, graph, mermaid]
---

# Module Dependency Graph (pacframework & pacdesigner)

```mermaid
graph TD
    subgraph BUILDER [builder]
        pacframework_builder_context_builder["builder.context_builder"]
        pacframework_builder_environment_builder["builder.environment_builder"]
        pacframework_builder_ui_builder["builder.ui_builder"]
    end
    subgraph CORE [core]
        pacframework_core_assets_lpc_credits["core.assets.lpc_credits"]
        pacframework_core_assets_models["core.assets.models"]
        pacframework_core_audio_audio_manager["core.audio.audio_manager"]
        pacframework_core_audio_driver["core.audio.driver"]
        pacframework_core_audio_emitter["core.audio.emitter"]
        pacframework_core_audio_emitter_manager["core.audio.emitter_manager"]
        pacframework_core_audio_fade_controller["core.audio.fade_controller"]
        pacframework_core_audio_models["core.audio.models"]
        pacframework_core_context["core.context"]
        pacframework_core_engine_asset_config["core.engine.asset_config"]
        pacframework_core_engine_cursor_config["core.engine.cursor_config"]
        pacframework_core_engine_game_config["core.engine.game_config"]
        pacframework_core_events_bus["core.events.bus"]
        pacframework_core_events_camera["core.events.camera"]
        pacframework_core_events_cutscene["core.events.cutscene"]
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
        pacframework_core_inventory_naming["core.inventory.naming"]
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
        pacframework_core_navigation_pixel_geometry["core.navigation.pixel_geometry"]
        pacframework_core_navigation_protocols["core.navigation.protocols"]
        pacframework_core_navigation_visibility_graph["core.navigation.visibility_graph"]
        pacframework_core_navigation_walkbox_graph["core.navigation.walkbox_graph"]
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
        pacframework_core_scene_entities_animator["core.scene.entities_animator"]
        pacframework_core_scene_models["core.scene.models"]
        pacframework_core_scene_scene_manager["core.scene.scene_manager"]
    end
    subgraph DESIGNER_APP [designer_app]
        pacdesigner_app_icon_provider["🎨 app.icon_provider"]
        pacdesigner_app_layout_manager["🎨 app.layout_manager"]
        pacdesigner_app_main_window["🎨 app.main_window"]
        pacdesigner_app_main_window_file_actions["🎨 app.main_window_file_actions"]
        pacdesigner_app_preview_actions_coordinator["🎨 app.preview_actions_coordinator"]
        pacdesigner_app_undo_shortcut_filter["🎨 app.undo_shortcut_filter"]
        pacdesigner_app_workspace_coordinator["🎨 app.workspace_coordinator"]
    end
    subgraph DESIGNER_CANVASPANE [designer_canvaspane]
        pacdesigner_canvaspane_canvas_pane_widget["🎨 canvaspane.canvas_pane_widget"]
        pacdesigner_canvaspane_cutscene_gizmo["🎨 canvaspane.cutscene_gizmo"]
        pacdesigner_canvaspane_cutscene_overlay["🎨 canvaspane.cutscene_overlay"]
        pacdesigner_canvaspane_drawing_animated_drawing["🎨 canvaspane.drawing.animated_drawing"]
        pacdesigner_canvaspane_drawing_fallback_drawing["🎨 canvaspane.drawing.fallback_drawing"]
        pacdesigner_canvaspane_drawing_static_drawing["🎨 canvaspane.drawing.static_drawing"]
        pacdesigner_canvaspane_elements_background_element["🎨 canvaspane.elements.background_element"]
        pacdesigner_canvaspane_elements_drawable_element["🎨 canvaspane.elements.drawable_element"]
        pacdesigner_canvaspane_elements_drawable_resize_handles["🎨 canvaspane.elements.drawable_resize_handles"]
        pacdesigner_canvaspane_elements_elevation_handle["🎨 canvaspane.elements.elevation_handle"]
        pacdesigner_canvaspane_elements_foreground_element["🎨 canvaspane.elements.foreground_element"]
        pacdesigner_canvaspane_elements_hotspot_element["🎨 canvaspane.elements.hotspot_element"]
        pacdesigner_canvaspane_elements_navigation_element["🎨 canvaspane.elements.navigation_element"]
        pacdesigner_canvaspane_elements_parallax_layer_element["🎨 canvaspane.elements.parallax_layer_element"]
        pacdesigner_canvaspane_elements_perspective_horizon_element["🎨 canvaspane.elements.perspective_horizon_element"]
        pacdesigner_canvaspane_elements_perspective_scaling["🎨 canvaspane.elements.perspective_scaling"]
        pacdesigner_canvaspane_elements_player_element["🎨 canvaspane.elements.player_element"]
        pacdesigner_canvaspane_elements_static_audio_emitter_element["🎨 canvaspane.elements.static_audio_emitter_element"]
        pacdesigner_canvaspane_elements_walkbox_element["🎨 canvaspane.elements.walkbox_element"]
        pacdesigner_canvaspane_ellipse_movement_gizmo["🎨 canvaspane.ellipse_movement_gizmo"]
        pacdesigner_canvaspane_events["🎨 canvaspane.events"]
        pacdesigner_canvaspane_manipulator["🎨 canvaspane.manipulator"]
        pacdesigner_canvaspane_movement_gizmos["🎨 canvaspane.movement_gizmos"]
        pacdesigner_canvaspane_pane_manager["🎨 canvaspane.pane_manager"]
        pacdesigner_canvaspane_panes_editor_pane["🎨 canvaspane.panes.editor_pane"]
        pacdesigner_canvaspane_panes_game_pane["🎨 canvaspane.panes.game_pane"]
        pacdesigner_canvaspane_panes_guide_pane["🎨 canvaspane.panes.guide_pane"]
        pacdesigner_canvaspane_projection_drawable_projection["🎨 canvaspane.projection.drawable_projection"]
        pacdesigner_canvaspane_projection_geometry_projection["🎨 canvaspane.projection.geometry_projection"]
        pacdesigner_canvaspane_projection_builder["🎨 canvaspane.projection_builder"]
        pacdesigner_canvaspane_protocols["🎨 canvaspane.protocols"]
        pacdesigner_canvaspane_registries_drawing_strategies["🎨 canvaspane.registries.drawing_strategies"]
        pacdesigner_canvaspane_registries_movement_strategies["🎨 canvaspane.registries.movement_strategies"]
        pacdesigner_canvaspane_registries_registries["🎨 canvaspane.registries.registries"]
        pacdesigner_canvaspane_scene_model["🎨 canvaspane.scene_model"]
    end
    subgraph DESIGNER_COMMANDS [designer_commands]
        pacdesigner_commands_base_command["🎨 commands.base_command"]
        pacdesigner_commands_cutscene_commands["🎨 commands.cutscene_commands"]
        pacdesigner_commands_drawing_audio_commands["🎨 commands.drawing_audio_commands"]
        pacdesigner_commands_drawing_commands["🎨 commands.drawing_commands"]
        pacdesigner_commands_drawing_perspective_commands["🎨 commands.drawing_perspective_commands"]
        pacdesigner_commands_drawing_visual_commands["🎨 commands.drawing_visual_commands"]
        pacdesigner_commands_hotspot_commands["🎨 commands.hotspot_commands"]
        pacdesigner_commands_layer_commands["🎨 commands.layer_commands"]
        pacdesigner_commands_movement_commands["🎨 commands.movement_commands"]
        pacdesigner_commands_scene_property_commands["🎨 commands.scene_property_commands"]
        pacdesigner_commands_static_audio_commands["🎨 commands.static_audio_commands"]
        pacdesigner_commands_vertex_commands["🎨 commands.vertex_commands"]
        pacdesigner_commands_walkbox_commands["🎨 commands.walkbox_commands"]
    end
    subgraph DESIGNER_CUTSCENE [designer_cutscene]
        pacdesigner_cutscene_preview_player["🎨 cutscene.preview_player"]
        pacdesigner_cutscene_sequencer_model["🎨 cutscene.sequencer_model"]
        pacdesigner_cutscene_sequencer_panel["🎨 cutscene.sequencer_panel"]
    end
    subgraph DESIGNER_DIALOGS [designer_dialogs]
        pacdesigner_dialogs_animation_preview_widget["🎨 dialogs.animation_preview_widget"]
        pacdesigner_dialogs_audio_preview_picker["🎨 dialogs.audio_preview_picker"]
        pacdesigner_dialogs_new_scene_dialog["🎨 dialogs.new_scene_dialog"]
        pacdesigner_dialogs_scoped_asset_picker["🎨 dialogs.scoped_asset_picker"]
        pacdesigner_dialogs_spritesheet_manifest["🎨 dialogs.spritesheet_manifest"]
        pacdesigner_dialogs_spritesheet_picker["🎨 dialogs.spritesheet_picker"]
        pacdesigner_dialogs_thumbnail_cache["🎨 dialogs.thumbnail_cache"]
    end
    subgraph DESIGNER_HIERARCHY [designer_hierarchy]
        pacdesigner_hierarchy_add_drawing_dialog["🎨 hierarchy.add_drawing_dialog"]
        pacdesigner_hierarchy_scene_tree_model["🎨 hierarchy.scene_tree_model"]
        pacdesigner_hierarchy_scene_tree_view["🎨 hierarchy.scene_tree_view"]
        pacdesigner_hierarchy_tree_builder["🎨 hierarchy.tree_builder"]
        pacdesigner_hierarchy_tree_node["🎨 hierarchy.tree_node"]
        pacdesigner_hierarchy_tree_visibility_helper["🎨 hierarchy.tree_visibility_helper"]
    end
    subgraph DESIGNER_INSPECTOR [designer_inspector]
        pacdesigner_inspector_coordinate_list_widget["🎨 inspector.coordinate_list_widget"]
        pacdesigner_inspector_cutscene_step_inspector["🎨 inspector.cutscene_step_inspector"]
        pacdesigner_inspector_drawing_audio_section["🎨 inspector.drawing_audio_section"]
        pacdesigner_inspector_drawing_inspector["🎨 inspector.drawing_inspector"]
        pacdesigner_inspector_drawing_perspective_section["🎨 inspector.drawing_perspective_section"]
        pacdesigner_inspector_drawing_transform_widget["🎨 inspector.drawing_transform_widget"]
        pacdesigner_inspector_drawing_visual_section["🎨 inspector.drawing_visual_section"]
        pacdesigner_inspector_environment_audio_inspector["🎨 inspector.environment.audio_inspector"]
        pacdesigner_inspector_environment_environment_inspector["🎨 inspector.environment.environment_inspector"]
        pacdesigner_inspector_environment_scene_environment_inspector["🎨 inspector.environment.scene_environment_inspector"]
        pacdesigner_inspector_environment_static_audio_emitter_inspector["🎨 inspector.environment.static_audio_emitter_inspector"]
        pacdesigner_inspector_hotspot_action_suggestions["🎨 inspector.hotspot.action_suggestions"]
        pacdesigner_inspector_hotspot_embedded_hotspot_section["🎨 inspector.hotspot.embedded_hotspot_section"]
        pacdesigner_inspector_hotspot_hotspot_properties_widget["🎨 inspector.hotspot.hotspot_properties_widget"]
        pacdesigner_inspector_hotspot_inspector["🎨 inspector.hotspot_inspector"]
        pacdesigner_inspector_inspector_panel["🎨 inspector.inspector_panel"]
        pacdesigner_inspector_layer_inspector["🎨 inspector.layer_inspector"]
        pacdesigner_inspector_movement_ellipse_section["🎨 inspector.movement.ellipse_section"]
        pacdesigner_inspector_movement_patrol_adapter["🎨 inspector.movement.patrol_adapter"]
        pacdesigner_inspector_movement_patrol_section["🎨 inspector.movement.patrol_section"]
        pacdesigner_inspector_movement_registry["🎨 inspector.movement.registry"]
        pacdesigner_inspector_movement_stationary_section["🎨 inspector.movement.stationary_section"]
        pacdesigner_inspector_numeric_spinbox["🎨 inspector.numeric_spinbox"]
        pacdesigner_inspector_player_entrance_detail_inspector["🎨 inspector.player.entrance_detail_inspector"]
        pacdesigner_inspector_player_entrances_inspector["🎨 inspector.player.entrances_inspector"]
        pacdesigner_inspector_player_player_inspector["🎨 inspector.player.player_inspector"]
        pacdesigner_inspector_polygon_adapters["🎨 inspector.polygon_adapters"]
        pacdesigner_inspector_sprite_visual_override_widgets["🎨 inspector.sprite_visual_override_widgets"]
        pacdesigner_inspector_walkbox_inspector["🎨 inspector.walkbox_inspector"]
    end
    subgraph DESIGNER_MAIN [designer_main]
        pacdesigner_main["🎨 main"]
    end
    subgraph DESIGNER_PREVIEW [designer_preview]
        pacdesigner_preview_models["🎨 preview.models"]
        pacdesigner_preview_run_dialog["🎨 preview.run_dialog"]
        pacdesigner_preview_state_builder["🎨 preview.state_builder"]
        pacdesigner_preview_subprocess_runner["🎨 preview.subprocess_runner"]
        pacdesigner_preview_variable_extractor["🎨 preview.variable_extractor"]
    end
    subgraph DESIGNER_SPRITE_CREATOR [designer_sprite_creator]
        pacdesigner_sprite_creator___main__["🎨 sprite_creator.__main__"]
        pacdesigner_sprite_creator_asset_catalog["🎨 sprite_creator.asset_catalog"]
        pacdesigner_sprite_creator_dialog["🎨 sprite_creator.dialog"]
        pacdesigner_sprite_creator_exporter["🎨 sprite_creator.exporter"]
        pacdesigner_sprite_creator_layer_model["🎨 sprite_creator.layer_model"]
        pacdesigner_sprite_creator_preview_widget["🎨 sprite_creator.preview_widget"]
    end
    subgraph DESIGNER_STATE [designer_state]
        pacdesigner_state_audio_emitter_mutator["🎨 state.audio_emitter_mutator"]
        pacdesigner_state_cutscene_mutator["🎨 state.cutscene_mutator"]
        pacdesigner_state_disk_watcher["🎨 state.disk_watcher"]
        pacdesigner_state_document_context["🎨 state.document_context"]
        pacdesigner_state_drawing_mutator["🎨 state.drawing_mutator"]
        pacdesigner_state_geometry_mutator["🎨 state.geometry_mutator"]
        pacdesigner_state_project_resolver["🎨 state.project_resolver"]
        pacdesigner_state_scene_io["🎨 state.scene_io"]
        pacdesigner_state_scene_settings_manager["🎨 state.scene_settings_manager"]
        pacdesigner_state_staging_manager["🎨 state.staging_manager"]
        pacdesigner_state_visibility_manager["🎨 state.visibility_manager"]
        pacdesigner_state_workspace_manager["🎨 state.workspace_manager"]
        pacdesigner_state_workspace_models["🎨 state.workspace_models"]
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
        pacframework_presentation_coordinators_save_load_coordinator["presentation.coordinators.save_load_coordinator"]
        pacframework_presentation_coordinators_scene_coordinator["presentation.coordinators.scene_coordinator"]
        pacframework_presentation_coordinators_viewport_coordinator["presentation.coordinators.viewport_coordinator"]
        pacframework_presentation_coordinators_window_coordinator["presentation.coordinators.window_coordinator"]
        pacframework_presentation_interactions_scene_interaction_handler["presentation.interactions.scene_interaction_handler"]
        pacframework_presentation_preview_bootstrap["presentation.preview_bootstrap"]
        pacframework_presentation_rendering_parallax_scenery_renderer["presentation.rendering.parallax_scenery_renderer"]
        pacframework_presentation_ui_arcade_gui_element["presentation.ui.arcade_gui_element"]
        pacframework_presentation_ui_container["presentation.ui.container"]
        pacframework_presentation_ui_cursor_ui["presentation.ui.cursor_ui"]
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
        pacframework_presentation_views_main_menu_view["presentation.views.main_menu_view"]
        pacframework_presentation_views_protocols["presentation.views.protocols"]
    end
    subgraph RENDERING [rendering]
        pacframework_rendering_animation_manifest["rendering.animation.manifest"]
        pacframework_rendering_animation_models["rendering.animation.models"]
        pacframework_rendering_animation_provider["rendering.animation.provider"]
        pacframework_rendering_drawables_animated_sprite["rendering.drawables.animated_sprite"]
        pacframework_rendering_drawables_base["rendering.drawables.base"]
        pacframework_rendering_drawables_moving_image["rendering.drawables.moving_image"]
        pacframework_rendering_drawables_player["rendering.drawables.player"]
        pacframework_rendering_drawables_static_image["rendering.drawables.static_image"]
        pacframework_rendering_entity_sprite_renderer["rendering.entity_sprite_renderer"]
        pacframework_rendering_layout["rendering.layout"]
        pacframework_rendering_object_sheet["rendering.object_sheet"]
        pacframework_rendering_static_image_renderer["rendering.static_image_renderer"]
    end
    subgraph TESTING [testing]
        pacframework_testing_validators_advisories["testing.validators_advisories"]
        pacframework_testing_validators_config["testing.validators_config"]
        pacframework_testing_validators_i18n["testing.validators_i18n"]
        pacframework_testing_validators_items["testing.validators_items"]
        pacframework_testing_validators_media["testing.validators_media"]
        pacframework_testing_validators_parallax["testing.validators_parallax"]
        pacframework_testing_validators_preproduction["testing.validators_preproduction"]
        pacframework_testing_validators_scenes["testing.validators_scenes"]
        pacframework_testing_validators_story["testing.validators_story"]
    end
    subgraph TESTINGTEST_PLUGIN [testingtest_plugin]
        pacframework_testingtest_plugin["testingtest_plugin"]
    end
    pacdesigner_app_layout_manager --> pacdesigner_hierarchy_scene_tree_view
    pacdesigner_app_layout_manager --> pacdesigner_inspector_inspector_panel
    pacdesigner_app_main_window --> pacdesigner_app_icon_provider
    pacdesigner_app_main_window --> pacdesigner_app_layout_manager
    pacdesigner_app_main_window --> pacdesigner_app_main_window_file_actions
    pacdesigner_app_main_window --> pacdesigner_app_preview_actions_coordinator
    pacdesigner_app_main_window --> pacdesigner_app_undo_shortcut_filter
    pacdesigner_app_main_window --> pacdesigner_app_workspace_coordinator
    pacdesigner_app_main_window --> pacdesigner_canvaspane_canvas_pane_widget
    pacdesigner_app_main_window --> pacdesigner_canvaspane_pane_manager
    pacdesigner_app_main_window --> pacdesigner_canvaspane_panes_editor_pane
    pacdesigner_app_main_window --> pacdesigner_canvaspane_panes_game_pane
    pacdesigner_app_main_window --> pacdesigner_canvaspane_panes_guide_pane
    pacdesigner_app_main_window --> pacdesigner_canvaspane_projection_builder
    pacdesigner_app_main_window --> pacdesigner_canvaspane_scene_model
    pacdesigner_app_main_window --> pacdesigner_cutscene_preview_player
    pacdesigner_app_main_window --> pacdesigner_cutscene_sequencer_panel
    pacdesigner_app_main_window --> pacdesigner_hierarchy_scene_tree_view
    pacdesigner_app_main_window --> pacdesigner_inspector_inspector_panel
    pacdesigner_app_main_window --> pacdesigner_sprite_creator_dialog
    pacdesigner_app_main_window --> pacdesigner_state_document_context
    pacdesigner_app_main_window --> pacdesigner_state_project_resolver
    pacdesigner_app_main_window --> pacframework_core_navigation_geometry
    pacdesigner_app_main_window_file_actions --> pacdesigner_app_main_window
    pacdesigner_app_main_window_file_actions --> pacdesigner_dialogs_new_scene_dialog
    pacdesigner_app_main_window_file_actions --> pacdesigner_state_project_resolver
    pacdesigner_app_main_window_file_actions --> pacdesigner_state_scene_io
    pacdesigner_app_main_window_file_actions --> pacframework_core_json_loader
    pacdesigner_app_main_window_file_actions --> pacframework_core_navigation_controllers_base
    pacdesigner_app_main_window_file_actions --> pacframework_core_scene_models
    pacdesigner_app_preview_actions_coordinator --> pacdesigner_app_icon_provider
    pacdesigner_app_preview_actions_coordinator --> pacdesigner_app_main_window
    pacdesigner_app_preview_actions_coordinator --> pacdesigner_preview_models
    pacdesigner_app_preview_actions_coordinator --> pacdesigner_preview_run_dialog
    pacdesigner_app_preview_actions_coordinator --> pacdesigner_preview_subprocess_runner
    pacdesigner_app_preview_actions_coordinator --> pacdesigner_state_document_context
    pacdesigner_app_undo_shortcut_filter --> pacdesigner_state_document_context
    pacdesigner_app_workspace_coordinator --> pacdesigner_app_main_window
    pacdesigner_app_workspace_coordinator --> pacdesigner_state_disk_watcher
    pacdesigner_app_workspace_coordinator --> pacdesigner_state_document_context
    pacdesigner_app_workspace_coordinator --> pacdesigner_state_scene_settings_manager
    pacdesigner_app_workspace_coordinator --> pacdesigner_state_staging_manager
    pacdesigner_app_workspace_coordinator --> pacdesigner_state_workspace_manager
    pacdesigner_app_workspace_coordinator --> pacdesigner_state_workspace_models
    pacdesigner_app_workspace_coordinator --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_canvas_pane_widget --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_canvas_pane_widget --> pacdesigner_canvaspane_pane_manager
    pacdesigner_canvaspane_canvas_pane_widget --> pacdesigner_canvaspane_panes_editor_pane
    pacdesigner_canvaspane_canvas_pane_widget --> pacdesigner_canvaspane_panes_game_pane
    pacdesigner_canvaspane_canvas_pane_widget --> pacdesigner_state_document_context
    pacdesigner_canvaspane_canvas_pane_widget --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_cutscene_gizmo --> pacdesigner_canvaspane_cutscene_overlay
    pacdesigner_canvaspane_cutscene_gizmo --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_cutscene_gizmo --> pacdesigner_commands_cutscene_commands
    pacdesigner_canvaspane_cutscene_gizmo --> pacdesigner_cutscene_preview_player
    pacdesigner_canvaspane_cutscene_gizmo --> pacdesigner_state_cutscene_mutator
    pacdesigner_canvaspane_cutscene_gizmo --> pacdesigner_state_document_context
    pacdesigner_canvaspane_cutscene_gizmo --> pacframework_core_narrative_cutscenes_models
    pacdesigner_canvaspane_cutscene_gizmo --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_cutscene_overlay --> pacdesigner_state_cutscene_mutator
    pacdesigner_canvaspane_cutscene_overlay --> pacframework_core_narrative_cutscenes_models
    pacdesigner_canvaspane_cutscene_overlay --> pacframework_core_navigation_controllers_base
    pacdesigner_canvaspane_cutscene_overlay --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_cutscene_overlay --> pacframework_core_scene_models
    pacdesigner_canvaspane_cutscene_overlay --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_canvaspane_cutscene_overlay --> pacframework_rendering_drawables_static_image
    pacdesigner_canvaspane_drawing_animated_drawing --> pacframework_core_json_loader
    pacdesigner_canvaspane_drawing_animated_drawing --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_drawing_animated_drawing --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_drawing_animated_drawing --> pacframework_rendering_animation_models
    pacdesigner_canvaspane_drawing_animated_drawing --> pacframework_rendering_layout
    pacdesigner_canvaspane_drawing_static_drawing --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_drawing_static_drawing --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_drawing_static_drawing --> pacframework_rendering_layout
    pacdesigner_canvaspane_elements_background_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_elements_drawable_resize_handles
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_elements_elevation_handle
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_elements_perspective_scaling
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_ellipse_movement_gizmo
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_movement_gizmos
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_commands_drawing_commands
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_commands_drawing_visual_commands
    pacdesigner_canvaspane_elements_drawable_element --> pacdesigner_state_document_context
    pacdesigner_canvaspane_elements_drawable_element --> pacframework_core_audio_models
    pacdesigner_canvaspane_elements_drawable_element --> pacframework_core_scene_drawings
    pacdesigner_canvaspane_elements_drawable_element --> pacframework_rendering_layout
    pacdesigner_canvaspane_elements_drawable_resize_handles --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_drawable_resize_handles --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_elements_elevation_handle --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_elevation_handle --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_foreground_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_hotspot_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_hotspot_element --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_hotspot_element --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_elements_hotspot_element --> pacdesigner_commands_hotspot_commands
    pacdesigner_canvaspane_elements_hotspot_element --> pacdesigner_state_document_context
    pacdesigner_canvaspane_elements_navigation_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_navigation_element --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_navigation_element --> pacdesigner_commands_scene_property_commands
    pacdesigner_canvaspane_elements_navigation_element --> pacdesigner_state_document_context
    pacdesigner_canvaspane_elements_navigation_element --> pacframework_core_interactions_models
    pacdesigner_canvaspane_elements_navigation_element --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_elements_parallax_layer_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_parallax_layer_element --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_elements_parallax_layer_element --> pacframework_rendering_layout
    pacdesigner_canvaspane_elements_perspective_horizon_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_perspective_scaling --> pacframework_core_scene_drawings
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_canvaspane_elements_elevation_handle
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_canvaspane_elements_perspective_scaling
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_commands_scene_property_commands
    pacdesigner_canvaspane_elements_player_element --> pacdesigner_state_document_context
    pacdesigner_canvaspane_elements_player_element --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_elements_player_element --> pacframework_core_scene_drawings
    pacdesigner_canvaspane_elements_player_element --> pacframework_rendering_layout
    pacdesigner_canvaspane_elements_static_audio_emitter_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_static_audio_emitter_element --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_static_audio_emitter_element --> pacdesigner_commands_static_audio_commands
    pacdesigner_canvaspane_elements_static_audio_emitter_element --> pacdesigner_state_document_context
    pacdesigner_canvaspane_elements_static_audio_emitter_element --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_elements_walkbox_element --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_elements_walkbox_element --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_elements_walkbox_element --> pacdesigner_commands_vertex_commands
    pacdesigner_canvaspane_elements_walkbox_element --> pacdesigner_state_document_context
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacdesigner_commands_drawing_commands
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacdesigner_commands_movement_commands
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacdesigner_state_document_context
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacframework_core_navigation_controllers_ellipse
    pacdesigner_canvaspane_ellipse_movement_gizmo --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_events --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_manipulator --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_movement_gizmos --> pacdesigner_canvaspane_ellipse_movement_gizmo
    pacdesigner_canvaspane_movement_gizmos --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_movement_gizmos --> pacdesigner_canvaspane_manipulator
    pacdesigner_canvaspane_movement_gizmos --> pacdesigner_commands_movement_commands
    pacdesigner_canvaspane_movement_gizmos --> pacdesigner_state_document_context
    pacdesigner_canvaspane_movement_gizmos --> pacframework_core_navigation_controllers_patrol
    pacdesigner_canvaspane_movement_gizmos --> pacframework_core_navigation_pixel_geometry
    pacdesigner_canvaspane_pane_manager --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_pane_manager --> pacdesigner_canvaspane_panes_game_pane
    pacdesigner_canvaspane_pane_manager --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_pane_manager --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_panes_editor_pane --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_panes_editor_pane --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_panes_editor_pane --> pacdesigner_canvaspane_scene_model
    pacdesigner_canvaspane_panes_game_pane --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_panes_game_pane --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_panes_game_pane --> pacdesigner_canvaspane_scene_model
    pacdesigner_canvaspane_panes_game_pane --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_panes_guide_pane --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_panes_guide_pane --> pacdesigner_canvaspane_scene_model
    pacdesigner_canvaspane_projection_drawable_projection --> pacdesigner_canvaspane_drawing_fallback_drawing
    pacdesigner_canvaspane_projection_drawable_projection --> pacdesigner_canvaspane_elements_drawable_element
    pacdesigner_canvaspane_projection_drawable_projection --> pacdesigner_canvaspane_elements_player_element
    pacdesigner_canvaspane_projection_drawable_projection --> pacdesigner_canvaspane_registries_registries
    pacdesigner_canvaspane_projection_drawable_projection --> pacdesigner_state_document_context
    pacdesigner_canvaspane_projection_drawable_projection --> pacframework_core_scene_drawings
    pacdesigner_canvaspane_projection_drawable_projection --> pacframework_rendering_animation_models
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_elements_drawable_element
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_elements_hotspot_element
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_elements_navigation_element
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_elements_static_audio_emitter_element
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_elements_walkbox_element
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_canvaspane_scene_model
    pacdesigner_canvaspane_projection_geometry_projection --> pacdesigner_state_document_context
    pacdesigner_canvaspane_projection_geometry_projection --> pacframework_core_interactions_models
    pacdesigner_canvaspane_projection_geometry_projection --> pacframework_core_navigation_walkbox_graph
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_cutscene_gizmo
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_background_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_drawable_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_foreground_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_parallax_layer_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_perspective_horizon_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_player_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_elements_walkbox_element
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_projection_drawable_projection
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_projection_geometry_projection
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_registries_registries
    pacdesigner_canvaspane_projection_builder --> pacdesigner_canvaspane_scene_model
    pacdesigner_canvaspane_projection_builder --> pacdesigner_state_document_context
    pacdesigner_canvaspane_protocols --> pacdesigner_canvaspane_events
    pacdesigner_canvaspane_protocols --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_registries_drawing_strategies --> pacdesigner_canvaspane_drawing_fallback_drawing
    pacdesigner_canvaspane_registries_drawing_strategies --> pacdesigner_canvaspane_elements_drawable_element
    pacdesigner_canvaspane_registries_drawing_strategies --> pacdesigner_canvaspane_registries_registries
    pacdesigner_canvaspane_registries_drawing_strategies --> pacdesigner_state_document_context
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_core_navigation_controllers_base
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_core_navigation_geometry
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_core_scene_drawings
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_exceptions
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_rendering_animation_models
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_rendering_drawables_moving_image
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_rendering_drawables_static_image
    pacdesigner_canvaspane_registries_drawing_strategies --> pacframework_rendering_object_sheet
    pacdesigner_canvaspane_registries_movement_strategies --> pacdesigner_canvaspane_movement_gizmos
    pacdesigner_canvaspane_registries_movement_strategies --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_registries_movement_strategies --> pacdesigner_state_document_context
    pacdesigner_canvaspane_registries_movement_strategies --> pacframework_core_navigation_controllers_base
    pacdesigner_canvaspane_registries_movement_strategies --> pacframework_core_navigation_controllers_ellipse
    pacdesigner_canvaspane_registries_movement_strategies --> pacframework_core_navigation_controllers_patrol
    pacdesigner_canvaspane_registries_registries --> pacdesigner_canvaspane_elements_drawable_element
    pacdesigner_canvaspane_registries_registries --> pacdesigner_canvaspane_movement_gizmos
    pacdesigner_canvaspane_registries_registries --> pacdesigner_canvaspane_protocols
    pacdesigner_canvaspane_registries_registries --> pacdesigner_state_document_context
    pacdesigner_canvaspane_registries_registries --> pacframework_core_navigation_controllers_base
    pacdesigner_canvaspane_registries_registries --> pacframework_core_registries_registry
    pacdesigner_canvaspane_registries_registries --> pacframework_core_scene_drawings
    pacdesigner_canvaspane_scene_model --> pacdesigner_canvaspane_protocols
    pacdesigner_commands_base_command --> pacdesigner_state_document_context
    pacdesigner_commands_cutscene_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_cutscene_commands --> pacdesigner_state_cutscene_mutator
    pacdesigner_commands_cutscene_commands --> pacdesigner_state_document_context
    pacdesigner_commands_cutscene_commands --> pacdesigner_state_scene_io
    pacdesigner_commands_cutscene_commands --> pacframework_core_narrative_cutscenes_models
    pacdesigner_commands_drawing_audio_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_drawing_audio_commands --> pacdesigner_state_document_context
    pacdesigner_commands_drawing_audio_commands --> pacframework_core_audio_models
    pacdesigner_commands_drawing_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_drawing_commands --> pacdesigner_state_document_context
    pacdesigner_commands_drawing_commands --> pacframework_core_audio_models
    pacdesigner_commands_drawing_commands --> pacframework_core_interactions_models
    pacdesigner_commands_drawing_commands --> pacframework_core_navigation_controllers_stationary
    pacdesigner_commands_drawing_commands --> pacframework_core_navigation_pixel_geometry
    pacdesigner_commands_drawing_commands --> pacframework_core_scene_drawings
    pacdesigner_commands_drawing_commands --> pacframework_core_scene_models
    pacdesigner_commands_drawing_commands --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_commands_drawing_commands --> pacframework_rendering_drawables_moving_image
    pacdesigner_commands_drawing_commands --> pacframework_rendering_drawables_static_image
    pacdesigner_commands_drawing_perspective_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_drawing_perspective_commands --> pacdesigner_state_document_context
    pacdesigner_commands_drawing_perspective_commands --> pacframework_core_scene_models
    pacdesigner_commands_drawing_perspective_commands --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_commands_drawing_perspective_commands --> pacframework_rendering_drawables_moving_image
    pacdesigner_commands_drawing_visual_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_drawing_visual_commands --> pacdesigner_state_document_context
    pacdesigner_commands_drawing_visual_commands --> pacframework_core_navigation_pixel_geometry
    pacdesigner_commands_drawing_visual_commands --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_commands_drawing_visual_commands --> pacframework_rendering_drawables_moving_image
    pacdesigner_commands_drawing_visual_commands --> pacframework_rendering_drawables_static_image
    pacdesigner_commands_hotspot_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_hotspot_commands --> pacdesigner_state_document_context
    pacdesigner_commands_hotspot_commands --> pacdesigner_state_scene_io
    pacdesigner_commands_hotspot_commands --> pacframework_core_interactions_models
    pacdesigner_commands_hotspot_commands --> pacframework_core_navigation_pixel_geometry
    pacdesigner_commands_layer_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_layer_commands --> pacdesigner_state_document_context
    pacdesigner_commands_layer_commands --> pacframework_core_scene_models
    pacdesigner_commands_movement_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_movement_commands --> pacdesigner_state_document_context
    pacdesigner_commands_movement_commands --> pacframework_core_navigation_controllers_ellipse
    pacdesigner_commands_movement_commands --> pacframework_core_navigation_controllers_patrol
    pacdesigner_commands_movement_commands --> pacframework_core_navigation_controllers_stationary
    pacdesigner_commands_movement_commands --> pacframework_core_navigation_pixel_geometry
    pacdesigner_commands_movement_commands --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_commands_movement_commands --> pacframework_rendering_drawables_moving_image
    pacdesigner_commands_scene_property_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_scene_property_commands --> pacdesigner_state_document_context
    pacdesigner_commands_scene_property_commands --> pacframework_core_interactions_models
    pacdesigner_commands_scene_property_commands --> pacframework_core_navigation_pixel_geometry
    pacdesigner_commands_scene_property_commands --> pacframework_core_scene_models
    pacdesigner_commands_static_audio_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_static_audio_commands --> pacdesigner_state_document_context
    pacdesigner_commands_static_audio_commands --> pacframework_core_audio_models
    pacdesigner_commands_vertex_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_vertex_commands --> pacdesigner_state_document_context
    pacdesigner_commands_vertex_commands --> pacframework_core_navigation_pixel_geometry
    pacdesigner_commands_walkbox_commands --> pacdesigner_commands_base_command
    pacdesigner_commands_walkbox_commands --> pacdesigner_state_document_context
    pacdesigner_commands_walkbox_commands --> pacframework_core_scene_models
    pacdesigner_cutscene_preview_player --> pacdesigner_canvaspane_cutscene_overlay
    pacdesigner_cutscene_preview_player --> pacdesigner_state_cutscene_mutator
    pacdesigner_cutscene_preview_player --> pacdesigner_state_document_context
    pacdesigner_cutscene_preview_player --> pacframework_core_narrative_cutscenes_models
    pacdesigner_cutscene_preview_player --> pacframework_core_navigation_geometry
    pacdesigner_cutscene_preview_player --> pacframework_core_navigation_pathfinding
    pacdesigner_cutscene_sequencer_model --> pacdesigner_state_cutscene_mutator
    pacdesigner_cutscene_sequencer_model --> pacframework_core_narrative_cutscenes_models
    pacdesigner_cutscene_sequencer_model --> pacframework_core_navigation_pixel_geometry
    pacdesigner_cutscene_sequencer_model --> pacframework_core_scene_models
    pacdesigner_cutscene_sequencer_panel --> pacdesigner_commands_cutscene_commands
    pacdesigner_cutscene_sequencer_panel --> pacdesigner_cutscene_sequencer_model
    pacdesigner_cutscene_sequencer_panel --> pacdesigner_state_cutscene_mutator
    pacdesigner_cutscene_sequencer_panel --> pacdesigner_state_document_context
    pacdesigner_cutscene_sequencer_panel --> pacframework_core_narrative_cutscenes_models
    pacdesigner_dialogs_animation_preview_widget --> pacdesigner_dialogs_spritesheet_manifest
    pacdesigner_dialogs_audio_preview_picker --> pacdesigner_state_document_context
    pacdesigner_dialogs_audio_preview_picker --> pacdesigner_state_project_resolver
    pacdesigner_dialogs_new_scene_dialog --> pacdesigner_dialogs_scoped_asset_picker
    pacdesigner_dialogs_new_scene_dialog --> pacdesigner_state_document_context
    pacdesigner_dialogs_new_scene_dialog --> pacframework_core_json_loader
    pacdesigner_dialogs_scoped_asset_picker --> pacdesigner_dialogs_thumbnail_cache
    pacdesigner_dialogs_scoped_asset_picker --> pacdesigner_state_document_context
    pacdesigner_dialogs_scoped_asset_picker --> pacdesigner_state_project_resolver
    pacdesigner_dialogs_scoped_asset_picker --> pacframework_core_json_loader
    pacdesigner_dialogs_scoped_asset_picker --> pacframework_exceptions
    pacdesigner_dialogs_scoped_asset_picker --> pacframework_rendering_object_sheet
    pacdesigner_dialogs_spritesheet_picker --> pacdesigner_dialogs_animation_preview_widget
    pacdesigner_dialogs_spritesheet_picker --> pacdesigner_dialogs_spritesheet_manifest
    pacdesigner_dialogs_spritesheet_picker --> pacdesigner_state_document_context
    pacdesigner_hierarchy_add_drawing_dialog --> pacdesigner_dialogs_scoped_asset_picker
    pacdesigner_hierarchy_add_drawing_dialog --> pacdesigner_dialogs_spritesheet_picker
    pacdesigner_hierarchy_add_drawing_dialog --> pacdesigner_state_document_context
    pacdesigner_hierarchy_add_drawing_dialog --> pacframework_core_navigation_controllers_stationary
    pacdesigner_hierarchy_add_drawing_dialog --> pacframework_core_navigation_pixel_geometry
    pacdesigner_hierarchy_add_drawing_dialog --> pacframework_core_scene_drawings
    pacdesigner_hierarchy_add_drawing_dialog --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_hierarchy_add_drawing_dialog --> pacframework_rendering_drawables_static_image
    pacdesigner_hierarchy_scene_tree_model --> pacdesigner_hierarchy_tree_builder
    pacdesigner_hierarchy_scene_tree_model --> pacdesigner_hierarchy_tree_node
    pacdesigner_hierarchy_scene_tree_model --> pacdesigner_hierarchy_tree_visibility_helper
    pacdesigner_hierarchy_scene_tree_model --> pacdesigner_state_document_context
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_commands_cutscene_commands
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_commands_drawing_commands
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_commands_hotspot_commands
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_commands_layer_commands
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_commands_static_audio_commands
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_commands_walkbox_commands
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_hierarchy_add_drawing_dialog
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_hierarchy_scene_tree_model
    pacdesigner_hierarchy_scene_tree_view --> pacdesigner_state_document_context
    pacdesigner_hierarchy_scene_tree_view --> pacframework_core_audio_models
    pacdesigner_hierarchy_scene_tree_view --> pacframework_core_interactions_models
    pacdesigner_hierarchy_scene_tree_view --> pacframework_core_navigation_pixel_geometry
    pacdesigner_hierarchy_scene_tree_view --> pacframework_core_scene_models
    pacdesigner_hierarchy_tree_builder --> pacdesigner_hierarchy_tree_node
    pacdesigner_hierarchy_tree_builder --> pacframework_core_interactions_models
    pacdesigner_hierarchy_tree_builder --> pacframework_core_navigation_controllers_stationary
    pacdesigner_hierarchy_tree_builder --> pacframework_core_scene_drawings
    pacdesigner_hierarchy_tree_builder --> pacframework_core_scene_models
    pacdesigner_hierarchy_tree_builder --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_hierarchy_tree_builder --> pacframework_rendering_drawables_moving_image
    pacdesigner_hierarchy_tree_visibility_helper --> pacdesigner_hierarchy_tree_node
    pacdesigner_hierarchy_tree_visibility_helper --> pacdesigner_state_document_context
    pacdesigner_inspector_coordinate_list_widget --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_cutscene_step_inspector --> pacdesigner_commands_cutscene_commands
    pacdesigner_inspector_cutscene_step_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_cutscene_step_inspector --> pacdesigner_state_cutscene_mutator
    pacdesigner_inspector_cutscene_step_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_cutscene_step_inspector --> pacframework_core_json_loader
    pacdesigner_inspector_cutscene_step_inspector --> pacframework_core_narrative_cutscenes_models
    pacdesigner_inspector_cutscene_step_inspector --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_cutscene_step_inspector --> pacframework_rendering_animation_models
    pacdesigner_inspector_cutscene_step_inspector --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_drawing_audio_section --> pacdesigner_commands_drawing_audio_commands
    pacdesigner_inspector_drawing_audio_section --> pacdesigner_dialogs_audio_preview_picker
    pacdesigner_inspector_drawing_audio_section --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_drawing_audio_section --> pacdesigner_state_document_context
    pacdesigner_inspector_drawing_audio_section --> pacframework_core_audio_models
    pacdesigner_inspector_drawing_inspector --> pacdesigner_commands_drawing_commands
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_drawing_audio_section
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_drawing_perspective_section
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_drawing_visual_section
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_hotspot_embedded_hotspot_section
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_inspector_panel
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_movement_registry
    pacdesigner_inspector_drawing_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_drawing_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_drawing_inspector --> pacframework_core_scene_drawings
    pacdesigner_inspector_drawing_inspector --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_drawing_inspector --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_drawing_inspector --> pacframework_rendering_drawables_static_image
    pacdesigner_inspector_drawing_perspective_section --> pacdesigner_commands_drawing_perspective_commands
    pacdesigner_inspector_drawing_perspective_section --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_drawing_perspective_section --> pacdesigner_state_document_context
    pacdesigner_inspector_drawing_perspective_section --> pacframework_core_scene_drawings
    pacdesigner_inspector_drawing_perspective_section --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_drawing_perspective_section --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_drawing_transform_widget --> pacdesigner_commands_drawing_visual_commands
    pacdesigner_inspector_drawing_transform_widget --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_drawing_transform_widget --> pacdesigner_state_document_context
    pacdesigner_inspector_drawing_transform_widget --> pacframework_core_json_loader
    pacdesigner_inspector_drawing_transform_widget --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_drawing_transform_widget --> pacframework_exceptions
    pacdesigner_inspector_drawing_transform_widget --> pacframework_rendering_animation_models
    pacdesigner_inspector_drawing_transform_widget --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_drawing_transform_widget --> pacframework_rendering_drawables_static_image
    pacdesigner_inspector_drawing_transform_widget --> pacframework_rendering_object_sheet
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_commands_drawing_commands
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_commands_drawing_visual_commands
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_dialogs_scoped_asset_picker
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_dialogs_spritesheet_picker
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_inspector_drawing_transform_widget
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_inspector_sprite_visual_override_widgets
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_sprite_creator_dialog
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_state_document_context
    pacdesigner_inspector_drawing_visual_section --> pacdesigner_state_workspace_manager
    pacdesigner_inspector_drawing_visual_section --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_drawing_visual_section --> pacframework_rendering_animation_models
    pacdesigner_inspector_drawing_visual_section --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_drawing_visual_section --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_drawing_visual_section --> pacframework_rendering_drawables_static_image
    pacdesigner_inspector_environment_audio_inspector --> pacdesigner_commands_scene_property_commands
    pacdesigner_inspector_environment_audio_inspector --> pacdesigner_dialogs_audio_preview_picker
    pacdesigner_inspector_environment_audio_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_environment_audio_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_environment_audio_inspector --> pacframework_core_scene_models
    pacdesigner_inspector_environment_environment_inspector --> pacdesigner_commands_scene_property_commands
    pacdesigner_inspector_environment_environment_inspector --> pacdesigner_dialogs_scoped_asset_picker
    pacdesigner_inspector_environment_environment_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_environment_scene_environment_inspector --> pacdesigner_commands_scene_property_commands
    pacdesigner_inspector_environment_scene_environment_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_environment_scene_environment_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_environment_scene_environment_inspector --> pacframework_core_scene_drawings
    pacdesigner_inspector_environment_scene_environment_inspector --> pacframework_core_scene_models
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacdesigner_commands_static_audio_commands
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacdesigner_dialogs_audio_preview_picker
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacdesigner_state_audio_emitter_mutator
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacframework_core_audio_models
    pacdesigner_inspector_environment_static_audio_emitter_inspector --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_hotspot_action_suggestions --> pacdesigner_state_document_context
    pacdesigner_inspector_hotspot_action_suggestions --> pacdesigner_state_project_resolver
    pacdesigner_inspector_hotspot_action_suggestions --> pacframework_core_inventory_models
    pacdesigner_inspector_hotspot_embedded_hotspot_section --> pacdesigner_inspector_hotspot_hotspot_properties_widget
    pacdesigner_inspector_hotspot_embedded_hotspot_section --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_hotspot_embedded_hotspot_section --> pacdesigner_state_document_context
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacdesigner_commands_cutscene_commands
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacdesigner_commands_hotspot_commands
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacdesigner_inspector_hotspot_action_suggestions
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacdesigner_state_document_context
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacframework_core_interactions_models
    pacdesigner_inspector_hotspot_hotspot_properties_widget --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_hotspot_inspector --> pacdesigner_inspector_coordinate_list_widget
    pacdesigner_inspector_hotspot_inspector --> pacdesigner_inspector_hotspot_hotspot_properties_widget
    pacdesigner_inspector_hotspot_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_hotspot_inspector --> pacdesigner_inspector_polygon_adapters
    pacdesigner_inspector_hotspot_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_cutscene_step_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_drawing_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_environment_audio_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_environment_environment_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_environment_scene_environment_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_environment_static_audio_emitter_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_hotspot_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_layer_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_player_entrance_detail_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_player_entrances_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_player_player_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_inspector_walkbox_inspector
    pacdesigner_inspector_inspector_panel --> pacdesigner_state_document_context
    pacdesigner_inspector_layer_inspector --> pacdesigner_commands_layer_commands
    pacdesigner_inspector_layer_inspector --> pacdesigner_dialogs_scoped_asset_picker
    pacdesigner_inspector_layer_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_layer_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_layer_inspector --> pacframework_core_scene_models
    pacdesigner_inspector_movement_ellipse_section --> pacdesigner_commands_movement_commands
    pacdesigner_inspector_movement_ellipse_section --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_movement_ellipse_section --> pacdesigner_state_document_context
    pacdesigner_inspector_movement_ellipse_section --> pacframework_core_navigation_controllers_ellipse
    pacdesigner_inspector_movement_ellipse_section --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_movement_ellipse_section --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_movement_ellipse_section --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_movement_patrol_adapter --> pacdesigner_commands_movement_commands
    pacdesigner_inspector_movement_patrol_adapter --> pacdesigner_state_document_context
    pacdesigner_inspector_movement_patrol_adapter --> pacframework_core_navigation_controllers_patrol
    pacdesigner_inspector_movement_patrol_adapter --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_movement_patrol_adapter --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_movement_patrol_adapter --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_movement_patrol_section --> pacdesigner_commands_movement_commands
    pacdesigner_inspector_movement_patrol_section --> pacdesigner_inspector_coordinate_list_widget
    pacdesigner_inspector_movement_patrol_section --> pacdesigner_inspector_movement_patrol_adapter
    pacdesigner_inspector_movement_patrol_section --> pacdesigner_state_document_context
    pacdesigner_inspector_movement_patrol_section --> pacframework_core_navigation_controllers_patrol
    pacdesigner_inspector_movement_patrol_section --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_movement_patrol_section --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_movement_registry --> pacdesigner_inspector_movement_ellipse_section
    pacdesigner_inspector_movement_registry --> pacdesigner_inspector_movement_patrol_section
    pacdesigner_inspector_movement_registry --> pacdesigner_inspector_movement_stationary_section
    pacdesigner_inspector_movement_registry --> pacdesigner_state_document_context
    pacdesigner_inspector_movement_stationary_section --> pacdesigner_commands_movement_commands
    pacdesigner_inspector_movement_stationary_section --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_movement_stationary_section --> pacdesigner_state_document_context
    pacdesigner_inspector_movement_stationary_section --> pacframework_core_navigation_controllers_stationary
    pacdesigner_inspector_movement_stationary_section --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_movement_stationary_section --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_inspector_movement_stationary_section --> pacframework_rendering_drawables_moving_image
    pacdesigner_inspector_player_entrance_detail_inspector --> pacdesigner_commands_scene_property_commands
    pacdesigner_inspector_player_entrance_detail_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_player_entrance_detail_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_player_entrance_detail_inspector --> pacframework_core_interactions_models
    pacdesigner_inspector_player_entrance_detail_inspector --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_player_entrances_inspector --> pacdesigner_commands_scene_property_commands
    pacdesigner_inspector_player_entrances_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_player_entrances_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_player_entrances_inspector --> pacframework_core_interactions_models
    pacdesigner_inspector_player_entrances_inspector --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_player_player_inspector --> pacdesigner_commands_cutscene_commands
    pacdesigner_inspector_player_player_inspector --> pacdesigner_commands_scene_property_commands
    pacdesigner_inspector_player_player_inspector --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_player_player_inspector --> pacdesigner_inspector_sprite_visual_override_widgets
    pacdesigner_inspector_player_player_inspector --> pacdesigner_state_document_context
    pacdesigner_inspector_player_player_inspector --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_player_player_inspector --> pacframework_core_scene_drawings
    pacdesigner_inspector_player_player_inspector --> pacframework_rendering_animation_models
    pacdesigner_inspector_polygon_adapters --> pacdesigner_commands_vertex_commands
    pacdesigner_inspector_polygon_adapters --> pacdesigner_state_document_context
    pacdesigner_inspector_polygon_adapters --> pacframework_core_navigation_pixel_geometry
    pacdesigner_inspector_sprite_visual_override_widgets --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_inspector_walkbox_inspector --> pacdesigner_commands_walkbox_commands
    pacdesigner_inspector_walkbox_inspector --> pacdesigner_inspector_coordinate_list_widget
    pacdesigner_inspector_walkbox_inspector --> pacdesigner_inspector_polygon_adapters
    pacdesigner_inspector_walkbox_inspector --> pacdesigner_state_document_context
    pacdesigner_main --> pacdesigner_app_main_window
    pacdesigner_main --> pacdesigner_state_document_context
    pacdesigner_preview_run_dialog --> pacdesigner_inspector_numeric_spinbox
    pacdesigner_preview_run_dialog --> pacdesigner_preview_models
    pacdesigner_preview_run_dialog --> pacdesigner_preview_variable_extractor
    pacdesigner_preview_run_dialog --> pacdesigner_state_document_context
    pacdesigner_preview_run_dialog --> pacframework_core_inventory_naming
    pacdesigner_preview_state_builder --> pacdesigner_preview_models
    pacdesigner_preview_state_builder --> pacframework_core_savegame_models
    pacdesigner_preview_subprocess_runner --> pacdesigner_preview_models
    pacdesigner_preview_subprocess_runner --> pacdesigner_preview_state_builder
    pacdesigner_preview_variable_extractor --> pacframework_core_inventory_models
    pacdesigner_preview_variable_extractor --> pacframework_core_json_loader
    pacdesigner_preview_variable_extractor --> pacframework_core_scene_models
    pacdesigner_sprite_creator___main__ --> pacdesigner_sprite_creator_dialog
    pacdesigner_sprite_creator_asset_catalog --> pacdesigner_sprite_creator_layer_model
    pacdesigner_sprite_creator_dialog --> pacdesigner_sprite_creator_asset_catalog
    pacdesigner_sprite_creator_dialog --> pacdesigner_sprite_creator_exporter
    pacdesigner_sprite_creator_dialog --> pacdesigner_sprite_creator_layer_model
    pacdesigner_sprite_creator_dialog --> pacdesigner_sprite_creator_preview_widget
    pacdesigner_sprite_creator_exporter --> pacframework_core_assets_lpc_credits
    pacdesigner_sprite_creator_exporter --> pacframework_rendering_animation_models
    pacdesigner_sprite_creator_preview_widget --> pacdesigner_sprite_creator_exporter
    pacdesigner_state_audio_emitter_mutator --> pacframework_core_audio_models
    pacdesigner_state_audio_emitter_mutator --> pacframework_core_scene_models
    pacdesigner_state_cutscene_mutator --> pacframework_core_narrative_cutscenes_models
    pacdesigner_state_cutscene_mutator --> pacframework_core_scene_models
    pacdesigner_state_document_context --> pacdesigner_state_geometry_mutator
    pacdesigner_state_document_context --> pacdesigner_state_project_resolver
    pacdesigner_state_document_context --> pacdesigner_state_scene_io
    pacdesigner_state_document_context --> pacdesigner_state_visibility_manager
    pacdesigner_state_document_context --> pacframework_core_audio_models
    pacdesigner_state_document_context --> pacframework_core_interactions_models
    pacdesigner_state_document_context --> pacframework_core_json_loader
    pacdesigner_state_document_context --> pacframework_core_navigation_pixel_geometry
    pacdesigner_state_document_context --> pacframework_core_scene_drawings
    pacdesigner_state_document_context --> pacframework_core_scene_models
    pacdesigner_state_document_context --> pacframework_rendering_drawables_static_image
    pacdesigner_state_drawing_mutator --> pacdesigner_state_scene_io
    pacdesigner_state_drawing_mutator --> pacframework_core_navigation_pixel_geometry
    pacdesigner_state_drawing_mutator --> pacframework_core_scene_models
    pacdesigner_state_drawing_mutator --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_state_drawing_mutator --> pacframework_rendering_drawables_moving_image
    pacdesigner_state_drawing_mutator --> pacframework_rendering_drawables_static_image
    pacdesigner_state_geometry_mutator --> pacdesigner_state_scene_io
    pacdesigner_state_geometry_mutator --> pacframework_core_navigation_pixel_geometry
    pacdesigner_state_geometry_mutator --> pacframework_core_scene_models
    pacdesigner_state_project_resolver --> pacframework_core_engine_game_config
    pacdesigner_state_project_resolver --> pacframework_core_json_loader
    pacdesigner_state_scene_io --> pacframework_core_interactions_models
    pacdesigner_state_scene_io --> pacframework_core_json_loader
    pacdesigner_state_scene_io --> pacframework_core_navigation_pixel_geometry
    pacdesigner_state_scene_io --> pacframework_core_scene_drawings
    pacdesigner_state_scene_io --> pacframework_core_scene_models
    pacdesigner_state_scene_io --> pacframework_rendering_drawables_animated_sprite
    pacdesigner_state_scene_io --> pacframework_rendering_drawables_moving_image
    pacdesigner_state_scene_io --> pacframework_rendering_drawables_static_image
    pacdesigner_state_scene_settings_manager --> pacdesigner_state_workspace_models
    pacdesigner_state_staging_manager --> pacdesigner_state_scene_io
    pacdesigner_state_staging_manager --> pacframework_core_scene_models
    pacdesigner_state_workspace_manager --> pacdesigner_state_workspace_models
    pacframework_builder_context_builder --> pacframework_core_audio_fade_controller
    pacframework_builder_context_builder --> pacframework_core_context
    pacframework_builder_context_builder --> pacframework_core_engine_cursor_config
    pacframework_builder_context_builder --> pacframework_core_events_bus
    pacframework_builder_context_builder --> pacframework_core_i18n_localization_manager
    pacframework_builder_context_builder --> pacframework_core_inventory_inventory_manager
    pacframework_builder_context_builder --> pacframework_core_narrative_cutscene_runner
    pacframework_builder_context_builder --> pacframework_core_narrative_ink_runner
    pacframework_builder_context_builder --> pacframework_core_navigation_geometry
    pacframework_builder_context_builder --> pacframework_core_registries_hotspot_action
    pacframework_builder_context_builder --> pacframework_core_registries_ink_event
    pacframework_builder_context_builder --> pacframework_core_registries_input
    pacframework_builder_context_builder --> pacframework_core_savegame_save_manager
    pacframework_builder_context_builder --> pacframework_core_scene_entities
    pacframework_builder_context_builder --> pacframework_core_scene_scene_manager
    pacframework_builder_context_builder --> pacframework_rendering_animation_manifest
    pacframework_builder_environment_builder --> pacframework_builder_context_builder
    pacframework_builder_environment_builder --> pacframework_builder_ui_builder
    pacframework_builder_environment_builder --> pacframework_core_audio_fade_controller
    pacframework_builder_environment_builder --> pacframework_core_context
    pacframework_builder_environment_builder --> pacframework_core_engine_cursor_config
    pacframework_builder_environment_builder --> pacframework_core_events_bus
    pacframework_builder_environment_builder --> pacframework_core_i18n_localization_manager
    pacframework_builder_environment_builder --> pacframework_core_inventory_inventory_manager
    pacframework_builder_environment_builder --> pacframework_core_narrative_cutscene_runner
    pacframework_builder_environment_builder --> pacframework_core_narrative_ink_runner
    pacframework_builder_environment_builder --> pacframework_core_navigation_geometry
    pacframework_builder_environment_builder --> pacframework_core_registries_hotspot_action
    pacframework_builder_environment_builder --> pacframework_core_registries_ink_event
    pacframework_builder_environment_builder --> pacframework_core_registries_input
    pacframework_builder_environment_builder --> pacframework_core_savegame_save_manager
    pacframework_builder_environment_builder --> pacframework_core_scene_entities
    pacframework_builder_environment_builder --> pacframework_core_scene_scene_manager
    pacframework_builder_environment_builder --> pacframework_presentation_camera_controller
    pacframework_builder_environment_builder --> pacframework_presentation_context
    pacframework_builder_environment_builder --> pacframework_presentation_ui_container
    pacframework_builder_environment_builder --> pacframework_presentation_ui_hud_visibility_controller
    pacframework_builder_environment_builder --> pacframework_presentation_ui_manager
    pacframework_builder_environment_builder --> pacframework_presentation_ui_protocols
    pacframework_builder_environment_builder --> pacframework_presentation_views_gameplay_view
    pacframework_builder_environment_builder --> pacframework_presentation_views_main_menu_view
    pacframework_builder_environment_builder --> pacframework_presentation_views_protocols
    pacframework_builder_ui_builder --> pacframework_core_context
    pacframework_builder_ui_builder --> pacframework_core_engine_cursor_config
    pacframework_builder_ui_builder --> pacframework_core_events_bus
    pacframework_builder_ui_builder --> pacframework_presentation_ui_container
    pacframework_builder_ui_builder --> pacframework_presentation_ui_cursor_ui
    pacframework_builder_ui_builder --> pacframework_presentation_ui_dialog_ui
    pacframework_builder_ui_builder --> pacframework_presentation_ui_inventory_ui
    pacframework_builder_ui_builder --> pacframework_presentation_ui_manager
    pacframework_builder_ui_builder --> pacframework_presentation_ui_menu_ui
    pacframework_builder_ui_builder --> pacframework_presentation_ui_pause_dialog
    pacframework_builder_ui_builder --> pacframework_presentation_ui_protocols
    pacframework_builder_ui_builder --> pacframework_presentation_ui_save_load_dialog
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
    pacframework_core_audio_models --> pacframework_core_navigation_pixel_geometry
    pacframework_core_context --> pacframework_core_audio_fade_controller
    pacframework_core_context --> pacframework_core_engine_game_config
    pacframework_core_context --> pacframework_core_events_bus
    pacframework_core_context --> pacframework_core_i18n_localization_manager
    pacframework_core_context --> pacframework_core_inventory_inventory_manager
    pacframework_core_context --> pacframework_core_narrative_cutscene_runner
    pacframework_core_context --> pacframework_core_narrative_ink_runner
    pacframework_core_context --> pacframework_core_registries_hotspot_action
    pacframework_core_context --> pacframework_core_registries_ink_event
    pacframework_core_context --> pacframework_core_registries_input
    pacframework_core_context --> pacframework_core_savegame_save_manager
    pacframework_core_context --> pacframework_core_scene_entities
    pacframework_core_context --> pacframework_core_scene_scene_manager
    pacframework_core_engine_game_config --> pacframework_core_engine_asset_config
    pacframework_core_engine_game_config --> pacframework_core_engine_cursor_config
    pacframework_core_engine_game_config --> pacframework_core_json_loader
    pacframework_core_events_cutscene --> pacframework_core_narrative_cutscenes_models
    pacframework_core_events_interaction --> pacframework_core_scene_models
    pacframework_core_events_scene --> pacframework_core_navigation_geometry
    pacframework_core_events_scene --> pacframework_core_scene_models
    pacframework_core_events_system --> pacframework_core_savegame_models
    pacframework_core_i18n_localization_manager --> pacframework_core_i18n_models
    pacframework_core_i18n_localization_manager --> pacframework_core_json_loader
    pacframework_core_interactions_models --> pacframework_core_navigation_pixel_geometry
    pacframework_core_inventory_inventory_manager --> pacframework_core_i18n_localization_manager
    pacframework_core_inventory_inventory_manager --> pacframework_core_inventory_models
    pacframework_core_inventory_inventory_manager --> pacframework_core_json_loader
    pacframework_core_json_loader --> pacframework_core_scene_models
    pacframework_core_json_loader --> pacframework_exceptions
    pacframework_core_json_registry_deserializer --> pacframework_core_registries_registry
    pacframework_core_narrative_cutscene_runner --> pacframework_core_events_bus
    pacframework_core_narrative_cutscene_runner --> pacframework_core_narrative_cutscenes_models
    pacframework_core_narrative_cutscene_runner --> pacframework_core_navigation_geometry
    pacframework_core_narrative_cutscene_runner --> pacframework_core_registries_cutscene
    pacframework_core_narrative_cutscenes_models --> pacframework_core_navigation_pixel_geometry
    pacframework_core_narrative_ink_runner --> pacframework_exceptions
    pacframework_core_navigation_controllers_base --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_base --> pacframework_core_navigation_protocols
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_pathfinding
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_pixel_geometry
    pacframework_core_navigation_controllers_destination --> pacframework_core_navigation_protocols
    pacframework_core_navigation_controllers_destination --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_navigation_pixel_geometry
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_navigation_protocols
    pacframework_core_navigation_controllers_ellipse --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_patrol --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_patrol --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_patrol --> pacframework_core_navigation_pixel_geometry
    pacframework_core_navigation_controllers_patrol --> pacframework_core_navigation_protocols
    pacframework_core_navigation_controllers_patrol --> pacframework_core_registries_movement
    pacframework_core_navigation_controllers_stationary --> pacframework_core_navigation_controllers_base
    pacframework_core_navigation_controllers_stationary --> pacframework_core_navigation_geometry
    pacframework_core_navigation_controllers_stationary --> pacframework_core_navigation_pixel_geometry
    pacframework_core_navigation_controllers_stationary --> pacframework_core_navigation_protocols
    pacframework_core_navigation_controllers_stationary --> pacframework_core_registries_movement
    pacframework_core_navigation_geometry --> pacframework_core_navigation_direction
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_astar
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_geometry
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_visibility_graph
    pacframework_core_navigation_pathfinding --> pacframework_core_navigation_walkbox_graph
    pacframework_core_navigation_pixel_geometry --> pacframework_core_navigation_geometry
    pacframework_core_navigation_visibility_graph --> pacframework_core_navigation_geometry
    pacframework_core_navigation_walkbox_graph --> pacframework_core_navigation_geometry
    pacframework_core_navigation_walkbox_graph --> pacframework_core_navigation_visibility_graph
    pacframework_core_registries_cutscene --> pacframework_core_narrative_cutscenes_models
    pacframework_core_registries_cutscene --> pacframework_core_navigation_geometry
    pacframework_core_registries_cutscene --> pacframework_core_registries_cutscene_handlers
    pacframework_core_registries_cutscene --> pacframework_core_scene_entities
    pacframework_core_registries_cutscene_handlers --> pacframework_core_narrative_cutscenes_models
    pacframework_core_registries_cutscene_handlers --> pacframework_core_navigation_geometry
    pacframework_core_registries_cutscene_handlers --> pacframework_core_registries_cutscene
    pacframework_core_registries_drawable --> pacframework_core_navigation_geometry
    pacframework_core_registries_drawable --> pacframework_core_registries_registry
    pacframework_core_registries_hotspot_action --> pacframework_core_audio_fade_controller
    pacframework_core_registries_hotspot_action --> pacframework_core_engine_game_config
    pacframework_core_registries_hotspot_action --> pacframework_core_events_bus
    pacframework_core_registries_hotspot_action --> pacframework_core_scene_scene_manager
    pacframework_core_registries_ink_event --> pacframework_core_audio_fade_controller
    pacframework_core_registries_ink_event --> pacframework_core_engine_game_config
    pacframework_core_registries_ink_event --> pacframework_core_events_bus
    pacframework_core_registries_ink_event --> pacframework_core_inventory_inventory_manager
    pacframework_core_registries_ink_event --> pacframework_core_inventory_naming
    pacframework_core_registries_ink_event --> pacframework_core_narrative_ink_runner
    pacframework_core_registries_ink_event --> pacframework_core_scene_entities
    pacframework_core_registries_ink_event --> pacframework_core_scene_scene_manager
    pacframework_core_registries_input --> pacframework_core_audio_fade_controller
    pacframework_core_registries_input --> pacframework_core_engine_game_config
    pacframework_core_registries_input --> pacframework_core_events_bus
    pacframework_core_registries_input --> pacframework_core_inventory_inventory_manager
    pacframework_core_registries_input --> pacframework_core_registries_key_mapping
    pacframework_core_registries_input --> pacframework_core_scene_scene_manager
    pacframework_core_registries_movement --> pacframework_core_navigation_controllers_base
    pacframework_core_registries_movement --> pacframework_core_registries_registry
    pacframework_core_savegame_save_manager --> pacframework_core_json_loader
    pacframework_core_savegame_save_manager --> pacframework_core_savegame_models
    pacframework_core_savegame_save_manager --> pacframework_exceptions
    pacframework_core_scene_drawings --> pacframework_core_interactions_models
    pacframework_core_scene_drawings --> pacframework_core_navigation_pixel_geometry
    pacframework_core_scene_entities --> pacframework_core_navigation_controllers_base
    pacframework_core_scene_entities --> pacframework_core_navigation_controllers_destination
    pacframework_core_scene_entities --> pacframework_core_navigation_geometry
    pacframework_core_scene_entities --> pacframework_core_scene_entities_animator
    pacframework_core_scene_models --> pacframework_core_audio_models
    pacframework_core_scene_models --> pacframework_core_interactions_models
    pacframework_core_scene_models --> pacframework_core_json_registry_deserializer
    pacframework_core_scene_models --> pacframework_core_narrative_cutscenes_models
    pacframework_core_scene_models --> pacframework_core_navigation_pixel_geometry
    pacframework_core_scene_models --> pacframework_core_registries_drawable
    pacframework_core_scene_models --> pacframework_core_scene_drawings
    pacframework_core_scene_scene_manager --> pacframework_core_interactions_models
    pacframework_core_scene_scene_manager --> pacframework_core_json_loader
    pacframework_core_scene_scene_manager --> pacframework_core_navigation_geometry
    pacframework_core_scene_scene_manager --> pacframework_core_scene_entities
    pacframework_core_scene_scene_manager --> pacframework_core_scene_models
    pacframework_core_scene_scene_manager --> pacframework_exceptions
    pacframework_presentation_camera_controller --> pacframework_core_navigation_geometry
    pacframework_presentation_commands_base --> pacframework_core_events_bus
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_audio_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_interaction_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_narrative_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_save_load_coordinator
    pacframework_presentation_commands_base --> pacframework_presentation_coordinators_scene_coordinator
    pacframework_presentation_commands_dispatcher --> pacframework_presentation_commands_base
    pacframework_presentation_commands_gameplay_control_commands --> pacframework_core_events_bus
    pacframework_presentation_commands_gameplay_control_commands --> pacframework_presentation_commands_base
    pacframework_presentation_commands_save_load_commands --> pacframework_core_events_bus
    pacframework_presentation_commands_save_load_commands --> pacframework_presentation_commands_base
    pacframework_presentation_commands_scene_commands --> pacframework_core_events_bus
    pacframework_presentation_commands_scene_commands --> pacframework_core_navigation_geometry
    pacframework_presentation_commands_scene_commands --> pacframework_presentation_commands_base
    pacframework_presentation_context --> pacframework_presentation_camera_controller
    pacframework_presentation_context --> pacframework_presentation_ui_hud_visibility_controller
    pacframework_presentation_context --> pacframework_presentation_ui_manager
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_audio_models
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_context
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_navigation_geometry
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_core_scene_models
    pacframework_presentation_coordinators_audio_coordinator --> pacframework_presentation_camera_controller
    pacframework_presentation_coordinators_interaction_coordinator --> pacframework_core_context
    pacframework_presentation_coordinators_interaction_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_interaction_coordinator --> pacframework_core_scene_models
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_core_context
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_core_registries_ink_event
    pacframework_presentation_coordinators_narrative_coordinator --> pacframework_presentation_ui_protocols
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_context
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_navigation_geometry
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_core_savegame_models
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_presentation_ui_manager
    pacframework_presentation_coordinators_save_load_coordinator --> pacframework_presentation_ui_save_load_dialog
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_engine_game_config
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_narrative_cutscene_runner
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_navigation_geometry
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_scene_drawings
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_scene_entities
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_scene_models
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_core_scene_scene_manager
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_presentation_camera_controller
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_presentation_coordinators_viewport_coordinator
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_rendering_animation_manifest
    pacframework_presentation_coordinators_scene_coordinator --> pacframework_rendering_animation_models
    pacframework_presentation_coordinators_viewport_coordinator --> pacframework_core_engine_game_config
    pacframework_presentation_coordinators_viewport_coordinator --> pacframework_presentation_camera_controller
    pacframework_presentation_coordinators_viewport_coordinator --> pacframework_presentation_viewport
    pacframework_presentation_coordinators_window_coordinator --> pacframework_core_events_bus
    pacframework_presentation_coordinators_window_coordinator --> pacframework_core_registries_input
    pacframework_presentation_coordinators_window_coordinator --> pacframework_presentation_coordinators_viewport_coordinator
    pacframework_presentation_coordinators_window_coordinator --> pacframework_presentation_ui_manager
    pacframework_presentation_coordinators_window_coordinator --> pacframework_presentation_ui_pause_dialog
    pacframework_presentation_interactions_scene_interaction_handler --> pacframework_core_events_bus
    pacframework_presentation_interactions_scene_interaction_handler --> pacframework_core_navigation_geometry
    pacframework_presentation_interactions_scene_interaction_handler --> pacframework_core_scene_entities
    pacframework_presentation_interactions_scene_interaction_handler --> pacframework_core_scene_models
    pacframework_presentation_interactions_scene_interaction_handler --> pacframework_core_scene_scene_manager
    pacframework_presentation_preview_bootstrap --> pacframework_builder_environment_builder
    pacframework_presentation_preview_bootstrap --> pacframework_core_engine_game_config
    pacframework_presentation_preview_bootstrap --> pacframework_core_events_cutscene
    pacframework_presentation_preview_bootstrap --> pacframework_core_events_system
    pacframework_presentation_preview_bootstrap --> pacframework_core_navigation_geometry
    pacframework_presentation_preview_bootstrap --> pacframework_core_savegame_models
    pacframework_presentation_preview_bootstrap --> pacframework_presentation_views_gameplay_view
    pacframework_presentation_rendering_parallax_scenery_renderer --> pacframework_core_scene_models
    pacframework_presentation_rendering_parallax_scenery_renderer --> pacframework_core_scene_scene_manager
    pacframework_presentation_rendering_parallax_scenery_renderer --> pacframework_presentation_camera_controller
    pacframework_presentation_rendering_parallax_scenery_renderer --> pacframework_rendering_layout
    pacframework_presentation_ui_arcade_gui_element --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_container --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_cursor_ui --> pacframework_core_engine_cursor_config
    pacframework_presentation_ui_cursor_ui --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_cursor_ui --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_dialog_ui --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_dialog_ui --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_dialog_ui --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_hud_visibility_controller --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_inventory_layout --> pacframework_core_navigation_geometry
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
    pacframework_presentation_ui_protocols --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_protocols --> pacframework_presentation_ui_models
    pacframework_presentation_ui_save_load_dialog --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_save_load_dialog --> pacframework_core_savegame_models
    pacframework_presentation_ui_save_load_dialog --> pacframework_core_savegame_save_manager
    pacframework_presentation_ui_save_load_dialog --> pacframework_presentation_ui_protocols
    pacframework_presentation_ui_save_load_dialog --> pacframework_presentation_ui_save_slot_card
    pacframework_presentation_ui_save_slot_card --> pacframework_core_i18n_localization_manager
    pacframework_presentation_ui_save_slot_card --> pacframework_core_savegame_models
    pacframework_presentation_ui_scene_debug_renderer --> pacframework_core_interactions_models
    pacframework_presentation_ui_scene_debug_renderer --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_scene_debug_renderer --> pacframework_core_scene_models
    pacframework_presentation_ui_scene_debug_renderer --> pacframework_core_scene_scene_manager
    pacframework_presentation_ui_scene_section --> pacframework_core_events_bus
    pacframework_presentation_ui_scene_section --> pacframework_core_navigation_geometry
    pacframework_presentation_ui_scene_section --> pacframework_core_registries_drawable
    pacframework_presentation_ui_scene_section --> pacframework_core_scene_entities
    pacframework_presentation_ui_scene_section --> pacframework_core_scene_models
    pacframework_presentation_ui_scene_section --> pacframework_core_scene_scene_manager
    pacframework_presentation_ui_scene_section --> pacframework_presentation_camera_controller
    pacframework_presentation_ui_scene_section --> pacframework_presentation_interactions_scene_interaction_handler
    pacframework_presentation_ui_scene_section --> pacframework_presentation_rendering_parallax_scenery_renderer
    pacframework_presentation_ui_scene_section --> pacframework_presentation_ui_scene_debug_renderer
    pacframework_presentation_ui_scene_section --> pacframework_rendering_drawables_player
    pacframework_presentation_views_gameplay_view --> pacframework_core_context
    pacframework_presentation_views_gameplay_view --> pacframework_core_engine_cursor_config
    pacframework_presentation_views_gameplay_view --> pacframework_core_events_bus
    pacframework_presentation_views_gameplay_view --> pacframework_core_inventory_naming
    pacframework_presentation_views_gameplay_view --> pacframework_core_navigation_geometry
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_commands_base
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_commands_dispatcher
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_context
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_audio_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_interaction_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_narrative_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_save_load_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_scene_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_viewport_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_coordinators_window_coordinator
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_interactions_scene_interaction_handler
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_ui_protocols
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_ui_save_load_dialog
    pacframework_presentation_views_gameplay_view --> pacframework_presentation_ui_scene_section
    pacframework_presentation_views_main_menu_view --> pacframework_core_context
    pacframework_presentation_views_main_menu_view --> pacframework_core_engine_cursor_config
    pacframework_presentation_views_main_menu_view --> pacframework_exceptions
    pacframework_presentation_views_main_menu_view --> pacframework_presentation_ui_save_load_dialog
    pacframework_presentation_views_main_menu_view --> pacframework_presentation_viewport
    pacframework_presentation_views_main_menu_view --> pacframework_presentation_views_protocols
    pacframework_presentation_views_main_menu_view --> pacframework_rendering_drawables_base
    pacframework_presentation_views_protocols --> pacframework_core_context
    pacframework_rendering_animation_manifest --> pacframework_core_json_loader
    pacframework_rendering_animation_manifest --> pacframework_core_navigation_geometry
    pacframework_rendering_animation_manifest --> pacframework_exceptions
    pacframework_rendering_animation_manifest --> pacframework_rendering_animation_models
    pacframework_rendering_animation_manifest --> pacframework_rendering_animation_provider
    pacframework_rendering_animation_models --> pacframework_core_json_loader
    pacframework_rendering_animation_provider --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_controllers_base
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_registries_drawable
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_registries_movement
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_scene_drawings
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_scene_entities
    pacframework_rendering_drawables_animated_sprite --> pacframework_core_scene_scene_manager
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_animation_manifest
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_animation_models
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_animated_sprite --> pacframework_rendering_entity_sprite_renderer
    pacframework_rendering_drawables_base --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_controllers_base
    pacframework_rendering_drawables_moving_image --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_moving_image --> pacframework_core_registries_drawable
    pacframework_rendering_drawables_moving_image --> pacframework_core_registries_movement
    pacframework_rendering_drawables_moving_image --> pacframework_core_scene_drawings
    pacframework_rendering_drawables_moving_image --> pacframework_core_scene_entities
    pacframework_rendering_drawables_moving_image --> pacframework_core_scene_scene_manager
    pacframework_rendering_drawables_moving_image --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_moving_image --> pacframework_rendering_object_sheet
    pacframework_rendering_drawables_moving_image --> pacframework_rendering_static_image_renderer
    pacframework_rendering_drawables_player --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_player --> pacframework_core_scene_entities
    pacframework_rendering_drawables_player --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_player --> pacframework_rendering_entity_sprite_renderer
    pacframework_rendering_drawables_static_image --> pacframework_core_navigation_geometry
    pacframework_rendering_drawables_static_image --> pacframework_core_navigation_pixel_geometry
    pacframework_rendering_drawables_static_image --> pacframework_core_registries_drawable
    pacframework_rendering_drawables_static_image --> pacframework_core_scene_drawings
    pacframework_rendering_drawables_static_image --> pacframework_core_scene_entities
    pacframework_rendering_drawables_static_image --> pacframework_rendering_drawables_base
    pacframework_rendering_drawables_static_image --> pacframework_rendering_object_sheet
    pacframework_rendering_drawables_static_image --> pacframework_rendering_static_image_renderer
    pacframework_rendering_entity_sprite_renderer --> pacframework_core_navigation_geometry
    pacframework_rendering_entity_sprite_renderer --> pacframework_core_scene_entities
    pacframework_rendering_entity_sprite_renderer --> pacframework_rendering_animation_models
    pacframework_rendering_entity_sprite_renderer --> pacframework_rendering_layout
    pacframework_rendering_object_sheet --> pacframework_core_json_loader
    pacframework_rendering_object_sheet --> pacframework_exceptions
    pacframework_rendering_static_image_renderer --> pacframework_core_navigation_geometry
    pacframework_rendering_static_image_renderer --> pacframework_rendering_layout
    pacframework_testing_validators_advisories --> pacframework_core_json_loader
    pacframework_testing_validators_advisories --> pacframework_testing_validators_i18n
    pacframework_testing_validators_advisories --> pacframework_testing_validators_story
    pacframework_testing_validators_config --> pacframework_core_assets_models
    pacframework_testing_validators_config --> pacframework_core_engine_game_config
    pacframework_testing_validators_config --> pacframework_core_json_loader
    pacframework_testing_validators_i18n --> pacframework_core_json_loader
    pacframework_testing_validators_i18n --> pacframework_testing_validators_story
    pacframework_testing_validators_items --> pacframework_core_inventory_naming
    pacframework_testing_validators_items --> pacframework_core_json_loader
    pacframework_testing_validators_media --> pacframework_core_json_loader
    pacframework_testing_validators_media --> pacframework_rendering_animation_models
    pacframework_testing_validators_media --> pacframework_rendering_object_sheet
    pacframework_testing_validators_parallax --> pacframework_core_engine_game_config
    pacframework_testing_validators_parallax --> pacframework_core_json_loader
    pacframework_testing_validators_parallax --> pacframework_core_scene_models
    pacframework_testing_validators_parallax --> pacframework_rendering_layout
    pacframework_testing_validators_parallax --> pacframework_testing_validators_advisories
    pacframework_testing_validators_preproduction --> pacframework_core_engine_game_config
    pacframework_testing_validators_preproduction --> pacframework_core_inventory_naming
    pacframework_testing_validators_preproduction --> pacframework_core_json_loader
    pacframework_testing_validators_preproduction --> pacframework_rendering_animation_models
    pacframework_testing_validators_preproduction --> pacframework_testing_validators_media
    pacframework_testing_validators_scenes --> pacframework_core_engine_game_config
    pacframework_testing_validators_scenes --> pacframework_core_json_loader
    pacframework_testing_validators_scenes --> pacframework_core_scene_models
    pacframework_testing_validators_story --> pacframework_core_json_loader
    pacframework_testingtest_plugin --> pacframework_core_engine_game_config
    pacframework_testingtest_plugin --> pacframework_testing_validators_advisories
    pacframework_testingtest_plugin --> pacframework_testing_validators_config
    pacframework_testingtest_plugin --> pacframework_testing_validators_i18n
    pacframework_testingtest_plugin --> pacframework_testing_validators_items
    pacframework_testingtest_plugin --> pacframework_testing_validators_media
    pacframework_testingtest_plugin --> pacframework_testing_validators_parallax
    pacframework_testingtest_plugin --> pacframework_testing_validators_preproduction
    pacframework_testingtest_plugin --> pacframework_testing_validators_scenes
    pacframework_testingtest_plugin --> pacframework_testing_validators_story
```
