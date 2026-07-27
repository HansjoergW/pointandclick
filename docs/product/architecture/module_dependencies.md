# Module Structure and Dependencies

This document provides a visual representation of the project's architectural layers, modules, class relationships, and runtime execution loops (Draw & Control loops).

## 1. Architectural Layers & Module Dependencies

```mermaid
graph TD
    %% Layers
    subgraph Game_Layer ["Game Application Layer (src/game/)"]
        GameMain["main.py (GameWindow)"]
    end

    subgraph Framework_Layer ["Point & Click Framework (src/pacframework/)"]
        SceneMod["scene (SceneManager, Inventory)"]
        UIMod["ui (DialogUI)"]
        NavMod["navigation (Pathfinding)"]
        NarrativeMod["narrative (InkRunner)"]
        AnimMod["animation (Sprite/Sheet Rendering)"]
        AudioMod["audio (SFX & Music Mixer)"]
        ExceptionsMod["exceptions (Custom Engine Errors)"]
    end

    %% Dependencies
    GameMain --> SceneMod
    GameMain --> UIMod
    GameMain --> NarrativeMod
    GameMain --> AudioMod
    GameMain --> AnimMod
    GameMain --> NavMod
    GameMain --> ExceptionsMod

    UIMod --> ExceptionsMod
    SceneMod --> ExceptionsMod
    NarrativeMod --> ExceptionsMod
    NavMod --> SceneMod
    AnimMod --> SceneMod

    %% Styling
    classDef game fill:#1f77b4,stroke:#fff,stroke-width:2px,color:#fff;
    classDef framework fill:#2ca02c,stroke:#fff,stroke-width:2px,color:#fff;
    class GameMain game;
    class SceneMod,UIMod,NavMod,NarrativeMod,AnimMod,AudioMod,ExceptionsMod framework;
```

## 2. Core Classes & Component Connections

```mermaid
classDiagram
    class GameWindow {
        +SceneManager scene_manager
        +DialogUI dialog_ui
        +setup()
        +on_draw()
        +on_mouse_press(x, y, button, modifiers)
        +on_key_press(symbol, modifiers)
    }

    class SceneManager {
        +dict current_scene
        +bool debug_mode
        +load_scene(scene_id)
        +draw_background(width, height)
        +draw_foreground(width, height)
        +draw_debug()
        +get_hotspot_at(x, y)
        +is_walkable(x, y)
    }

    class DialogUI {
        +bool active
        +str speaker
        +str text
        +show_dialog(text, speaker, on_advance)
        +hide()
        +advance()
        +draw(width, height)
        +handle_click(x, y, width)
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

    GameWindow --> SceneManager : owns & orchestrates
    GameWindow --> DialogUI : owns & renders
    GameWindow --> InkRunner : evaluates narrative
    GameWindow --> Inventory : manages player items
```

## 3. Runtime Loops (Draw & Control Flow)

### 3.1 Frame Draw Loop (`on_draw`)
The render loop executes every frame to draw layers in Z-order:

```mermaid
sequenceDiagram
    autonumber
    participant Window as GameWindow
    participant Scene as SceneManager
    participant UI as DialogUI

    Window->>Window: clear()
    Window->>Scene: draw_background(width, height)
    Note over Window: [Future: Draw Player Character / Sprites]
    Window->>Scene: draw_foreground(width, height)
    Window->>Scene: draw_debug() (If debug_mode enabled)
    Window->>UI: draw(width, height) (If active)
```

### 3.2 Input & Event Control Flow
How user input is routed to UI, scene interactions, and story evaluation:

```mermaid
sequenceDiagram
    autonumber
    participant User as Player Input
    participant Window as GameWindow
    participant UI as DialogUI
    participant Scene as SceneManager
    participant Story as InkRunner

    alt Dialogue Active
        User->>Window: Click / SPACE / ENTER
        Window->>UI: handle_click() / advance()
        UI-->>Window: Close or Next Line
    else Scene Exploration
        User->>Window: Click Hotspot at (x, y)
        Window->>Scene: get_hotspot_at(x, y)
        alt Hotspot Hit
            Scene-->>Window: hotspot dict
            Window->>Story: evaluate_knot(action_knot)
            Story-->>Window: text output & events
            Window->>UI: show_dialog(text, speaker)
        else Walkable Click
            Window->>Scene: is_walkable(x, y)
            Note over Window: Pathfind & move player character
        end
    end
```

## 4. Dependency Rules
1. **Game Layer -> Framework Layer:** Permitted. The game orchestrates all framework submodules to build the game loop.
2. **Framework Layer -> Game Layer:** **FORBIDDEN**. The framework code must remain completely agnostic of the game's scenes, items, and assets.
3. **Cross-Module imports within Framework:** Permitted only when flowing from higher-level subsystem to lower-level (e.g. `navigation` depends on `scene` to check walkboxes, `animation` depends on `scene` to position characters/sprites).

