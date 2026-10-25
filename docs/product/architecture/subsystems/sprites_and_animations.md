---
id: ARC-SPRITES-AND-ANIMATIONS
title: Sprites And Animations
type: architecture
status: approved
description: Architecture specification for Sprite Sheets, Manifest Conventions, Animation Lifecycles, and Tooling.
tags: [architecture, subsystem, sprites, animations, manifest, lpc, pacdesigner, cli]
---

# Subsystem: Sprite Sheets, Animation Manifests & Asset Conventions

## 1. Overview & Core Philosophy

The **Sprites & Animations Subsystem** unifies how 2D graphical sprites and frame sequences are defined, loaded, previewed, and animated across the `pacframework` engine and `pacdesigner` tooling.

### Single Source of Truth via Declarative Manifests
All animated entities—regardless of whether they are characters (player, NPCs), ambient creatures (rats, bats), or stationary objects (smoke, campfires, spinning coins)—are defined by a **YAML/JSON Sprite Manifest** (`SpriteManifestModel`).

The engine and editor enforce a strict architectural rule:
- **No Raw PNG Sniffing:** Neither runtime renderers nor editor canvas panes inspect raw PNG dimensions or guess layout types.
- **No Hardcoded Engine Crop Heuristics:** Hardcoded pixel/grid math (e.g. slicing row 10 / col 0 for LPC) is banned from presentation views and canvas drawings.
- **No Legacy Fallbacks:** Entities must supply a valid manifest file.

```mermaid
graph TD
    subgraph AssetLayer ["1. Asset & Tooling Layer"]
        LPCConfig["Character Definition (YAML)<br/>e.g. player_definition.yaml"]
        Tool["CLI Tooling / LPC Builder<br/>pac sprite build-lpc"]
        PNG["Spritesheet Image<br/>(e.g. player_sheet.png)"]
        YAML["Sprite Manifest<br/>(e.g. player.yaml)"]
    end

    subgraph ParsingLayer ["2. Unified Runtime Parsing"]
        Parser["ManifestSpriteSheet<br/>(pacframework.rendering.animation)"]
    end

    subgraph ConsumerLayer ["3. Engine & Tool Consumers"]
        Engine["Engine Runtime<br/>(EntitySpriteRenderer)"]
        Designer["Scene Designer<br/>(AnimatedDrawing / CanvasPane)"]
        Chooser["Animation Chooser / Inspector<br/>(Generic 'loop' Preview)"]
    end

    LPCConfig --> Tool
    Tool --> PNG
    Tool --> YAML
    PNG --> Parser
    YAML --> Parser
    Parser --> Engine
    Parser --> Designer
    Parser --> Chooser
```

---

## 2. Manifest Schema (`SpriteManifestModel`)

Each manifest conforms to `SpriteManifestModel` (`data/schemas/sprite.schema.json`):

```yaml
sprite_id: player
image: player_sheet.png
frame_size:
  width: 64
  height: 64
animations:
  walk_south:
    frames:
      - [0, 10]
      - [1, 10]
      - [2, 10]
    fps: 8.0
    loop: true
  idle_south:
    frames:
      - [0, 2]
      - [0, 2]
      - [0, 2]
      - [1, 2]
    fps: 2.0
    loop: true
  loop:
    frames:
      - [0, 10]
      - [0, 11]
      - [0, 8]
      - [0, 9]
    fps: 2.0
    loop: true
```

### Frame Indexing Formats
Frames in an animation sequence are expressed either as:
1. `[col, row]` coordinates (0-indexed, where `[0, 0]` is top-left frame).
2. Linear integer frame indices `[0, 1, 2, ...]` (row-major).

---

## 3. Standardized Animation Naming Conventions

To provide predictable behavior across runtime state machines, movement controllers, and authoring tools, animations adhere to strict naming conventions:

### 3.1 Stationary & Object Animations (`"loop"`)
For non-locomotive objects (e.g. smoke puffs, spinning items, fires, flickering lights), animations must use the identifier:
- **`"loop"`**: The default continuous animation sequence.
  - Replaces legacy and misleading names like `"run"`.
  - Default action in `StationaryMovementConfig` (`action: "loop"`).

### 3.2 Directional Locomotion Animations
For characters and entities that traverse the scene in 4 directions:
- **`walk_north`**, **`walk_south`**, **`walk_east`**, **`walk_west`**
- **`run_north`**, **`run_south`**, **`run_east`**, **`run_west`** (optional fast movement)

### 3.3 Directional Idle Keyframes (`idle_<direction>`)
When an entity stops moving or rests statically in a specific orientation:
- **`idle_south`**, **`idle_east`**, **`idle_north`**, **`idle_west`**
- **Single-Frame Definition:** Each `idle_<direction>` consists of exactly **1 frame** (the canonical standing posture for that orientation, e.g. column 0 of the walk row).
- **Default Frame Rate:** `fps: 1.0`, `loop: true`.

### 3.4 Directional Wait Animations (`wait_<direction>`)
When an entity remains inactive for an extended period and plays an idle breathing/fidgeting/blinking cycle:
- **`wait_south`**, **`wait_east`**, **`wait_north`**, **`wait_west`**
- **Multi-Frame Sequence:** Animated sequence (e.g. repeated resting keyframe with subtle breathing or head movement).
- **Runtime Transition:** In `EntitySpriteRenderer`, if the character is not moving, the renderer plays `wait_<direction>` if available, falling back to static `idle_<direction>`.

### 3.5 Turntable Preview Animation (`"loop"`)
For all animated entities (characters, creatures, scenery objects), manifests define a standard `"loop"` sequence:
- **Scenery & Stationary Objects:** The standard continuous animation sequence (e.g. smoke rising, flame flickering, coin rotating).
- **Multi-Directional Characters:** A turntable sequence cycling through the 1-frame idle posture of each direction (e.g. `[idle_south, idle_east, idle_north, idle_west]`).
- **Tooling Parity:** Enables visual dialogs (such as an Animation Chooser or Asset Inspector) to uniformly display a revolving preview for all entities without requiring branching logic between characters and objects.

---

## 4. LPC (Liberated Pixel Cup) Manifest Layout

LPC spritesheets follow a standardized 21-row layout (64x64 pixels per frame). Generated LPC companion manifests map these rows deterministically:

| LPC Action | Row Range | Directions | Standard Frame Mapping in Manifest |
| :--- | :--- | :--- | :--- |
| **Spellcast** | Rows 0..3 | N (0), W (1), S (2), E (3) | Frames 0..6 (7 frames) |
| **Thrust** | Rows 4..7 | N (4), W (5), S (6), E (7) | Frames 0..7 (8 frames) |
| **Walk** | Rows 8..11 | N (8), W (9), S (10), E (11) | Frames 0..8 (9 frames) |
| **Slash** | Rows 12..15 | N (12), W (13), S (14), E (15) | Frames 0..5 (6 frames) |
| **Shoot** | Rows 16..19 | N (16), W (17), S (18), E (19) | Frames 0..12 (13 frames) |
| **Hurt / Die** | Row 20 | Single direction | Frames 0..5 (6 frames) |

### LPC Directional Idle Keyframes (1 Frame Each)
- **`idle_north`**: Walk Row 8, Col 0: `[[0, 8]]` (fps: 1.0)
- **`idle_west`**: Walk Row 9, Col 0: `[[0, 9]]` (fps: 1.0)
- **`idle_south`**: Walk Row 10, Col 0: `[[0, 10]]` (fps: 1.0)
- **`idle_east`**: Walk Row 11, Col 0: `[[0, 11]]` (fps: 1.0)

### LPC Directional Wait Sequences (Multi-Frame)
- **`wait_north`**: Cast Row 0 frames: `[[0, 0], [0, 0], [0, 0], [1, 0]]` (fps: 2.0)
- **`wait_west`**: Cast Row 1 frames: `[[0, 1], [0, 1], [0, 1], [1, 1]]` (fps: 2.0)
- **`wait_south`**: Cast Row 2 frames: `[[0, 2], [0, 2], [0, 2], [1, 2]]` (fps: 2.0)
- **`wait_east`**: Cast Row 3 frames: `[[0, 3], [0, 3], [0, 3], [1, 3]]` (fps: 2.0)

### LPC Turntable Loop
- **`loop`**: `[[0, 10], [0, 11], [0, 8], [0, 9]]` (fps: 2.0, South -> East -> North -> West)

---

## 5. Tooling & CLI Integration

### 5.1 LPC Character Generation Workflow
When building an LPC character from layered part definitions (e.g. `player_definition.yaml`):

```bash
# Generate PNG spritesheet and companion player.yaml manifest simultaneously
poetry run pac sprite build --config demo_game/assets/sprites/player/player_definition.yaml
```

The tool:
1. Calls `lpcg-build` to composite the layers into the target spritesheet PNG.
2. Emits the companion `<character_id>.yaml` manifest matching `SpriteManifestModel` with all pre-mapped animations (`walk_*`, `idle_*`, `wait_*`, `loop`, `cast`, `thrust`, `slash`, `shoot`, `die`).

---

## 6. Framework & Designer Execution

1. **`ManifestSpriteSheet`:**
   - Single loader for all animated sprites.
   - Caches parsed frames per animation key.
   - When an entity rests:
     1. Plays `wait_<direction>` if available.
     2. Falls back to static `idle_<direction>`.
     3. Falls back to frame 0 of `walk_<direction>`.
2. **`AnimatedSpriteDrawable`:**
   - Configured with `image: "sprites/.../<sprite>.yaml"`.
   - Loads uniformly via `ManifestSpriteSheet`.
3. **`AnimatedDrawing` (in `pacdesigner` Canvas):**
   - Reads `<sprite>.yaml`.
   - **Default Canvas Preview Keyframe:**
     - Defaults to **`loop` frame 0** (for objects and turntable characters).
     - If `loop` is not defined, uses `idle_south` frame 0, or first frame of the first defined animation.
   - Completely decoupled from any pixel row or LPC specifics.
