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
        +show_view(GameplayView)
    }

    class GameplayView {
        +SceneManager scene_manager
        +DialogUI dialog_ui
        +SceneSection scene_section
        +setup()
        +on_key_press(symbol, modifiers)
    }

    class SceneSection {
        +SceneManager scene_manager
        +on_draw()
        +on_mouse_press(x, y, button, modifiers)
        +on_key_press(symbol, modifiers)
    }

    class DialogUI {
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
    GameplayView --> SceneSection : registers in SectionManager
    GameplayView --> DialogUI : registers modal Section
    SceneSection --> SceneManager : renders background & debug
    DialogUI ..> arcade_Section : inherits (modal=True)
    SceneSection ..> arcade_Section : inherits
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

    Win->>View: on_draw()
    View->>SecMgr: draw_sections()
    SecMgr->>SceneSec: on_draw()
    Note over SceneSec: draw_background() -> draw_foreground() -> draw_debug()
    alt Dialogue Active (enabled=True)
        SecMgr->>DialogSec: on_draw() (Draws modal overlay on top)
    end
```

### 3.2 Input & Event Control Flow (Arcade Native Section Isolation)
How Arcade's `SectionManager` automatically routes user input via `modal=True`:

```mermaid
sequenceDiagram
    autonumber
    participant User as Player Input
    participant SecMgr as SectionManager
    participant DialogSec as DialogUI (modal=True)
    participant SceneSec as SceneSection
    participant Story as InkRunner

    alt Dialogue Active (DialogUI enabled)
        User->>SecMgr: Click / SPACE / ENTER
        SecMgr->>DialogSec: on_mouse_press() / on_key_press()
        Note over SecMgr: Modal section captures event; SceneSection receives NOTHING
        DialogSec->>DialogSec: advance() / hide()
    else Normal Exploration (DialogUI disabled)
        User->>SecMgr: Click Hotspot at (x, y)
        SecMgr->>SceneSec: on_mouse_press(x, y)
        SceneSec->>SceneSec: get_hotspot_at(x, y)
        alt Hotspot Hit
            SceneSec->>Story: evaluate_knot(action_knot)
            Story-->>DialogSec: show_dialog(text, speaker) (Enables modal section)
        else Walkable Click
            SceneSec->>SceneSec: is_walkable(x, y)
            Note over SceneSec: Pathfind & move player character
        end
    end
```

## 4. Dependency Rules
1. **Game Layer -> Framework Layer:** Permitted. The game orchestrates all framework submodules to build the game loop.
2. **Framework Layer -> Game Layer:** **FORBIDDEN**. The framework code must remain completely agnostic of the game's scenes, items, and assets.
3. **Cross-Module imports within Framework:** Permitted only when flowing from higher-level subsystem to lower-level (e.g. `navigation` depends on `scene` to check walkboxes, `animation` depends on `scene` to position characters/sprites).

