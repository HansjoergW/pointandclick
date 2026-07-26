# Module Structure and Dependencies

This document provides a visual representation of the project's architectural layers, modules, and permitted dependency directions.

## Visualizing Module Dependencies

```mermaid
graph TD
    %% Layers
    subgraph Game_Layer ["Game Application Layer (src/game/)"]
        GameMain["main.py (Game Loop / Window)"]
    end

    subgraph Framework_Layer ["Point & Click Framework (src/pacframework/)"]
        SceneMod["scene (SceneManager)"]
        NavMod["navigation (Pathfinding)"]
        NarrativeMod["narrative (InkRunner)"]
        AnimMod["animation (Sprite/Sheet Rendering)"]
        AudioMod["audio (SFX & Music Mixer)"]
        ExceptionsMod["exceptions (Custom Engine Errors)"]
    end

    %% Dependencies
    GameMain --> SceneMod
    GameMain --> NarrativeMod
    GameMain --> AudioMod
    GameMain --> AnimMod
    GameMain --> NavMod
    GameMain --> ExceptionsMod

    SceneMod --> ExceptionsMod
    NarrativeMod --> ExceptionsMod
    NavMod --> SceneMod
    AnimMod --> SceneMod

    %% Styling
    classDef game fill:#1f77b4,stroke:#fff,stroke-width:2px,color:#fff;
    classDef framework fill:#2ca02c,stroke:#fff,stroke-width:2px,color:#fff;
    class GameMain game;
    class SceneMod,NavMod,NarrativeMod,AnimMod,AudioMod,ExceptionsMod framework;
```

## Dependency Rules
1. **Game Layer -> Framework Layer:** Permitted. The game orchestrates all framework submodules to build the game loop.
2. **Framework Layer -> Game Layer:** **FORBIDDEN**. The framework code must remain completely agnostic of the game's scenes, items, and assets.
3. **Cross-Module imports within Framework:** Permitted only when flowing from higher-level subsystem to lower-level (e.g. `navigation` depends on `scene` to check walkboxes, `animation` depends on `scene` to position characters/sprites).
