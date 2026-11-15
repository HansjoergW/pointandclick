---
id: ARC-MODULE-DEPENDENCIES
title: Module Dependencies
type: architecture
status: approved
description: Architecture specification for Module Dependencies.
tags: [architecture, subsystem, module, dependencies]
---

# Module Structure and Dependencies

This document provides a visual representation of the project's architectural layers, modules, class relationships, and runtime execution loops (Draw & Control loops).

## 1. Architectural Layers & Module Dependencies

```mermaid
graph TD
    %% Layers
    subgraph Game_Layer ["Game Application Layer (demo_game/src/game/)"]
        GameMain["main.py (GameWindow)"]
    end

    subgraph Designer_Tooling ["Scene Designer Tooling (src/pacdesigner/)"]
        DesignerApp["app (MainWindow, LayoutManager)"]
        DesignerState["state (DocumentContext, SceneIO)"]
        DesignerCanvas["canvaspane (CanvasPaneWidget, Panes, Elements, Projection)"]
        DesignerCommands["commands (Undo/Redo QUndoCommands)"]
        DesignerHierarchy["hierarchy (SceneTreeModel, SceneTreeView)"]
        DesignerInspector["inspector (InspectorPanel, Property Inspectors)"]
        DesignerPreview["preview (SubprocessPreviewRunner)"]
        DesignerSpriteCreator["sprite_creator (LpcSpriteCreatorDialog)"]
    end

    subgraph Framework_Layer ["Point & Click Framework (src/pacframework/)"]
        CLIMod["cli (Click CLI & commands)"]
        BuilderMod["builder (GameEnvironmentBuilder)"]
        ContextMod["core.context (GameContext)"]
        ViewsMod["presentation.views (PACGameplayView)"]
        CoordMod["presentation.coordinators (Scene, Audio, SaveLoad, Interaction, Narrative)"]
        HUDCtrlMod["presentation.ui (HUDVisibilityController, Modals, Bars)"]
        CoreEvents["core.events (EventBus)"]
        EventMod["presentation.events (Typed Presentation Events)"]
        CmdMod["presentation.commands (GameCommands & Dispatcher)"]
        SceneMod["scene (SceneManager, Inventory, Entities)"]
        UIMod["ui (DialogUI, PriorityUIManager)"]
        NavMod["navigation (Pathfinding, Geometry)"]
        NarrativeMod["narrative (InkRunner)"]
        AnimMod["animation (Sprite/Sheet Rendering)"]
        AudioMod["audio (SFX & Music Mixer)"]
        SaveGameMod["savegame (SaveGameManager, models)"]
        ExceptionsMod["exceptions (Custom Engine Errors)"]
        JsonMod["json (SceneLoader, models)"]
        CoreConfig["core.config (PACGameConfig)"]
    end

    %% Dependencies
    GameMain --> BuilderMod
    GameMain --> CoreConfig
    BuilderMod --> CoreConfig
    BuilderMod --> ContextMod
    BuilderMod --> ViewsMod
    BuilderMod --> UIMod
    CLIMod --> CoreConfig
    CLIMod --> SceneMod
    CLIMod --> ViewsMod
    
    %% Designer Tooling Dependencies
    DesignerApp --> DesignerState
    DesignerApp --> DesignerCanvas
    DesignerApp --> DesignerHierarchy
    DesignerApp --> DesignerInspector
    DesignerApp --> DesignerCommands
    DesignerApp --> DesignerPreview
    DesignerApp --> DesignerSpriteCreator
    DesignerState --> SceneMod
    DesignerState --> JsonMod
    DesignerCanvas --> NavMod
    DesignerPreview -. "subprocess" .-> CLIMod

    ViewsMod --> ContextMod
    ViewsMod --> CoordMod
    ViewsMod --> HUDCtrlMod
    ViewsMod --> EventMod
    ViewsMod --> UIMod
    ViewsMod --> ExceptionsMod
    ViewsMod --> CoreConfig
    CoordMod --> EventMod
    UIMod --> EventMod
    CoordMod --> SceneMod
    CoordMod --> NarrativeMod
    CoordMod --> AudioMod
    CoordMod --> SaveGameMod
    CoordMod --> ExceptionsMod

    UIMod --> ExceptionsMod
    SceneMod --> ExceptionsMod
    NarrativeMod --> ExceptionsMod
    SaveGameMod --> ExceptionsMod
    NavMod --> SceneMod
    AnimMod --> SceneMod
    SceneMod --> JsonMod

    %% Styling
    classDef game fill:#1f77b4,stroke:#fff,stroke-width:2px,color:#fff;
    classDef framework fill:#2ca02c,stroke:#fff,stroke-width:2px,color:#fff;
    classDef designer fill:#9333ea,stroke:#fff,stroke-width:2px,color:#fff;
    class GameMain game;
    class DesignerApp,DesignerState,DesignerCanvas,DesignerCommands,DesignerHierarchy,DesignerInspector,DesignerPreview,DesignerSpriteCreator designer;
    class CLIMod,SceneMod,UIMod,NavMod,NarrativeMod,AnimMod,AudioMod,ExceptionsMod,JsonMod,ViewsMod,CoordMod,CmdMod,EventMod framework;
```

## 2. Core Classes & Component Connections

```mermaid
classDiagram
    class GameWindow {
        +show_view(GameplayView)
    }

    class GameplayView {
        +GameContext context
        +PresentationContext presentation
        +PriorityUIManager ui_manager
        +HUDVisibilityController hud_controller
        +SceneSection scene_section
        +CameraController camera_controller
        +setup()
        +on_key_press(symbol, modifiers)
    }

    class PresentationContext {
        +PriorityUIManager ui_manager
        +HUDVisibilityController hud_controller
        +CameraController camera_controller
    }

    class HUDVisibilityController {
        +MenuUIProtocol menu_ui
        +InventoryUIProtocol inventory_ui
        +float top_trigger_y
        +float bot_trigger_y
        +on_mouse_motion(virtual_x, virtual_y)
    }

    class PriorityUIManager {
        +register_element(element)
        +dispatch_mouse_press(x, y, button, modifiers)
        +dispatch_mouse_motion(x, y, dx, dy)
        +dispatch_key_press(symbol, modifiers)
    }

    class UIContainer {
        +InventoryUIProtocol inventory_ui
        +DialogUIProtocol dialog_ui
        +MenuUIProtocol menu_ui
    }

    class SceneSection {
        +SceneManager scene_manager
        +arcade_Texture background_texture
        +arcade_Texture foreground_texture
        +list scenery_renderers
        +bool debug_mode
        +str selected_item
        +on_draw()
        +on_mouse_press(x, y, button, modifiers)
        +on_key_press(symbol, modifiers)
        +draw_background(width, height)
        +draw_foreground(width, height)
        +draw_debug()
    }

    class DefaultDialogUI {
        +bool active (enabled)
        +bool modal
        +str speaker
        +str text
        +show_dialog(text, speaker, on_advance)
        +hide()
        +advance()
        +on_draw()
        +on_mouse_press(x, y, button, modifiers)
        +on_key_press(symbol, modifiers)
    }

    class DefaultInventoryUI {
        +Inventory inventory
        +InventorySlotLayout layout
        +str selected_item_id
        +select_item(item_id)
        +clear_selection()
        +get_selected_item()
        +on_draw()
        +on_mouse_press(x, y, button, modifiers)
    }

    class InventorySlotLayout {
        +int bar_height
        +int slot_width
        +int slot_gap
        +int bottom_offset
        +calculate_slot_rect(index, screen_width)
        +hit_test(position, num_slots, screen_width)
        +calculate_tooltip_rect(position, text_length)
        +draw_slot_box(rect, is_selected)
        +draw_tooltip_box(rect)
        +draw_bar_background(screen_width, label_text)
    }

    class SceneDebugRenderer {
        +bool debug_mode
        +draw_debug_overlay(walkbox, obstacles, hotspots, player, camera_controller)
    }

    class SaveSlotCardRenderer {
        +draw_slot_card(rect, is_selected, is_hovered, metadata)
    }

    class Direction {
        <<enumeration>>
        NORTH
        SOUTH
        EAST
        WEST
        NORTH_EAST
        NORTH_WEST
        SOUTH_EAST
        SOUTH_WEST
        +to_vector()
        +from_vector(dx, dy)
        +to_angle_degrees()
        +from_angle_degrees(degrees)
    }

    class DefaultMenuUI {
        +list actions
        +bool enabled
        +draw()
        +on_mouse_press(x, y, button, modifiers)
    }

    class PlayerCharacterEntity {
        +float x
        +float y
        +float speed
        +bool is_moving
        +set_destination(target, walkbox)
        +update(delta_time)
    }

    class PlayerDrawable {
        +PlayerCharacterEntity player
        +get_ground_pivot()
        +draw()
    }

    class EntitySpriteRenderer {
        +draw_entity(entity)
    }

    class SceneManager {
        +dict current_scene
        +load_scene(scene_id)
        +get_hotspot_at(x, y)
        +is_walkable(x, y)
    }

    class SceneLoader {
        +load_scene(scenes_path, scene_id)*
    }

    class InkRunner {
        +Story story
        +evaluate_knot(knot_name)
        +get_variable(var_name)
        +set_variable(var_name, value)
    }

    class Inventory {
        +list items
        +add_item(item_id)
        +remove_item(item_id)
        +has_item(item_id)
    }

    GameWindow --> GameplayView : launches via show_view
    GameplayView --> PriorityUIManager : dispatches input and draws UI
    GameplayView --> HUDVisibilityController : edge-hover visibility
    GameplayView --> SceneSection : renders world layers
    GameplayView --> PlayerCharacterEntity : owns avatar state
    PriorityUIManager --> DefaultDialogUI : manages
    PriorityUIManager --> DefaultInventoryUI : manages
    PriorityUIManager --> DefaultMenuUI : manages
    HUDVisibilityController --> DefaultMenuUI : toggles visibility
    HUDVisibilityController --> DefaultInventoryUI : toggles visibility
    DefaultInventoryUI --> Inventory : reads item database
    DefaultInventoryUI --> InventorySlotLayout : delegates slot layout and chrome
    SceneSection --> SceneManager : queries scene state
    SceneSection --> SceneDebugRenderer : delegates debug overlays
    SceneSection --> PlayerDrawable : draws player via Z-ordered Drawable pipeline
    PlayerDrawable --> EntitySpriteRenderer : uses to render avatar
    PlayerCharacterEntity --> Pathfinding : calculates path waypoints
    SceneManager --> SceneLoader : delegates loading
```

## 3. Runtime Loops (Draw & Control Flow)

### 3.1 Frame Draw Loop (`on_draw`)
Arcade's `SectionManager` draws registered sections in Z-order:

```mermaid
sequenceDiagram
    autonumber
    participant Win as GameWindow
    participant View as GameplayView
    participant SecMgr as SectionManager
    participant SceneSec as SceneSection
    participant DialogSec as DialogUI

    Win->>View: on_draw
    View->>SecMgr: draw_sections
    SecMgr->>SceneSec: on_draw
    Note over SceneSec: draw_background -> draw_foreground -> draw_debug
    alt Dialogue Active
        SecMgr->>DialogSec: on_draw
    end
```

### 3.2 Input & Event Control Flow (Arcade Native Section Isolation)
How Arcade's `SectionManager` automatically routes user input via `modal=True`:

```mermaid
sequenceDiagram
    autonumber
    participant User as Player Input
    participant SecMgr as SectionManager
    participant DialogSec as DialogUI
    participant SceneSec as SceneSection
    participant Player as PlayerCharacter
    participant View as GameplayView
    participant Story as InkRunner

    alt Dialogue Active
        User->>SecMgr: Click or Key Press
        SecMgr->>DialogSec: on_mouse_press or on_key_press
        Note over SecMgr: Modal section captures event
        DialogSec->>DialogSec: advance dialogue
    else Normal Exploration
        User->>SecMgr: Click Hotspot at (x, y)
        SecMgr->>SceneSec: on_mouse_press(x, y)
        SceneSec->>SceneSec: get_hotspot_at(x, y)
        alt Hotspot Hit with Selected Item
            SceneSec->>Player: set_destination(walk_to, on_arrival)
            Note over Player: Player moves to walk_to position
            Player->>View: on_arrival callback(hotspot, selected_item)
            alt Correct Item (use_item_<id> matched)
                View->>Story: evaluate_knot(use_key_on_door)
                Story-->>DialogSec: show_dialog(text, speaker)
            else Wrong Item (fallback)
                View-->>DialogSec: show_dialog("Dieser Schlüssel passt hier nicht.")
            end
            View->>SecMgr: clear_selection()
        else Hotspot Hit (No Item)
            SceneSec->>Player: set_destination(walk_to, on_arrival)
            Player->>View: on_arrival callback(hotspot, None)
            View->>Story: evaluate_knot(action_knot)
            Story-->>DialogSec: show_dialog(text, speaker)
        else Walkable Click
            SceneSec->>Player: set_destination(x, y)
            Note over Player: Player moves to clicked coordinates
        end
    end
```

## 4. Dependency Rules
1. **Game Layer -> Framework Layer:** Permitted. The game orchestrates all framework submodules to build the game loop.
2. **Framework Layer -> Game Layer:** **FORBIDDEN**. The framework code must remain completely agnostic of the game's scenes, items, and assets.
3. **Cross-Module imports within Framework:** Permitted only when flowing from higher-level subsystem to lower-level (e.g. `navigation` depends on `scene` to check walkboxes, `animation` depends on `scene` to position characters/sprites).

